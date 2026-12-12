"""Army specialists: new roles for the Legion, the Squad and the raiders, each built from its own army's kit and
palette. Per army: a rocket man (bazooka), a gun emplacement (gunner behind cover with a tripod gun), a holy
mage; plus a flamethrower + gas mask trooper and an arcanist for the two armies that lacked them, and the
raiders' chainsaw rollerskater. Shared magic pieces: burst (rays in a disc), star_burst (rays in all directions).
"""
import numpy as np

from body import Figure, sgn, R, L
from scene import unit, perp_frame
from squad import (P, soldier as sq_soldier, kit, helmet as sq_helmet, bare_head, gear, hold, place_hand, low_ready,
                   anchor, STAND, AIM, WIDE, ATTN, KNEEL, KNEEL_DROP)
import legion as lg
import raiders as rd
from characters2 import hood_up


def rot(f, v):
    """Turn a torso-frame offset by the figure's twist."""
    c, s_ = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])

HOLY, HOLY_LT, PSI, TOXIC, FIRE_LT = "#ffd36b", "#fff1b8", "#c07bff", "#9cff4a", "#ffd060"
GILT = "#c9a43a"


def magic_materials(sc):
    sc.material("glow", HOLY, HOLY_LT, PSI, TOXIC, FIRE_LT, rd.K["FIRE"], P["LENS"], P["LAMP"])
    sc.material("metal", GILT)


def frame(d, u):
    d = unit(d)
    u = unit(np.asarray(u, float) - d * np.dot(u, d))
    return d, u, np.cross(d, u)


# ---------------------------------------------------------------- magic
def burst(sc, c, n, colour, count=14, r_in=0.4, r_out=3.0, rad=0.15, seed=0, tilt=0.0, core_r=None):
    """Rays of light fanning out in the plane normal to n (tilt > 0 leans them toward n)."""
    rng = np.random.default_rng(seed)
    c = np.asarray(c, float)
    n = unit(n)
    u, v = perp_frame(n)
    if core_r:
        sc.sphere(c, core_r, colour, k=0.1, sharp=0.6, mat="glow")
    for i in range(count):
        a = 2 * np.pi * i / count + rng.uniform(-0.1, 0.1)
        dr = unit(u * np.cos(a) + v * np.sin(a) + n * (tilt + rng.uniform(-0.12, 0.12)))
        ln = r_out * (1.0 if i % 2 == 0 else 0.72) * rng.uniform(0.9, 1.1)
        sc.capsule(c + dr * r_in, c + dr * ln, rad if i % 2 == 0 else rad * 0.8, 0.1, colour, k=0.05, sharp=0.9,
                   mat="glow")


def thrust_rays(sc, c, fwd, colour, count=9, length=4.0, spread=0.55, bias=(0, 0, 0), rad=0.16, seed=0, r_in=0.4):
    """Arcane rays: an irregular, lopsided sheaf of jagged bolts thrusting forward along fwd from c (not a radial
    star: symmetric bursts read as holy light, see NOTES). bias leans the whole sheaf to one side."""
    rng = np.random.default_rng(seed)
    c, fwd = np.asarray(c, float), unit(fwd)
    a, b = perp_frame(fwd)
    bias = np.asarray(bias, float)
    for i in range(count):
        ang = rng.uniform(0, 2 * np.pi)
        sp = spread * rng.uniform(0.15, 1.0)
        dr = unit(fwd + (a * np.cos(ang) + b * np.sin(ang)) * sp + bias)
        ln = length * rng.uniform(0.4, 1.15)
        kink = (a * rng.normal() + b * rng.normal()) * 0.12 * ln
        p0 = c + dr * r_in
        pts = [p0, p0 + dr * ln * 0.45 + kink, p0 + dr * ln * 0.75 - kink * 0.5, p0 + dr * ln]
        r0 = rad * rng.uniform(0.75, 1.15)
        sc.chain(pts, [r0, r0 * 0.85, r0 * 0.7, 0.09], colour, k=0.04, sharp=0.9, mat="glow")


def star_burst(sc, c, colour, count=18, r_in=0.8, r_out=3.4, rad=0.15, seed=0, min_z=-0.35):
    """Rays in every direction (Fibonacci sphere), skipping the ones pointing too far down."""
    rng = np.random.default_rng(seed)
    c = np.asarray(c, float)
    gold = np.pi * (3 - np.sqrt(5))
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count
        if z < min_z:
            continue
        r = np.sqrt(1 - z * z)
        dr = np.array([r * np.cos(gold * i), r * np.sin(gold * i), z])
        ln = r_out * (1.0 if i % 2 == 0 else 0.7) * rng.uniform(0.9, 1.1)
        sc.capsule(c + dr * r_in * 0.8, c + dr * ln, rad if i % 2 == 0 else rad * 0.8, 0.1, colour, k=0.05,
                   sharp=0.9, mat="glow")


def fire_gout(sc, tip, d, u, length=4.2, r1=1.25, seed=0):
    """A roll of flame from a nozzle: swelling, rising, licking."""
    rng = np.random.default_rng(seed)
    for i in range(9):
        t = i / 8
        p = tip + d * length * t + u * (0.9 * t * t) + rng.normal(0, 0.18, 3) * t
        r = 0.28 + (r1 - 0.28) * t ** 0.8
        sc.sphere(p, r, FIRE_LT if i < 2 else rd.K["FIRE"], k=0.35, sharp=0.5, mat="glow", noise=(0.08, 3, 1))
    for j in range(4):  # licks curling off the top
        a = rng.uniform(0.4, 0.9)
        p = tip + d * length * a + u * 0.9 * a * a
        sc.capsule(p, p + u * rng.uniform(1.0, 1.6) + d * 0.6 + rng.normal(0, 0.4, 3) * (1, 0, 0), 0.4, 0.1,
                   rd.K["FIRE"], k=0.2, sharp=0.5, mat="glow")


