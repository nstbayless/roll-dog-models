"""Turrets and rusty robots, all on bases: a Squad-style automated sentry turret, a rusty robot turret, a tin-can
war machine (crab claw, pizza-cutter saw arm, point-defence laser charm, three stubby spindly legs), a spider robot,
a drill walker and a giant spiked wheel with arms. Original designs.
Helpers: rust_spots, rivet_ring, robo_leg, claw_arm, saw_disc, eye_lamp.
"""
import numpy as np

from body import base
from scene import unit, shade, perp_frame, rot_point
from characters2 import std_material, _beast_fig
from squad import P as SQ, materials as sq_materials

RUST, RUST_DK, RUST_LT = "#8a5232", "#5a3220", "#b4743e"
IRON_, IRON_DK, CHROME = "#6e6862", "#45403c", "#b8bcc0"
PAINT, PAINT2 = "#6a7656", "#8a6a2e"  # faded olive and ochre, chipped
EYE, LASER = "#ff3a1a", "#ff5a7a"
BLOOD, BLOOD_DK = "#5a1812", "#3a100c"  # old, dried, caked on


def blood(sc, p, d, n=4, size=0.35, seed=0, spread=0.5):
    """A few crusty dried-blood blotches on whatever surface lies along -d from around p."""
    rng = np.random.default_rng(seed)
    d = unit(d)
    u, v = perp_frame(d)
    for _ in range(n):
        o = (u * rng.normal() + v * rng.normal()) * spread
        q = sc.surface(np.asarray(p, float) + o + d * 2.0, -d, reach=3.0)
        if q is not None:
            r = size * rng.uniform(0.6, 1.2)
            sc.ellipsoid(q, (r, r * 0.7, 0.09), BLOOD if rng.random() < 0.6 else BLOOD_DK, axes=(u, v), k=0.06,
                         sharp=0.95, noise=(0.04, 8, 1))


def rust_materials(sc):
    std_material(sc)
    sc.material("metal", IRON_, IRON_DK, CHROME)
    sc.material("satin", RUST, RUST_DK, RUST_LT, PAINT, PAINT2)
    sc.material("glow", EYE, LASER, "#7af0ff")


def rust_base(sc, radius=12.5, seed=0):
    rng = np.random.default_rng(seed)
    rocks = [(rng.uniform(-radius + 3, radius - 3), rng.uniform(-radius + 3, radius - 3), rng.uniform(1.0, 1.6),
              rng.uniform(0.8, 1.2), 0.5) for _ in range(2)]
    base(sc, ground="#8a7656", rim="#2a2420", rock="#7a6e5e", grass="#6a6a3a", radius=radius, rocks=rocks,
         tufts=[(radius * 0.6, radius * 0.5, 4, 1.0)])
    a = rng.uniform(0, 2 * np.pi)  # a scrap bolt and a cog in the dirt
    p = np.array([radius * 0.7 * np.cos(a), radius * 0.7 * np.sin(a), 3.15])
    sc.torus(p, (0.2, 0.1, 1), 0.7, 0.22, colour=RUST_DK, k=0.05)
    for i in range(8):
        b = a + i * np.pi / 4
        sc.box(p + (0.9 * np.cos(b), 0.9 * np.sin(b), 0), (0.2, 0.15, 0.15), 0.04, RUST_DK, k=0.04)