# ---------------------------------------------------------------- rocket men
def grip_scaled(sc, P0, d, u, s):
    """Context: draw a gun `s` times bigger about its pistol grip (P0 = bore above the grip)."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    return sc.scaled(s, pivot=P0 - unit(u - d * 0.25) * 0.85)


TUBE_S, LAUNCHER_S, PLASMA_S, EMPLACE_S = 1.25, 1.3, 1.45, 1.3


def rocket_tube(sc, f, P0, d, u, colour="#4f5440"):
    with grip_scaled(sc, P0, d, u, TUBE_S):
        _rocket_tube(sc, f, P0, d, u, colour)


def _rocket_tube(sc, f, P0, d, u, colour="#4f5440"):
    """1940s-style rocket launcher: plain olive tube, flared muzzle, wire blast guard, wooden stock and grips."""
    C = lg.C
    d, u, v = frame(d, u)
    T = P0 + u * 0.9
    O, S, W = colour, C["STEEL"], C["WOOD"]
    g = unit(u - d * 0.25)
    sc.capsule(T - d * 5.0, T + d * 5.0, 0.5, None, O, k=0.05, sharp=1.0)
    sc.cylinder(T + d * 5.2, d, 0.66, 0.3, 0.08, O, k=0.08)                         # flared muzzle
    for e in (5.5, -5.3):
        sc.cylinder(T + d * e, d, 0.4, 0.6, 0.05, None, op="s", k=0.03)            # open both ends
    sc.torus(T - d * 4.4, d, 0.8, 0.09, colour=S, k=0.03, sharp=1.0)               # wire blast guard
    for a in (0.0, 2.1, 4.2):
        q = u * np.cos(a) + v * np.sin(a)
        sc.capsule(T - d * 3.6 + q * 0.48, T - d * 4.4 + q * 0.8, 0.08, None, S, k=0.02)
    for t in (-2.3, 2.6):
        sc.torus(T + d * t, d, 0.52, 0.08, colour=S, k=0.02, sharp=1.0)
    sc.box(T - d * 1.5 - u * 0.66, (0.28, 1.1, 0.28), 0.12, W, axes=(v, d), k=0.08)  # shoulder stock
    sc.capsule(P0 + u * 0.3, P0 - g * 0.85, 0.24, 0.22, W, k=0.06)                   # pistol grip
    sc.capsule(P0 + d * 2.2 + u * 0.4, P0 + d * 2.2 - u * 0.4, 0.22, 0.2, W, k=0.06)  # fore grip
    sc.box(T + d * 0.8 - u * 0.62, (0.3, 0.45, 0.22), 0.06, S, axes=(v, d), k=0.04)   # battery box
    for t in (-0.8, 3.4):  # leaf sights on the left of the tube
        sc.box(T + d * t - v * 0.58 + u * 0.3, (0.06, 0.1, 0.38), 0.03, S, axes=(v, d), k=0.02)


def lg_bazooka(sc):
    C = lg.C
    f = lg.soldier(sc, 13, legs=AIM, head_tilt=0.15, head_turn=-0.05, skin=1)
    magic_materials(sc)
    lg.dress_body(sc, f, cross_strap=False)
    d, u = unit((0.05, -1, 0.06)), np.array([0, 0, 1.0])
    P0 = anchor(f, 0.25, -2.4, 0.6)  # tube rides on top of the pauldron, both grips ahead of the shoulder
    hold(f, P0, d, u, fore=2.2, poleR=(-1, 0.2, -0.8), poleL=(1, 0.2, -1), scale=TUBE_S)
    lg.dress_arms(sc, f)
    rocket_tube(sc, f, P0, d, u, colour="#4f5440")  # olive drab: the red pauldrons are enough red
    sc.box(f.t(0, 2.5, 20.4), (1.5, 0.7, 1.9), 0.35, C["KHAKI"], k=0.2)  # rocket bag
    for x in (-0.8, 0.0, 0.8):
        b, top = f.t(x, 2.6, 21.6), f.t(x * 1.25, 2.9, 24.2)
        sc.capsule(b, top, 0.38, 0.14, "#4f5440", k=0.05)
        sc.sphere(top, 0.15, C["BRASS"], k=0.03)
    sc.torus(f.t(0, 0.2, 21.2), unit((0.6, 0.02, 0.8)), 2.9, 0.12, Rv=1.95, colour=C["LEATHER"], k=0.06)
    lg.helmet(sc, f)
    lg.canteen(sc, f)
    return f


def scrap_launcher(sc, f, P0, d, u):
    """A rusty pipe with a painted warhead jammed in the front, held together with tape."""
    K = rd.K
    d, u, v = frame(d, u)
    T = P0 + u * 0.95
    g = unit(u - d * 0.25)
    sc.capsule(T - d * 4.4, T + d * 3.8, 0.6, None, K["RUST"], k=0.05, sharp=1.0, noise=(0.03, 5, 0))
    sc.cylinder(T - d * 4.6, d, 0.44, 0.6, 0.05, None, op="s", k=0.03)
    sc.sphere(T + d * 4.1, 0.82, "#a8321e", k=0.1, sharp=0.97)                     # warhead
    sc.capsule(T + d * 4.1, T + d * 5.9, 0.8, 0.14, "#a8321e", k=0.1, sharp=0.97)
    sc.torus(T + d * 4.2, d, 0.82, 0.12, colour="#d8c24a", k=0.03)                  # yellow band
    sc.capsule(T + d * 5.8, T + d * 6.3, 0.16, 0.1, K["CHROME"], k=0.03)            # fuse
    for t in (-2.6, 1.4):
        sc.torus(T + d * t, d, 0.64, 0.14, colour=K["CLOTH"], k=0.03, noise=(0.02, 10, 2))
    sc.box(T - d * 0.6 + v * 0.62, (0.05, 1.4, 0.16), 0.03, "#d8c24a", axes=(v, d), k=0.02)  # painted stripe
    sc.capsule(P0 + u * 0.4, P0 - g * 0.85, 0.24, 0.22, K["WOOD"], k=0.06)
    sc.chain([T + d * 2.0 - u * 0.5, P0 + d * 2.2 - u * 0.2, P0 + d * 2.0 - u * 0.6], [0.16] * 3, K["SCRAP_DK"],
             k=0.05)
    for s_ in (-0.25, 0.25):  # fork sight
        sc.capsule(T + d * 1.6 - v * 0.45 + u * 0.2, T + d * 1.6 - v * (0.45 + s_ * 0.4) + u * 1.1, 0.07, None,
                   K["CHROME"], k=0.02)


def rd_rocket(sc):
    K = rd.K
    f = rd.raider(sc, 7, "#9a6a4a", legs=AIM, build="muscular", head_tilt=0.12, head_turn=-0.05)
    magic_materials(sc)
    f.trousers(K["CLOTH"], thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.5, cuff=K["SCRAP"])
    f.torso()
    rd.scrap_plate(sc, f, colour=K["SCRAP"])
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"])
    d, u = unit((0.04, -1, 0.06)), np.array([0, 0, 1.0])
    P0 = anchor(f, -0.2, -2.6, 0.2)  # tube rides on top of the right shoulder, both grips out in front of it
    hold(f, P0, d, u, fore=2.3, poleR=(-1, 0.2, -0.8), poleL=(1, 0.2, -1))
    rd.tyre_pauldron(sc, f, L)
    rd.wraps(sc, f, R)
    rd.wraps(sc, f, L)
    scrap_launcher(sc, f, P0, d, u)
    a, b = f.t(1.6, 2.5, 16.6), f.t(-1.0, 2.6, 24.6)  # spare rocket strapped across the back
    sc.capsule(a, b, 0.55, 0.5, K["RUST"], k=0.06)
    sc.capsule(b, b + unit(b - a) * 1.5, 0.7, 0.12, "#a8321e", k=0.08)
    for t in (0.3, 0.7):
        sc.torus(a + (b - a) * t, unit(b - a), 0.6, 0.12, colour=K["LEATHER_DK"], k=0.03)
    fw = rot(f, (0, -1, 0))  # scars and war paint on the bare chest and arms
    rd.scar(sc, f.t(-1.8, -2, 23.0), f.t(0.6, -2, 19.6), fw, seed=1)
    rd.scar(sc, f.t(1.2, -2, 21.8), f.t(2.2, -2, 20.4), fw, stitches=False, seed=2)
    rd.paint_stripes(sc, f.t(0.6, -2, 22.6), f.t(2.0, -2, 20.6), fw, "#8a1a14", width=0.28, n=3, gap=0.55)
    el, sh = f.J["elbowL"], f.J["shoulderL"]
    rd.scar(sc, sh + (el - sh) * 0.3, sh + (el - sh) * 0.8, (1, -0.3, 0), seed=3)
    f.head()
    f.brows("#1a1210", 1.0)
    rd.war_paint(sc, f, "#8a1a14")
    hp, hf = f.hp, unit(f.hp(0, -1, 0) - f.J["head"])
    rd.scar(sc, hp(0.75, -1.2, 0.9), hp(1.0, -1.2, -0.9), hf, r=0.08, seed=4)  # through the left brow
    for x in (-0.25, 0.0, 0.25):  # chin stripes
        rd.paint_stripes(sc, hp(x, -1.4, -1.2), hp(x, -1.4, -1.9), hf, "#8a1a14", width=0.12, n=1)
    rd.goggles(sc, f, on_eyes=False)
    rd.mohawk(sc, f, "#3a8a3a", 1.0)
    return f


def sq_launcher(sc, P0, d, u):
    with grip_scaled(sc, P0, d, u, LAUNCHER_S):
        _sq_launcher(sc, P0, d, u)


def _sq_launcher(sc, P0, d, u):
    """Twin-tube guided launcher with a top optic."""
    G, GL, AD = P["GUN"], P["GUN_LT"], P["ARMOR_DK"]
    d, u, v = frame(d, u)
    T = P0 + u * 1.15 + d * 0.3
    ax = (v, d)
    g = unit(u - d * 0.25)
    sc.box(T, (0.62, 4.9, 0.85), 0.22, AD, axes=ax, k=0.08, sharp=1.0)
    for z in (-0.38, 0.38):
        for e in (5.1, -5.1):
            sc.cylinder(T + d * e + u * z, d, 0.32, 0.6, 0.05, None, op="s", k=0.03)
        sc.point(T + d * 4.6 + u * z, P["LAMP"])
    for t in (-3.6, 3.7):
        sc.box(T + d * t, (0.7, 0.18, 0.93), 0.06, G, axes=ax, k=0.04, sharp=1.0)
    sc.box(T + d * 1.6 + v * 0.62, (0.06, 1.2, 0.12), 0.03, P["STRIPE"], axes=ax, k=0.02)
    sc.box(T + d * 0.6 + u * 1.15, (0.3, 0.9, 0.35), 0.12, G, axes=ax, k=0.05, sharp=1.0)  # optic
    sc.sphere(T + d * 1.55 + u * 1.15, 0.22, P["LENS"], k=0.03, mat="glow")
    sc.capsule(P0 + u * 0.3, P0 - g * 0.85, 0.24, 0.22, G, k=0.06, sharp=1.0)
    sc.capsule(P0 + d * 2.4 + u * 0.3, P0 + d * 2.4 - u * 0.4, 0.22, 0.2, G, k=0.06, sharp=1.0)


def sq_rocket(sc):
    f = sq_soldier(sc, 13, legs=KNEEL, drop=KNEEL_DROP, head_tilt=0.12, head_turn=-0.05)
    magic_materials(sc)
    d, u = unit((0.04, -1, 0.05)), np.array([0, 0, 1.0])
    P0 = anchor(f, -0.3, -2.4, 0.6)  # twin tube rides on top of the pauldron, both grips ahead of the shoulder
    hold(f, P0, d, u, fore=2.4, poleR=(-1, 0.2, -0.8), poleL=(1, 0.2, -1), scale=LAUNCHER_S)
    kit(sc, f)
    sq_launcher(sc, P0, d, u)
    for x in (-0.75, 0.75):  # two reload canisters on the pack
        sc.box(f.t(x, 3.3, 22.4), (0.55, 0.55, 2.0), 0.2, P["ARMOR"], k=0.1)
        sc.point(f.t(x, 2.7, 24.45), P["LAMP"])
    sq_helmet(sc, f)
    gear(sc, f, "holster", "canteen")
    return f


# ---------------------------------------------------------------- flamers
def respirator(sc, f):
    hp = f.hp
    for s_ in (-1, 1):
        ax = unit(hp(s_ * 0.8, -0.8, -0.5) - f.J["head"])
        c = hp(s_ * 1.05, -1.7, -1.25)
        sc.cylinder(c, ax, 0.42, 0.3, 0.1, P["GUN_LT"], k=0.06)
        sc.cylinder(c + ax * 0.32, ax, 0.3, 0.05, 0.03, P["ARMOR_DK"], k=0.03)


def plasma_flamer(sc, f, P0, d, u):
    G, GL, AD = P["GUN"], P["GUN_LT"], P["ARMOR_DK"]
    d, u, v = frame(d, u)
    ax = (v, d)
    g = unit(u - d * 0.25)
    G0 = P0 - g * 0.85
    with sc.scaled(PLASMA_S, pivot=G0):  # the gun itself at heroic scale; the back pack stays as it is
        sc.box(P0 + d * 0.3, (0.36, 1.5, 0.55), 0.16, G, axes=ax, k=0.06, sharp=1.0)
        sc.capsule(P0 - u * 0.35, P0 - g * 0.85, 0.24, 0.22, G, k=0.06, sharp=1.0)
        sc.capsule(P0 + d * 1.6, P0 + d * 4.6, 0.3, 0.26, GL, k=0.05, sharp=1.0)
        for t in (2.6, 3.2, 3.8):
            sc.torus(P0 + d * t, d, 0.36, 0.08, colour=AD, k=0.02, sharp=1.0)
        sc.cylinder(P0 + d * 4.8, d, 0.4, 0.25, 0.08, AD, k=0.04)
        sc.sphere(P0 + d * 5.2, 0.24, P["LAMP"], k=0.05, sharp=0.6, mat="glow")  # pilot flame
        sc.capsule(P0 + d * 5.2, P0 + d * 5.7 + u * 0.4, 0.17, 0.1, P["LAMP"], k=0.05, mat="glow")
        sc.box(P0 + d * 0.3 + v * 0.37, (0.04, 0.9, 0.1), 0.02, P["STRIPE"], axes=ax, k=0.02)
    for x in (-0.95, 0.95):  # fuel cells
        sc.capsule(f.t(x, 3.75, 18.8), f.t(x, 3.75, 23.6), 0.78, None, "#3a4252", k=0.1, sharp=0.97, mat="satin")
        sc.torus(f.t(x, 3.75, 21.2), (0, 0, 1), 0.8, 0.1, colour=P["LENS"], k=0.03, mat="glow")
        sc.cylinder(f.t(x, 3.75, 24.4), (0, 0, 1), 0.45, 0.18, 0.05, GL, k=0.04)
    hs = G0 + (P0 - d * 1.1 - u * 0.2 - G0) * PLASMA_S  # hose leaves the back of the scaled gun
    sc.chain([hs, hs - d * 0.6 - u * 1.2, f.t(-1.8, 1.6, 16.8), f.t(-0.95, 3.75, 18.2)], [0.22] * 4, AD, k=0.2)


def sq_flamer(sc):
    f = sq_soldier(sc, 14, legs=STAND, head_turn=0.05, build="heavy")
    magic_materials(sc)
    P0, d, u = low_ready(f)
    P0 = P0 + (0, 0.2, 0.4)
    hold(f, P0, d, u, fore=2.4, scale=PLASMA_S)
    kit(sc, f)
    plasma_flamer(sc, f, P0, d, u)
    sq_helmet(sc, f)
    respirator(sc, f)
    gear(sc, f, "knife", "holster")
    return f


def raider_mask(sc, f):
    """Leather hood-mask with big round eyepieces and a single fat filter can."""
    K, hp = rd.K, f.hp
    fwd = unit(hp(0, -1, 0) - f.J["head"])
    with sc.dense(1.4):
        sc.ellipsoid(hp(0, -0.1, 0.05), (1.78, 1.98, 2.02), K["LEATHER_DK"], k=0.15, sharp=0.95, noise=(0.03, 6, 1))
        for s_ in (-1, 1):
            c = hp(s_ * 0.66, -1.75, 0.2)
            sc.cylinder(c, fwd, 0.5, 0.22, 0.08, K["SCRAP_DK"], k=0.05)
            sc.cylinder(c - fwd * -0.22, fwd, 0.39, 0.03, 0.02, K["GLASS"], k=0.02, mat="gloss")
        fa = unit(fwd + unit(hp(0, 0, -1) - f.J["head"]) * 0.45)
        c = hp(0, -2.2, -1.05)
        sc.cylinder(c, fa, 0.72, 0.42, 0.12, K["RUST"], k=0.08)
        for t in (-0.15, 0.15):
            sc.torus(c + fa * t, fa, 0.74, 0.07, colour=K["SCRAP_DK"], k=0.02)
        sc.cylinder(c + fa * 0.45, fa, 0.5, 0.05, 0.03, K["SCRAP_DK"], k=0.02)
    rd.rivets(sc, hp(0, -1.85, 1.0), ((1, 0, 0), (0, 0, 1)), (1.0, 0.25), 5)


def junk_flamer(sc, f, P0, d, u):
    K = rd.K
    d, u, v = frame(d, u)
    g = unit(u - d * 0.25)
    sc.capsule(P0 - d * 1.0, P0 + d * 4.6, 0.22, 0.2, K["SCRAP_DK"], k=0.04)
    sc.cylinder(P0 + d * 4.75, d, 0.36, 0.28, 0.06, K["BRASS"], k=0.04)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.85, 0.24, 0.22, K["WOOD"], k=0.06)
    sc.capsule(P0 + d * 0.9, P0 + d * 0.9 + u * 0.6, 0.08, None, K["SCRAP"], k=0.02)  # valve
    sc.torus(P0 + d * 0.9 + u * 0.65, u, 0.42, 0.09, colour="#a8321e", k=0.02)
    sc.torus(P0 + d * 3.0, d, 0.3, 0.12, colour=K["CLOTH"], k=0.02, noise=(0.02, 10, 2))
    fire_gout(sc, P0 + d * 4.55, d, u, length=8.0, r1=1.7, seed=3)  # a long roll of fire, well out in front
    for x in (-1.05, 1.05):  # propane bottles
        sc.capsule(f.t(x, 3.1, 18.2), f.t(x, 3.1, 22.6), 1.0, None, "#d8d2c2", k=0.1, sharp=0.95, noise=(0.03, 5, 0))
        sc.cylinder(f.t(x, 3.1, 23.9), (0, 0, 1), 0.42, 0.3, 0.06, K["BRASS"], k=0.04)
        sc.torus(f.t(x, 3.1, 23.75), (0, 0, 1), 0.55, 0.14, colour=K["SCRAP_DK"], k=0.05)
    for z in (19.0, 22.0):
        sc.torus(f.t(0, 2.2, z), (0, 0, 1), 3.0, 0.14, Rv=2.3, colour=K["LEATHER_DK"], k=0.05)
    sc.chain([P0 - d * 1.0, P0 - d * 1.4 - u * 1.6, f.t(-1.9, 1.8, 15.8), f.t(-1.05, 3.1, 16.9)], [0.17] * 4,
             K["RUBBER"], k=0.2)


def rd_flamer(sc):
    K = rd.K
    f = rd.raider(sc, 8, "#c89a74", legs=WIDE, build="heavy", head_turn=0.05, head_tilt=0.05)
    magic_materials(sc)
    f.trousers(K["LEATHER_DK"], thick=0.26)
    f.boots(K["RUBBER"], height=0.55, cuff=K["SCRAP_DK"])
    f.torso()
    f.shirt("#5e5a3a", thick=0.22, noise=(0.05, 4, 0))
    sc.ellipsoid(f.t(0, -0.3, 15.6), (2.8, 2.05, 7.2), K["LEATHER"], shell=0.15, k=0.1, sharp=0.9,
                 clip=((0, 1, 0), f.t(0, -0.7, 15.6)), clipk=0.05, noise=(0.04, 4, 0))  # welder's apron
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"])
    P0, d, u = low_ready(f)
    P0 = P0 + (0, 0.1, 0.3)
    hold(f, P0, d, u, fore=2.1)
    rd.tyre_pauldron(sc, f, R, spikes=False)
    rd.wraps(sc, f, R, K["LEATHER"])
    rd.wraps(sc, f, L, K["LEATHER"])
    junk_flamer(sc, f, P0, d, u)
    f.head()
    raider_mask(sc, f)
    rd.mohawk(sc, f, "#e07a1a", 1.4)
    return f


# ---------------------------------------------------------------- arcanists
def sq_arcanist(sc):
    f = sq_soldier(sc, 15, legs=WIDE, head_tilt=0.05, head_turn=-0.1, female=True, build="avg")
    magic_materials(sc)
    hand = f.J["shoulderR"] + np.array([0.6, -6.2, 0.9])
    place_hand(f, R, hand, (0, -0.15, 1), (0, -1, 0), "open", pole=(-1, 0.2, -0.8))
    hl = f.J["shoulderL"] + np.array([1.0, -2.0, -5.8])
    place_hand(f, L, hl, (0.3, -0.4, -1), (0, -1, 0), "open", pole=(1, 0.5, -0.5))
    kit(sc, f)
    bare_head(sc, f, "#c99a7a", "#2a1a2e", "bun")
    hp = f.hp
    fwd = unit(hp(0, -1, 0) - f.J["head"])
    for s_ in (-1, 1):  # eyes lit from within
        q = sc.surface(hp(s_ * 0.55, -4, 0.05), -fwd)
        if q is not None:
            sc.sphere(q, 0.18, PSI, k=0.02, mat="glow")
    sc.torus(hp(0, 0.1, 0.95), unit(hp(0, 0, 1) - f.J["head"]), 1.68, 0.1, colour=P["GUN_LT"], k=0.04)  # circlet
    q = sc.surface(hp(0, -4, 1.0), -fwd)
    if q is not None:
        sc.octa(q, 0.25, 1.5, PSI, k=0.03, mat="glow")
    for sd in (R, L):  # psi coils round the forearms
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        for t in (0.35, 0.7):
            sc.torus(el + (wr - el) * t, unit(wr - el), 0.86, 0.09, colour=PSI, k=0.03, mat="glow")
    w = f.J["wristR"]  # hex ward before the palm, rays bursting out of it
    n = np.array([0, -1.0, 0])
    c = w + np.array([0, -1.6, 1.3])
    hexv = [c + np.array([np.cos(a), 0, np.sin(a)]) * 1.55 for a in np.linspace(0, 2 * np.pi, 7)]
    for a, b in zip(hexv[:-1], hexv[1:]):
        sc.capsule(a, b, 0.13, None, PSI, k=0.03, mat="glow")
    sc.torus(c, n, 0.85, 0.11, colour=PSI, k=0.03, mat="glow")
    sc.sphere(c, 0.42, PSI, k=0.1, sharp=0.6, mat="glow")
    for hv in hexv[0:6:2]:  # spokes tie the hex ward and inner ring to the core
        sc.capsule(c, hv, 0.12, None, PSI, k=0.03, mat="glow")
    thrust_rays(sc, c, n, PSI, count=11, length=4.2, spread=0.7, bias=(-0.35, 0, 0.2), seed=3, r_in=0.15)
    sc.capsule(w + (0, -0.05, 0.5), c, 0.16, None, PSI, k=0.05, mat="glow")
    g = f.J["gripL"]  # crackle round the lowered hand
    thrust_rays(sc, g, (0.2, -1, -0.3), PSI, count=5, length=1.6, spread=0.9, bias=(0.3, 0, 0), rad=0.12, seed=4,
                r_in=0.3)
    sc.sphere(g, 0.38, PSI, k=0.05, mat="glow")
    return f


def rd_arcanist(sc):
    K = rd.K
    SKIN, COAT = "#8a5a3c", "#5a4e3a"
    f = rd.raider(sc, 9, SKIN, legs=WIDE, build="slim", head_tilt=-0.3)
    magic_materials(sc)
    f.trousers(K["CLOTH"], thick=0.22)
    f.boots(K["LEATHER_DK"], height=0.4)
    f.torso(colour=COAT)
    f.shirt(COAT, thick=0.2, noise=(0.05, 4, 0))
    rd.duster(sc, f, COAT, hem=7.0)
    orb = f.t(0, -1.3, 31.2)
    for sd in (R, L):
        x = sgn(sd)
        place_hand(f, sd, orb + (x * 1.45, 0.15, -0.5), (x * 0.25, 0, 1), (-x, 0, 0), "open",
                   pole=(x, 0.4, -0.5))
        f.sleeve(sd, COAT, thick=0.2, to=0.7, noise=(0.05, 4, 0))
        rd.wraps(sc, f, sd)
    sc.sphere(orb, 0.95, TOXIC, k=0.1, sharp=0.6, mat="glow")
    for nrm in ((1, 0, 0.3), (0.3, 1, -0.2)):
        sc.torus(orb, unit(nrm), 1.35, 0.1, colour=TOXIC, k=0.03, mat="glow")
    thrust_rays(sc, orb, (0.25, -1, 0.35), TOXIC, count=13, length=4.4, spread=0.75, bias=(0.3, 0, 0.15), seed=5,
                r_in=0.8)
    for sd in (R, L):  # the light runs down the arms
        g = f.J["grip" + sd]
        sc.capsule(g, orb, 0.14, None, TOXIC, k=0.03, mat="glow")
    rd.bandolier(sc, f, side=-1, shells=TOXIC)  # vials
    from characters2 import mantle
    mantle(sc, f, "#3e3428", thick=0.32, noise=(0.07, 6, 1))  # ragged fur mantle over the shoulders
    fw = rot(f, (0, -1, 0))
    for (x, z, c) in ((-1.6, 19.2, "#6a5a3a"), (1.7, 18.4, "#4a5444"), (-0.9, 16.0, "#7a4a32")):  # patches
        q = sc.surface(f.t(x, -6, z), fw)
        if q is not None:
            sc.box(q - fw * 0.02, (0.55, 0.05, 0.5), 0.04, c, axes=(rot(f, (1, 0, 0.12 * x)), fw), k=0.04)
            for dx in (-0.45, 0.45):
                for dz in (-0.4, 0.4):
                    sc.sphere(q + rot(f, (dx, -0.06, dz)), 0.06, K["CHROME"], k=0.01)
    c = f.belt(17.4, K["LEATHER_DK"], K["BRASS"], thick=0.34)
    for x in (-1.9, 1.6):  # pouches on the belt
        sc.box(c + rot(f, (x, -1.1, -0.5)), (0.45, 0.3, 0.5), 0.12, K["LEATHER"], k=0.08)
    for i, x in enumerate((-0.7, 0.2, 0.9)):  # fetishes hanging off the belt: a vial, a bird skull, feathers
        a_ = c + rot(f, (x, -1.55, -0.2))
        b_ = a_ + np.array([0.05 * i, -0.1, -1.3 - 0.3 * i])
        sc.capsule(a_, b_, 0.05, None, K["CLOTH"], k=0.02)
        if i == 0:
            sc.capsule(b_ - (0, 0, 0.1), b_ - (0, 0, 0.7), 0.2, None, TOXIC, k=0.04, mat="glow")
        elif i == 1:
            sc.ellipsoid(b_ - (0, 0, 0.3), (0.28, 0.32, 0.26), "#e8e0c8", k=0.06)
            sc.capsule(b_ - (0, 0.2, 0.35), b_ - (0, 0.75, 0.5), 0.1, 0.03, "#e8e0c8", k=0.03)
        else:
            for j in range(3):
                sc.ellipsoid(b_ + (0.15 * (j - 1), 0, -0.5), (0.1, 0.05, 0.55), ("#3a3a3a", "#6a2a1a", "#d8d0b8")[j],
                             k=0.03)
    for sd in (R, L):  # leather bracers with glowing etched runes
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        sc.capsule(wr + (el - wr) * 0.15, wr + (el - wr) * 0.6, 0.6, 0.68, K["LEATHER"], k=0.08)
        for t in (0.25, 0.45):
            sc.torus(wr + (el - wr) * t, el - wr, 0.66, 0.06, colour=TOXIC, k=0.02, mat="glow")
    for i, a in enumerate(np.linspace(-0.9, 0.9, 7)):  # necklace of teeth and bones
        p = f.t(np.sin(a) * 1.5, -1.95 + 0.4 * abs(np.sin(a)), 22.6 - 0.9 * np.cos(a))
        sc.capsule(p, p + (0, -0.1, -0.55 if i % 2 else -0.35), 0.13, 0.1, "#e8e0c8", k=0.05)
    f.head()
    f.brows("#1a1210", 0.9)
    rd.war_paint(sc, f, TOXIC)
    hood_up(sc, f, COAT)
    return f


WISPS = ("#1a3cff", "#3f86ff", "#8fd0ff", "#eef8ff", "#2a5ae8")  # psychic energy: electric blues to white (5 entries: callers index % 5)


def wisp(sc, a, b, colour, seed=0, curl=0.5, r0=0.15, r1=0.1, n=13):
    """A thin glowing wisp from a to b, curling round the straight line (psychic energy, smoke)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(seed)
    uu, vv = perp_frame(unit(b - a))
    ph, turns = rng.uniform(0, 2 * np.pi), rng.uniform(0.6, 1.1)
    pts = [a + (b - a) * t + (uu * np.cos(ph + t * turns * 2 * np.pi) + vv * np.sin(ph + t * turns * 2 * np.pi))
           * curl * np.sin(np.pi * t) for t in np.linspace(0, 1, n)]
    sc.chain(pts, list(np.linspace(r0, r1, n)), colour, k=0.05, sharp=1.0, mat="glow")


def rd_psycho(sc):
    """Psychic maniac in the grip of a splitting headache: a wiry raider in a studded biker cut over a torn
    straitjacket, leathers and spiked wristbands, a club patch on his back, staggering on
    buckling knees, head wrenched over onto one shoulder, one hand shoving at his temple and the other clawing into
    his scalp where the rig bolted into his skull has split it open; light wells out of the crack and runs
    down his face. Eyes bulging, teeth bared in a rictus, veins standing out on the temples, a nosebleed. The junk
    he can't stop lifting whirls up out of the crack on curling wisps of electric-blue psychic energy (hubcap, knife, bottle, bolts)."""
    K = rd.K
    SKIN, JACKET, STRAP, VEST = "#d8b49a", "#cfc6b0", "#5a4a36", "#262220"
    STAGGER = (((-1.0, -3.0, 9.0), (-2.5, -2.4, 4.1), (-0.6, -1, 0)), ((2.5, 1.3, 9.3), (3.2, 3.7, 4.4), (0.4, -1, 0.35)))
    f = rd.raider(sc, 21, SKIN, legs=STAGGER, build="slim", lean=0.26, twist=0.3, drop=1.3, head_tilt=0.22,
                  head_turn=0.2, roll=0.5)
    magic_materials(sc)
    sc.material("glow", *WISPS)
    sc.material("leather", VEST)
    f.trousers(VEST, thick=0.22)
    f.boots(K["RUBBER"], height=0.5, cuff=K["CHROME"])
    f.torso(colour=JACKET, chest=False)
    f.shirt(JACKET, thick=0.24, noise=(0.05, 4, 0))
    # biker cut over the straitjacket: studded leather, open down the front, club patch on the back
    fwd = unit(rot(f, (0, -1, -f.lean)))
    ex = rot(f, (1, 0, 0))
    for sx in (-1, 1):  # two front panels, each cut back from the centre line: a V opening down the front
        n = unit(-sx * ex + fwd * 1.2)
        sc.ellipsoid(f.J["chest"], (2.4 * f.w + 0.6, 2.05, 2.55), VEST, shell=0.15, k=0.3, sharp=0.95,
                     clip=(n, f.t(sx * 0.35, -1.0, 22.2)), clip2=((0, 0, -1), f.t(0, 0, 18.4)), clipk=0.1)
        sc.ellipsoid(f.t(0, 0.05, 19.4), (1.75 * f.w + 0.55, 1.8, 2.35), VEST, shell=0.15, k=0.3, sharp=0.95,
                     clip=(n, f.t(sx * 0.5, -0.8, 19.4)), clip2=((0, 0, -1), f.t(0, 0, 17.3)), clipk=0.1)
    bk = unit(rot(f, (0, 1, f.lean)))
    for zz, xs in ((23.5, (-2.0, -1.4, -0.8, 0.8, 1.4, 2.0)), (22.8, (-1.7, -1.1, 1.1, 1.7))):  # yoke studs
        for xx in xs:
            q = sc.surface(f.t(xx, 5.0, zz), -bk)
            if q is not None:
                sc.sphere(q, 0.15, K["CHROME"], k=0.03, sharp=1.0)
    q = sc.surface(f.t(0, 5.0, 20.6), -bk)
    if q is not None:  # club patch: a cracked skull in a red ring, a rocker above
        sc.cylinder(q + bk * 0.02, bk, 1.15, 0.06, 0.03, "#7a1e16", k=0.02)
        sc.cylinder(q + bk * 0.07, bk, 0.85, 0.05, 0.02, "#d8c890", k=0.02)
        sc.ellipsoid(q + bk * 0.12 + (0, 0, 0.1), (0.42, 0.08, 0.48), "#2a2420", axes=(rot(f, (1, 0, 0)), bk), k=0.02)
        sc.capsule(q + bk * 0.2 + (0.05, 0, 0.5), q + bk * 0.2 + (-0.1, 0, -0.1), 0.06, None, WISPS[2], k=0.01, mat="glow")
        sc.box(q + bk * 0.04 + (0, 0, 1.55), (1.3, 0.05, 0.26), 0.08, "#d8c890", axes=(rot(f, (1, 0, 0)), bk), k=0.02)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.38)
    rd.chain(sc, f.t(-1.2, -1.75, 17.1), f.t(-2.4, 0.4, 16.0), 0.2, K["CHROME"])  # wallet chain
    x, fw, up = rd._head_axes(f)
    hd = lambda v: f.hp(*v) - f.J["head"]  # noqa: E731  head-frame direction
    # left heel of the hand shoving at the left temple, pushing the head over; right hand clawing into the scalp
    nL, fL = unit(hd((-1, 0.1, -0.15))), unit(hd((0.1, 0.35, 1)))
    place_hand(f, L, f.hp(1.42, -0.35, 0.45) + nL * 0.25 + fL * 0.45, fL, nL, "claw", pole=(1, 0.3, -0.4))
    nR, fR = unit(hd((0.75, -0.1, -0.65))), unit(hd((0.6, -0.35, 0.7)))
    place_hand(f, R, f.hp(-1.1, 0.25, 1.35) + nR * 0.25 + fR * 0.4, fR, nR, "claw", pole=(-1, 0.2, 0.5))
    for sd in (R, L):
        f.sleeve(sd, JACKET, thick=0.22, to=0.92, noise=(0.05, 4, 0))
        el, w = f.J["elbow" + sd], f.J["wrist" + sd]  # spiked leather wristband
        a = unit(el - w)
        c = w + (el - w) * 0.3
        sc.capsule(c - a * 0.35, c + a * 0.35, 0.74, None, VEST, k=0.05)
        uu, vv = perp_frame(a)
        for i in range(6):
            o = uu * np.cos(i * 1.05) + vv * np.sin(i * 1.05)
            sc.capsule(c + o * 0.6, c + o * 1.1, 0.13, 0.04, K["CHROME"], k=0.02, sharp=1.0)
    # straitjacket straps: around the chest, the sleeve ends trailing loose, buckles
    for z, rw, ry in ((21.6, 2.4 * f.w + 0.2, 1.75), (19.4, 1.75 * f.w + 0.22, 1.5)):  # snug on the shirt
        c = f.t(0, 0, z)
        sc.torus(c, (0, 0, 1), rw, 0.16, Rv=ry, colour=STRAP, k=0.08)
        sc.box(f.t(0.8, -ry - 0.05, z), (0.25, 0.08, 0.22), 0.04, K["SCRAP"], k=0.03)  # buckle
    for sd in (R, L):  # long strap ends swinging from each cuff
        w = f.J["wrist" + sd]
        sc.chain([w + (0, 0, -0.1), w + (sgn(sd) * 0.4, 0.3, -1.4), w + (sgn(sd) * 0.3, 0.7, -2.8)], [0.15, 0.14, 0.12],
                 STRAP, k=0.05)
        sc.box(w + (sgn(sd) * 0.3, 0.7, -2.9), (0.2, 0.07, 0.22), 0.03, K["SCRAP"], k=0.03)
    sc.chain([f.t(0, 1.6, 17.2), f.t(0.3, 2.2, 14.4), f.t(-0.2, 2.6, 12.0)], [0.14, 0.13, 0.12], STRAP, k=0.06)
    rd.spiked_collar(sc, f, spikes=8, lift=0.75, R=1.1, band=0.26)  # leather spiked choker, riding high
    f.head()
    hp = f.hp
    sc.ellipsoid(hp(0, 0.3, 1.0), (1.55, 1.75, 0.75), "#5a4030", k=0.4, sharp=0.9, noise=(0.08, 6, 1))  # shaved stubble
    rd.knit_brows(sc, f, "#3a2a20", 1.2)
    rd.manic_eyes(sc, f, WISPS[2], glow=True, size=1.1)
    rd.bared_teeth(sc, f, gape=0.0, width=0.6)
    sc.chain([hp(0.15, -1.8, -0.5), hp(0.25, -1.75, -0.8), hp(0.42, -1.65, -1.25), hp(0.5, -1.45, -1.7)],
             [0.1, 0.09, 0.08, 0.06], "#6a1810", k=0.03)  # nosebleed
    rd.veins(sc, f, [[(-1.3, -0.75, 0.25), (-1.2, -0.85, 0.6), (-1.15, -0.65, 0.95), (-1.05, -0.8, 1.3)],
                     [(-1.2, -0.85, 0.6), (-0.95, -1.15, 0.85)],
                     [(1.3, -0.8, 0.2), (1.25, -0.6, 0.55), (1.1, -0.85, 0.9)],
                     [(0.2, -1.55, 0.65), (0.3, -1.45, 1.0), (0.15, -1.25, 1.4), (0.3, -0.95, 1.75)]])
    # the skull rig: bolts screwed into the bone, cables down the back; the skull has split between them
    with sc.dense(1.6):
        crack = rd.skull_crack(sc, f, [(-0.3, 1.0, 1.75), (-0.05, 0.55, 1.95), (-0.35, 0.1, 1.95), (-0.1, -0.4, 1.85),
                                       (-0.45, -0.85, 1.55), (-0.3, -1.2, 1.15)], WISPS[2], drips=(4, 5))
        for p in ((0.55, 0.6, 1.8), (-1.0, 0.7, 1.4), (0.5, -0.6, 1.75), (-0.2, 1.5, 1.2)):
            q, dn = rd._on_skull(sc, f, p)
            if q is not None:
                sc.cylinder(q + dn * 0.1, dn, 0.17, 0.25, 0.03, K["SCRAP_DK"], k=0.02)
                sc.cylinder(q + dn * 0.35, dn, 0.28, 0.08, 0.03, K["SCRAP"], k=0.02)
        for sd in (-1, 1):
            sc.chain([hp(sd * 0.55, 1.2, 1.3), hp(sd * 1.1, 2.1, -0.2), f.t(sd * 1.2, 1.9, 22.6)], [0.11] * 3,
                     K["RUBBER"], k=0.05)
    # the junk storm, boiling up out of the crack on a braid of electric-blue psychic wisps
    root = crack[1]
    junk_c = root + np.array([1.6, 0.6, 4.4])
    for i in range(3):
        wisp(sc, root, junk_c, WISPS[i], seed=i, curl=0.55, r0=0.17, r1=0.13)
    for i, (a, b) in enumerate(((crack[3], (-0.6, -0.6, 2.6)), (crack[0], (-0.9, 0.9, 2.2)), (crack[2], (0.9, -0.4, 2.9)),
                                (crack[4], (-1.3, -0.8, 1.6)))):  # loose wisps licking up out of the split
        wisp(sc, a, a + np.array(b), WISPS[(i + 3) % len(WISPS)], seed=10 + i, curl=0.5, r0=0.15, r1=0.1)
    sc.sphere(junk_c, 0.4, WISPS[2], k=0.1, mat="glow")
    items = [("hubcap", junk_c + (0.8, 0.5, 1.2)), ("knife", junk_c + (-1.7, -0.7, 0.7)),
             ("bottle", junk_c + (1.8, -1.0, -0.6)), ("bolt", junk_c + (-0.5, -1.2, 2.3)),
             ("bolt", junk_c + (0.4, 1.1, -0.8))]
    rng = np.random.default_rng(21)
    for kind, p in items:
        for j in range(2):
            wisp(sc, junk_c, p, WISPS[int(rng.integers(len(WISPS)))], seed=int(rng.integers(1000)), curl=0.4,
                 r0=0.14, r1=0.13)
        if kind == "hubcap":
            n = unit((0.5, -0.7, 0.5))
            sc.cylinder(p, n, 1.2, 0.12, 0.1, "#b8bcc0", k=0.05, sharp=1.0)
            sc.cylinder(p + n * 0.15, n, 0.45, 0.1, 0.05, K["SCRAP_DK"], k=0.03)
        elif kind == "knife":
            d = unit((0.6, -0.3, 0.8))
            sc.box(p + d * 0.9, (0.25, 1.1, 0.06), 0.03, "#c8ccd0", axes=(unit(np.cross(d, (0, 0, 1))), d), k=0.02)
            sc.capsule(p - d * 0.3, p - d * 1.2, 0.2, None, K["LEATHER_DK"], k=0.03)
        elif kind == "bottle":
            d = unit((-0.4, 0.2, 1))
            sc.capsule(p - d * 0.6, p + d * 0.5, 0.45, 0.45, "#4a6a3a", k=0.1, mat="gloss")
            sc.capsule(p + d * 0.5, p + d * 1.3, 0.18, 0.16, "#4a6a3a", k=0.08, mat="gloss")
        else:
            d = unit(rng.normal(size=3))
            sc.cylinder(p, d, 0.14, 0.5, 0.02, K["SCRAP"], k=0.02)
            sc.cylinder(p + d * 0.5, d, 0.28, 0.12, 0.03, K["SCRAP_DK"], k=0.02)
    return f