def rust_spots(sc, centre, reach, n, seed, colours=(RUST, RUST_LT), zmin=3.4, size=0.6):
    """Blotches of rust scattered over whatever surface surrounds `centre`."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        d = unit(rng.normal(size=3))
        q = sc.surface(np.asarray(centre) + d * reach, -d, reach=reach)
        if q is not None and q[2] > zmin:
            sc.ellipsoid(q, (size, size * 0.8, 0.14), colours[rng.integers(len(colours))], axes=perp_frame(d)[:2],
                         k=0.15, noise=(0.05, 5, 1))


def rivet_ring(sc, c, n, R_, count, colour=IRON_DK, r=0.18):
    u, v = perp_frame(n)
    for a in np.linspace(0, 2 * np.pi, count, endpoint=False):
        sc.sphere(np.asarray(c) + (u * np.cos(a) + v * np.sin(a)) * R_, r, colour, k=0.03, sharp=1.0)


def robo_leg(sc, hip, knee, foot, r=0.55, colour=IRON_, joint=RUST_DK, pad=IRON_DK):
    """Piston leg: thigh, knee ball, shin, flat foot pad resting on the base."""
    hip, knee, foot = (np.asarray(p, float) for p in (hip, knee, foot))
    sc.sphere(hip, r * 1.5, joint, k=0.1)
    sc.capsule(hip, knee, r, r * 0.85, colour, k=0.08, noise=(0.03, 6, 0))
    sc.sphere(knee, r * 1.35, joint, k=0.1)
    sc.capsule(knee, foot + (0, 0, 0.5), r * 0.8, r * 0.6, colour, k=0.08)
    sc.capsule(knee + (foot - knee) * 0.15, knee + (foot - knee) * 0.6, r * 1.05, r * 1.05, shade(colour, 0.8), k=0.05)
    sc.cylinder(np.array([foot[0], foot[1], 3.3]), (0, 0, 1), r * 2.0, 0.3, 0.12, pad, k=0.1)


def eye_lamp(sc, c, n, r=0.8, colour=EYE, hood=IRON_DK):
    n = unit(n)
    sc.cylinder(c - n * 0.1, n, r * 1.3, r * 0.55, 0.1, hood, k=0.1)
    sc.sphere(c + n * 0.25, r, colour, k=0.05, mat="glow")


def saw_disc(sc, c, axis, R_, colour=CHROME, teeth=24):
    axis = unit(axis)
    u, v = perp_frame(axis)
    sc.cylinder(c, axis, R_, 0.14, 0.04, colour, k=0.03, sharp=1.0)
    for i in range(teeth):
        a = 2 * np.pi * i / teeth
        r_ = u * np.cos(a) + v * np.sin(a)
        t_ = -u * np.sin(a) + v * np.cos(a)
        p = c + r_ * R_
        sc.capsule(p - t_ * 0.3, p + r_ * 0.45 + t_ * 0.1, 0.12, 0.04, colour, k=0.02, sharp=1.0)
    sc.cylinder(c, axis, R_ * 0.25, 0.3, 0.05, IRON_DK, k=0.05)
    rivet_ring(sc, c + axis * 0.3, axis, R_ * 0.17, 5)


MUD, MUD_DK = "#5e5648", "#36302a"  # grey-brown dried mud, wet dark mud


def mud_clods(sc, pts, r, seed=0, n=3):
    """Lumps of wet mud caked round the given points (claws, feet that have been in the dirt)."""
    rng = np.random.default_rng(seed)
    for p in pts:
        for _ in range(n):
            d = unit(rng.normal(size=3) + (0, 0, -0.6))  # mostly on the undersides, where it was dug in
            q = sc.surface(np.asarray(p, float) + d * 3.0, -d, reach=3.5)
            if q is None:
                continue
            u, v = perp_frame(d)
            rr = r * rng.uniform(0.6, 1.0)
            sc.ellipsoid(q, (rr, rr * 0.8, rr * 0.45), MUD if rng.random() < 0.6 else MUD_DK, axes=(u, v), k=0.15,
                         sharp=0.9, noise=(0.06, 7, 0))


def claw_arm(sc, sh, el, wr, d, colour, open_=0.5, size=1.0, mud=False, seed=0):
    """Crab-style arm ending in a two-fingered pincer opening along d (mud: caked in dirt from the grip up)."""
    d = unit(d)
    u, v = perp_frame(d)
    sc.sphere(sh, 1.0 * size, RUST_DK, k=0.1)
    sc.capsule(sh, el, 0.6 * size, 0.55 * size, colour, k=0.08)
    sc.sphere(el, 0.85 * size, RUST_DK, k=0.1)
    sc.capsule(el, wr, 0.55 * size, 0.7 * size, colour, k=0.08)
    sc.ellipsoid(wr + d * 0.9 * size, (1.1 * size, 1.5 * size, 1.0 * size), colour, axes=(v, d), k=0.2)
    for s_ in (1, -1):  # the two fingers, curving together at the tips
        o = u * s_
        a = wr + d * 1.8 * size + o * 0.4 * size
        b = a + (d * 1.6 + o * open_ * 1.6) * size
        c = b + (d * 1.4 - o * 1.0) * size
        sc.chain([a, b, c], [0.6 * size, 0.45 * size, 0.12 * size], colour, k=0.1)
        for t in (0.35, 0.7):  # serrations on the inside edge
            p = a + (b - a) * t
            sc.capsule(p, p - o * 0.55 * size, 0.14 * size, 0.04, IRON_DK, k=0.02)
        if mud:
            mud_clods(sc, [a + (b - a) * 0.5, b, b + (c - b) * 0.5], 0.6 * size, seed=seed + (s_ > 0), n=4)
    if mud:
        mud_clods(sc, [wr + d * 0.9 * size, wr + d * 0.3 * size, wr - (wr - el) * 0.25], 0.8 * size, seed=seed + 7,
                  n=5)


# ---------------------------------------------------------------- turrets
def sq_turret(sc):
    """Squad automated sentry: armoured pedestal, gimballed twin-barrel head, sensor eye, ammo drum and antenna."""
    sq_materials(sc); std_material(sc)
    A, AD, G, GL, S = SQ["ARMOR"], SQ["ARMOR_DK"], SQ["GUN"], SQ["GUN_LT"], SQ["STRIPE"]
    base(sc, ground="#4f4d48", rock="#6f6a62", rocks=[(7, 6, 1.4, 1.0, 0.5)], radius=12.5)
    for a in np.linspace(0, 2 * np.pi, 3, endpoint=False) + 0.5:  # braced feet
        f = np.array([6.0 * np.cos(a), 6.0 * np.sin(a), 3.3])
        sc.capsule(f, np.array([1.4 * np.cos(a), 1.4 * np.sin(a), 7.2]), 0.55, 0.65, AD, k=0.2)
        sc.box(f + (0, 0, 0.05), (1.0, 1.4, 0.3), 0.1, G, axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)),
               k=0.05)
        sc.sphere(f + (0, 0, 0.4), 0.3, GL, k=0.03)
    sc.cylinder((0, 0, 6.2), (0, 0, 1), 2.3, 3.0, 0.4, A, k=0.2)                      # pedestal
    sc.cylinder((0, 0, 9.4), (0, 0, 1), 2.7, 0.35, 0.15, G, k=0.05)                     # slewing ring
    for z in (5.0, 7.0):
        sc.torus((0, 0, z), (0, 0, 1), 2.35, 0.12, colour=S, k=0.03)
    d = unit((-0.62, -1, 0.12))
    v = unit(np.cross(d, (0, 0, 1)))
    up = np.cross(v, d)
    c = np.array([0, 0, 12.0])
    for s_ in (-1, 1):  # yoke arms
        sc.box(c + v * s_ * 2.6 - up * 1.0, (0.35, 1.2, 1.9), 0.15, AD, axes=(v, d), k=0.1)
    sc.capsule(c - v * 2.7, c + v * 2.7, 0.55, 0.55, G, k=0.05)                          # trunnion
    sc.ellipsoid(c, (2.2, 3.2, 1.9), A, axes=(v, d), k=0.3, sharp=0.95)                 # gun head
    sc.box(c + up * 1.2 - d * 0.4, (1.6, 2.2, 0.6), 0.3, AD, axes=(v, d), k=0.2)       # top deck
    sc.box(c + up * 1.85 - d * 0.4 + v * 0.0, (0.9, 1.4, 0.12), 0.06, S, axes=(v, d), k=0.03)
    for s_ in (-1, 1):  # twin barrels with shrouds and muzzle brakes
        b0 = c + d * 2.4 + v * s_ * 0.75 - up * 0.2
        sc.capsule(b0, b0 + d * 3.2, 0.55, 0.5, AD, k=0.05)
        sc.capsule(b0, b0 + d * 6.8, 0.24, None, G, k=0.03, sharp=1.0)
        sc.cylinder(b0 + d * 6.4, d, 0.42, 0.4, 0.06, GL, k=0.04)
        sc.cylinder(b0 + d * 6.9, d, 0.18, 0.3, 0.02, None, op="s", k=0.02)
        for t in (3.6, 4.2, 4.8):
            sc.torus(b0 + d * t, d, 0.3, 0.07, colour=GL, k=0.02)
    eye_lamp(sc, c + d * 2.6 + up * 1.15, d, 0.55, SQ["LENS"], hood=G)                 # sensor eye
    for s_ in (-1, 1):
        sc.sphere(c + d * 2.9 + up * 0.5 + v * s_ * 1.6, 0.22, SQ["LAMP"], k=0.02, mat="glow")
    drum = c - v * 3.6 - d * 0.6 - up * 0.4                                             # ammo drum
    sc.cylinder(drum, v, 1.5, 0.7, 0.2, AD, k=0.1)
    rivet_ring(sc, drum - v * 0.72, v, 1.1, 6, GL, 0.14)
    sc.chain([drum + d * 1.2 + up * 0.6, c - v * 2.4 + d * 1.6 + up * 0.4, c - v * 1.0 + d * 2.4],
             [0.32, 0.32, 0.3], GL, k=0.08)  # feed chute
    sc.capsule(c - d * 2.2 + up * 1.6 + v * 1.0, c - d * 2.6 + up * 6.2 + v * 1.2, 0.12, 0.05, G, k=0.03)  # antenna
    sc.sphere(c - d * 2.6 + up * 6.3 + v * 1.2, 0.2, SQ["LAMP"], k=0.02, mat="glow")
    sc.chain([np.array([2.4, 1.4, 6.6]), np.array([4.0, 3.0, 4.2]), np.array([5.6, 5.4, 3.4]),
              np.array([7.4, 6.0, 3.3])], [0.25] * 4, "#1a1d24", k=0.05)  # power cable to a battery box
    sc.box((8.0, 6.4, 4.2), (1.2, 0.9, 1.0), 0.2, AD, k=0.1)
    sc.box((8.0, 6.4, 5.25), (1.0, 0.7, 0.08), 0.04, S, k=0.03)
    return _beast_fig({"head": c + d * 2.6 + up * 1.15})


def lg_turret(sc):
    """Legion clockwork gun: an automaton turret in a sandbag ring. A riveted steel boiler drum turns on a geared
    ring, mounting a water-jacketed heavy machine gun, a brass optic with a red glass eye, steam pipes, a pressure
    gauge and a winding crank."""
    import legion as lg
    C = lg.C
    lg.materials(sc); std_material(sc)
    ST, BR, WD, RED = C["STEEL"], C["BRASS"], C["WOOD"], "#d8301e"
    sc.material("glow", RED)
    base(sc, ground="#5a5040", rock="#6a6256", rocks=[(-8, 6, 1.4, 1.0, 0.5)], radius=12.5)
    with sc.part("base"):
        for i in range(14):  # sandbag ring, open at the front
            a = np.radians(-60 + i * (300 / 13)) - np.pi / 2
            for row, rr in enumerate((7.4, 7.2)):
                aa = a + (0.12 if row else 0)
                p = np.array([rr * np.cos(aa), rr * np.sin(aa), 3.6 + row * 1.05])
                sc.ellipsoid(p, (0.95, 1.5, 0.55), "#8a7a58", axes=((np.cos(aa), np.sin(aa), 0), (-np.sin(aa), np.cos(aa), 0)),
                             k=0.15, noise=(0.05, 4, 0))
    sc.cylinder((0, 0, 4.4), (0, 0, 1), 3.2, 1.3, 0.3, WD, k=0.2)                           # timber footing
    sc.cylinder((0, 0, 6.2), (0, 0, 1), 2.6, 0.5, 0.1, BR, k=0.05)                          # geared ring
    for a in np.linspace(0, 2 * np.pi, 20, endpoint=False):
        sc.box((2.7 * np.cos(a), 2.7 * np.sin(a), 6.2), (0.22, 0.14, 0.45), 0.03, BR,
               axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)), k=0.02)
    c = np.array([0, 0, 9.4])
    sc.cylinder(c, (0, 0, 1), 2.4, 2.8, 0.5, ST, k=0.2)                                     # boiler drum
    sc.ellipsoid(c + (0, 0, 2.8), (2.4, 2.4, 1.1), ST, k=0.3)
    for z in (-1.8, 0.0, 1.8):
        sc.torus(c + (0, 0, z), (0, 0, 1), 2.45, 0.14, colour=BR, k=0.04)
        rivet_ring(sc, c + (0, 0, z + 0.4), (0, 0, 1), 2.45, 14, C["STEEL"], 0.12)
    d = unit((-0.6, -1, 0.06))
    v = unit(np.cross(d, (0, 0, 1)))
    up = np.cross(v, d)
    g = c + (0, 0, 1.2) + d * 2.0
    sc.box(g, (1.0, 1.6, 0.9), 0.2, ST, axes=(v, d), k=0.15)                                # gun mantlet
    sc.capsule(g + d * 0.8, g + d * 6.4, 0.6, 0.6, BR, k=0.05)                              # water jacket
    for t in np.linspace(1.6, 5.8, 8):
        sc.torus(g + d * t, d, 0.62, 0.08, colour=ST, k=0.02)
    sc.capsule(g + d * 6.2, g + d * 7.6, 0.22, None, ST, k=0.02, sharp=1.0)
    sc.cylinder(g + d * 7.7, d, 0.36, 0.25, 0.05, ST, k=0.02)
    sc.capsule(g + d * 1.2 + up * 0.6, g + d * 2.6 + up * 1.6, 0.18, None, BR, k=0.04)    # condenser hose
    sc.chain([g + d * 2.6 + up * 1.6, c + v * 1.6 + up * 3.4, c + v * 2.2 + (0, 0, 1.0)], [0.18] * 3, BR, k=0.05)
    sc.box(g - v * 1.4 - up * 0.3, (0.7, 0.9, 0.7), 0.1, C["KHAKI"], axes=(v, d), k=0.1)  # ammo box
    sc.chain([g - v * 1.4 + up * 0.5 + d * 0.4, g - v * 0.9 + up * 0.5 + d * 0.9], [0.22, 0.22], BR, k=0.05)
    oc = c + (0, 0, 3.6) + d * 0.4                                                          # optic turret
    sc.cylinder(oc, (0, 0, 1), 0.85, 0.6, 0.2, BR, k=0.15)
    sc.capsule(oc, oc + d * 1.4 + up * 0.2, 0.42, 0.38, BR, k=0.05)
    sc.sphere(oc + d * 1.55 + up * 0.2, 0.34, RED, k=0.02, mat="glow")
    sc.torus(oc + d * 1.45 + up * 0.2, d, 0.42, 0.08, colour=ST, k=0.02)
    for sx in (-1, 1):  # steam pipes up the back, one venting
        p = c + v * sx * 1.4 - d * 2.0
        sc.capsule(p - (0, 0, 2.0), p + (0, 0, 3.6), 0.26, 0.26, BR, k=0.05)
    vent = c - v * 1.4 - d * 2.0 + (0, 0, 3.8)
    sc.chain([vent, vent + (0.2, 0.3, 1.2), vent + (0.6, 0.6, 2.2)], [0.35, 0.55, 0.8], "#c8c4be", k=0.4,
             noise=(0.12, 3, 0))  # steam
    gc = c + v * 2.2 - d * 0.6 + (0, 0, 0.6)                                                 # pressure gauge
    sc.cylinder(gc, v, 0.55, 0.15, 0.05, BR, k=0.05)
    sc.cylinder(gc + v * 0.16, v, 0.42, 0.03, 0.01, "#efe8d4", k=0.01)
    sc.capsule(gc + v * 0.2, gc + v * 0.2 + up * 0.32 + d * 0.15, 0.04, None, "#1a1512", k=0.01)
    ck = c - v * 2.4 - d * 0.4 - (0, 0, 0.6)                                                 # winding crank
    sc.capsule(c - v * 2.2 - d * 0.4 - (0, 0, 0.6), ck - v * 0.6, 0.15, None, ST, k=0.04)
    sc.capsule(ck - v * 0.6, ck - v * 0.6 + up * 1.0 + d * 0.3, 0.13, None, ST, k=0.03)
    sc.capsule(ck - v * 0.6 + up * 1.0 + d * 0.3, ck - v * 1.2 + up * 1.0 + d * 0.3, 0.18, None, WD, k=0.04)
    sc.box(c + d * 2.45 - up * 0.9, (0.9, 0.08, 0.35), 0.03, C["RED"], axes=(v, d), k=0.02)   # regimental plate
    return _beast_fig({"head": oc + d * 1.55})


def ma_turret(sc):
    """Marine sentry gun: a slab-armoured gun pod on a splayed tripod, sensor cluster with a red lens, belt box,
    camo netting over the top, and a cable to its battery pack."""
    import marines as mr
    M = mr.M
    mr.materials(sc); std_material(sc)
    O, A, AL, G, GL = M["OLIVE"], M["ARMOR"], M["ARMOR_LT"], M["GUN"], M["GUN_LT"]
    base(sc, ground="#5a543a", rock="#6a6656", grass="#4f6a2e", rocks=[(7, 6, 1.4, 1.0, 0.5)], radius=12.5,
         tufts=[(-7, 6, 5, 1.2), (6, -7, 4, 1.0)])
    hub = np.array([0, 0.6, 10.0])
    for a in np.radians([90, 210, 330]):  # splayed tripod with spade feet
        ft = np.array([6.2 * np.cos(a), 0.6 + 6.2 * np.sin(a), 3.4])
        sc.capsule(hub, ft + (0, 0, 0.5), 0.45, 0.4, A, k=0.15)
        sc.capsule(hub + (ft - hub) * 0.3, hub + (ft - hub) * 0.7, 0.62, 0.55, O, k=0.05)
        sc.box(ft, (0.9, 0.9, 0.25), 0.1, G, k=0.08)
    sc.cylinder(hub + (0, 0, 0.6), (0, 0, 1), 1.4, 0.7, 0.3, A, k=0.2)
    d = unit((-0.62, -1, 0.05))
    v = unit(np.cross(d, (0, 0, 1)))
    up = np.cross(v, d)
    c = hub + (0, 0, 2.6)
    sc.box(c, (1.7, 2.6, 1.3), 0.35, O, axes=(v, d), k=0.15)                                 # gun pod
    for s_ in (-1, 1):
        sc.box(c + v * s_ * 1.85, (0.15, 2.3, 1.15), 0.1, A, axes=(v, d), k=0.05)           # side slabs
    sc.box(c + up * 1.4, (1.5, 2.2, 0.15), 0.1, A, axes=(v, d), k=0.05)
    sc.capsule(c + d * 2.4, c + d * 7.6, 0.28, None, G, k=0.03, sharp=1.0)                  # barrel
    sc.capsule(c + d * 2.4, c + d * 4.6, 0.5, 0.5, A, k=0.05)                                # shroud
    sc.cylinder(c + d * 7.7, d, 0.4, 0.3, 0.05, GL, k=0.02)
    sc.box(c - v * 2.6 - up * 0.2, (0.7, 1.0, 0.9), 0.1, O, axes=(v, d), k=0.1)            # belt box
    sc.chain([c - v * 2.4 + up * 0.6 + d * 0.4, c - v * 1.9 + up * 0.5 + d * 1.0], [0.22, 0.22], M["BRASS"], k=0.05)
    sen = c + up * 2.0 + d * 1.2                                                              # sensor cluster
    sc.box(sen, (0.8, 0.6, 0.5), 0.12, A, axes=(v, d), k=0.1)
    sc.sphere(sen + d * 0.6, 0.34, M["LENS"], k=0.02, mat="glow")
    for s_ in (-1, 1):
        sc.cylinder(sen + d * 0.5 + v * s_ * 0.55 - up * 0.1, d, 0.18, 0.12, 0.03, GL, k=0.02)
    sc.capsule(sen - d * 0.4 + v * 0.5, sen - d * 1.0 + v * 0.8 + up * 4.0, 0.08, 0.04, G, k=0.02)  # whip antenna
    rng = np.random.default_rng(3)
    for i in range(10):  # camo netting draped over the pod
        p = c + up * 1.6 + v * rng.uniform(-1.6, 1.6) + d * rng.uniform(-2.4, 1.0)
        q = sc.surface(p + up * 3, -up, reach=4)
        if q is not None:
            sc.ellipsoid(q, (0.7, 0.55, 0.15), (M["OLIVE"], M["BROWN"], M["TAN"], "#3a4a28")[i % 4], k=0.2,
                         noise=(0.08, 5, 0))
    sc.chain([hub - (0, 0, 0.6), np.array([2.6, 3.0, 5.0]), np.array([5.6, 5.2, 3.4]), np.array([7.2, 5.8, 3.4])],
             [0.22] * 4, "#1a1d18", k=0.05)  # power cable
    sc.box((7.8, 6.2, 4.2), (1.2, 0.8, 1.0), 0.2, O, k=0.1)
    sc.box((7.8, 6.2, 5.25), (0.9, 0.6, 0.08), 0.04, A, k=0.03)
    return _beast_fig({"head": sen})


def rust_turret(sc):
    """Rusty robot turret: an oil-drum head with one red eye and a three-pipe gatling, on splayed scaffold legs."""
    rust_materials(sc)
    rust_base(sc, seed=3)
    for a in np.linspace(0, 2 * np.pi, 4, endpoint=False) + 0.3:  # scaffold legs
        f = np.array([6.2 * np.cos(a), 6.2 * np.sin(a), 3.3])
        top = np.array([1.6 * np.cos(a), 1.6 * np.sin(a), 9.0])
        sc.capsule(f, top, 0.4, 0.45, IRON_, k=0.08)
        sc.cylinder(f, (0, 0, 1), 0.9, 0.3, 0.1, IRON_DK, k=0.05)
        mid = f + (top - f) * 0.45
        b = np.array([6.2 * np.cos(a + np.pi / 2), 6.2 * np.sin(a + np.pi / 2), 3.3])
        sc.capsule(mid, b + (np.array([1.6 * np.cos(a + np.pi / 2), 1.6 * np.sin(a + np.pi / 2), 9.0]) - b) * 0.45,
                   0.2, None, RUST_DK, k=0.05)  # cross braces
    sc.cylinder((0, 0, 9.3), (0, 0, 1), 2.4, 0.6, 0.2, RUST_DK, k=0.1)                  # turntable
    rivet_ring(sc, (0, 0, 9.9), (0, 0, 1), 2.0, 10)
    sc.cylinder((0, 0, 10.4), (0, 0, 1), 1.5, 0.9, 0.2, IRON_DK, k=0.2)                   # neck into the drum
    d = unit((-0.62, -1, 0.06))
    v = unit(np.cross(d, (0, 0, 1)))
    up = np.cross(v, d)
    c = np.array([0, 0, 13.6])
    sc.cylinder(c, up, 3.0, 3.2, 0.5, PAINT, k=0.2, noise=(0.05, 4, 0))                  # drum body
    for t in (-1.6, 1.6):
        sc.torus(c + up * t, up, 3.05, 0.22, colour=RUST_DK, k=0.05)
    sc.ellipsoid(c + up * 3.1, (2.9, 2.9, 1.0), RUST, axes=(v, d), k=0.3, noise=(0.05, 4, 0))  # dented lid
    sc.sphere(c + up * 2.0 + d * 3.0 + v * 1.2, 0.6, None, op="s", k=0.2)                # dent
    eye_lamp(sc, c + d * 2.9 + up * 1.2, d, 0.9)
    sc.box(c + d * 3.05 + up * 2.25, (1.4, 0.4, 0.15), 0.05, IRON_DK, axes=(v, d), k=0.03)  # brow plate
    g0 = c + d * 2.6 - up * 1.2                                                          # gatling
    sc.cylinder(g0 + d * 0.3, d, 1.1, 0.6, 0.1, IRON_DK, k=0.05)
    for a in np.linspace(0, 2 * np.pi, 3, endpoint=False):
        o = (v * np.cos(a) + up * np.sin(a)) * 0.55
        sc.capsule(g0 + o, g0 + o + d * 5.6, 0.3, None, IRON_, k=0.03, sharp=1.0)
        sc.sphere(g0 + o + d * 5.75, 0.2, None, op="s", k=0.02)
    for t in (2.4, 5.0):
        sc.cylinder(g0 + d * t, d, 1.05, 0.18, 0.05, RUST_DK, k=0.03)
    sc.capsule(c - d * 2.2 + up * 2.6 - v * 1.2, c - d * 2.6 + up * 6.4 - v * 1.4, 0.45, 0.4, IRON_DK, k=0.05)  # stack
    sc.cylinder(c - d * 2.6 + up * 6.4 - v * 1.4, (0, 0, 1), 0.48, 0.12, 0.04, None, op="s", k=0.02)
    sc.box(c + v * 3.2, (0.4, 1.6, 1.4), 0.15, PAINT2, axes=(v, d), k=0.1)              # ammo box
    sc.chain([c + v * 3.4 + d * 1.0 + up * 0.8, c + v * 2.2 + d * 2.6, g0 + v * 0.9], [0.22] * 3, CHROME, k=0.05)
    rivet_ring(sc, c + d * 3.0, d, 2.4, 10)
    rust_spots(sc, c, 6, 22, 1)
    return _beast_fig({"head": c + d * 2.9 + up * 1.2})


# ---------------------------------------------------------------- rusty robots
def tin_can(sc):
    """Tin-can war machine: a riveted can on three stubby spindly legs, crab claw on one side, pizza-cutter saw on the
    other, and a point-defence laser dangling from an antenna like a charm."""
    rust_materials(sc)
    rust_base(sc, seed=5)
    c = np.array([0, 0, 13.5])
    sc.cylinder(c, (0, 0, 1), 4.0, 3.4, 0.6, PAINT, k=0.2, noise=(0.04, 4, 0))
    for z in (-2.6, 0.0, 2.6):
        sc.torus(c + (0, 0, z), (0, 0, 1), 4.05, 0.2, colour=RUST_DK, k=0.05)
        rivet_ring(sc, c + (0, 0, z + 0.4), (0, 0, 1), 4.05, 16)
    sc.ellipsoid(c + (0, 0, 3.4), (4.0, 4.0, 1.4), RUST, k=0.3)                          # domed lid
    sc.cylinder(c + (0, 0, 4.8), (0, 0, 1), 0.9, 0.3, 0.1, IRON_DK, k=0.05)               # lid knob
    sc.sphere(c + (2.0, -3.2, -1.4), 0.9, None, op="s", k=0.3)                            # dents
    sc.sphere(c + (-3.0, 2.6, 1.8), 0.7, None, op="s", k=0.3)
    vis = c + (0, -3.9, 1.6)  # visor slot with a single sliding eye
    sc.box(vis, (2.4, 0.5, 0.55), 0.1, IRON_DK, k=0.05)
    sc.sphere(vis + (0.8, -0.3, 0), 0.55, EYE, k=0.04, mat="glow")
    for x in (-1.6, -0.8, 0.0):
        sc.box(c + (x, -4.05, -0.9), (0.25, 0.2, 0.7), 0.05, None, op="s", k=0.02)        # speaker grille
    for i, a in enumerate(np.array([90, 210, 330]) * np.pi / 180):                      # three stubby spindly legs
        r_ = np.array([np.cos(a), np.sin(a), 0])
        robo_leg(sc, c + r_ * 3.2 + (0, 0, -3.6), c + r_ * 6.2 + (0, 0, -4.6), r_ * 7.6, r=0.42, colour=IRON_)
    claw_arm(sc, c + (4.0, -0.6, 0.8), c + (7.0, -2.2, -0.6), c + (7.4, -4.8, 0.6), (0.05, -1, 0.15), PAINT2,
             open_=0.55)
    # pizza-cutter saw arm
    sh = c + (-4.0, -0.4, 1.0)
    el = c + (-6.4, -2.4, 2.2)
    hub = c + (-6.6, -6.2, 1.2)
    sc.sphere(sh, 1.0, RUST_DK, k=0.1)
    sc.capsule(sh, el, 0.6, 0.55, IRON_, k=0.08)
    sc.sphere(el, 0.8, RUST_DK, k=0.1)
    for s_ in (-1, 1):  # fork
        sc.capsule(el + (s_ * 0.5, 0, 0), hub + (s_ * 0.45, 0, 0), 0.32, 0.32, IRON_, k=0.05)
    sc.capsule(hub + (-0.6, 0, 0), hub + (0.6, 0, 0), 0.35, 0.35, IRON_DK, k=0.03)
    saw_disc(sc, hub, (1, 0, 0), 3.2)
    for k_, a in enumerate((0.3, 1.4, 2.2, 3.6, 4.4, 5.5)):  # caked blood on the teeth and smeared on the disc
        r_ = np.array([0, np.cos(a), np.sin(a)])
        sc.ellipsoid(hub + r_ * 3.45 + (0.05 * (k_ % 2), 0, 0), (0.25, 0.5, 0.35), BLOOD if k_ % 2 else BLOOD_DK,
                     axes=((1, 0, 0), np.cross((1, 0, 0), r_)), k=0.08, noise=(0.05, 7, 1))
    for sd in (-1, 1):
        blood(sc, hub + (0, -1.2, 1.4), (sd, 0, 0), n=4, size=0.5, seed=40 + sd, spread=1.2)
    # the charm: point-defence laser dangling from a bent antenna
    root = c + (1.6, 1.8, 4.2)
    tip = root + (1.2, -0.8, 4.8)
    sc.chain([root, root + (0.2, 0, 2.6), root + (0.9, -0.4, 4.4), tip], [0.18, 0.15, 0.13, 0.12], IRON_DK, k=0.05)
    links = [tip + (0.15 * np.sin(i), 0, -0.6 * i) for i in range(1, 5)]
    prev = tip
    for p in links:
        sc.capsule(prev, p, 0.12, None, CHROME, k=0.03)
        prev = p
    pd = links[-1] + (0, 0, -0.8)
    sc.sphere(pd, 0.85, CHROME, k=0.1, sharp=1.0)
    sc.torus(pd, (0, 0, 1), 0.86, 0.12, colour=RUST_DK, k=0.03)
    sc.capsule(pd, pd + unit((-0.3, -1, -0.4)) * 1.7, 0.16, 0.1, IRON_DK, k=0.03)
    sc.sphere(pd + unit((-0.3, -1, -0.4)) * 1.75, 0.16, LASER, k=0.02, mat="glow")
    sc.sphere(pd + unit((0, -1, 0.3)) * 0.8, 0.25, LASER, k=0.02, mat="glow")
    rust_spots(sc, c, 7, 26, 2)
    return _beast_fig({"head": vis})


def spider_bot(sc):
    """Rusty spider robot: riveted abdomen and head, eight long piston legs, a cluster of red eyes and mandible cutters."""
    rust_materials(sc)
    rust_base(sc, radius=14, seed=7)
    c = np.array([-1.0, 1.8, 11.5])
    TILT = (unit((-0.35, 0.2, 1.0)), 0.5)  # turned to its right ...
    REAR = (np.array([1.0, 0.15, 0]), 0.22)  # ... and reared up at the front
    def tw(p):
        return rot_point(rot_point(p, *REAR, pivot=c), *TILT, pivot=c)
    ctx1, ctx2 = sc.rotated(*TILT, pivot=c), sc.rotated(*REAR, pivot=c)
    ctx1.__enter__(); ctx2.__enter__()
    sc.ellipsoid(c + (0, 3.0, 0.8), (3.8, 4.4, 3.0), PAINT2, k=0.4, noise=(0.04, 4, 0))   # abdomen
    for t in (-1.6, 0.0, 1.6):  # plate seams
        sc.torus(c + (0, 3.0 + t, 0.8), (0, 1, 0), 3.7 * np.sqrt(1 - (t / 4.6) ** 2), 0.16, Rv=2.9, colour=RUST_DK, k=0.05)
    sc.ellipsoid(c + (0, -1.2, 0.2), (2.8, 2.8, 2.0), IRON_, k=0.4)                       # thorax
    hc = c + (0, -4.0, 0.0)
    sc.ellipsoid(hc, (2.0, 1.8, 1.6), PAINT2, k=0.4, noise=(0.04, 4, 0))                  # head
    for x, z, r_ in ((-0.7, 0.6, 0.42), (0.7, 0.6, 0.42), (-1.3, 0.2, 0.28), (1.3, 0.2, 0.28), (-0.35, 1.1, 0.25),
                     (0.35, 1.1, 0.25)):
        sc.sphere(hc + (x, -1.6, z), r_, EYE, k=0.03, mat="glow")
    for s_ in (-1, 1):  # mandible cutters
        a = hc + (s_ * 0.8, -1.4, -0.9)
        sc.chain([a, a + (s_ * 0.5, -1.2, -0.6), a + (-s_ * 0.2, -2.0, -0.9)], [0.35, 0.25, 0.08], CHROME, k=0.05)
    for i in range(4):  # hip sockets inside the tilted body
        for s_ in (-1, 1):
            sc.sphere(c + (s_ * 2.2, -1.0 + i * 0.7, -0.2), 0.75, RUST_DK, k=0.1)
    sc.capsule(c + (0, 6.6, 1.6), c + (0, 7.6, 2.6), 0.5, 0.35, IRON_DK, k=0.05)          # exhaust
    ctx2.__exit__(None, None, None); ctx1.__exit__(None, None, None)
    hc = tw(hc)
    for i in range(4):
        for s_ in (-1, 1):
            a = np.radians(-60 + i * 38)
            hip = tw(c + (s_ * 2.2, -1.0 + i * 0.7, -0.2))
            out = np.array([s_ * np.cos(a), np.sin(a), 0])
            out = rot_point(out, *TILT, pivot=(0, 0, 0)) * np.array([1, 1, 0])
            knee = hip + out * 4.2 + (0, 0, 4.8)
            foot = np.array([c[0], c[1], 0]) + out * 10.0 + (0, 0, 3.0)
            if i == 0 and s_ == 1:  # one foreleg raised, feeling the air
                knee = hip + out * 2.5 + (0, -1.5, 5.5)
                foot = knee + np.array([0.7, -6.6, -2.4])  # as long a shin as the other legs
            sc.sphere(hip, 0.75, RUST_DK, k=0.1)
            sc.capsule(hip, knee, 0.45, 0.4, IRON_, k=0.08)
            sc.sphere(knee, 0.6, RUST_DK, k=0.1)
            sc.capsule(knee, foot + (0, 0, 0.6), 0.38, 0.2, IRON_, k=0.08)
            sc.capsule(knee + (foot - knee) * 0.1, knee + (foot - knee) * 0.45, 0.55, 0.5, PAINT2, k=0.06)
            sc.cylinder(foot + (0, 0, 0.25), (0, 0, 1), 0.5, 0.2, 0.08, IRON_DK, k=0.05)
    rust_spots(sc, c + (0, 1.5, 0), 6, 24, 3)
    return _beast_fig({"head": hc})


def drill_walker(sc):
    """Drill walker: a boxy furnace body on four stomping legs, a huge spiral drill thrust out front, smoke stacks."""
    rust_materials(sc)
    rust_base(sc, radius=14, seed=9)
    c = np.array([0, 3.0, 13.5])
    TILT = ((0.35, 0.25, 1.0), 0.42)  # yawed toward its prey, rolled and nosed down: lurching, like the mimic
    for x in (-1, 1):  # four legs: hips ride the tilted body, feet stay planted
        for y in (-1, 1):
            hip0 = c + (x * 3.4, y * 2.6, -1.8)
            hip = rot_point(hip0, *TILT, pivot=c)
            foot = np.array([hip0[0] + x * 4.4 + (1.2 if (x, y) == (1, -1) else 0), hip0[1] + y * 2.0
                             - (1.6 if (x, y) == (1, -1) else 0), 3.0])
            knee = (hip + foot) / 2 + np.array([x * 2.6, y * 0.8, 3.2])
            robo_leg(sc, hip, knee, foot, r=0.65, colour=IRON_)
    tilt_ctx = sc.rotated(*TILT, pivot=c)
    tilt_ctx.__enter__()
    sc.box(c, (3.6, 3.8, 2.8), 0.8, PAINT, k=0.3, noise=(0.04, 4, 0))                      # body
    sc.box(c + (0, 0, 3.0), (2.8, 3.0, 0.4), 0.3, RUST_DK, k=0.1)
    for x in (-1, 1):
        sc.box(c + (x * 3.7, 0, 0.4), (0.15, 2.8, 0.15), 0.05, RUST_DK, k=0.03)
        for y in (-2.4, -0.8, 0.8, 2.4):
            sc.sphere(c + (x * 3.75, y, 1.2), 0.18, IRON_DK, k=0.02)
    eye_lamp(sc, c + (0, -3.8, 1.6), (0, -1, 0.1), 0.6)
    # the drill: tapering cone with spiral flutes
    d = unit((-0.33, -1, -0.05))  # nearly straight ahead once the body's yaw is applied
    a = c + (0, -3.4, -0.4)
    sc.cylinder(a, d, 2.4, 0.6, 0.2, IRON_DK, k=0.1)                                       # collar
    rivet_ring(sc, a + d * 0.6, d, 2.0, 10, CHROME, 0.16)
    tip = a + d * 9.0
    sc.capsule(a + d * 0.5, tip, 2.0, 0.1, IRON_, k=0.05, sharp=0.97)
    u, v = perp_frame(d)
    for ph in (0.0, np.pi):
        pts = []
        for t in np.linspace(0.06, 0.95, 26):
            r_ = 2.0 * (1 - t) + 0.12 * t + 0.25
            ang = ph + t * 4.5 * np.pi
            pts.append(a + d * (0.5 + 8.5 * t) + (u * np.cos(ang) + v * np.sin(ang)) * r_)
        sc.chain(pts, list(np.linspace(0.35, 0.12, len(pts))), CHROME, k=0.05)
    for sx in (-1, 1):  # smoke stacks
        p = c + (sx * 1.6, 2.4, 3.2)
        sc.capsule(p, p + (sx * 0.4, 0.6, 4.2), 0.55, 0.5, IRON_DK, k=0.05)
        sc.cylinder(p + (sx * 0.4, 0.6, 4.3), (0, 0, 1), 0.52, 0.15, 0.03, None, op="s", k=0.02)
        sc.chain([p + (sx * 0.4, 0.6, 4.0), p + (sx * 0.5, 0.7, 5.0), p + (sx * 0.6, 0.8, 5.9)], [0.5, 0.65, 0.9],
                 "#6a6460", k=0.4, noise=(0.1, 3, sx + 2))  # smoke rising from the stack
        sc.sphere(p + (sx * 0.6, 0.8, 5.9), 0.9, "#6a6460", k=0.4, noise=(0.15, 3, sx + 2))  # smoke puffs
        sc.sphere(p + (sx * 0.9, 1.4, 7.0), 1.1, "#7a7470", k=0.4, noise=(0.15, 3, sx + 5))
    sc.box(c + (0, 3.9, 0), (1.6, 0.3, 1.4), 0.1, RUST, k=0.05)                            # furnace hatch
    sc.box(c + (0, 4.15, -0.2), (1.0, 0.1, 0.5), 0.05, "#ffb040", k=0.02, mat="glow")
    for x in (-1, 1):  # hip sockets, so the legs (drawn untilted) seat into the tilted body
        for y in (-1, 1):
            sc.sphere(c + (x * 3.4, y * 2.6, -1.8), 1.1, RUST_DK, k=0.2)
    tilt_ctx.__exit__(None, None, None)
    rust_spots(sc, c, 7, 22, 4)
    return _beast_fig({"head": rot_point(c + (0, -3.8, 1.6), *TILT, pivot=c)})


def spike_wheel(sc):
    """A giant spiked wheel rolling on its rim, leaning slightly as it turns, a riveted hub with a red eye, blood caked
    on its spikes, and two jointed arms grabbing forward with mud caked on their claws."""
    rust_materials(sc)
    rust_base(sc, radius=12.5, seed=11)
    R_ = 8.0
    c0 = np.array([0, 0, 3.0 + R_ + 0.9])
    ax0 = unit((1, -0.85, 0))  # axle: the wheel is turned a little so the front view shows its face
    roll = unit(np.cross(ax0, (0, 0, 1)))  # rolling direction; lean the wheel over a little about it, as if cornering
    LEAN = 0.13
    contact = np.array([0, 0, 3.0])
    c = rot_point(c0, roll, LEAN, contact)
    ax = unit(rot_point(c0 + ax0, roll, LEAN, contact) - c)
    u, v = perp_frame(ax)
    rng = np.random.default_rng(12)
    sc.torus(c, ax, R_, 0.95, colour="#2a2624", k=0.1, noise=(0.03, 8, 1))              # tyre
    sc.torus(c, ax, R_ - 1.0, 0.4, colour=IRON_, k=0.05)                                  # rim
    for i in range(8):  # spokes
        a = 2 * np.pi * i / 8
        r_ = u * np.cos(a) + v * np.sin(a)
        sc.capsule(c + r_ * 1.6, c + r_ * (R_ - 1.1), 0.38, 0.32, IRON_, k=0.05)
    for i in range(18):  # spikes, none pointing into the ground
        a = 2 * np.pi * i / 18
        r_ = u * np.cos(a) + v * np.sin(a)
        if r_[2] < -0.75:
            continue
        p = c + r_ * (R_ + 0.6)
        sc.capsule(p, p + r_ * 2.0, 0.42, 0.04, CHROME, k=0.04, sharp=1.0)
        sc.sphere(p, 0.5, IRON_DK, k=0.05)
        if i % 3 != 1:  # caked blood: a crust from the spike's root up toward the point, clotted lumps, smears
            col = BLOOD if rng.random() < 0.6 else BLOOD_DK
            t1 = rng.uniform(0.9, 1.6)
            sc.capsule(p + r_ * 0.1, p + r_ * t1, 0.48, 0.44 - 0.19 * t1 + 0.07, col, k=0.05, sharp=0.97,
                       noise=(0.05, 8, 0))
            tg = np.cross(ax, r_)
            for j in range(2):
                q = p + r_ * rng.uniform(0.2, t1 * 0.8) + tg * rng.choice([-1, 1]) * 0.3
                sc.sphere(q, rng.uniform(0.16, 0.24), BLOOD_DK, k=0.06, sharp=0.97, noise=(0.04, 8, 0))
            sd = 1 if i % 2 else -1
            sc.ellipsoid(c + r_ * (R_ + 0.25) + ax * sd * 0.85 + tg * rng.uniform(-0.4, 0.4), (0.8, 0.5, 0.14), col,
                         axes=(tg, r_), k=0.1, sharp=0.97, noise=(0.05, 6, 0))  # smeared down the tyre wall
    sc.cylinder(c, ax, 2.0, 1.4, 0.4, PAINT2, k=0.2)                                      # hub
    rivet_ring(sc, c + ax * 1.4, ax, 1.5, 8)
    rivet_ring(sc, c - ax * 1.4, ax, 1.5, 8)
    eye_lamp(sc, c + ax * 1.5, ax, 0.75)
    fwd = unit(np.cross(ax, (0, 0, 1)))
    if fwd[1] > 0:
        fwd = -fwd
    for s_ in (-1, 1):  # arms out of both axle ends: one raised high to smash down, one clawing at the ground
        a0 = c + ax * s_ * 1.6
        a1 = a0 + ax * s_ * 1.8
        sc.capsule(a0, a1, 0.6, 0.6, IRON_DK, k=0.05)
        if s_ > 0:
            el = a1 + ax * 1.6 + (0, 0, 4.2) - fwd * 0.6
            wr = el + fwd * 2.2 + (0, 0, 3.4) + ax * 0.4
            claw_arm(sc, a1, el, wr, fwd * 0.7 + np.array([0, 0, 0.7]), RUST, open_=0.75, size=0.85, mud=True, seed=3)
        else:
            el = a1 - ax * 1.4 + fwd * 2.4 + (0, 0, 0.6)
            wr = el + fwd * 2.8 + (0, 0, -5.6) - ax * 0.4
            claw_arm(sc, a1, el, wr, fwd * 0.6 + np.array([0, 0, -0.8]), RUST, open_=0.3, size=0.85, mud=True, seed=5)
    rust_spots(sc, c, 4, 14, 5)
    return _beast_fig({"head": c + ax * 1.5})


MACHINES = {"sq_turret": sq_turret, "lg_turret": lg_turret, "ma_turret": ma_turret, "rust_turret": rust_turret, "tin_can": tin_can, "spider_bot": spider_bot,
            "drill_walker": drill_walker, "spike_wheel": spike_wheel}