def hacksaw(sc, grip, d, up, L=4.2, H=1.5, K=None):
    """A hacksaw: pistol handle at grip, a bent bar frame running forward along d, the toothed blade below."""
    K = K or rd.K
    d = unit(d); up = unit(np.asarray(up, float) - d * np.dot(up, d))
    v = np.cross(d, up)
    sc.capsule(grip - up * 0.5, grip + up * 0.6, 0.22, 0.2, "#7a2a1e", k=0.04)               # handle
    top0, top1 = grip + up * H, grip + up * H + d * L
    sc.chain([grip + up * 0.5, top0, top1, top1 - up * (H - 0.15)], [0.09] * 4, K["SCRAP"], k=0.03)
    b0, b1 = grip + up * 0.15 + d * 0.1, top1 - up * (H - 0.15)
    sc.box((b0 + b1) / 2, (0.08, np.linalg.norm(b1 - b0) / 2, 0.22), 0.03, "#c0c4c8", axes=(v, unit(b1 - b0)), k=0.02)
    for t in np.linspace(0.05, 0.95, 12):  # teeth, big enough to survive the mesh
        p = b0 + (b1 - b0) * t - up * 0.2
        sc.capsule(p, p - up * 0.2 + d * 0.1, 0.08, 0.02, "#c0c4c8", k=0.01)


def rd_butcher(sc):
    """The butcher: a hulking raider in a blood-crusted leather apron, far too many hacksaws: one raised overhead
    welded to a cleaver, one thrust forward, a fan of them on his back, more on the belt; meat hooks on chains, a
    sharpening steel, goggles and a leather muzzle."""
    from machines import blood
    K = rd.K
    SKIN, APRON = "#c8906a", "#5a3a28"
    BRACE = (((-2.8, 0.4, 9.6), (-3.4, 1.8, 4.2), (-0.5, -1, 0.1)), ((2.6, -2.4, 9.6), (3.0, -3.0, 4.1), (0.4, -1, 0)))
    f = rd.raider(sc, 22, SKIN, legs=BRACE, build="heavy", lean=0.18, twist=-0.3, drop=0.9, head_tilt=0.15,
                  head_turn=0.15)
    magic_materials(sc)
    f.trousers(K["CLOTH"], thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.45)
    f.torso()
    sc.ellipsoid(f.t(0, -0.3, 19.6), (2.9, 1.9, 3.4), SKIN, k=0.6)  # gut
    # the apron: neck strap, heavy leather bib down past the knees, stiff with old blood
    sc.ellipsoid(f.t(0, -0.2, 16.4), (3.0, 2.55, 6.8), APRON, shell=0.22, k=0.4, sharp=0.9, noise=(0.05, 4, 0),
                 clip=((0, 1, 0), f.t(0, -0.5, 16)), clip2=((0, 0, 1), f.t(0, 0, 22.8)), clipk=0.2)
    for s_ in (-1, 1):
        sc.capsule(f.t(s_ * 1.6, -1.9, 22.4), f.J["neck"] + (s_ * 0.8, 0.3, 0.2), 0.16, None, APRON, k=0.1)
    sc.torus(f.t(0, 0.1, 18.2), (0, 0, 1), 3.25, 0.2, Rv=2.35, colour=K["LEATHER_DK"], k=0.08)  # apron ties / belt
    fw = rot(f, (0, -1, 0.0))
    sc.box(f.t(0, -2.4, 20.4), (1.9, 0.14, 2.4), 0.12, APRON, axes=(rot(f, (1, 0, 0)), unit(fw + np.array([0, 0, 0.0]))),
           k=0.35, noise=(0.04, 4, 0))  # the bib, standing proud of the gut
    # right arm raised: the cleaver-saw; left arm thrust forward with a hacksaw
    place_hand(f, R, f.J["shoulderR"] + rot(f, (0.2, 0.6, 5.2)), (0, 0.15, 1), (1, 0, 0), "grip", pole=(-1, 0.4, -0.4))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.4, -5.6, -0.6)), rot(f, (0, -1, 0.1)), (0, 0, -1), "grip",
               pole=(1, 0.3, -0.8))
    for sd in (R, L):
        rd.wraps(sc, f, sd, K["LEATHER_DK"])
    g = f.J["gripR"]
    cd = unit(rot(f, (0.1, -0.6, 0.8)))  # cleaver: handle, broad blade, a hacksaw blade bolted along its spine
    sc.capsule(g - cd * 0.7, g + cd * 0.7, 0.24, 0.24, lg.C["WOOD"], k=0.04)
    sv = unit(np.cross(cd, (1, 0, 0)))
    blade_c = g + cd * 2.6 + sv * 0.6
    sc.box(blade_c, (1.25, 1.9, 0.07), 0.08, "#9a9ea2", axes=(sv, cd), k=0.03)
    sc.sphere(blade_c + sv * 0.6 - cd * 1.1, 0.2, None, op="s", k=0.02)  # hanging hole
    hacksaw(sc, g + cd * 0.9 - sv * 0.5, cd, -sv, L=3.4, H=0.8)
    blood(sc, blade_c + sv * 0.6, np.cross(sv, cd), n=4, size=0.45, seed=1, spread=0.7)
    blood(sc, blade_c + sv * 0.6, -np.cross(sv, cd), n=3, size=0.45, seed=2, spread=0.7)
    hacksaw(sc, f.J["gripL"], rot(f, (0, -1, 0.1)), (0, 0, 1), L=3.6)
    # the fan of hacksaws on his back, handles up
    bk = f.t(0, 2.0, 20.5)
    sc.box(bk, (1.6, 0.4, 1.8), 0.3, K["LEATHER_DK"], k=0.2)
    for i, a in enumerate(np.linspace(-0.9, 0.9, 6)):
        dd = unit(rot(f, (np.sin(a), 0.15, np.cos(a))))
        hacksaw(sc, bk + dd * 1.4 + rot(f, (0, 0.5, 0)), dd, rot(f, (0, 1, 0)), L=3.0, H=1.0)
    # belt: hacksaws hanging, meat hooks on chains, the sharpening steel
    for x in (-2.6, 2.4):
        p = f.t(x, -0.6, 17.6)
        hacksaw(sc, p, (np.sign(x) * 0.15, 0.1, -1), (0, -1, 0), L=2.6, H=1.0)
    for x in (-1.4, 0.8):
        p = f.t(x, -2.0, 17.8)
        rd.chain(sc, p, p + (0.2, -0.3, -2.4), r=0.18)
        hk = p + (0.2, -0.3, -2.7)
        sc.chain([hk, hk + (0, -0.2, -0.8), hk + (0, -0.9, -1.1), hk + (0, -1.1, -0.5)], [0.14, 0.13, 0.11, 0.05],
                 K["SCRAP"], k=0.03)
    for s_ in (-1, 1):  # two crossed on the bib
        a = f.t(s_ * 1.5, -2.62, 21.8)
        hacksaw(sc, a, (-s_ * 0.65, -0.05, -0.75), (0, -1, 0.1), L=3.6, H=1.1)
    for sd in (R, L):  # and one down each boot
        an = f.J["ankle" + sd]
        hacksaw(sc, an + (sgn(sd) * 0.7, -0.2, 2.6), (0, 0.05, -1), (sgn(sd), 0, 0), L=2.6, H=0.9)
    st = f.t(2.6, 0.6, 17.4)
    sc.capsule(st, st + (0.2, 0.3, -4.0), 0.12, 0.08, "#b8bcc0", k=0.02)
    sc.capsule(st - (0, 0, -0.1), st + (0, 0, 1.0), 0.22, 0.22, lg.C["WOOD"], k=0.03)
    for i in range(6):  # blood caked on the apron
        q = sc.surface(f.t(-1.4 + 0.6 * i, -6, 12 + (i * 1.7) % 7), (0, 1, 0))
        if q is not None:
            sc.ellipsoid(q, (0.55, 0.12, 0.8), "#4a1410" if i % 2 else "#5e1a12", k=0.05, noise=(0.05, 7, 1))
    f.head()
    f.brows("#2a1a12", 1.2)
    rd.goggles(sc, f)
    hp = f.hp
    sc.ellipsoid(hp(0, -1.2, -1.0), (1.45, 1.0, 0.75), K["LEATHER_DK"], k=0.2,
                 clip=((0, 1, 0), hp(0, -0.6, 0)))  # leather muzzle over mouth and jaw
    for x in (-0.6, 0.0, 0.6):
        sc.sphere(hp(x, -2.05, -1.0), 0.12, K["SCRAP"], k=0.02)
    sc.capsule(hp(-1.3, -0.6, 1.6), hp(0.6, -1.4, 1.0), 0.08, None, "#a85a4a", k=0.03)  # stitched scar
    # old wounds everywhere the apron doesn't cover: shoulders, upper arms, back, the gut's flank
    bk = rot(f, (0, 1, 0))
    rd.scar(sc, f.t(-2.0, 2, 23.6), f.t(1.2, 2, 19.0), bk, r=0.14, n=12, seed=31)
    rd.scar(sc, f.t(1.8, 2, 23.0), f.t(2.4, 2, 20.0), bk, r=0.1, stitches=False, seed=32)
    rd.scar(sc, f.t(-0.6, 2, 18.6), f.t(1.6, 2, 18.9), bk, r=0.1, seed=33)
    for sd, sd_ in ((R, -1), (L, 1)):
        sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
        out = unit(np.array([sd_, -0.4, 0.2]))
        rd.scar(sc, sh + (el - sh) * 0.15, sh + (el - sh) * 0.75, out, r=0.1, seed=34 + sd_)
    rd.scar(sc, f.t(-2.6, -1, 21.6), f.t(-2.9, -1, 19.0), rot(f, (-1, -0.3, 0)), r=0.1, stitches=False, seed=37)
    hf = unit(hp(0, -1, 0) - f.J["head"])
    rd.scar(sc, hp(-0.95, -1.0, 0.9), hp(-0.55, -1.0, -0.5), hf, r=0.07, seed=38)  # through the right eyebrow
    return f


# ---------------------------------------------------------------- holy mages
def lg_chaplain(sc):
    C = lg.C
    f = lg.soldier(sc, 14, legs=STAND, head_tilt=-0.15, head_turn=0.1, skin=3)
    magic_materials(sc)
    lg.dress_body(sc, f, cross_strap=False)
    hand = f.J["shoulderR"] + np.array([-0.3, -2.4, 6.0])
    place_hand(f, R, hand, (0, -0.2, 1), (0, -1, 0), "open", pole=(-1, 0.3, -0.5))
    bk = f.t(0.9, -2.55, 19.8)
    place_hand(f, L, bk + (0.95, -0.1, 0), (-1, -0.1, 0), (0, 1, 0), "grip", pole=(1, 0.3, -0.8))
    lg.dress_arms(sc, f, armband=C["WHITE"], sigil=False)
    sc.box(bk, (1.0, 0.32, 1.3), 0.1, "#5a1e1a", k=0.05)  # the book
    sc.box(bk + (-0.08, 0, 0), (0.95, 0.26, 1.22), 0.05, "#efe6cc", k=0.03)
    q = sc.surface(bk + (0, -3, 0), (0, 1, 0))
    if q is not None:
        burst(sc, q + (0, -0.05, 0), (0, -1, 0), GILT, count=8, r_in=0.15, r_out=0.6, rad=0.1, core_r=0.22)
    for x in (-0.95, 0.95):  # stole
        q = sc.surface(f.t(x, -5, 23.2))
        if q is not None:
            sc.box(q + (0, -0.05, -3.4), (0.42, 0.1, 3.6), 0.06, C["WHITE"], k=0.08)
            sc.box(q + (0, -0.06, -6.9), (0.44, 0.12, 0.18), 0.04, GILT, k=0.03)
    w = f.J["wristR"]  # a sun held up in the open hand
    c = w + np.array([0, -1.3, 1.7])
    sc.sphere(c, 0.65, HOLY_LT, k=0.1, sharp=0.6, mat="glow")
    sc.torus(c, (0, -1, 0), 1.25, 0.12, colour=HOLY, k=0.03, mat="glow")
    burst(sc, c, (0, -1, 0), HOLY, count=20, r_in=0.6, r_out=3.7, rad=0.15, seed=7)
    sc.capsule(w + (0, -0.4, 0.5), c, 0.16, None, HOLY, k=0.03, mat="glow")
    lg.cap(sc, f)
    return f




RECEIPT, PRINT = "#f1ede2", "#2a2a30"


def purity_seal(sc, start, dirn, rng, strips=2):
    """Squad purity seal as printed paper, not wax: a stamped paper tag stuck to whatever the probe from `start`
    along `dirn` hits, with long receipt-like strips of printed litany hanging from it under gravity, laid along
    the surface and curling off at the ends."""
    sc.material("matte", RECEIPT)
    dirn = unit(dirn)
    q = sc.surface(np.asarray(start, float), dirn)
    if q is None:
        return
    n = -dirn
    dn = np.array([0, 0, -1.0]) - n * n[2]
    dn = unit(dn) if np.linalg.norm(dn) > 0.2 else perp_frame(n)[0]
    side = np.cross(n, dn)
    with sc.detail(0.04):
        sc.box(q + n * 0.05, (0.42, 0.32, 0.05), 0.03, RECEIPT, axes=(side, dn), k=0.03)  # the stamped tag
        sc.box(q + n * 0.11, (0.28, 0.2, 0.02), 0.01, P["STRIPE"], axes=(side, dn), k=0.01)  # its printed seal mark
        for i in range(strips + 1):
            ln = rng.uniform(0.8, 1.3)
            top = q + side * (0.26 * (i - strips / 2)) + dn * 0.2
            sc.box(top + dn * ln + n * 0.04, (0.11, ln, 0.03), 0.02, RECEIPT, axes=(side, dn), k=0.03)
            end = top + dn * 2 * ln + n * 0.04
            sc.capsule(end, end + dn * 0.2 + n * 0.25, 0.06, None, RECEIPT, k=0.03)  # curling off the armour
            for t in np.arange(0.2, 2 * ln - 0.1, 0.16):  # printed lines, receipt style
                for w in (-0.05, 0.03):
                    sc.point(top + dn * t + side * w + n * 0.08, PRINT)


def sq_sanctifier(sc):
    f = sq_soldier(sc, 16, legs=ATTN, head_tilt=-0.05, build="muscular")
    magic_materials(sc)
    f.arm(R, f.t(-4.3, 1.1, 20.0), f.t(-5.0, -2.4, 20.8), "grip", palm=(1, 0, 0))
    place_hand(f, L, f.J["shoulderL"] + np.array([1.4, -4.6, -1.2]), (0.2, -0.2, 1), (0, -1, 0), "open",
               pole=(1, 0.2, -0.8))
    kit(sc, f)
    g = f.J["gripR"]
    lo, hi = g + (0, 0, 3.3 - g[2]), g + (0, 0, 33.5 - g[2])
    sc.capsule(lo, hi, 0.2, 0.18, P["GUN_LT"], k=0.04, sharp=1.0)  # emitter staff
    for z in (hi[2] - 1.2, g[2] + 1.0, g[2] - 1.0):
        sc.cylinder(np.array([hi[0], hi[1], z]), (0, 0, 1), 0.32, 0.25, 0.08, P["GUN"], k=0.04)
    top = hi + np.array([0, 0, 1.0])
    sc.torus(top, (0, -1, 0), 0.9, 0.12, colour=P["GUN"], k=0.04)
    sc.octa(top, 0.5, 1.6, HOLY_LT, k=0.05, mat="glow")
    star_burst(sc, top, HOLY, count=16, r_in=0.6, r_out=2.6, rad=0.14, seed=8, min_z=-0.5)
    # purity seals all over: chest, pauldrons, thighs, helmet, pack and staff
    rng = np.random.default_rng(16)
    sh_r, sh_l = f.J["shoulderR"], f.J["shoulderL"]
    for start, dirn in ((f.t(1.0, -5, 21.8), (0, 1, 0)), (f.t(-1.3, -5, 19.6), (0, 1, 0)),
                        (sh_r + (-4.5, -0.4, -0.3), (1, 0, 0)), (sh_l + (4.5, -0.4, -0.3), (-1, 0, 0)),
                        (f.J["hipR"] + (f.J["kneeR"] - f.J["hipR"]) * 0.3 + (-0.3, -4, 0), (0, 1, 0)),
                        (f.J["hipL"] + (f.J["kneeL"] - f.J["hipL"]) * 0.45 + (0.3, -4, 0), (0, 1, 0)),
                        (f.t(0.9, 5, 21.2), (0, -1, 0))):
        purity_seal(sc, start, dirn, rng)
    hj = f.J["head"]
    nh = unit(f.hp(1.2, -0.6, 0.7) - hj)
    purity_seal(sc, hj + nh * 4.5, -nh, rng, strips=1)
    purity_seal(sc, g + (0, -3, 2.6), (0, 1, 0), rng)  # on the staff above the fist
    hc = f.t(0, 2.0, 28.4)  # projected halo on a mast from the pack
    sc.capsule(f.t(0, 2.9, 23.4), hc + (0, 0, -2.35), 0.2, 0.16, P["GUN_LT"], k=0.05, sharp=1.0)
    sc.torus(hc, (0, 1, 0), 2.35, 0.17, colour=HOLY, k=0.04, mat="glow")
    burst(sc, hc, (0, 1, 0), HOLY, count=16, r_in=2.4, r_out=3.4, rad=0.12, seed=9)
    sq_helmet(sc, f, medic=True)
    w = f.J["wristL"]
    star_burst(sc, f.J["gripL"] + (0, -0.6, 0.6), HOLY, count=10, r_in=0.3, r_out=1.3, rad=0.12, seed=10, min_z=-1)
    sc.sphere(f.J["gripL"] + (0, -0.6, 0.6), 0.35, HOLY_LT, k=0.08, mat="glow")
    return f


def rd_prophet(sc):
    K = rd.K
    SKIN, ROBE = "#b07a56", "#c8bca0"
    f = rd.raider(sc, 10, SKIN, legs=STAND, build="slim", head_tilt=-0.2, head_turn=0.15)
    magic_materials(sc)
    f.trousers(K["CLOTH"])
    f.boots(K["LEATHER_DK"], height=0.35)
    f.torso(colour=ROBE)
    f.shirt(ROBE, thick=0.25, noise=(0.05, 4, 0))
    sc.cone(0, 0.3, 4.4, 20.4, 4.0, 2.45, ROBE, folds=8, famp=0.5, shell=0.2, expo=1.3, k=0.6, noise=(0.06, 4, 0))
    sh = f.t(0, 0.25, 22.4)  # shoulder mantle over the top of the robe, blending skirt into chest
    sc.ellipsoid(sh, (3.75, 2.6, 2.6), ROBE, shell=0.22, k=0.5, sharp=0.8, noise=(0.05, 4, 0),
                 clip=((0, 0, -1), sh + (0, 0, -2.0)), clipk=0.3)
    sc.torus(f.J["neck"] + (0, 0.1, -0.3), (0, 0.15, 1), 1.25, 0.4, colour=ROBE, k=0.3, noise=(0.05, 6, 0))  # cowl
    for a in np.linspace(0, 2 * np.pi, 9, endpoint=False):  # ragged hem
        sc.sphere((3.9 * np.cos(a), 0.3 + 3.9 * np.sin(a), 4.2), 0.7, None, op="s", k=0.15)
    sc.torus(f.t(0, 0.1, 17.4), (0, 0, 1), 2.35, 0.2, Rv=1.85, colour=K["DUST"], k=0.08, noise=(0.03, 10, 2))
    place_hand(f, R, f.J["shoulderR"] + np.array([-0.5, -2.0, 6.4]), (0, -1, 0.2), (0, 0, -1), "grip",
               pole=(-1, 0.4, -0.4))
    place_hand(f, L, f.J["shoulderL"] + np.array([0.9, -6.0, 0.4]), (0.1, -1, 0.3), (0, 0, 1), "open",
               pole=(1, 0.2, -0.7))
    for sd in (R, L):
        f.sleeve(sd, ROBE, thick=0.25, flare=0.35, to=0.85, noise=(0.05, 4, 0))
    g = f.J["gripR"]  # lantern hung from the raised fist
    lc = g + np.array([0, 0, -1.9])
    sc.capsule(g + (0, 0, 0.25), lc + (0, 0, 1.0), 0.1, None, K["SCRAP_DK"], k=0.03)
    for z in (0.95, -0.95):
        sc.cylinder(lc + (0, 0, z), (0, 0, 1), 0.68, 0.13, 0.05, K["RUST"], k=0.04)
    sc.capsule(lc - (0, 0, 0.8), lc + (0, 0, 0.8), 0.5, None, HOLY_LT, k=0.1, mat="glow")
    star_burst(sc, lc, HOLY, count=18, r_in=0.75, r_out=3.0, rad=0.13, seed=11, min_z=-0.6)
    f.head()
    f.brows("#d8d4c8", 1.3)
    f.hair("long", "#cfcac0")
    f.beard("long", "#d8d4c8")
    hc = f.t(0, 2.9, 28.8)  # bicycle-wheel halo strung with bulbs
    n = unit((0, 1, 0.12))
    sc.capsule(f.t(0, 2.3, 17.8), hc, 0.2, None, K["SCRAP_DK"], k=0.05)
    for z in (19.5, 22.5):
        sc.torus(f.t(0, 0.25, z), (0, 0, 1), 2.6, 0.14, Rv=2.15, colour=K["LEATHER_DK"], k=0.05)
    sc.torus(hc, n, 2.6, 0.2, colour=K["RUBBER"], k=0.04)
    sc.torus(hc, n, 2.35, 0.1, colour=K["CHROME"], k=0.03)
    sc.sphere(hc, 0.32, K["CHROME"], k=0.04)
    u_, v_ = perp_frame(n)
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        dr = u_ * np.cos(a) + v_ * np.sin(a)
        sc.capsule(hc, hc + dr * 2.35, 0.1, None, K["CHROME"], k=0.02)
        sc.sphere(hc + dr * 2.62 - n * 0.25, 0.28, HOLY_LT, k=0.04, mat="glow")
    burst(sc, hc, n, HOLY, count=12, r_in=2.85, r_out=3.7, rad=0.12, seed=12)
    return f


def rd_biker_prophet(sc):
    """Wasteland road-preacher: leather cut-off vest over scripture war paint, chaps, a spiked tyre pauldron, a
    steering-wheel halo strung with headlamps on a back pole, a lit road flare raised, a bike-chain censer swinging."""
    K = rd.K
    SKIN, LEATH, DENIM_DK = "#9a6a48", "#2a1c16", "#2e2a26"
    f = rd.raider(sc, 11, SKIN, legs=STAND, build="avg", head_tilt=-0.15, head_turn=0.2, lean=-0.04)
    magic_materials(sc)
    f.trousers(DENIM_DK, thick=0.24)
    for sd in (R, L):  # leather chaps over the trousers
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        o = np.array([sgn(sd) * 0.35, -0.25, 0])
        sc.capsule(hip + o, kn + o, 1.35, 0.98, LEATH, k=0.2, sharp=0.9)
        sc.capsule(kn + o, an + o + (0, 0, 0.9), 0.98, 0.82, LEATH, k=0.2, sharp=0.9)
        for t in np.linspace(0.1, 0.9, 6):  # side fringe studs
            sc.sphere(hip + (kn - hip) * t + (sgn(sd) * 1.35, 0, 0), 0.12, K["CHROME"], k=0.02, sharp=1.0)
    f.boots(K["LEATHER_DK"], height=0.45, cuff=K["CHROME"])
    f.torso()
    rd.war_paint(sc, f)
    for z in (22.6, 21.6, 20.6):  # scripture lines painted down the chest
        q = sc.surface(f.t(0.15, -5, z))
        if q is not None:
            sc.box(q + (0, 0.02, 0), (0.75, 0.05, 0.06), 0.02, K["PAINT"], k=0.01)
    # cut-off leather vest: open front panels and a back panel with a winged-wheel patch
    for sx in (-1, 1):
        sc.box(f.t(sx * 1.75, -0.6, 21.0), (0.85, 1.15, 2.9), 0.4, LEATH, axes=((1, 0, 0), (0, 1, 0)), k=0.35,
               sharp=0.9)
        sc.capsule(f.t(sx * 1.3, -1.25, 23.6), f.t(sx * 1.0, -1.45, 19.0), 0.18, 0.18, K["CHROME"], k=0.05)  # zip
    sc.box(f.t(0, 1.5, 21.2), (2.55, 0.55, 2.9), 0.4, LEATH, k=0.35, sharp=0.9)  # thick enough to bury the blades
    pc = f.t(0, 2.08, 21.8)
    sc.cylinder(pc, (0, 1, 0), 0.95, 0.06, 0.02, "#c8bca0", k=0.02)
    sc.torus(pc + (0, 0.08, 0), (0, 1, 0), 0.6, 0.12, colour=K["PAINT"], k=0.02)
    for sx in (-1, 1):
        sc.ellipsoid(pc + (sx * 1.4, 0.05, 0.25), (0.9, 0.06, 0.4), "#c8bca0", axes=((1, 0, 0.35 * sx), (0, 1, 0)), k=0.02)
    c = f.belt(17.4, LEATH, K["CHROME"], thick=0.5)
    for a in np.linspace(-1.2, 1.2, 9):  # bike-chain belt
        sc.torus(f.t(2.4 * np.sin(a), -2.0 * np.cos(a) + 0.05, 16.8 - 0.3 * abs(a)), (np.cos(a), np.sin(a), 0), 0.22,
                 0.07, colour=K["CHROME"], k=0.02)
    rd.tyre_pauldron(sc, f, L)
    # right hand: a lit road flare held high; left hand: bike-chain censer
    place_hand(f, R, f.J["shoulderR"] + np.array([-0.6, -2.0, 6.2]), (0, -0.3, 1), (1, 0, 0), "grip",
               pole=(-1, 0.4, -0.4))
    place_hand(f, L, f.J["shoulderL"] + np.array([1.4, -4.4, -4.0]), (0.2, -0.4, -1), (0, -1, 0), "fist",
               pole=(1, 0.3, -0.7))
    for sd in (R, L):
        rd.wraps(sc, f, sd, K["LEATHER"])
    g, ga = f.J["gripR"], unit(f.J["gripaxisR"])
    up = unit(np.array([0, -0.15, 1.0]))
    sc.capsule(g - up * 1.2, g + up * 1.8, 0.32, 0.32, "#c8281e", k=0.05)
    sc.cylinder(g + up * 1.9, up, 0.3, 0.12, 0.03, "#2a2420", k=0.02)
    star_burst(sc, g + up * 2.3, FIRE_LT, count=14, r_in=0.3, r_out=2.0, rad=0.12, seed=21, min_z=0.2)
    sc.sphere(g + up * 2.25, 0.4, "#fff1b8", k=0.05, mat="glow")
    w = f.J["wristL"] + np.array([0, -0.4, -0.6])
    links = [w + np.array([0.15 * np.sin(i), -0.25 * i, -0.75 * i]) for i in range(5)]
    for a_, b_ in zip(links, links[1:]):
        sc.capsule(a_, b_, 0.13, None, K["CHROME"], k=0.03)
    cn = links[-1] + np.array([0, -0.2, -0.9])  # a piston-head censer, smoking
    sc.cylinder(cn, (0, 0, 1), 0.65, 0.5, 0.1, K["SCRAP_DK"], k=0.05)
    sc.sphere(cn + (0, 0, 0.6), 0.45, K["SCRAP"], k=0.05)
    sc.chain([cn + (0, 0, 1.0), cn + (0.3, 0.2, 2.0), cn + (0.1, 0.6, 3.2)], [0.35, 0.55, 0.75], "#8a8680",
             k=0.4, noise=(0.12, 3, 7))
    # steering-wheel halo on a back pole, headlamp bulbs round the rim
    hc = f.t(0, 2.9, 29.2)
    n = unit((0, 1, 0.15))
    sc.capsule(f.t(0, 1.7, 18.4), hc - n * 0.3, 0.22, None, K["SCRAP_DK"], k=0.05)
    sc.torus(hc, n, 2.5, 0.28, colour=LEATH, k=0.04)
    sc.cylinder(hc, n, 0.55, 0.3, 0.1, K["CHROME"], k=0.04)
    u_, v_ = perp_frame(n)
    for a in (np.pi / 2, np.pi / 2 + 2.1, np.pi / 2 - 2.1):
        dr = u_ * np.cos(a) + v_ * np.sin(a)
        sc.capsule(hc, hc + dr * 2.3, 0.18, 0.14, K["CHROME"], k=0.03)
    for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        dr = u_ * np.cos(a) + v_ * np.sin(a)
        sc.sphere(hc + dr * 2.75 - n * 0.2, 0.32, HOLY_LT, k=0.04, mat="glow")
    burst(sc, hc, n, HOLY, count=10, r_in=3.0, r_out=3.9, rad=0.12, seed=22)
    f.head()
    f.brows("#bcb6aa", 1.4)
    f.beard("long", "#c8c2b6", length=1.2)
    rd.goggles(sc, f, on_eyes=False)
    with sc.dense(1.6):  # black bandana knotted over the scalp
        sc.ellipsoid(f.hp(0, 0.2, 0.6), (1.62, 1.78, 1.25), "#1a1a1a", k=0.15, sharp=0.95,
                     clip=((0, 0, -1), f.hp(0, 0, 0.35)), clipk=0.1)
        sc.capsule(f.hp(0, 1.6, 0.5), f.hp(0.4, 2.6, -0.6), 0.2, 0.1, "#1a1a1a", k=0.1)
    return f


# ---------------------------------------------------------------- gun emplacements
def sandbag_wall(sc, cy, rows, colour, width=7.0, curve=0.06, seed=0):
    """Two bags deep, curving round toward the gunner at the ends. Returns the height of the top."""
    rng = np.random.default_rng(seed)
    for r in range(rows):
        z = 3.5 + 0.85 * r
        for dy, wd in ((0.0, width), (1.1, width - 1.6)):
            off = 0.8 if (r + int(dy > 0)) % 2 else 0.0
            for x in np.arange(-wd / 2 + off, wd / 2 + 0.01, 1.6):
                y = cy + dy + curve * x * x
                yaw = np.arctan(2 * curve * x) + rng.uniform(-0.08, 0.08)
                ax = ((np.cos(yaw), np.sin(yaw), 0), (-np.sin(yaw), np.cos(yaw), 0))
                sc.ellipsoid((x, y, z), (0.88 * rng.uniform(0.95, 1.05), 0.6, 0.5), colour, axes=ax, k=0.15,
                             sharp=0.9, noise=(0.03, 6, 1))
    return 3.5 + 0.85 * (rows - 1) + 0.5


def tripod(sc, P0, d, u, top, colour, r=0.17, s=1.0, narrow=False):
    """s: the gun on it is drawn s times bigger about P0 (the cradle moves with it; the feet stay on `top`).
    narrow: all three feet kept over a narrow wall top (a plank) ahead of the cradle, each on a flat pad."""
    d, u, v = frame(d, u)
    pv = P0 + (d * 2.4 - u * 0.9) * s
    sc.capsule(pv, P0 + (d * 2.4 - u * 0.35) * s, 0.24 * s, None, colour, k=0.05)  # cradle
    sc.sphere(pv, 0.32, colour, k=0.05)
    h = pv[2] - top + 0.1
    feet = ((pv + v * 1.9 + d * 1.5, pv - v * 1.9 + d * 1.5, pv + d * 0.35) if narrow else
            (pv + v * 1.6 + d * 1.0, pv - v * 1.6 + d * 1.0, pv - d * 0.9))
    for foot in feet:
        sc.capsule(pv, foot - (0, 0, h), r, r * 0.85, colour, k=0.05)
        if narrow:
            sc.cylinder(foot - (0, 0, h - 0.12), (0, 0, 1), 0.38, 0.1, 0.05, colour, k=0.05)  # flat foot pad


def spade_grips(sc, P0, d, u, grip_c, bar_c):
    d, u, v = frame(d, u)
    sc.box(P0 - d * 0.05, (0.62, 0.2, 0.55), 0.08, bar_c, axes=(v, d), k=0.05, sharp=1.0)
    for s_ in (-1, 1):
        gp = P0 - d * 0.6 + v * s_ * 0.7 - u * 0.35
        sc.capsule(gp - u * 0.55, gp + u * 0.55, 0.2, None, grip_c, k=0.04)
        sc.capsule(gp + u * 0.55, P0 + v * s_ * 0.4 + u * 0.25, 0.12, None, bar_c, k=0.03)
        sc.capsule(gp - u * 0.55, P0 + v * s_ * 0.4 - u * 0.45, 0.12, None, bar_c, k=0.03)


def man_the_gun(f, P0, d, u, s=EMPLACE_S):
    d, u, v = frame(d, u)
    for sd, s_ in ((R, 1), (L, -1)):
        gp = P0 + (-d * 0.6 + v * s_ * 0.7 - u * 0.35) * s
        place_hand(f, sd, gp, d, -v * s_, "grip", pole=(sgn(sd), 0.4, -0.7))


def gun_frame(f, top):
    d, u = unit((0, -1, 0.03)), np.array([0, 0, 1.0])
    P0 = np.array([0.0, f.J["shoulderR"][1] - 4.4, top + 3.6])
    return P0, d, u


def heavy_mg(sc, P0, d, u, top):
    C = lg.C
    d, u, v = frame(d, u)
    S = C["STEEL"]
    ax = (v, d)
    with sc.scaled(EMPLACE_S, pivot=P0):
        _heavy_mg_body(sc, P0, d, u, v, S, ax, C)
    tripod(sc, P0, d, u, top, S, s=EMPLACE_S)
    bx = np.array([2.6, P0[1] - 2.6, top + 0.45])  # ammo box and the belt feeding in from the left
    sc.box(bx, (0.5, 0.85, 0.5), 0.1, "#4f5440", k=0.06)
    pts = [P0 + d * 1.4 - v * 0.65, P0 + d * 1.6 - v * 1.4 - u * 0.4, bx + (0, 0.2, 0.6)]
    sc.chain(pts, [0.2] * 3, C["BRASS"], k=0.1, mat="metal")
    sc.chain([P0 + d * 5.0 - u * 0.6, P0 + d * 4.6 - u * 1.6 + v * 1.2, np.array([-2.6, P0[1] - 2.8, top + 0.5])],
             [0.14] * 3, "#2a2622", k=0.1)  # condenser hose to a can
    sc.cylinder(np.array([-2.6, P0[1] - 2.8, top + 0.75]), (0, 0, 1), 0.5, 0.7, 0.1, "#4f5440", k=0.05)


def _heavy_mg_body(sc, P0, d, u, v, S, ax, C):
    sc.box(P0 + d * 1.3, (0.6, 1.5, 0.65), 0.15, S, axes=ax, k=0.05, sharp=1.0)
    sc.capsule(P0 + d * 2.6, P0 + d * 8.0, 0.62, None, "#4a4a3e", k=0.05, sharp=1.0)  # water jacket
    for t in np.linspace(3.2, 7.6, 6):
        sc.torus(P0 + d * t, d, 0.64, 0.07, colour=S, k=0.02, sharp=1.0)
    sc.capsule(P0 + d * 8.0, P0 + d * 9.0, 0.4, 0.24, S, k=0.04, sharp=1.0)
    sc.cylinder(P0 + d * 9.1, d, 0.12, 0.25, 0.02, None, op="s", k=0.02)
    sc.box(P0 + d * 0.9 + u * 0.8, (0.12, 0.25, 0.22), 0.04, S, axes=ax, k=0.02)  # rear sight
    sc.box(P0 + d * 7.6 + u * 0.75, (0.06, 0.08, 0.18), 0.03, S, axes=ax, k=0.02)
    spade_grips(sc, P0, d, u, C["WOOD"], S)


def lg_emplacement(sc):
    C = lg.C
    f = lg.soldier(sc, 15, legs=KNEEL, drop=KNEEL_DROP, head_tilt=0.25, lean=0.22, skin=4)
    magic_materials(sc)
    lg.dress_body(sc, f, pouches=False)
    top = sandbag_wall(sc, -8.9, 11, C["KHAKI"], seed=1)
    P0, d, u = gun_frame(f, top)
    man_the_gun(f, P0, d, u)
    lg.dress_arms(sc, f)
    heavy_mg(sc, P0, d, u, top)
    lg.helmet(sc, f)
    return f


def barricade(sc, cy):
    A, AD, GL = P["ARMOR"], P["ARMOR_DK"], P["GUN_LT"]
    for x in (-3.0, 0.0, 3.0):
        yaw = -0.22 * np.sign(x)
        ax = ((np.cos(yaw), np.sin(yaw), 0), (-np.sin(yaw), np.cos(yaw), 0))
        y = cy + 0.3 * abs(x) / 3
        sc.box((x, y, 7.75), (1.55, 0.75, 4.75), 0.25, AD, axes=ax, k=0.1, sharp=0.95)
        sc.box((x, y - 0.78, 11.0), (1.15, 0.06, 0.12), 0.03, P["LAMP"], axes=ax, k=0.02, mat="glow")
        sc.box((x, y - 0.8, 6.0), (0.9, 0.1, 1.6), 0.1, A, axes=ax, k=0.05)
    for x in (-3.7, 3.7):  # braces
        sc.capsule((x, cy + 0.9, 10.5), (x, cy + 2.9, 3.2), 0.22, None, GL, k=0.05)
    sc.box((0, cy, 12.6), (4.6, 0.9, 0.12), 0.06, GL, k=0.05)
    return 12.7


def autocannon(sc, P0, d, u, top):
    with sc.scaled(EMPLACE_S, pivot=P0):
        _autocannon(sc, P0, d, u)
    tripod(sc, P0, d, u, top, P["GUN_LT"], s=EMPLACE_S, narrow=True)  # all feet on the barricade's top plank


def _autocannon(sc, P0, d, u):
    G, GL, AD = P["GUN"], P["GUN_LT"], P["ARMOR_DK"]
    d, u, v = frame(d, u)
    ax = (v, d)
    sc.box(P0 + d * 1.4, (0.65, 1.7, 0.7), 0.2, G, axes=ax, k=0.06, sharp=1.0)
    for s_ in (-1, 1):  # rails
        sc.box(P0 + d * 5.2 + u * s_ * 0.36, (0.22, 2.6, 0.12), 0.05, GL, axes=ax, k=0.03, sharp=1.0)
    sc.capsule(P0 + d * 2.8, P0 + d * 7.9, 0.2, None, GL, k=0.03, sharp=1.0)
    for t in np.linspace(3.3, 7.2, 5):
        sc.torus(P0 + d * t, d, 0.42, 0.09, colour=P["LENS"], k=0.03, mat="glow")
    sc.box(P0 + d * 8.0, (0.4, 0.3, 0.4), 0.1, AD, axes=ax, k=0.04, sharp=1.0)
    sc.cylinder(P0 + d * 1.2 - v * 1.0 - u * 0.1, v, 0.9, 0.35, 0.1, AD, k=0.06)  # power drum
    sc.point(P0 + d * 1.2 - v * 1.36 - u * 0.1, P["LAMP"])
    sc.box(P0 + d * 2.7 + u * 0.35, (1.9, 0.12, 1.25), 0.1, P["ARMOR"], axes=ax, k=0.05)  # gun shield
    sc.box(P0 + d * 2.7 + u * 0.95, (0.5, 0.3, 0.09), 0.03, None, axes=ax, op="s", k=0.02)  # view slit
    sc.box(P0 + d * 2.62 + u * 1.32 + v * 1.0, (0.6, 0.05, 0.07), 0.02, P["STRIPE"], axes=ax, k=0.02)
    sc.box(P0 + d * 0.7 + u * 0.95, (0.2, 0.5, 0.25), 0.06, G, axes=ax, k=0.03, sharp=1.0)  # sight
    sc.point(P0 + d * 1.22 + u * 0.95, P["LENS"])
    spade_grips(sc, P0, d, u, G, GL)


def sq_emplacement(sc):
    f = sq_soldier(sc, 17, legs=KNEEL, drop=KNEEL_DROP, head_tilt=0.25, lean=0.22)
    magic_materials(sc)
    top = barricade(sc, -8.3)
    P0, d, u = gun_frame(f, top)
    man_the_gun(f, P0, d, u)
    kit(sc, f)
    autocannon(sc, P0, d, u, top)
    sq_helmet(sc, f)
    return f


def tyre_wall(sc, cy, n=9, seed=0):
    K = rd.K
    rng = np.random.default_rng(seed)
    for x in (-3.1, 0.0, 3.1):
        for i in range(n):
            c = (x + rng.uniform(-0.15, 0.15), cy + 0.25 * abs(x) / 3 + rng.uniform(-0.15, 0.15), 3.5 + 1.0 * i)
            sc.torus(c, unit((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), 1)), 1.3, 0.5,
                     colour=K["RUBBER"], k=0.1, noise=(0.03, 8, 2))
        sc.cylinder((x, cy + 0.25 * abs(x) / 3, 3.5 + 0.5 * n), (0, 0, 1), 1.0, 0.5 * n - 0.2, 0.1, K["DUST"], k=0.1)
    top = 3.5 + (n - 1) + 0.5
    sc.box((0, cy, top + 0.22), (4.6, 0.95, 0.22), 0.06, K["WOOD"], k=0.05, noise=(0.03, 6, 1))  # plank
    sc.box((-1.8, cy - 1.55, 8.0), (1.4, 0.08, 2.2), 0.05, K["RUST"], axes=((1, 0.1, 0), (-0.1, 1, 0.12)), k=0.1,
           noise=(0.04, 4, 0))  # sheet of scrap wired to the front
    return top + 0.44


def gatling(sc, P0, d, u, top, legs=True):
    K = rd.K
    d, u, v = frame(d, u)
    sc.cylinder(P0 + d * 1.1, d, 0.8, 0.9, 0.15, K["SCRAP_DK"], k=0.06)
    for i in range(6):
        a = 2 * np.pi * i / 6
        o = (u * np.cos(a) + v * np.sin(a)) * 0.45
        sc.capsule(P0 + d * 1.8 + o, P0 + d * 7.4 + o, 0.17, None, K["SCRAP"], k=0.03)
    for t in (3.8, 6.9):
        sc.cylinder(P0 + d * t, d, 0.75, 0.12, 0.05, K["RUST"], k=0.04)
    sc.capsule(P0 + d * 1.8, P0 + d * 7.0, 0.22, None, K["SCRAP_DK"], k=0.03)
    sc.capsule(P0 + d * 1.0 - v * 0.8, P0 + d * 1.0 - v * 1.5, 0.1, None, K["SCRAP"], k=0.02)  # crank
    sc.capsule(P0 + d * 1.0 - v * 1.5, P0 + d * 1.0 - v * 1.5 + u * 0.9, 0.1, None, K["SCRAP"], k=0.02)
    sc.capsule(P0 + d * 1.0 - v * 1.5 + u * 0.9, P0 + d * 1.0 - v * 1.9 + u * 0.9, 0.16, None, K["WOOD"], k=0.02)
    sc.torus(P0 + d * 5.4, d, 0.82, 0.13, colour=K["CLOTH"], k=0.03, noise=(0.02, 10, 2))
    for i in range(5):  # painted teeth on the housing
        a = -0.9 + 0.45 * i
        q = P0 + d * 1.6 + (u * np.cos(a + 1.57) + v * np.sin(a + 1.57)) * 0.83
        sc.capsule(q, q - d * 0.4, 0.1, None, "#e8e0c8", k=0.02)
    spade_grips(sc, P0, d, u, K["RUBBER"], K["SCRAP_DK"])
    if legs:
        tripod(sc, P0, d, u, top, K["SCRAP_DK"], r=0.19)
    bx = np.array([2.6, P0[1] - 2.6, top + 0.5])  # ammo crate and belt
    sc.box(bx, (0.6, 0.8, 0.5), 0.08, K["WOOD"], k=0.05)
    sc.chain([P0 + d * 1.2 - v * 0.82, P0 + d * 1.6 - v * 1.6 - u * 0.5, bx + (0, 0.2, 0.6)], [0.2] * 3, K["BRASS"],
             k=0.1, mat="metal")


def rd_emplacement(sc):
    K = rd.K
    f = rd.raider(sc, 11, "#a87454", legs=KNEEL, build="muscular", drop=KNEEL_DROP, head_tilt=0.25, lean=0.22)
    magic_materials(sc)
    sc.ellipsoid(np.array(KNEEL[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), K["CLOTH"], k=0.4)
    f.trousers(K["CLOTH"], thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.45, cuff=K["SCRAP"])
    f.torso(chest=False)
    rd.bare_chest(sc, f)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"])
    WY = -8.3
    top = tyre_wall(sc, WY, seed=2)
    P0, d, u = gun_frame(f, top)
    GS = 1.4  # heroic gatling
    man_the_gun(f, P0, d, u, s=GS)
    rd.tyre_pauldron(sc, f, L)
    rd.bandolier(sc, f, side=1)
    rd.wraps(sc, f, R)
    rd.wraps(sc, f, L)
    with sc.scaled(GS, pivot=P0):
        gatling(sc, P0, d, u, top, legs=False)
    # the tripod drawn at full size outside the scaling: cradle under the big gun, all three feet splayed out
    # along the plank (two wide, one at the back edge) and each bolted down on a flat pad
    dd, uu, vv = frame(d, u)
    pv = P0 + (dd * 2.4 - uu * 0.9) * GS
    sc.capsule(pv, P0 + (dd * 2.4 - uu * 0.35) * GS, 0.32, None, K["SCRAP_DK"], k=0.05)  # cradle post
    sc.sphere(pv, 0.42, K["SCRAP_DK"], k=0.05)
    for fx, fy in ((pv[0] + 3.0, WY - 0.35), (pv[0] - 3.0, WY - 0.35), (pv[0], WY + 0.55)):
        foot = np.array([fx, fy, top + 0.08])
        sc.capsule(pv, foot, 0.22, 0.18, K["SCRAP_DK"], k=0.05)
        sc.cylinder(foot, (0, 0, 1), 0.42, 0.08, 0.04, K["SCRAP_DK"], k=0.04)  # foot pad on the plank
        sc.cylinder(foot + (0, 0, 0.12), (0, 0, 1), 0.12, 0.08, 0.03, K["CHROME"], k=0.02)  # bolt
    bk = rot(f, (0, 1, 0))  # a wicked stitched scar slashed right across the bare back
    rd.scar(sc, f.t(-2.2, 2, 23.4), f.t(1.9, 2, 18.2), bk, r=0.16, n=13, wobble=0.18, seed=11)
    rd.scar(sc, f.t(1.4, 2, 23.0), f.t(2.3, 2, 21.2), bk, r=0.1, stitches=False, seed=12)
    rd.chest_hair(sc, f, "#2a1a12", seed=11)
    f.head()
    f.brows("#2a1a12", 1.1)
    f.beard("short", "#2a1a12")
    rd.goggles(sc, f, on_eyes=False)
    rd.mohawk(sc, f, "#d8c24a", 0.9)
    return f


# ---------------------------------------------------------------- the rollerskater
SKATE_LEGS = (((-1.4, -3.6, 9.4), (-1.5, -1.0, 5.15), (-0.15, -1, 0)),
              ((1.9, 3.0, 10.6), (3.0, 7.2, 7.8), (0.55, -0.55, -0.5)))


def skate(sc, f, side, boot, wheel, planted):
    K = rd.K
    an, kn = f.J["ankle" + side], f.J["knee" + side]
    fd = np.asarray(f.J["foot" + side], float)
    if planted:
        fh, up = unit(fd - (0, 0, fd[2])), np.array([0, 0, 1.0])
    else:
        fh = unit(fd)
        up = unit(unit(kn - an) - fh * np.dot(unit(kn - an), fh))
    sx = unit(np.cross(fh, up))
    sc.capsule(an - up * 0.3, an + (kn - an) * 0.35, 0.7, 0.78, boot, k=0.2, sharp=0.9)
    sc.torus(an + (kn - an) * 0.35, unit(kn - an), 0.78, 0.14, colour="#d23a7a", k=0.04)
    sc.ellipsoid(an + fh * 0.75 - up * 0.6, (0.66, 1.45, 0.55), boot, axes=(sx, fh), k=0.25, sharp=0.9)
    sc.sphere(an - fh * 0.2 - up * 0.6, 0.6, boot, k=0.2, sharp=0.9)
    for t in (0.3, 0.9):  # laces
        sc.capsule(an + fh * t - up * 0.05 + sx * 0.35, an + fh * t - up * 0.05 - sx * 0.35, 0.1, None, "#d23a7a",
                   k=0.02)
    sc.sphere(an + fh * 2.05 - up * 1.05, 0.35, K["RUBBER"], k=0.08)  # toe stop
    sc.box(an + fh * 0.55 - up * 1.2, (0.45, 1.55, 0.1), 0.05, K["CHROME"], axes=(sx, fh), k=0.04)
    for t in (-0.45, 1.5):
        sc.box(an + fh * t - up * 1.4, (0.3, 0.2, 0.18), 0.05, K["CHROME"], axes=(sx, fh), k=0.03)
        for s_ in (-1, 1):
            sc.cylinder(an + fh * t - up * 1.7 + sx * s_ * 0.55, sx, 0.45, 0.2, 0.08, wheel, k=0.04)


def chainsaw(sc, P0, d, u, body="#c4471e", blood=True):
    K = rd.K
    d, u, v = frame(d, u)
    ax = (v, d)
    g = unit(u - d * 0.25)
    grip = P0 - g * 0.85
    sc.capsule(grip - g * 0.55, grip + g * 0.55, 0.26, None, K["RUBBER"], k=0.05)  # rear handle
    sc.capsule(grip - g * 0.55, P0 + d * 0.8 - u * 0.75, 0.2, None, K["RUBBER"], k=0.05)
    sc.box(P0 + d * 1.6 - u * 0.1, (0.62, 1.25, 0.8), 0.3, body, axes=ax, k=0.1, sharp=0.95)  # engine
    sc.torus(P0 + d * 1.7 + u * 0.75, v, 0.72, 0.14, colour=K["RUBBER"], k=0.04)  # top handle
    sc.cylinder(P0 + d * 1.4 + v * 0.66, v, 0.48, 0.08, 0.04, K["SCRAP_DK"], k=0.03)  # starter cover
    sc.capsule(P0 + d * 1.2 - v * 0.65 + u * 0.3, P0 + d * 0.6 - v * 0.75 + u * 0.3, 0.16, None, K["CHROME"], k=0.03)
    sc.box(P0 + d * 5.0 - u * 0.15, (0.13, 2.4, 0.48), 0.1, K["CHROME"], axes=ax, k=0.04, sharp=1.0)  # bar
    sc.cylinder(P0 + d * 7.4 - u * 0.15, v, 0.48, 0.13, 0.05, K["CHROME"], k=0.04)
    rng = np.random.default_rng(1)
    for t in np.linspace(2.7, 7.3, 13):
        for s_ in (-1, 1):
            p = P0 + d * t - u * 0.15 + u * s_ * 0.56
            sc.box(p, (0.16, 0.13, 0.1), 0.03, K["SCRAP_DK"], axes=ax, k=0.02)
            if blood and rng.uniform() < 0.35:
                sc.sphere(p + u * s_ * 0.06, 0.13, "#7a1010", k=0.03)


def war_skate(sc, f, side, planted):
    """A roller skate built for the wasteland: a scuffed leather boot strapped onto a rusty steel plate, buckles,
    spiked steel wheels and a rusted-bolt toe stop."""
    K = rd.K
    BOOT, WHEEL = K["LEATHER_DK"], "#5a4a3e"
    an, kn = f.J["ankle" + side], f.J["knee" + side]
    fd = np.asarray(f.J["foot" + side], float)
    if planted:
        fh, up = unit(fd - (0, 0, fd[2])), np.array([0, 0, 1.0])
    else:
        fh = unit(fd)
        up = unit(unit(kn - an) - fh * np.dot(unit(kn - an), fh))
    sx = unit(np.cross(fh, up))
    sc.capsule(an - up * 0.3, an + (kn - an) * 0.4, 0.72, 0.8, BOOT, k=0.2, sharp=0.9)
    sc.ellipsoid(an + fh * 0.75 - up * 0.6, (0.68, 1.45, 0.56), BOOT, axes=(sx, fh), k=0.25, sharp=0.9)
    sc.sphere(an - fh * 0.2 - up * 0.6, 0.62, BOOT, k=0.2, sharp=0.9)
    for t in (0.15, 0.3):  # strap buckles round the shaft
        sc.torus(an + (kn - an) * t, unit(kn - an), 0.8, 0.1, colour=K["LEATHER"], k=0.03)
        sc.box(an + (kn - an) * t + sx * 0.8, (0.08, 0.2, 0.18), 0.03, K["SCRAP"], axes=(sx, unit(kn - an)), k=0.02)
    sc.box(an + fh * 0.6 - up * 1.22, (0.5, 1.65, 0.12), 0.05, K["RUST"], axes=(sx, fh), k=0.05,
           noise=(0.04, 5, 0))  # rusty plate
    rd.rivets(sc, an + fh * 0.6 - up * 1.1, (sx, fh), (0.38, 1.4), 6)
    sc.cylinder(an + fh * 2.15 - up * 1.05, fh, 0.3, 0.25, 0.05, K["SCRAP_DK"], k=0.04)  # bolt toe stop
    for t in (-0.45, 1.55):
        sc.box(an + fh * t - up * 1.42, (0.3, 0.2, 0.2), 0.05, K["SCRAP_DK"], axes=(sx, fh), k=0.03)
        for s_ in (-1, 1):
            c = an + fh * t - up * 1.75 + sx * s_ * 0.55
            sc.cylinder(c, sx, 0.48, 0.2, 0.06, WHEEL, k=0.04)
            for k_ in range(6):  # spikes round the rim
                a_ = k_ * np.pi / 3
                dr = fh * np.cos(a_) + up * np.sin(a_)
                sc.capsule(c + dr * 0.42, c + dr * 0.72, 0.07, 0.02, K["CHROME"], k=0.02)


def prosthetic_arm(sc, f, side, elbow, wrist, metal=None):
    """A wicked scrap-built prosthetic from mid upper arm down: a riveted socket strapped to the stump, twin
    piston rods to a geared elbow, a forearm of rods and a hydraulic ram, a three-hooked claw."""
    K = rd.K
    M, MD, RUST = metal or K["SCRAP"], K["SCRAP_DK"], K["RUST"]
    sh = f.J["shoulder" + side]
    el, wr = np.asarray(elbow, float), np.asarray(wrist, float)
    f.J["elbow" + side], f.J["wrist" + side] = el, wr
    m = f.m
    a = unit(el - sh)
    st = sh + (el - sh) * 0.42  # the flesh stump, with a deltoid
    sc.capsule(sh, st, 0.8 * m, 0.7 * m, f.skin, sharp=0.97, k=0.35)
    sc.ellipsoid(sh + a * 0.45 * m + [sgn(side) * 0.12, 0, 0], (0.88 * m, 0.92 * m, 1.45 * m), f.skin,
                 axes=perp_frame(a), sharp=0.97, k=0.45)
    sc.cylinder(st + a * 0.25, a, 0.95 * m, 0.6, 0.12, RUST, k=0.06, noise=(0.03, 5, 0))  # socket
    for k_ in range(4):  # spikes on the socket
        ang = k_ * np.pi / 2 + 0.4
        o_ = perp_frame(a)[0] * np.cos(ang) + perp_frame(a)[1] * np.sin(ang)
        sc.capsule(st + a * 0.25 + o_ * 0.85, st + a * 0.25 + o_ * 1.5, 0.14, 0.02, K["CHROME"], k=0.02, sharp=1.0)
    for t in (-0.2, 0.35):
        sc.torus(st + a * t, a, 1.0 * m, 0.12, colour=K["LEATHER"], k=0.03)
    u_, v_ = perp_frame(a)
    for s_ in (-1, 1):  # twin piston rods to the elbow
        o = (u_ * 0.35 + v_ * 0.2 * s_) * s_
        sc.capsule(st + a * 0.7 + o, el + o * 0.6, 0.22, None, M, k=0.03)
    sc.cylinder(el, unit(np.cross(a, unit(wr - el))) if abs(np.dot(a, unit(wr - el))) < 0.98 else u_, 0.55, 0.32,
                0.08, MD, k=0.05)  # geared elbow
    ax = unit(np.cross(a, unit(wr - el))) if abs(np.dot(a, unit(wr - el))) < 0.98 else u_
    for k_ in range(10):  # gear teeth
        ang = k_ * np.pi / 5
        b_ = unit(np.cross(ax, a))
        dr = a * np.cos(ang) + b_ * np.sin(ang)
        sc.box(el + dr * 0.6, (0.1, 0.1, 0.3), 0.02, MD, axes=(unit(np.cross(ax, dr)), dr), k=0.02)
    fa = unit(wr - el)
    fu, fv = perp_frame(fa)
    for s_ in (-1, 1):
        sc.capsule(el + fu * 0.3 * s_, wr + fu * 0.24 * s_, 0.19, 0.16, M, k=0.03)
    sc.capsule(el + fv * 0.42, el + fv * 0.42 + fa * 1.6, 0.3, None, RUST, k=0.03)  # hydraulic ram
    sc.capsule(el + fv * 0.35 + fa * 1.6, wr + fv * 0.25, 0.11, None, K["CHROME"], k=0.02)
    sc.chain([el - fv * 0.3, el - fv * 0.5 + fa * 0.8, wr - fv * 0.35], [0.09] * 3, K["RUBBER"], k=0.04)  # hose
    sc.sphere(wr, 0.42, MD, k=0.05)  # wrist
    sc.box(wr + fa * 0.5, (0.55, 0.55, 0.36), 0.1, M, axes=(fu, fa), k=0.04)  # palm block
    rd.rivets(sc, wr + fa * 0.45 + fv * 0.3, (fu, fa), (0.3, 0.2), 4)
    for k_, sang in enumerate((-0.5, 0.15, 0.8)):  # three hooked talons
        base_ = wr + fa * 0.7 + fu * 0.3 * np.sin(sang * 2.0) + fv * (0.25 if k_ != 2 else -0.3)
        d0 = unit(fa + fu * sang * 0.5)
        mid = base_ + d0 * 1.0
        tip = mid + unit(d0 - fv * 0.9) * 0.9
        sc.chain([base_, mid, tip], [0.18, 0.13, 0.03], K["CHROME"], k=0.03, sharp=1.0)


def rd_skater(sc):
    """Wasteland roller-raider bombing in on spiked steel skates, a heroic rusty chainsaw low and forward in her
    right fist, a scrap-built prosthetic left arm with a hooked claw thrown back for balance; studded club cut,
    spiked collar and band, hubcap pauldron, patched leather trousers with scrap knee plates, a black crest."""
    K = rd.K
    SKIN, HAIR, LEATH = "#b08664", "#1a1614", "#3a2a20"
    rd.materials(sc)
    rd.waste_base(sc, 12)
    magic_materials(sc)
    f = Figure(sc, SKIN, build="slim", female=True, lean=0.32, drop=1.6, head_tilt=-0.08, head_turn=-0.1,
               lips="#6a4a42")
    for side, (kn, an, ft) in zip((R, L), SKATE_LEGS):
        f.leg(side, kn, an, foot=ft, grounded=False)
    f.trousers(LEATH, thick=0.22)
    for sd in (R, L):
        an, kn, hip = f.J["ankle" + sd], f.J["knee" + sd], f.J["hip" + sd]
        n = unit(np.cross(unit(hip - kn), (sgn(sd), 0, 0))) * -1
        sc.box(kn + n * 0.75, (0.62, 0.12, 0.8), 0.08, K["RUST"], axes=(unit(np.cross(n, unit(hip - kn))), n),
               k=0.06, noise=(0.04, 5, 0))  # scrap knee plates
        sc.capsule(kn + n * 0.85, kn + n * 1.45, 0.14, 0.02, K["CHROME"], k=0.02)  # knee spike
        sc.box(hip + (kn - hip) * 0.45 + n * 1.0, (0.45, 0.06, 0.4), 0.04, "#5a4a38",
               axes=(unit(np.cross(n, unit(hip - kn))), n), k=0.04)  # patch on the thigh
        war_skate(sc, f, sd, planted=(sd == R))
    f.torso(chest=False)
    f.shirt("#2a2622", thick=0.2, to_hips=False)
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.4, hem=19.2, lapel=rd.CLUB)
    f.belt(17.2, K["LEATHER_DK"], K["CHROME"], thick=0.3)
    for a_ in np.linspace(-1.0, 1.0, 7):  # bike chain hung off the belt
        sc.torus(f.t(2.2 * np.sin(a_), -1.8 * np.cos(a_), 16.4 - 0.4 * (1 - a_ * a_)), (np.cos(a_), np.sin(a_), 0),
                 0.2, 0.07, colour=K["CHROME"], k=0.02)
    d, u = unit((0.12, -1, -0.1)), np.array([0, 0, 1.0])
    P0 = anchor(f, -0.3, -3.4, -4.2)
    hold(f, P0, d, u, left=False, poleR=(-1, 0.4, -0.5))
    shl = f.J["shoulderL"]
    prosthetic_arm(sc, f, L, shl + np.array([1.4, 1.6, -2.4]), shl + np.array([2.4, 4.0, -3.6]))
    rd.hubcap_pauldron(sc, f, R)
    rd.spiked_band(sc, f, R, K["LEATHER_DK"], at=0.3, n=5)
    # a touch of pop-punk in the wasteland: a striped arm warmer, pin badges on the cut, a checkerboard patch,
    # the crest's tips dyed electric teal
    PINK, TEAL, ACID = "#e0287a", "#22c8c0", "#d8e82a"
    elR, wrR = f.J["elbowR"], f.J["wristR"]
    ax_ = unit(wrR - elR)
    for k_, t in enumerate(np.linspace(0.42, 0.95, 6)):
        sc.torus(elR + (wrR - elR) * t, ax_, 0.62 if t < 0.9 else 0.58, 0.16, colour=PINK if k_ % 2 else "#1a1616",
                 k=0.04)
    fwc = rot(f, (0, -1, 0))
    for (x, z), col in zip(((-1.6, 21.6), (-1.9, 20.5), (1.7, 21.9), (1.5, 20.2)), (PINK, TEAL, ACID, "#f0ece0")):
        q = sc.surface(f.t(x, -5, z), -fwc)
        if q is not None:
            sc.cylinder(q - fwc * 0.04, -fwc, 0.3, 0.06, 0.03, col, k=0.02)  # pin badge
            sc.cylinder(q - fwc * 0.1, -fwc, 0.12, 0.03, 0.01, "#1a1616", k=0.01)
    with sc.detail(0.08):
        kn, hip = f.J["kneeL"], f.J["hipL"]
        for i_ in range(3):
            for j_ in range(3):
                p_ = kn + (hip - kn) * (0.35 + 0.1 * i_) + rot(f, (0.25 * (j_ - 1), 0, 0))
                q = sc.surface(p_ + fwc * 3.0, -fwc, reach=4)
                if q is not None:
                    sc.box(q, (0.12, 0.03, 0.12), 0.01, "#f0ece0" if (i_ + j_) % 2 else "#1a1616",
                           axes=(rot(f, (1, 0, 0)), fwc), k=0.005)
    S = 1.6  # heroic chainsaw, grown about the fist
    d_, u_, _ = frame(d, u)
    grip = P0 - unit(u_ - d_ * 0.25) * 0.85
    with sc.scaled(S, pivot=grip):
        chainsaw(sc, P0, d, u, body="#7a3a1e")
    rd.spiked_collar(sc, f, spikes=7)
    f.head()
    f.brows(HAIR, 0.9)
    hp = f.hp
    rd.mohawk(sc, f, HAIR, 1.25)
    for t in np.linspace(-0.9, 1.0, 7):  # teal-dyed crest tips (same spike layout as rd.mohawk)
        a_ = np.pi / 2 - t * 1.0
        p_ = f.hp(0, -1.5 * np.cos(a_) + 0.15, 1.55 * np.sin(a_) + 0.25)
        up_ = unit(p_ - f.J["head"])
        sc.ellipsoid(p_ + up_ * 0.4 * 1.25 + up_ * 0.55 * 1.25, (0.13, 0.25, 0.3), "#22c8c0",
                     axes=((1, 0, 0), unit(np.cross(up_, (1, 0, 0)))), k=0.1, sharp=0.95)
    rd.war_paint(sc, f, "#7a1a14")
    rd.scar(sc, hp(0.6, -1.2, 0.8), hp(0.95, -1.2, -0.6), unit(hp(0, -1, 0) - f.J["head"]), r=0.07, seed=42)
    rd.goggles(sc, f, on_eyes=True)
    return f


SPECIALISTS = {"lg_bazooka": lg_bazooka, "rd_rocket": rd_rocket, "sq_rocket": sq_rocket,
               "sq_flamer": sq_flamer, "rd_flamer": rd_flamer,
               "sq_arcanist": sq_arcanist, "rd_arcanist": rd_arcanist,
               "lg_chaplain": lg_chaplain, "sq_sanctifier": sq_sanctifier, "prophet": rd_prophet, "rd_prophet": rd_biker_prophet,
               "lg_emplacement": lg_emplacement, "sq_emplacement": sq_emplacement, "rd_emplacement": rd_emplacement,
               "rd_skater": rd_skater, "rd_psycho": rd_psycho,
               "rd_butcher": rd_butcher}
