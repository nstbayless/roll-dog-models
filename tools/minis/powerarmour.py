"""Power armour: a heavy armoured company grown from troupe.power_knight into a full army.
Massive sealed suits in field-worn gunmetal grey with olive drab panels over a black flex suit, orange trim and a
glowing orange chevron under the breast; a black wraparound visor band with a red eye slit; cyan reactor cells.
The helm is a rounded dome with a brow ridge, an angular jaw guard with filter cans, ear sensor pods and an antenna.
Flat layered pauldrons, a sculpted breastplate with pectoral and ab plates, a big reactor pack with twin exhausts.
The heraldry is a key upright inside a ring, in orange, on the left pauldron, breast, tabard and banners.
Shared pieces: suit (body on its stance + heavy boots, built inside the suit scale), finish (armour, tabard, pack,
helm), helm (any frame: on the head or in a hand), key_sigil (the emblem); weapons carbine, cannon, pistol,
shotgun, long_rifle, launcher, flamer_gun, power_sword (steel or hard-light), power_axe; pa_base (ash and slabs).
"""
from contextlib import contextmanager

import numpy as np

from body import Figure, base, sgn, scale_joints, R, L, base_part, flight_stand
from scene import unit, shade, perp_frame
from characters2 import cplate, cape, ribbon
from squad import place_hand, hold, cross_patch, KNEEL, KNEEL_DROP
from specialists import frame, star_burst, thrust_rays, wisp, WISPS, fire_gout
import marines as mr

A = dict(PLATE="#4c535a", PLATE_DK="#2a2f34", PLATE_LT="#5d6444", BRONZE="#5d6444", BRONZE_DK="#41452f",
         ACC="#c8521e", CHEV="#ff6a24", UNDER="#141618", CLOTH="#3a3c30", CLOTH_LT="#4e5040", GUN="#24272a",
         GUN_LT="#454a50", VISOR="#ff4a30", CORE="#7ff4ff", CELL="#e8ffff", LEATHER="#2c2924", BLADE="#b8c0c6",
         BAND="#0e1216", GRIME="#1c1e1f", VERD="#2e2c26", WORN="#646b72")
# BRONZE/BRONZE_DK are the olive trim (the old names stay so every piece re-themes at once); ACC is the orange trim,
# CHEV the glowing chevron; VERD is now an oil/soot streak and WORN bare steel at worn edges.
SKINS = ("#c99a72", "#8a5a3c", "#e0b48e", "#5a3a26", "#f0c8a8", "#a8764e")
HAIRS = ("#2a2018", "#141210", "#8a8a86", "#4a3020", "#c8c4bc", "#1a1512")

STRIDE, BRACED, LUNGE, CROUCH, THROW = mr.STRIDE, mr.BRACED, mr.LUNGE, mr.CROUCH, mr.THROW
POISED = (((-2.3, 0.6, 10.2), (-2.6, 2.6, 4.2), (-0.55, -0.85, 0)), ((2.1, -2.6, 10.0), (2.4, -3.2, 4.1), (0.2, -1, 0)))
DARK = [False]  # set while drawing a powered-down suit: no chevron or readout glow
PS = 1.12   # the suit is drawn 1.12x about the base top (like power_knight)
WS = 1.55   # weapons a further 1.55x about their grip (~1.75x overall): power armour wants huge guns
MS = 1.35   # melee weapons drawn this much bigger about the fist
rot = mr.rot
Z = np.array([0, 0, 1.0])


def materials(sc):
    sc.material("metal", A["GUN"], A["GUN_LT"], A["BLADE"], A["WORN"])
    sc.material("matte", A["PLATE"], A["PLATE_DK"], A["PLATE_LT"], A["BRONZE_DK"], A["UNDER"], A["CLOTH"],
                A["CLOTH_LT"], A["GRIME"], A["VERD"], A["ACC"])
    sc.material("gloss", A["BAND"])
    sc.material("leather", A["LEATHER"])
    sc.material("glow", A["VISOR"], A["CORE"], A["CELL"], A["CHEV"])


@base_part
def pa_base(sc, seed, radius=10.5, slabs=True):
    """Grey ash with a couple of broken flagstones and spent casings."""
    rng = np.random.default_rng(700 + seed)
    base(sc, ground="#4a4844", rock="#66625b", grass="#5b5a40", radius=radius,
         rocks=[(rng.uniform(-8, 8), rng.choice([-1, 1]) * rng.uniform(5, 8), 1.1, 0.9, 0.4)],
         tufts=[(rng.uniform(-7, 7), rng.uniform(5, 8), 4, 0.9)])
    if slabs:
        for i in range(2):
            a = rng.uniform(0, 2 * np.pi)
            c = np.array([(radius - 3.4) * np.cos(a), (radius - 3.4) * np.sin(a), 3.1])
            yaw = rng.uniform(0, np.pi)
            sc.box(c, (1.4, 0.9, 0.3), 0.1, "#6e6a62", axes=((np.cos(yaw), np.sin(yaw), 0.1 * (i - 0.5)),
                                                            (-np.sin(yaw), np.cos(yaw), 0)), k=0.1, noise=(0.03, 4, 0))
    a = rng.uniform(0, 2 * np.pi)
    for i in range(4):
        p = np.array([6.0 * np.cos(a) + rng.uniform(-1, 1), 6.0 * np.sin(a) + rng.uniform(-1, 1), 3.15])
        b = rng.uniform(0, np.pi)
        sc.capsule(p, p + (0.7 * np.cos(b), 0.7 * np.sin(b), 0), 0.17, None, "#8a7a52", k=0.02)


# ---------------------------------------------------------------- the emblem
def key_sigil(sc, c, n, up=(0, 0, 1), size=0.8, colour=None, disc=None, probe=True, mat=None, ring=True, reach=8.0):
    """The order's sigil: a key standing upright inside a ring, laid on the surface near c facing n.
    disc: colour of a backing roundel."""
    colour = colour or A["ACC"]
    n = unit(n)
    up = unit(np.asarray(up, float) - n * np.dot(up, n))
    side = np.cross(up, n)
    q = sc.surface(np.asarray(c, float) + n * 3, -n, reach=reach) if probe else np.asarray(c, float)
    if q is None:
        return None
    s = size
    with sc.detail(0.06):
        if disc:
            sc.cylinder(q + n * 0.02, n, s * 1.08, 0.08, 0.05, disc, k=0.04, sharp=1.0)
        o = n * (0.12 if disc else 0.04)
        if ring:
            sc.torus(q + o, n, s * 0.92, max(0.07, s * 0.1), colour=colour, k=0.03, sharp=1.0, mat=mat)
        sc.torus(q + o + up * s * 0.42, n, s * 0.2, max(0.07, s * 0.08), colour=colour, k=0.03, sharp=1.0, mat=mat)
        sc.capsule(q + o + up * s * 0.22, q + o - up * s * 0.62, max(0.07, s * 0.085), None, colour, k=0.03,
                   sharp=1.0, mat=mat)
        for t, w in ((0.58, 0.2), (0.36, 0.14)):  # the bit
            sc.box(q + o - up * s * t + side * s * (0.05 + w * 0.6), (s * w * 0.6, max(0.06, s * 0.07), 0.06), 0.03,
                   colour, axes=(side, up), k=0.03, sharp=1.0, mat=mat)
    return q


# ---------------------------------------------------------------- the body
@contextmanager
def suit(sc, seed, legs, drop=0.7, build="heavy", female=False, lifted=(), feet=None, toes=None, radius=10.5,
         slabs=True, **kw):
    """Flex-suited body on its stance with heavy sabaton boots, drawn PS times bigger about the base top.
    Use as `with suit(...) as f:` and pose, arm and finish inside; joints are scaled on exit.
    lifted: sides whose foot is off the ground; feet: {side: ground z} for a raised foothold (unscaled z)."""
    lifted = tuple(lifted) if isinstance(lifted, (tuple, list)) else ((lifted,) if lifted else ())
    materials(sc)
    pa_base(sc, seed, radius=radius, slabs=slabs)
    feet, toes = feet or {}, toes or {}
    with sc.scaled(PS):
        f = Figure(sc, SKINS[seed % len(SKINS)], build=build, female=female, drop=drop, **kw)
        f._seed, f._face = seed, f.skin
        f.skin = A["UNDER"]
        for side, (kn, an, ft) in zip((R, L), legs):
            f.leg(side, kn, an, foot=ft, grounded=False)
        if legs is KNEEL:
            sc.ellipsoid(np.array(legs[0][0]) + (0, 1.2, -0.25), (0.9, 2.6, 0.5), A["PLATE_DK"], k=0.4)
            lifted = lifted + (R,)
        for sd in (R, L):
            boot(sc, f, sd, sd in lifted, feet.get(sd), toes.get(sd))
        f.torso(colour=A["UNDER"], chest=False)
        f.skin = A["PLATE_DK"]  # arms and gauntlets
        yield f
    scale_joints(f, PS)


def boot(sc, f, sd, lifted=False, ground=None, toe=None):
    """Heavy armoured boot: thick sole, plated foot with a olive toe cap, ankle collar."""
    kn, an = f.J["knee" + sd], f.J["ankle" + sd]
    P, PD, B = A["PLATE"], A["PLATE_DK"], A["BRONZE_DK"]
    if lifted:
        fd = unit(toe) if toe is not None else unit(f.J["foot" + sd])
        sh = unit(an - kn)
        lat = unit(np.cross(fd, sh)) if np.linalg.norm(np.cross(fd, sh)) > 0.2 else np.array([1.0, 0, 0])
        up = unit(np.cross(lat, fd))
        sc.box(an + fd * 0.8 + sh * 0.15, (0.85, 1.45, 0.62), 0.38, P, axes=(lat, fd), k=0.15)
        sc.box(an + fd * 0.8 + sh * 0.15 - up * 0.6, (0.9, 1.6, 0.18), 0.08, PD, axes=(lat, fd), k=0.1)
        sc.box(an + fd * 1.95 + sh * 0.1, (0.75, 0.4, 0.5), 0.2, B, axes=(lat, fd), k=0.08)
        sc.capsule(an + sh * 0.2, an - sh * 1.0, 1.0, 0.95, PD, k=0.15)
        return
    gz = 3.0 if ground is None else ground
    fh = f.J["foot" + sd]
    fh = unit(np.array([fh[0], fh[1], 0.0]))
    lat = np.cross(fh, Z)
    b0 = np.array([an[0], an[1], gz])
    sc.box(b0 + fh * 0.7 + Z * 0.22, (1.0, 1.85, 0.25), 0.1, PD, axes=(lat, fh), k=0.08)            # sole
    sc.box(b0 + fh * 0.75 + Z * 0.85, (0.88, 1.45, 0.5), 0.4, P, axes=(lat, fh), k=0.15)            # foot plate
    sc.box(b0 + fh * 1.95 + Z * 0.72, (0.8, 0.45, 0.42), 0.2, B, axes=(lat, fh), k=0.08)           # toe cap
    sc.capsule(b0 + Z * 0.6, an + (kn - an) * 0.15, 1.05, 1.0, PD, k=0.15)                         # ankle collar
    sc.box(b0 - fh * 0.75 + Z * 0.7, (0.7, 0.35, 0.5), 0.15, P, axes=(lat, fh), k=0.08)            # heel guard


# ---------------------------------------------------------------- armour
def cuirass(sc, f, emblem=True, colour=None):
    """Sculpted breastplate after power_knight: a rounded shell sloping into the abdomen, bevelled olive pectoral
    plates over a glowing orange chevron, a keel between paired ab plates, a gorget with raised collar flanges."""
    P, PD, PL, B = colour or A["PLATE"], A["PLATE_DK"], A["PLATE_LT"], A["BRONZE"]
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    ax = (X, Y)
    ch = f.J["chest"]
    sc.ellipsoid(ch - Y * 0.05 - Z * 0.2, (3.2, 2.35, 2.85), P, axes=ax, k=0.1, sharp=0.95, shell=0.24,
                 clip=(Y, ch + Y * 0.25), clipk=0.05)                                  # breastplate: a rounded shell
    sc.ellipsoid(ch - Y * 0.35 - Z * 1.0, (2.6, 2.1, 1.9), P, axes=ax, k=0.6, sharp=0.95)  # sloping to the abdomen
    sc.ellipsoid(ch + Y * 0.15 - Z * 0.1, (3.1, 2.2, 2.75), PD, axes=ax, k=0.1, sharp=0.95, shell=0.22,
                 clip=(-Y, ch + Y * 0.25), clipk=0.05)                                 # back plate
    for x in (-1, 1):  # bevelled pectoral plates, the orange chevron glowing along their lower edges
        q = sc.surface(f.t(x * 1.3, -6, 22.7), Y)
        if q is None:
            continue
        xa, ya = unit(X + Z * x * 0.25), unit(Y + Z * 0.3)
        sc.box(q + Y * 0.08, (1.3, 0.3, 0.85), 0.25, PL, axes=(xa, ya), k=0.12, sharp=0.95)
        sc.box(q - Y * 0.14 + Z * 0.08 + X * x * 0.05, (1.0, 0.12, 0.6), 0.14, PL, axes=(xa, ya), k=0.06,
               sharp=0.95)                                                             # raised bevel face
        with sc.detail(0.07):
            sc.box(q - Y * 0.26 - Z * 0.72 + X * x * 0.2, (1.05, 0.13, 0.1), 0.05,
                   "#4a2416" if DARK[0] else A["CHEV"], axes=(xa, Y), k=0.03, sharp=1.0,
                   mat=None if DARK[0] else "glow")
    q = sc.surface(f.t(0, -6, 20.0), Y)
    if q is not None:
        sc.box(q - Y * 0.04 + Z * 0.1, (0.2, 0.28, 1.45), 0.1, PD, axes=ax, k=0.1)      # keel
    for i, z in enumerate((20.55, 19.7, 18.85)):  # paired ab plates
        for x in (-1, 1):
            q = sc.surface(f.t(x * 0.78, -6, z), Y)
            if q is not None:
                sc.box(q + Y * 0.08, (0.6 - 0.05 * i, 0.24, 0.36), 0.12, P if i % 2 == 0 else PD,
                       axes=(unit(X - Z * x * 0.1), unit(Y + Z * 0.35)), k=0.08, sharp=0.95)
    nk = f.J["neck"]
    sc.torus(nk + Y * 0.25 - Z * 0.45, unit(Z + Y * 0.15), 1.75, 0.55, Rv=1.6, colour=PD, k=0.2)      # collar
    sc.cylinder(nk + Y * 0.35 + Z * 0.15, unit(Z + Y * 0.15), 2.0, 0.85, 0.42, P, k=0.2, shell=0.3)  # gorget
    with sc.detail(0.07):
        sc.torus(nk + Y * 0.35 + Z * 0.95, unit(Z + Y * 0.15), 1.9, 0.16, colour=B, sharp=1.0, k=0.06)  # olive lip
    sc.box(nk + Y * 1.65 + Z * 0.85, (1.95, 0.5, 1.2), 0.35, PD, axes=ax, k=0.2)                  # high back guard
    for x in (-1, 1):  # raised collar flanges
        sc.box(nk + X * x * 1.6 - Y * 0.15 + Z * 0.2, (0.2, 1.0, 0.75), 0.12, P, axes=(X, unit(Y + Z * 0.2)), k=0.1)


def hips(sc, f, tabard=True, back_cloth=True):
    P, PD, B = A["PLATE"], A["PLATE_DK"], A["BRONZE"]
    c = f.belt(17.2, PD, B, thick=0.45)
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    for x, y in ((-1.9, -0.9), (1.9, -0.9), (2.6, 0.7), (-2.6, 0.7)):
        sc.box(c + X * x * 0.95 + Y * y, (0.42, 0.32, 0.46), 0.08, PD, axes=(X, Y), k=0.06)          # canisters
    for s_ in (R, L):
        x = sgn(s_)
        hip = f.J["hip" + s_]
        a = unit(X * np.cos(0.3) * x + Z * np.sin(0.3))
        sc.box(hip + X * x * 1.15 - Y * 0.3 + Z * 0.4, (0.25, 1.25, 1.35), 0.12, P, axes=(a, Y), k=0.1, sharp=0.95)
        sc.box(hip + X * x * 1.32 - Y * 0.3 - Z * 0.85, (0.1, 1.15, 0.1), 0.04, B, axes=(a, Y), k=0.03)
    if tabard:
        pts = ribbon(sc, f, [(0.0, z) for z in np.arange(17.0, 9.4, -0.7)], 2.1, A["CLOTH"], thick=0.1, k=0.35)
        if len(pts) > 5:
            key_sigil(sc, pts[3], -Y, size=0.62, ring=True)
        if len(pts) > 1:
            d = unit(pts[-1] - pts[-2])
            ac = unit(np.cross(d, -Y))
            e = pts[-1] + d * 0.1 - Y * 0.12
            sc.capsule(e - ac * 1.05, e + ac * 1.05, 0.1, None, B, k=0.04)
    if back_cloth:
        ribbon(sc, f, [(0.0, z) for z in np.arange(17.0, 10.4, -0.7)], 2.4, A["CLOTH"], back=True, thick=0.1, k=0.35)


def pauldron(sc, f, sd, emblem=True, marks=0):
    """Flat layered pauldron: a low top plate sloping down and out with an olive ridge, two lames stepping down
    beneath it, a third following the upper arm; padded underneath so it stays on when the arm lifts."""
    P, PD, PL, B = A["PLATE"], A["PLATE_DK"], A["PLATE_LT"], A["BRONZE"]
    sh = f.J["shoulder" + sd]
    el = f.J.get("elbow" + sd, sh + np.array([sgn(sd) * 0.6, 0, -4]))
    a = unit(el - sh)
    o = np.array([sgn(sd), 0, 0])
    Yw = np.array([0, 1.0, 0])
    sc.sphere(sh + o * 0.75 + Z * 0.35, 1.45, PD, k=0.3)                     # padding under the plates
    for j, (dz, dx, sl, r, col) in enumerate(((0.75, 1.0, 0.4, (2.05, 1.95, 0.72), P),
                                               (0.2, 1.3, 0.7, (1.95, 1.85, 0.6), PD),
                                               (-0.35, 1.55, 1.0, (1.8, 1.72, 0.55), P))):
        tilt = unit(o - Z * sl)
        nrm = unit(Z + o * sl)
        c = sh + o * dx + Z * dz
        with sc.scheme_detail(0.1):  # crisp scheme patterns (rank chevrons) on the plates
            sc.ellipsoid(c, r, col, axes=(tilt, Yw), shell=0.2, k=0.1, sharp=0.97,
                         clip=(-nrm, c - nrm * 0.05), clip2=(-o, sh + o * 0.55), clipk=0.05)
        if j == 0:
            top = c + nrm * (r[2] - 0.1)
            sc.box(top + o * 0.15, (1.1, 1.55, 0.18), 0.08, PL, axes=(tilt, Yw), k=0.2, sharp=0.97)   # olive ridge
            with sc.detail(0.07):
                sc.torus(c - nrm * 0.02, nrm, 1.95, 0.12, Rv=1.85, colour=PD, k=0.06)                     # rolled rim
    p0 = sh + a * 2.2 + o * 0.45
    cplate(sc, p0 - a * 0.45, p0 + a * 0.45, 1.35, 1.25, unit(o * 0.8 - a * 0.2 + Z * 0.2), -0.3, PD, th=0.17)
    out = unit(o + Z * 0.3)
    if emblem:
        key_sigil(sc, sh + o * 4 + Z * 0.35, out, up=(0, 0, 1), size=0.6, disc=PD)
    for i in range(marks):  # rank bars
        q = sc.surface(sh + o * 4 + Z * (0.75 - 0.4 * i) + (0, -0.2, 0), -o)
        if q is not None:
            with sc.detail(0.07):
                sc.box(q, (0.07, 0.8, 0.12), 0.03, A["ACC"], k=0.03, sharp=1.0)


def arm_plates(sc, f, sd, readout=False):
    P, PD, B = A["PLATE"], A["PLATE_DK"], A["BRONZE"]
    sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
    o = np.array([sgn(sd), 0, 0])
    a, b = unit(el - sh), unit(wr - el)
    sc.sphere(el - a * 0.05, 0.68, PD, k=0.12, sharp=0.95)
    if np.linalg.norm(a - b) > 0.05:
        sc.capsule(el - a * 0.1, el - a * 0.1 + unit(a - b) * 0.8, 0.45, 0.15, P, k=0.1, sharp=0.97)    # couter
    u_b, _ = perp_frame(b)
    hl = (np.linalg.norm(wr - el) - 0.85) / 2
    sc.box(el + b * (0.55 + hl), (0.9, hl, 0.85), 0.34, P, axes=(u_b, b), k=0.12, sharp=0.95)            # vambrace
    with sc.detail(0.07):
        sc.torus(wr - b * 0.3, b, 0.88, 0.16, colour=B, sharp=1.0, k=0.06)                                               # cuff
    if readout:
        top = unit(np.cross(b, (1, 0, 0)))
        if top[2] < 0:
            top = -top
        sc.box(el + b * 1.7 + top * 0.95, (0.45, 0.8, 0.2), 0.08, PD, axes=(np.cross(b, top), b), k=0.08)
        sc.box(el + b * 1.7 + top * 1.13, (0.24, 0.45, 0.04), 0.03, A["CORE"], axes=(np.cross(b, top), b), k=0.03,
               mat="glow")


def leg_plates(sc, f, sd):
    """Cuisses with a front plate and two hip lames, a fanned knee cop with an olive boss, a panelled greave."""
    P, PD, PL, B = A["PLATE"], A["PLATE_DK"], A["PLATE_LT"], A["BRONZE"]
    hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
    x = sgn(sd)
    cplate(sc, hip + (kn - hip) * 0.1, kn - (kn - hip) * 0.12, 1.9, 1.35, (x * 0.4, -1, 0), -0.4, P, th=0.2)
    cplate(sc, hip + (kn - hip) * 0.15, kn - (kn - hip) * 0.2, 1.85, 1.3, (x, 0.2, 0), -0.25, PD, th=0.18)
    th_d = unit(kn - hip)
    tf = unit(np.cross(th_d, (1, 0, 0)))
    if tf[1] > 0:
        tf = -tf
    tl = np.linalg.norm(kn - hip)
    lat = np.cross(th_d, tf)
    sc.box(hip + th_d * tl * 0.55 + tf * 1.55, (1.2, 0.25, tl * 0.3), 0.15, PL, axes=(lat, tf), k=0.08, sharp=0.97)
    with sc.detail(0.07):
        sc.box(hip + th_d * tl * 0.85 + tf * 1.62, (1.1, 0.12, 0.1), 0.04, B, axes=(lat, tf), k=0.02, sharp=1.0)
    for i in range(2):  # hip lames over the top of the thigh
        c = hip + th_d * (0.5 + 0.75 * i) + tf * 1.45 + Z * 0.2
        sc.box(c, (1.45 - 0.1 * i, 0.22, 0.36), 0.12, P if i == 0 else PD, axes=(lat, unit(tf + th_d * -0.3)),
               k=0.06, sharp=0.97)
    sh_d = unit(an - kn)
    fwd = unit(np.cross(sh_d, (1, 0, 0)))
    if fwd[1] > 0:
        fwd = -fwd
    kc = kn + fwd * 0.85 + Z * 0.1
    sc.ellipsoid(kc, (1.0, 0.5, 1.1), PL, axes=((1, 0, 0), fwd), k=0.1, sharp=0.97)                   # knee cop
    for e in (-1, 1):  # side wings
        sc.ellipsoid(kc + np.array([e * 0.95, 0, 0]) - fwd * 0.4, (0.15, 0.7, 0.8), P, axes=((1, 0, 0), fwd), k=0.08)
    sc.box(kc + th_d * -1.1 + fwd * 0.05, (0.85, 0.2, 0.3), 0.1, PD, axes=((1, 0, 0), fwd), k=0.06)    # lame above
    with sc.detail(0.07):
        sc.torus(kc + fwd * 0.45, fwd, 0.5, 0.11, colour=B, sharp=1.0, k=0.03)
    gl = np.linalg.norm(an - kn)
    gax = (np.cross(sh_d, fwd), fwd)
    gc = (kn + an) / 2 + sh_d * 0.1 + fwd * 0.1
    sc.box(gc, (1.25, 1.15, gl * 0.42), 0.32, P, axes=gax, k=0.15, sharp=0.97)                       # greave
    for t in (-0.25, 0.2):  # panel lines across the shin
        sc.box(gc + sh_d * gl * t + fwd * 1.15, (1.0, 0.06, 0.05), 0.02, A["GRIME"], axes=gax, k=0.02)
    sc.box(gc + fwd * 1.2 - sh_d * gl * 0.03, (0.22, 0.12, gl * 0.3), 0.06, PD, axes=gax, k=0.06)     # shin ridge
    for e in (-1, 1):  # bolts
        sc.sphere(gc + fwd * 1.1 + np.cross(sh_d, fwd) * e * 0.85 - sh_d * gl * 0.3, 0.13, PD, k=0.02, sharp=1.0)


def weather(sc, f, seed=0, n=45):
    """Paint-only wear: oil and soot runs, grime streaks, scuffs of bare steel."""
    rng = np.random.default_rng(seed + 31)
    c0 = f.J["pelvis"] + Z * 3
    for i in range(n):
        d = unit(rng.normal(size=3) * (1, 1, 0.5))
        st = c0 + d * 14 + Z * rng.uniform(-9, 9)
        q = sc.surface(st, -d, reach=14)
        if q is None or q[2] < 4.0:
            continue
        nrm = unit(-d * (1, 1, 0) + 1e-6)
        down = unit(Z * -1 - nrm * np.dot(-Z, nrm))
        lat = np.cross(nrm, down)
        col = (shade(A["PLATE"], 0.8), shade(A["PLATE"], 0.7), shade(A["PLATE"], 0.86), shade(A["PLATE"], 1.18))[i % 4]
        ln = rng.uniform(0.4, 1.0)
        sc.ellipsoid(q + down * ln * 0.6 - nrm * 0.03, (0.12 if i % 4 != 3 else 0.2, ln * (1 if i % 4 != 3 else 0.4), 0.06), col, axes=(lat, down),
                     k=0.02, sharp=0.6)


def power_pack(sc, f, stacks=True, emblem=True):
    """Big reactor pack: a deep housing, a top cowl and a lower cell bay, a round reactor drum with a cyan core behind
    a grille, cell lights, twin exhausts angled back over the shoulders."""
    P, PD, B = A["PLATE"], A["PLATE_DK"], A["BRONZE"]
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    ax = (X, Y)
    sc.box(f.t(0, 3.2, 21.5), (2.5, 1.45, 2.85), 0.6, PD, axes=ax, k=0.25)              # housing
    sc.box(f.t(0, 3.85, 23.35), (1.95, 0.85, 0.7), 0.3, P, axes=ax, k=0.15)              # top cowl
    sc.box(f.t(0, 3.9, 19.6), (1.95, 0.9, 0.95), 0.35, P, axes=ax, k=0.15)               # cell bay
    rc = f.t(0, 4.45, 21.5)
    sc.cylinder(rc, Y, 1.2, 0.5, 0.2, P, k=0.12)                                         # reactor drum
    with sc.detail(0.07):
        sc.torus(rc + Y * 0.5, Y, 1.0, 0.14, colour=B, sharp=1.0, k=0.04)
    sc.cylinder(rc + Y * 0.52, Y, 0.78, 0.06, 0.04, A["CORE"], k=0.03, mat="glow")
    sc.sphere(rc + Y * 0.5, 0.3, A["CELL"], k=0.03, mat="glow")
    for t in (0.0, np.pi / 2):  # grille bars over the core
        v = X * np.cos(t) + Z * np.sin(t)
        sc.box(rc + Y * 0.62, (0.85, 0.07, 0.07), 0.03, PD, axes=(v, Y), k=0.02)
    for x in (-1, 1):  # cell lights down the bay
        sc.box(f.t(x * 1.3, 4.82, 19.6), (0.12, 0.06, 0.7), 0.04, A["CELL"], axes=ax, k=0.03, mat="glow")
    if stacks:
        up = unit(rot(f, (0, 0.35, 1)))
        for x in (-1, 1):
            b = f.t(x * 1.55, 3.6, 24.2)
            sc.cylinder(b, up, 0.62, 0.95, 0.15, P, k=0.1)                                # exhaust
            sc.cylinder(b + up * 0.95, up, 0.44, 0.08, 0.04, "#141414", k=0.04)
            with sc.detail(0.07):
                sc.torus(b + up * 0.3, up, 0.64, 0.1, colour=B, sharp=1.0, k=0.03)
    if emblem:
        key_sigil(sc, f.t(0, 6, 23.35), Y, size=0.48)
    return rc


def sleeves(sc, f):
    for sd in (R, L):
        if "elbow" + sd in f.J:
            f.sleeve(sd, A["UNDER"], thick=0.14, to=0.85, folds=False)


# ---------------------------------------------------------------- helms (H maps helm-space x, y, z to world)
def head_frame(f):
    hc = f.J["head"]
    return f.hp, hc


def obj_frame(c, fwd, up):
    """Frame for a helm that is not on a head (carried, dropped)."""
    fwd = unit(fwd)
    up = unit(np.asarray(up, float) - fwd * np.dot(up, fwd))
    x = np.cross(up, -fwd) * -1
    c = np.asarray(c, float)
    return (lambda a, b, d: c + x * a - fwd * b + up * d), c


def helm(sc, H, hc, kind="std", crest=None, glow=True):
    """Domed helm after power_knight: armoured cranium and neck guard, a black wraparound visor band with a red eye
    slit under a brow ridge, an angular jaw guard with a centre ridge and filter cans, ear sensor pods, an antenna.
    kind: std, sgt (olive jaw, orange crown stripe), scout (second antenna + monocular), sniper (rangefinder),
    med (white cross), psy (cables + crown node), mask (chaplain's olive jaw with orange tear lines).
    crest: plume colour. glow: False for a dead (dark) slit."""
    P, PD, PL, B = A["PLATE"], A["PLATE_DK"], A["PLATE_LT"], A["BRONZE"]
    hf = unit(H(0, -1, 0) - hc)
    hx = unit(H(1, 0, 0) - hc)
    hn = unit(H(0, 0, 1) - hc)
    ax = (hx, hf)
    jaw = PL if kind in ("sgt", "mask") else P
    with sc.dense(1.5):
        sc.ellipsoid(H(0, 0.25, 0.4), (1.85, 2.1, 1.9), P, axes=ax, k=0.2, sharp=0.95, clip=(-hn, H(0, 0, -0.75)),
                     clipk=0.12)                                                                    # cranium
        sc.ellipsoid(H(0, 0.9, -0.9), (1.8, 1.25, 1.0), PD, axes=ax, k=0.3, sharp=0.95)            # neck guard
        with sc.detail(0.06):
            sc.ellipsoid(H(0, 0.05, 0.15), (2.0, 2.25, 0.38), A["BAND"], axes=ax, k=0.04, sharp=1.0,
                         clip=(-hf, H(0, -0.5, 0)), clipk=0.05)                                     # visor band
        if kind != "skull":
            sc.box(H(0, -1.45, -0.95), (1.1, 0.75, 0.62), 0.3, jaw, axes=(hx, unit(hf - hn * 0.25)), k=0.2,
                   sharp=0.97)                                                                      # jaw guard
            sc.capsule(H(0, -2.05, -0.55), H(0, -1.85, -1.4), 0.14, 0.12, PD, k=0.08)              # its centre ridge
        for x in (-1, 1):
            sc.cylinder(H(x * 0.95, -1.5, -1.15), unit(hf * 0.7 + hx * x * 0.7 - hn * 0.2), 0.38, 0.3, 0.12, PD,
                        k=0.08)                                                                     # filter cans
            sc.box(H(x * 1.75, 0.1, -0.25), (0.35, 0.85, 0.85), 0.25, PD, axes=ax, k=0.12)         # sensor pods
        sc.capsule(H(-1.5, -1.25, 0.72), H(1.5, -1.25, 0.72), 0.2, None, P, k=0.15)                 # brow ridge
        sc.box(H(0, 0.1, 1.85), (0.22, 1.7, 0.2), 0.1, A["ACC"] if kind == "sgt" else PD, axes=ax, k=0.15)  # crown
        sc.capsule(H(-1.95, 0.4, 0.2), H(-2.2, 1.6, 2.8), 0.1, 0.06, PD, k=0.03)                   # antenna
        if kind == "skull":  # techno-necromancer: a sculpted bone skull faceplate, sockets glowing green
            BONE, BONE_LT, HOLE, NEC = "#cfc6ad", "#e4dcc6", "#0e0f10", "#7dff8a"
            bk = dict(k=0.12, sharp=0.97)
            sc.ellipsoid(H(0, -1.45, 0.35), (1.4, 0.8, 1.25), BONE, axes=ax, **bk)                 # brow and temples
            for x in (-1, 1):
                sc.capsule(H(x * 1.15, -1.95, 0.72), H(x * 0.12, -2.15, 0.6), 0.26, 0.22, BONE, **bk)  # brow ridge
                sc.ellipsoid(H(x * 0.92, -1.85, -0.3), (0.5, 0.45, 0.36), BONE, axes=ax, **bk)     # cheekbones
                sc.capsule(H(x * 0.85, -1.55, -1.35), H(x * 1.1, -1.05, -0.45), 0.24, 0.2, BONE, **bk)  # jaw hinge
            sc.ellipsoid(H(0, -1.9, -0.72), (0.78, 0.5, 0.38), BONE, axes=ax, **bk)                # upper jaw
            sc.box(H(0, -1.7, -1.42), (0.78, 0.5, 0.3), 0.22, BONE, axes=ax, **bk)                 # mandible
            for x in (-1, 1):                                                                      # eye sockets
                sc.sphere(H(x * 0.52, -2.35, 0.2), 0.42, None, op="s", k=0.06)
            for p_ in ((0.13, -0.32, 0.16), (-0.13, -0.32, 0.16), (0, -0.16, 0.14)):              # nasal hole
                sc.sphere(H(p_[0], -2.3, p_[1]), p_[2], None, op="s", k=0.04)
            sc.box(H(0, -2.3, -1.06), (0.62, 0.2, 0.06), 0.04, None, axes=ax, op="s", k=0.03)     # mouth line
            with sc.detail(0.05):
                for x in (-1, 1):  # socket floors dark, a green coal burning in each
                    for dx, dz in ((0.3, 0.05), (-0.3, 0.05), (0, 0.32), (0.22, -0.24), (-0.22, -0.24)):
                        q = sc.surface(H(x * 0.52 + dx, -4.5, 0.2 + dz), -hf, reach=5)
                        if q is not None:
                            sc.point(q, HOLE)
                    sc.sphere(H(x * 0.52, -2.02, 0.18), 0.25, NEC, k=0.02, sharp=1.0, mat="glow")
                for dx, dz in ((0.12, -0.3), (-0.12, -0.3), (0, -0.18)):
                    q = sc.surface(H(dx, -4.5, dz), -hf, reach=5)
                    if q is not None:
                        sc.point(q, HOLE)
                for i, x in enumerate(np.linspace(-0.56, 0.56, 8)):  # teeth either side of the mouth line
                    for z_, h_ in ((-0.9, 0.15), (-1.22, 0.13)):
                        q = sc.surface(H(x, -4.5, z_), -hf, reach=5)
                        if q is not None:
                            sc.box(q - hf * 0.02, (0.065, 0.06, h_), 0.03, BONE_LT, axes=ax, k=0.02, sharp=1.0)
                    q = sc.surface(H(x + 0.08, -4.5, -1.06), -hf, reach=5)
                    if q is not None and i < 7:
                        sc.point(q, HOLE)
            glow = False
        if glow:  # the red eye slit across the band
            pts = []
            for x in np.linspace(-0.85, 0.85, 7):
                q = sc.surface(H(x, -4.5, 0.15), -hf, reach=5)
                if q is not None:
                    pts.append(q)
            if len(pts) > 1:
                with sc.detail(0.05):
                    sc.chain(pts, [0.11] * len(pts), glow if isinstance(glow, str) else A["VISOR"], k=0.03,
                             mat="glow")
        if crest:
            sc.chain([H(0, 0.4, 2.2), H(0, 1.8, 2.5), H(0, 3.2, 1.5), H(0.2, 4.0, -0.4), H(0.4, 4.3, -2.2)],
                     [0.4, 0.5, 0.45, 0.32, 0.12], crest, k=0.25, noise=(0.04, 10, 1))
        if kind == "scout":
            sc.capsule(H(-1.95, 0.6, 0.0), H(-2.1, 2.0, 2.4), 0.09, 0.06, PD, k=0.03)
            sc.box(H(0.95, -2.1, 0.75), (0.32, 0.55, 0.32), 0.1, PD, axes=ax, k=0.06)
            sc.sphere(H(0.95, -2.65, 0.75), 0.22, A["VISOR"], k=0.03, mat="glow")
        if kind == "sniper":
            sc.box(H(-1.95, -0.6, 0.35), (0.3, 0.8, 0.35), 0.1, PD, k=0.06, axes=ax)
            sc.capsule(H(-1.95, -0.9, 0.35), H(-0.75, -2.35, 0.3), 0.12, None, PD, k=0.03)
            sc.cylinder(H(-0.75, -2.4, 0.3), hf, 0.38, 0.14, 0.05, B, k=0.03)
            sc.sphere(H(-0.75, -2.55, 0.3), 0.25, A["VISOR"], k=0.02, mat="glow")
        if kind == "med":
            q = sc.surface(H(1.0, -0.4, 1.9) + hn * 3, -hn, reach=4)
            if q is not None:
                cross_patch(sc, q, unit(q - hc), up=hf, size=0.5)
        if kind == "mask":
            for x in (-1, 1):
                q = sc.surface(H(x * 0.5, -4, -0.7), -hf, reach=5)
                if q is not None:
                    with sc.detail(0.05):
                        sc.capsule(q, q - hn * 0.6, 0.07, None, A["ACC"], k=0.02, sharp=1.0)
        if kind == "psy":  # psy-hood: cables from the crown into the pack
            for i, x in enumerate((-0.9, -0.3, 0.3, 0.9)):
                a = H(x, 1.4, 1.6)
                sc.chain([a, H(x * 1.4, 2.8, 1.2), H(x * 1.6, 3.6, -0.6), H(x * 1.5, 3.4, -2.4)],
                         [0.17, 0.16, 0.15, 0.15], A["GUN"], k=0.06)
            sc.cylinder(H(0, 0.3, 2.0), hn, 1.1, 0.3, 0.15, B, k=0.1)
            sc.sphere(H(0, 0.3, 2.35), 0.4, WISPS[2], k=0.05, mat="glow")


def helm_on(sc, f, kind="std", crest=None):
    H, hc = head_frame(f)
    helm(sc, H, hc, kind, crest)


def bare_head(sc, f, seed=0, hair=None, style="short", beard=None, scar=True):
    f.skin = f._face
    sc.material("skin", f._face)
    hair = hair or HAIRS[seed % len(HAIRS)]
    f.head()
    f.brows(hair, 1.0)
    if style:
        f.hair(style, hair)
    if beard:
        f.beard(beard, hair)
    if scar:
        hx = unit(f.hp(1, 0, 0) - f.J["head"])
        with sc.detail(0.05):
            for t in np.linspace(0, 1, 7):
                q = sc.surface(f.hp(-0.75 - 0.2 * t, -4, 0.6 - 1.2 * t), unit(f.hp(0, 1, 0) - f.hp(0, 0, 0)), reach=5)
                if q is not None:
                    sc.point(q, shade(f._face, 0.7), mat="matte")
    f.skin = A["PLATE_DK"]
    return hx


def finish(sc, f, helm_kind="std", crest=None, pack=True, tabard=True, emblem=True, marks=0, pauldrons=(R, L),
           stacks=True, readout=L, cape_=None, plate_colour=None):
    """Armour every posed limb, belt and tabard, pauldrons, reactor pack, helm. helm_kind None: no helm (call
    bare_head yourself or leave the head off)."""
    sleeves(sc, f)
    if cape_:
        cape(sc, f, cape_, z0=5.0, r0=5.2, collar=False)
    cuirass(sc, f, emblem=emblem, colour=plate_colour)
    hips(sc, f, tabard=tabard)
    for sd in (R, L):
        leg_plates(sc, f, sd)
        if "elbow" + sd in f.J:
            arm_plates(sc, f, sd, readout=(sd == readout))
    for sd in pauldrons:
        pauldron(sc, f, sd, emblem=(sd == L and emblem), marks=marks if sd == R else 0)
    if pack:
        power_pack(sc, f, stacks=stacks)
    with sc.detail(0.1):
        weather(sc, f, getattr(f, "_seed", 0))
    if helm_kind:
        helm_on(sc, f, helm_kind, crest)


# ---------------------------------------------------------------- weapons (P0 = bore point above the grip)
def _grip(d, u):
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    return -unit(u - d * 0.25) * 0.85


def scaled(sc, P0, d, u, s=WS):
    return sc.scaled(s, pivot=P0 + _grip(d, u))


def scaled_pt(P0, off, d, u, ws=WS):
    go = _grip(d, u)
    return P0 + go + (np.asarray(off, float) - go) * ws


def p0_for(point, off, d, u, ws=WS):
    go = _grip(d, u)
    return np.asarray(point, float) - ws * (np.asarray(off, float) - go) - go


def shoulder(f, d, ws=WS, butt=(-3.3, -0.3)):
    """P0 seating the scaled butt in the right shoulder pocket, inside the pauldron."""
    d = unit(d)
    u = unit(Z - d * d[2])
    B = f.J["shoulderR"] + rot(f, (1.0, -1.1, -0.6))
    go = _grip(d, u)
    G = B - ws * (d * butt[0] + u * butt[1] - go)
    return G - go, d, u


def carbine(sc, P0, d, u, ws=WS, gl=False, length=5.6, scope=False):
    with scaled(sc, P0, d, u, ws):
        _carbine(sc, P0, d, u, gl, length, scope)
    return scaled_pt(P0, d * (length + 0.6), d, u, ws)


def _carbine(sc, P0, d, u, gl, length, scope):
    """Power-armour carbine: slab receiver, a gunmetal shroud with three vent slots, a olive muzzle brake, angled box
    magazine, short stock with a olive butt plate, top sight with an orange lens."""
    d, u, v = frame(d, u)
    ax = (v, d)
    G, GL, P, PD, B = A["GUN"], A["GUN_LT"], A["PLATE"], A["PLATE_DK"], A["BRONZE"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.98, 0.26, 0.24, G, k=0.05)                                      # grip
    sc.box(P0 - d * 0.2 + u * 0.05, (0.42, 1.8, 0.62), 0.14, G, axes=ax, k=0.05, sharp=1.0)            # receiver
    sc.box(P0 - d * 2.45 - u * 0.12, (0.36, 0.95, 0.55), 0.18, PD, axes=ax, k=0.08)                    # stock
    sc.box(P0 - d * 3.35 - u * 0.12, (0.4, 0.1, 0.62), 0.05, B, axes=ax, k=0.03)                       # butt plate
    sc.box(P0 + d * 1.0 - u * 1.0, (0.3, 0.42, 0.85), 0.08, GL, axes=(v, unit(d * 0.25 - u)), k=0.04)  # magazine
    sc.torus(P0 + d * 0.35 - u * 0.62, v, 0.3, 0.07, colour=G, k=0.02)
    sc.box(P0 + d * 2.75, (0.48, 1.25, 0.55), 0.14, P, axes=ax, k=0.06, sharp=1.0)                      # shroud
    for t in (2.1, 2.75, 3.4):
        for s_ in (-1, 1):
            sc.box(P0 + d * t + v * s_ * 0.5 + u * 0.1, (0.1, 0.16, 0.3), 0.04, None, axes=ax, op="s", k=0.02)
    sc.capsule(P0 + d * 3.9, P0 + d * length, 0.2, None, G, k=0.03, sharp=1.0)                         # barrel
    m = P0 + d * (length + 0.1)
    sc.box(m, (0.36, 0.45, 0.36), 0.1, B, axes=ax, k=0.04, sharp=1.0)                                  # brake
    for s_ in (-1, 1):
        sc.box(m + v * s_ * 0.36, (0.06, 0.1, 0.22), 0.02, None, axes=ax, op="s", k=0.02)
    sc.box(P0 + u * 0.78 + d * 0.3, (0.22, 0.65, 0.25), 0.08, G, axes=ax, k=0.04, sharp=1.0)          # sight
    sc.sphere(P0 + u * 0.78 + d * 0.98, 0.17, A["VISOR"], k=0.02, mat="glow")
    if scope:
        sc.capsule(P0 + u * 1.05 - d * 0.6, P0 + u * 1.05 + d * 2.0, 0.28, 0.28, G, k=0.04)
        sc.cylinder(P0 + u * 1.05 + d * 2.05, d, 0.36, 0.12, 0.04, B, k=0.03)
        sc.sphere(P0 + u * 1.05 + d * 2.15, 0.24, A["VISOR"], k=0.02, mat="glow")
    if gl:
        sc.capsule(P0 + d * 2.2 - u * 0.75, P0 + d * 4.6 - u * 0.75, 0.38, 0.38, PD, k=0.05)
        sc.cylinder(P0 + d * 4.65 - u * 0.75, d, 0.3, 0.1, 0.04, None, op="s", k=0.02)
        sc.torus(P0 + d * 4.5 - u * 0.75, d, 0.38, 0.08, colour=B, sharp=1.0, k=0.02)


def long_rifle(sc, P0, d, u, ws=WS):
    """Long-barrelled marksman's carbine: the carbine receiver with a long fluted barrel, big scope, bipod."""
    with scaled(sc, P0, d, u, ws):
        _carbine(sc, P0, d, u, False, 8.2, True)
        d_, u_, v_ = frame(d, u)
        for s_ in (-1, 1):
            sc.capsule(P0 + d_ * 4.6 - u_ * 0.2, P0 + d_ * 3.0 - u_ * 0.5 + v_ * s_ * 0.3, 0.09, None, A["GUN_LT"],
                       k=0.02)
    return scaled_pt(P0, d * 8.8, d, u, ws)


def cannon(sc, P0, d, u, ws=WS):
    """Rotary cannon: four barrels bound in olive rings, a deep receiver, carry handle, big ammo drum."""
    with scaled(sc, P0, d, u, ws):
        d, u, v = frame(d, u)
        ax = (v, d)
        G, GL, P, PD, B = A["GUN"], A["GUN_LT"], A["PLATE"], A["PLATE_DK"], A["BRONZE"]
        g = unit(u - d * 0.25)
        sc.capsule(P0 - u * 0.3, P0 - g * 0.98, 0.27, 0.25, G, k=0.05)
        sc.box(P0 + d * 0.6, (0.75, 1.9, 0.85), 0.25, P, axes=ax, k=0.06, sharp=1.0)
        sc.box(P0 - d * 1.6 + u * 0.1, (0.6, 0.6, 0.6), 0.2, PD, axes=ax, k=0.06)
        sc.cylinder(P0 + d * 1.0 - u * 1.4 + v * 0.2, v, 1.05, 0.6, 0.15, PD, k=0.06)                    # drum
        sc.torus(P0 + d * 1.0 - u * 1.4 + v * 0.82, v, 0.85, 0.09, colour=B, sharp=1.0, k=0.03)
        for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):
            o = u * np.cos(a + 0.4) + v * np.sin(a + 0.4)
            sc.capsule(P0 + d * 2.4 + o * 0.4, P0 + d * 9.6 + o * 0.38, 0.22, 0.2, G, k=0.03, sharp=1.0)
        for t in (2.6, 5.6, 9.2):
            sc.torus(P0 + d * t, d, 0.66, 0.12, colour=B, sharp=1.0, k=0.03)
        sc.cylinder(P0 + d * 2.5, d, 0.7, 0.25, 0.08, G, k=0.04)
        sc.chain([P0 + d * -0.4 + u * 0.85, P0 + d * 0.8 + u * 1.6, P0 + d * 2.0 + u * 0.85], [0.14, 0.15, 0.14], G,
                 k=0.04)
        sc.capsule(P0 + d * 3.6 - u * 0.4, P0 + d * 3.6 - u * 1.25, 0.24, 0.22, G, k=0.04)               # fore grip
    return scaled_pt(P0, d * 9.9, d, u, ws)


def shotgun(sc, P0, d, u, ws=WS):
    """Breaching shotgun: heavy receiver, round drum ahead of the grip, fat bore with a olive choke, pump."""
    with scaled(sc, P0, d, u, ws):
        d, u, v = frame(d, u)
        ax = (v, d)
        G, GL, P, PD, B = A["GUN"], A["GUN_LT"], A["PLATE"], A["PLATE_DK"], A["BRONZE"]
        g = unit(u - d * 0.25)
        sc.capsule(P0 - u * 0.3, P0 - g * 0.98, 0.26, 0.24, G, k=0.05)
        sc.box(P0 - d * 0.1, (0.46, 1.5, 0.66), 0.15, G, axes=ax, k=0.05, sharp=1.0)
        sc.box(P0 - d * 2.2 - u * 0.2, (0.36, 0.9, 0.55), 0.2, PD, axes=(v, unit(d + u * 0.2)), k=0.08)
        sc.cylinder(P0 + d * 1.15 - u * 1.0, v, 0.95, 0.42, 0.15, P, k=0.05)                            # drum
        sc.cylinder(P0 + d * 1.15 - u * 1.0 + v * 0.44, v, 0.4, 0.05, 0.03, B, k=0.02)
        sc.capsule(P0 + d * 1.4 + u * 0.05, P0 + d * 5.0 + u * 0.05, 0.34, 0.32, G, k=0.03, sharp=1.0)
        sc.box(P0 + d * 3.0 - u * 0.4, (0.42, 0.9, 0.36), 0.12, P, axes=ax, k=0.05)                     # pump
        sc.cylinder(P0 + d * 5.1, d, 0.44, 0.3, 0.08, B, k=0.04)
        sc.cylinder(P0 + d * 5.35, d, 0.24, 0.2, 0.02, None, op="s", k=0.02)
        sc.box(P0 + u * 0.75 + d * 0.2, (0.18, 0.4, 0.2), 0.06, G, axes=ax, k=0.03)
    return scaled_pt(P0, d * 5.4, d, u, ws)


def pistol(sc, g, gax, d, ws=1.9):
    """Heavy slab pistol, its grip along gax through the fist at g; olive muzzle, orange cell."""
    with sc.scaled(ws, pivot=g):
        d, gax = unit(d), unit(gax)
        u = unit(gax - d * np.dot(gax, d))
        v = np.cross(d, u)
        P0 = g + u * 0.75
        sc.capsule(g - u * 0.55, P0, 0.24, 0.22, A["GUN"], k=0.05)
        sc.box(P0 + d * 0.75 + u * 0.1, (0.3, 1.25, 0.38), 0.1, A["PLATE"], axes=(v, d), k=0.05, sharp=1.0)
        sc.box(P0 + d * 0.55 - u * 0.25, (0.26, 0.85, 0.15), 0.05, A["GUN"], axes=(v, d), k=0.04)
        sc.box(P0 + d * 2.1 + u * 0.1, (0.28, 0.18, 0.28), 0.06, A["BRONZE"], axes=(v, d), k=0.04)
        sc.cylinder(P0 + d * 2.3 + u * 0.1, d, 0.12, 0.1, 0.02, None, op="s", k=0.02)
        sc.box(P0 + d * 0.2 + v * 0.32, (0.04, 0.3, 0.12), 0.02, A["CORE"], axes=(v, d), k=0.02, mat="glow")
        sc.torus(P0 + d * 0.05 - u * 0.4, v, 0.22, 0.06, colour=A["GUN"], k=0.02)
    return g + (P0 + d * 2.35 + u * 0.1 - g) * ws


def power_sword(sc, g, h, b, *a, **kw):
    with sc.scaled(MS, pivot=g):
        return _power_sword(sc, g, h, b, *a, **kw)


def _power_sword(sc, g, h, b, L=8.0, w=0.62):
    """Broad power sword through the fist at g along h, edge toward b: key-bow ring pommel, olive key-bit guard,
    a steel blade with cyan field lines along both edges."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    s = np.cross(h, b)
    sc.capsule(g - h * 0.85, g + h * 0.6, 0.22, 0.21, A["LEATHER"], k=0.04, noise=(0.02, 10, 2))
    sc.torus(g - h * 1.3, s, 0.4, 0.13, colour=A["BRONZE"], sharp=1.0, k=0.04)                                     # ring pommel
    gc = g + h * 0.75
    sc.box(gc, (1.15, 0.22, 0.24), 0.08, A["BRONZE"], axes=(b, h), k=0.05)
    for e in (-1, 1):
        sc.box(gc + b * e * 1.05 + h * 0.3, (0.18, 0.35, 0.22), 0.06, A["BRONZE"], axes=(b, h), k=0.04)  # bit teeth
    sc.box(gc + h * 0.45, (0.4, 0.3, 0.3), 0.08, A["GUN"], axes=(b, h), k=0.04)                         # emitter
    blade0 = gc + h * 0.7
    sc.box(blade0 + h * (L / 2), (w, L / 2, 0.11), 0.05, A["BLADE"], axes=(b, h), k=0.05, sharp=1.0,
           clip=(unit(h + b * 0.9), blade0 + h * (L - 0.15) - b * w * 0.2), clip2=(unit(h - b * 0.9), blade0 + h * (L - 0.15) + b * w * 0.2))
    for e in (-1, 1):
        sc.capsule(blade0 + b * e * (w - 0.08) + h * 0.2, blade0 + b * e * (w - 0.12) + h * (L - 0.9), 0.1, 0.08,
                   A["CORE"], k=0.03, mat="glow")
    sc.capsule(blade0 + h * 0.3, blade0 + h * (L - 1.5), 0.06, None, A["CELL"], k=0.02, mat="glow")      # fuller
    return gc

def energy_blade(sc, g, h, b, *a, **kw):
    with sc.scaled(MS, pivot=g):
        return _energy_blade(sc, g, h, b, *a, **kw)


def _energy_blade(sc, g, h, b, L=10.0, w=0.8, grip=1.5):
    """Hard-light greatsword after power_knight's: a long two-hand grip from g along h, a heavy emitter block with an
    olive collar and an orange stripe, and a flat, slightly tapering edge of cyan light with a white-hot core."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    s = np.cross(h, b)
    sc.capsule(g - h * 0.95, g + h * grip, 0.28, None, A["PLATE_DK"], k=0.04)                     # grip
    for t in np.arange(-0.6, grip, 0.45):
        sc.torus(g + h * t, h, 0.29, 0.06, colour=A["GUN"], k=0.02)                                 # grip rings
    sc.sphere(g - h * 1.15, 0.42, A["PLATE"], k=0.05)                                               # pommel
    ec = g + h * (grip + 0.55)
    sc.box(ec, (0.62, 0.55, 0.4), 0.14, A["PLATE"], axes=(b, h), k=0.05)                            # emitter
    sc.torus(ec - h * 0.45, h, 0.42, 0.12, Rv=0.32, colour=A["BRONZE"], k=0.03, sharp=1.0)
    with sc.detail(0.06):
        for e in (-1, 1):
            sc.box(ec + s * e * 0.41, (0.45, 0.3, 0.03), 0.02, A["ACC"], axes=(b, h), k=0.02, sharp=1.0)
    b0 = ec + h * 0.45
    sc.box(b0 + h * (L / 2), (w, L / 2, 0.2), 0.12, A["CORE"], axes=(b, h), k=0.06, sharp=1.0, mat="glow",
           clip=(unit(h + b * 0.8), b0 + h * (L - 0.2) - b * w * 0.3),
           clip2=(unit(h - b * 0.25), b0 + h * (L - 0.2) + b * w * 0.4))                           # the blade of light
    sc.capsule(b0 + h * 0.1, b0 + h * (L - 1.4), 0.18, 0.1, A["CELL"], k=0.05, mat="glow")         # white-hot core
    return ec


def power_axe(sc, g, h, b, *a, **kw):
    with sc.scaled(MS, pivot=g):
        return _power_axe(sc, g, h, b, *a, **kw)


def _power_axe(sc, g, h, b, L=10.0, below=1.4):
    """Two-handed power axe: long olive-banded haft, a broad bearded head with an orange field edge, back spike."""
    h, b = unit(h), unit(b)
    b = unit(b - h * np.dot(b, h))
    s = np.cross(h, b)
    sc.capsule(g - h * below, g + h * L, 0.28, 0.26, A["GUN"], k=0.04)
    for t in (-below + 0.2, L * 0.45, L - 2.8):
        sc.torus(g + h * t, h, 0.3, 0.09, colour=A["BRONZE"], sharp=1.0, k=0.02)
    c = g + h * (L - 1.4)
    sc.box(c + b * 0.5, (0.65, 1.0, 0.24), 0.1, A["PLATE"], axes=(b, h), k=0.06)
    arc = [c + b * (1.1 + 1.35 * np.cos(a)) + h * (2.4 * np.sin(a)) for a in np.linspace(-1.3, 1.3, 9)]
    for i in range(len(arc) - 1):
        p, q = arc[i], arc[i + 1]
        tg = unit(q - p)
        inn = unit(np.cross(s, tg))
        if np.dot(inn, b) > 0:
            inn = -inn
        w = 0.7 * np.cos(np.linspace(-1.3, 1.3, 9)[i] * 0.8) + 0.15
        sc.box((p + q) / 2 + inn * w * 0.6, (w, np.linalg.norm(q - p) / 2 + 0.08, 0.13), 0.05, A["BLADE"],
               axes=(inn, tg), k=0.05, sharp=1.0, mat="metal")
    sc.chain(arc, [0.1] * len(arc), A["CORE"], k=0.03, mat="glow")
    sc.capsule(c - b * 0.2, c - b * 1.6 + h * 0.4, 0.3, 0.06, A["BRONZE"], k=0.04)
    key_sigil(sc, c + b * 0.5 + s * 0.3, s, up=h, size=0.45, probe=True)


def launcher(sc, P0, d, u, ws=1.45):
    """Shoulder rocket pod: a 2x2 block of tubes in a gunmetal box, olive-rimmed mouths, sight and front grip."""
    with scaled(sc, P0, d, u, ws):
        d, u, v = frame(d, u)
        ax = (v, d)
        c = P0 + u * 1.25 + d * 0.8
        sc.box(c, (1.2, 3.9, 1.1), 0.3, A["PLATE"], axes=ax, k=0.08, sharp=1.0)
        for a in (-1, 1):
            for b_ in (-1, 1):
                m = c + d * 3.9 + v * a * 0.55 + u * b_ * 0.5
                sc.cylinder(m, d, 0.42, 0.12, 0.05, A["BRONZE"], k=0.03)
                sc.cylinder(m + d * 0.1, d, 0.3, 0.2, 0.03, None, op="s", k=0.02)
                sc.sphere(m - d * 0.2, 0.25, "#3a1a10", k=0.02)
        sc.box(c - d * 3.9, (1.0, 0.15, 0.9), 0.1, A["PLATE_DK"], axes=ax, k=0.05)
        g = unit(u - d * 0.25)
        sc.capsule(P0 + u * 0.3, P0 - g * 0.98, 0.26, 0.24, A["GUN"], k=0.05)
        sc.capsule(P0 + d * 2.4 + u * 0.3, P0 + d * 2.4 - u * 0.85, 0.24, 0.22, A["GUN"], k=0.05)
        sc.box(c + v * 1.35 + d * 1.5, (0.2, 0.7, 0.35), 0.08, A["GUN"], axes=ax, k=0.04)
        sc.sphere(c + v * 1.35 + d * 2.25, 0.2, A["VISOR"], k=0.02, mat="glow")
        key_sigil(sc, c + v * 1.3, v, up=u, size=0.55, probe=True)


def muzzle(sc, tip, d, seed=0):
    mr.muzzle_flash(sc, tip, d, seed)


def place_pistol(f, sd, at, aim):
    """Hand at `at` with a pistol grip pointing along aim; returns (grip, grip axis)."""
    sidev = rot(f, (sgn(sd), 0, 0))
    place_hand(f, sd, at, aim, -sidev * sgn(sd) * -1 if sd == L else sidev, "grip",
               pole=(sgn(sd), 0, -1))
    gax = f.J["gripaxis" + sd]
    return f.J["grip" + sd], (gax if gax[2] >= 0 else -gax)


# ---------------------------------------------------------------- line troops
def pa_rifleman(sc):
    """Braced and turned into the shot, carbine shouldered inside the pauldron, firing."""
    with suit(sc, 1, BRACED, drop=0.9, lean=0.02, twist=-0.7, head_tilt=0.1) as f:
        P0, d, u = shoulder(f, mr.aim_dir(f.twist, 0.03))
        hold(f, P0, d, u, fore=2.8, scale=WS, poleR=(-1, 0.6, -0.4), poleL=(0.6, -0.2, -1))
        tip = carbine(sc, P0, d, u)
        muzzle(sc, tip, d, 1)
        finish(sc, f)
    return f


def pa_kneeling(sc):
    """Down on one knee behind the shield of his own bulk, carbine shouldered, under-barrel launcher."""
    with suit(sc, 2, KNEEL, drop=KNEEL_DROP, lean=0.2, twist=0.4, head_tilt=0.15) as f:
        P0, d, u = shoulder(f, mr.aim_dir(f.twist, 0.0))
        hold(f, P0, d, u, fore=2.6, scale=WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
        carbine(sc, P0, d, u, gl=True)
        finish(sc, f)
    return f


def pa_officer(sc):
    """Knight-captain, bare-headed and grey, striding on with the power sword levelled to point the line forward;
    his crested helm hangs from the left hand. A black cape falls from beneath the pauldrons."""
    with suit(sc, 3, STRIDE, drop=0.8, lean=0.08, twist=-0.3, head_turn=-0.1, head_tilt=-0.08) as f:
        h = unit(rot(f, (-0.1, -1, 0.5)))
        mr.grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.4, -4.8, 1.2)), h, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.6))
        power_sword(sc, f.J["gripR"], h, rot(f, (0, 0, 1)), L=8.4)
        place_hand(f, L, f.J["hipL"] + rot(f, (2.2, -0.6, 0.6)), (0, 0, -1), rot(f, (-1, 0, 0)), "grip",
                   pole=(1, 0.4, -0.3))
        finish(sc, f, helm_kind=None, cape_=A["CLOTH"], marks=3)
        bare_head(sc, f, 3, hair=HAIRS[2], style="short", beard="short")
        g = f.J["gripL"]
        H, hc = obj_frame(g + np.array([0.3, 0, -2.4]), rot(f, (0.6, -1, -0.1)), (0, 0, 1))
        helm(sc, H, hc, glow=False)
        sc.capsule(g, hc + np.array([0, 0, 1.6]), 0.3, None, A["PLATE_DK"], k=0.1)
    return f


def pa_sergeant(sc):
    """Sergeant halted mid-stride, carbine at the trail in the left hand, right fist raised to call the advance;
    a olive faceplate and a horsehair crest mark the rank."""
    with suit(sc, 4, POISED, drop=0.6, lean=0.04, twist=0.3, head_turn=-0.45, head_tilt=-0.08) as f:
        place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.8, -0.4, 5.4)), (0, -0.1, 1), (0, -1, 0), "fist",
                   pole=(-1, 0.2, -0.3))
        d = unit(rot(f, (0.1, -1, -0.45)))
        u = unit(np.cross(d, rot(f, (1, 0, 0))))
        if u[2] < 0:
            u = -u
        g = f.J["shoulderL"] + rot(f, (1.0, -0.6, -4.6))
        mr.grip_on(f, L, g, d, -u, pole=(1, 0.4, -0.5))
        P0 = p0_for(f.J["gripL"], d * 2.6 - u * 0.35, d, u)
        carbine(sc, P0, d, u)
        finish(sc, f, helm_kind="sgt", crest="#7a1e1a", marks=2)
    return f


def pa_gunner(sc):
    """Rotary cannon fired from the hip, leaning into the recoil, a feed belt looping to the reactor pack."""
    with suit(sc, 5, BRACED, drop=1.1, lean=-0.12, twist=-0.35, head_tilt=-0.05) as f:
        P0, d, u = mr.hip_ready(f, pitch=0.06)
        P0 = P0 + rot(f, (0.4, 0.3, 0.6))
        hold(f, P0, d, u, fore=3.6, scale=WS, poleR=(-1, 0.6, -0.6), poleL=(0.6, 0.2, -1))
        tip = cannon(sc, P0, d, u)
        muzzle(sc, tip, d, 5)
        finish(sc, f)
        dr = scaled_pt(P0, d * 1.0 - u * 1.4 - np.cross(d, u) * 0.6, d, u)
        sc.chain([dr, f.J["hipR"] + rot(f, (-1.8, 2.2, -0.5)), f.t(-1.6, 3.6, 18.6)], [0.3, 0.3, 0.3], A["BRONZE_DK"],
                 k=0.1, noise=(0.03, 12, 2))
        for i in range(5):
            p = P0 + rot(f, (1.4 + 0.3 * i, 0.3 * i, -0.8 - 1.0 * i))
            sc.capsule(p, p + (0.35, 0.1, -0.2), 0.14, None, A["BRONZE"], k=0.02)
    return f


def rubble(sc, c, r=2.0, h=2.6, seed=0):
    """A broken block of masonry (base part). Returns its top z."""
    rng = np.random.default_rng(seed)
    with sc.part("base"):
        c = np.asarray(c, float)
        sc.box(c, (r, r * 0.8, h / 2), 0.3, "#6e6a62", axes=((1, 0.15, 0.05), (-0.15, 1, 0)), k=0.15,
               noise=(0.05, 3, 0))
        for i in range(3):
            p = c + np.array([rng.uniform(-r, r), rng.uniform(-r, r) * 0.8, h / 2 - 0.2])
            sc.box(p, (0.5, 0.4, 0.3), 0.1, "#77736a", k=0.1)
    return c[2] + h / 2


def pa_sniper(sc):
    """Marksman with one boot up on broken masonry, leaning into the long rifle, rangefinder over the slit."""
    top = rubble(sc, (2.4, -3.4, 3.0 + 1.3), r=2.2, h=2.6, seed=6)
    LEGS = (((-2.4, 0.6, 10.0), (-2.7, 2.6, 4.2), (-0.5, -0.85, 0)), ((2.4, -3.2, 12.2), (2.5, -3.6, top + 1.1), (0.2, -1, 0)))
    with suit(sc, 6, LEGS, drop=0.9, lean=0.2, twist=-0.55, head_tilt=0.18, feet={L: top}) as f:
        P0, d, u = shoulder(f, mr.aim_dir(f.twist, -0.02))
        hold(f, P0, d, u, fore=3.2, scale=WS, poleR=(-1, 0.4, -0.6), poleL=(0.6, -0.2, -1))
        long_rifle(sc, P0, d, u)
        finish(sc, f, helm_kind="sniper", tabard=False)
    return f


def pa_scout(sc):
    """Outrider at a heavy run, the ground shaking: carbine across the chest, antenna helm, no stacks on the pack."""
    RUN = (((-2.0, 2.4, 10.4), (-2.2, 5.8, 7.4), (-0.2, -0.4, -1)), ((2.0, -3.2, 10.8), (2.2, -3.8, 4.1), (0.2, -1, 0)))
    with suit(sc, 7, RUN, drop=0.7, lean=0.28, twist=-0.4, head_turn=0.3, head_tilt=0.1, lifted=R,
              toes={R: (0, 0.3, -1)}) as f:
        P0 = f.t(0.3, -3.2, 21.2)
        d, u = unit(rot(f, (0.6, -0.8, 0.3))), Z
        hold(f, P0, d, u, fore=2.4, scale=WS, poleR=(-1, 0.2, -1), poleL=(1, -0.2, -1))
        carbine(sc, P0, d, u, length=4.8)
        finish(sc, f, helm_kind="scout", stacks=False, tabard=False)
    return f


def grenade(sc, c, s=1.0):
    sc.sphere(c, 0.6 * s, A["PLATE"], k=0.05)
    sc.torus(c, Z, 0.6 * s, 0.1 * s, colour=A["BRONZE"], sharp=1.0, k=0.02)
    sc.cylinder(c + Z * 0.62 * s, Z, 0.25 * s, 0.15 * s, 0.04, A["GUN"], k=0.02)
    sc.sphere(c + Z * 0.8 * s, 0.12 * s, A["VISOR"], k=0.02, mat="glow")


def pa_grenadier(sc):
    """Mid-throw: wound back with a grenade cocked behind the helm, other arm flung out to aim; more on the belt."""
    with suit(sc, 8, THROW, drop=1.0, lean=-0.1, twist=-0.75, head_turn=0.6, head_tilt=-0.05) as f:
        place_hand(f, R, f.J["shoulderR"] + np.array([0.3, 2.8, 2.8]), (0, -0.3, 1), (0, -1, 0), "fist",
                   pole=(-0.6, 1, -0.6))
        place_hand(f, L, f.J["shoulderL"] + np.array([-0.8, -5.6, 1.4]), (-0.1, -1, 0.15), (0, 0, -1), "open",
                   pole=(1, 0, -1))
        grenade(sc, f.J["gripR"] + Z * 0.3, 1.25)
        finish(sc, f)
        for i in range(3):
            q = sc.surface(f.t(-1.8 + 1.0 * i, -5, 16.6), rot(f, (0, 1, 0)))
            if q is not None:
                grenade(sc, q + rot(f, (0, -0.4, -0.3)), 0.75)
    return f


def pa_shotgunner(sc):
    """Breacher lunging through a doorway, drum shotgun fired from the hip, both boots dug in."""
    with suit(sc, 9, LUNGE, drop=1.8, lean=0.18, twist=-0.55, head_tilt=0.12) as f:
        P0, d, u = mr.hip_ready(f, pitch=0.03)
        P0 = P0 + rot(f, (0.2, 0.0, 0.9))
        hold(f, P0, d, u, fore=2.9, scale=WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
        tip = shotgun(sc, P0, d, u)
        muzzle(sc, tip, d, 9)
        finish(sc, f)
    return f


def pa_sword_pistol(sc):
    """Duellist turning in: the power sword cocked high behind the helm for a downward cut, the heavy pistol
    levelled at arm's length."""
    LEGS = (((-2.6, 0.8, 9.4), (-3.0, 3.6, 4.2), (-0.8, -0.5, 0)), ((2.3, -3.4, 9.6), (2.6, -4.8, 4.1), (0.15, -1, 0)))
    with suit(sc, 10, LEGS, drop=1.6, lean=0.08, twist=-0.5, head_turn=0.25, head_tilt=0.05) as f:
        aim = mr.aim_dir(f.twist + 0.35, 0.06)
        place_hand(f, L, f.J["shoulderL"] + aim * 6.2 + Z * 0.3, aim, rot(f, (-1, 0, 0)), "grip", pole=(1, 0, -1))
        gax = f.J["gripaxisL"] if f.J["gripaxisL"][2] >= 0 else -f.J["gripaxisL"]
        tip = pistol(sc, f.J["gripL"], gax, aim)
        muzzle(sc, tip, aim, 10)
        h = mr.grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.9, 1.0, 5.8)), rot(f, (0.3, 0.8, 0.5)),
                       rot(f, (1, -0.4, 0)), pole=rot(f, (-1, 0.3, -0.2)))
        power_sword(sc, f.J["gripR"], h, rot(f, (0, -0.3, 1)), L=8.0)
        finish(sc, f)
    return f

def pa_power_knight(sc):
    """The company's blademaster, from the original power knight: surging forward in a long lunge with the
    hard-light greatsword hauled up in both gauntlets into a high diagonal guard over the right shoulder, ready to
    come down; the carbine is mag-locked across the reactor."""
    with suit(sc, 29, LUNGE, drop=1.5, lean=0.18, twist=-0.3, head_turn=0.2, head_tilt=0.08) as f:
        h = unit(rot(f, (-0.55, 0.25, 0.8)))
        # hilt held well out in front of the chest and nearer the middle, the left elbow down and forward, so the
        # left arm reaches across in front of the plate instead of through it
        gL = f.J["shoulderL"] + np.array([-5.1, -3.45, 0.6])  # within the left arm's reach, in front of the chest
        g1 = gL - h * 1.5
        mr.grip_on(f, R, g1, h, rot(f, (-1, 0, 0)), pole=rot(f, (-1, 0.3, -0.5)))
        mr.grip_on(f, L, g1 + h * 1.5, h, rot(f, (1, 0, 0)), pole=rot(f, (0.2, -1.0, -1.0)))
        energy_blade(sc, f.J["gripR"], h, rot(f, (0.3, -1, 0)), L=10.0)
        finish(sc, f, marks=1)
        mag_lock(sc, f, x=0.0)
    return f

def pa_hostage(sc):
    """Captive: kneeling, disarmed, the helm torn off and lying cracked beside him, the reactor pack ripped out
    (a dark socket and torn cables on the back, no glow anywhere), the gauntlets locked together in a heavy
    mag-clamp chained to a ring anchor in the ground; chin up, glaring, defiant."""
    seed = 31
    anchor = np.array([0.6, -6.4, 3.0])
    with sc.part("base"):
        sc.cylinder(anchor + Z * 0.15, Z, 0.9, 0.18, 0.08, A["GUN"], k=0.05)
        sc.torus(anchor + Z * 0.85, (1, 0, 0), 0.55, 0.16, colour=A["GUN_LT"], k=0.04)
    DARK[0] = True
    try:
        with suit(sc, seed, KNEEL, drop=KNEEL_DROP, lean=-0.12, twist=0.15, head_turn=-0.2, head_tilt=-0.3) as f:
            X = rot(f, (1, 0, 0))
            c = f.J["pelvis"] + rot(f, (0, -3.2, 1.4))
            place_hand(f, R, c - X * 0.55, rot(f, (0.15, -1, -0.35)), X, "fist", pole=(-1, 0.3, -0.6))
            place_hand(f, L, c + X * 0.55, rot(f, (-0.15, -1, -0.35)), -X, "fist", pole=(1, 0.3, -0.6))
            finish(sc, f, helm_kind=None, pack=False, readout=None, tabard=False)
            bare_head(sc, f, seed, style="short", beard=None)
            # the mag-clamp over both wrists, dead and dark
            wr, wl = f.J["wristR"], f.J["wristL"]
            mc = (wr + wl) / 2
            xa = unit(wl - wr)
            fa = unit(rot(f, (0, -1, 0)) - xa * np.dot(rot(f, (0, -1, 0)), xa))
            sc.box(mc, (np.linalg.norm(wl - wr) / 2 + 0.75, 0.85, 0.75), 0.25, A["GUN"], axes=(xa, fa), k=0.08)
            for e in (-1, 1):
                sc.torus(mc + xa * e * (np.linalg.norm(wl - wr) / 2 + 0.1), xa, 0.85, 0.16, colour=A["GUN_LT"], k=0.04)
            sc.box(mc + fa * 0.85, (0.5, 0.06, 0.2), 0.04, "#3a1a14", axes=(xa, fa), k=0.02)       # dead status light
            # chain from the clamp to the anchor (anchor given in world, the suit draws in its own frame)
            an = anchor / PS + np.array([0, 0, 3.0 * (1 - 1 / PS)]) + Z * 0.85 / PS
            a0 = mc - Z * 0.7
            n = max(4, int(np.linalg.norm(an - a0) / 0.5))
            for i in range(n + 1):
                t = i / n
                q = a0 + (an - a0) * t - Z * 0.9 * np.sin(np.pi * t)
                d = unit(an - a0)
                nrm = unit(np.cross(d, Z)) if i % 2 == 0 else unit(np.cross(d, np.cross(d, Z)))
                sc.torus(q, nrm, 0.32, 0.1, u=d, colour=A["GUN_LT"], k=0.02)
            # the ripped-out pack: a dark socket, torn cables hanging
            Y = rot(f, (0, 1, 0))
            sc.box(f.t(0, 2.6, 21.4), (1.7, 0.45, 2.1), 0.3, A["PLATE_DK"], axes=(X, Y), k=0.15)
            sc.box(f.t(0, 3.0, 21.4), (1.3, 0.12, 1.7), 0.2, "#0c0c0d", axes=(X, Y), k=0.05)
            for i, x in enumerate((-0.9, -0.2, 0.6, 1.1)):
                top = f.t(x, 2.95, 22.2 - 0.4 * i)
                sc.chain([top, f.t(x * 1.1, 3.6, 20.6 - 0.3 * i), f.t(x * 1.25, 3.8, 19.0 - 0.5 * i)],
                         [0.16, 0.14, 0.12], ("#202224", "#5a2a20", "#2a2f34", "#4a4a22")[i], k=0.05)
    finally:
        DARK[0] = False
    H, hc = obj_frame(np.array([-6.0, 1.5, 4.4]), (-0.5, -0.4, 0.75), (0.4, -0.8, 0.3))
    with sc.part("figure"):  # a dropped helm stands up off the ground: figure part (impostor)
        helm(sc, H, hc, glow=False)
        for t in (0.0, 0.5, 1.0):  # crack across the visor band
            q = sc.surface(H(-0.6 + 0.6 * t, -4.5, 0.1 + 0.35 * np.sin(t * 6)), unit(hc - H(0, -1, 0)), reach=5)
            if q is not None:
                with sc.detail(0.05):
                    sc.capsule(q, q + unit(H(1, 0, 0.6) - hc) * 0.5, 0.06, None, "#8a9096", k=0.01, sharp=1.0)
    return f

def pa_wounded(sc):
    """Down on one knee and hurt: a scorched, cracked breach torn in the left flank of the breastplate, sparking,
    a little blood running from it, the right gauntlet pressed over it; the left fist props him up on the carbine
    planted muzzle-down; the reactor sputters (a spark and a dimmed, half-dark core)."""
    seed = 35
    SPARK, BLOOD = "#ffd27a", "#5a0e0c"
    with suit(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.32, twist=0.25, head_turn=0.3, head_tilt=0.35) as f:
        sc.material("glow", SPARK)
        sc.material("gloss", BLOOD)
        X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
        kn = f.J["kneeL"]
        P0 = np.array([kn[0] + 1.4, kn[1] - 2.2, 11.2])
        mr.grip_on(f, L, P0 + Z * 1.6, Z, rot(f, (1, 0, 0)), pole=(1, 0.4, -0.6))
        bp = f.t(1.3, -1.6, 19.6)  # breach on the left flank
        place_hand(f, R, bp - Y * 1.2 + X * 0.4 - Z * 1.6, unit(X - Z * 0.2), Y, "open", pole=(-1, 0.2, -1))
        finish(sc, f, readout=None)
        # carbine planted muzzle-down as a prop
        carbine(sc, P0, -Z, rot(f, (-1, 0, 0)), ws=1.3)
        sc.capsule(P0 - Z * 6.5, np.array([P0[0], P0[1], 2.95]), 0.3, 0.32, A["GUN"], k=0.04)
        # the breach: scorch, a torn hole, cracks, sparks, a trickle of blood
        q = sc.surface(f.t(1.45, -6, 19.4), Y)
        if q is not None:
            n = unit(-Y + X * 0.4)
            with sc.detail(0.08):
                for i in range(9):
                    a = i * 0.7
                    o = (X * np.cos(a) + Z * np.sin(a)) * (0.5 + 0.12 * (i % 3))
                    sc.ellipsoid(q + o - n * 0.02, (0.55, 0.4, 0.08), "#151413", axes=(unit(o + 1e-6), n),
                                 k=0.02, sharp=0.7)                                                  # scorch
            sc.ellipsoid(q + n * 0.1, (0.5, 0.35, 0.6), None, axes=(X, n), op="s", k=0.08)           # the hole
            sc.sphere(q - n * 0.25, 0.42, "#3a1210", k=0.1)                                         # wound inside
            with sc.detail(0.05):
                for a in (0.4, 2.0, 3.6, 5.0):  # cracks radiating out
                    d = X * np.cos(a) + Z * np.sin(a)
                    pts = [sc.surface(q + d * t + n * 2, -n, reach=4) for t in (0.6, 1.1, 1.6)]
                    pts = [p for p in pts if p is not None]
                    if len(pts) > 1:
                        sc.chain(pts, [0.06] * len(pts), "#0c0c0c", k=0.02, sharp=1.0)
                b0 = q - Z * 0.45 + n * 0.05
                sc.chain([b0, b0 - Z * 0.6 + X * 0.05, b0 - Z * 1.2 + X * 0.08], [0.11, 0.09, 0.07], BLOOD, k=0.05,
                         sharp=1.0)
            star_burst(sc, q + n * 0.3 + X * 0.3, SPARK, count=7, r_in=0.15, r_out=1.0, rad=0.07, seed=seed,
                       min_z=-1.0)
            for i, o in enumerate((-0.25, 0.2)):  # torn cables hanging out of the breach
                c0 = q + X * o + n * 0.05
                sc.chain([c0 - n * 0.2, c0 + n * 0.5 - Z * 0.4, c0 + n * 0.7 - Z * 1.2 + X * 0.2 * (i - 0.5)],
                         [0.13, 0.12, 0.1], ("#202224", "#8a2a1a")[i], k=0.04)
        # more battle damage down the left side: holed, gouged and split plates, bare steel at the torn edges
        rng = np.random.default_rng(seed)
        el, sh = f.J["elbowL"], f.J["shoulderL"]
        BARE = "#a2a8ae"  # bright bare steel where the paint and plate are torn
        sc.material("metal", BARE)
        kn_, an_ = f.J["kneeL"], f.J["ankleL"]
        hits = [(sh + Z * 0.7 + X * 0.6 - Y * 0.3, 0.7), (sh + X * 0.9 - Z * 0.5 - Y * 0.6, 0.55),
                ((sh + el) / 2 + X * 0.3 - Y * 0.2, 0.55), (f.t(2.0, -1.3, 22.2), 0.6), (f.t(2.4, -0.2, 18.2), 0.5),
                (f.J["hipL"] + (kn_ - f.J["hipL"]) * 0.45, 0.65), (f.t(1.9, -1.6, 21.0), 0.45),
                (el + (f.J["wristL"] - el) * 0.4, 0.45), (kn_ - Y * 0.6, 0.5), (an_ + (kn_ - an_) * 0.5, 0.5),
                (f.t(2.6, 0.8, 20.0), 0.55), (sh + X * 1.2 + Y * 0.6, 0.5)]
        for i, (p, r) in enumerate(hits):
            q = sc.surface(p + X * 5 - Y * 1.0, unit(-X * 5 + Y * 1.0), reach=8)
            if q is None:
                continue
            n = unit(X - Y * 0.2)
            t1 = unit(np.cross(n, Z))
            with sc.detail(0.07):
                for j in range(6):  # scorch
                    a = j * 1.05 + rng.uniform(0, 0.5)
                    o = (t1 * np.cos(a) + Z * np.sin(a)) * r * rng.uniform(0.9, 1.5)
                    sc.ellipsoid(q + o, (r * 0.9, r * 0.6, 0.06), "#151413", axes=(unit(o), n), k=0.02, sharp=0.7)
            if i % 2 == 0:  # a punched hole with petalled, bare-steel lips
                sc.sphere(q + n * 0.05, r, None, op="s", k=0.05)
                sc.sphere(q - n * (r * 0.9), r * 0.85, "#0e0e0f", k=0.05)
                sc.torus(q - n * 0.05, n, r * 1.02, 0.07, colour=BARE, k=0.02, sharp=1.0)
                for a in np.linspace(0, 2 * np.pi, 4, endpoint=False) + rng.uniform(0, 1):
                    dd = t1 * np.cos(a) + Z * np.sin(a)
                    sc.box(q + dd * r * 1.05 + n * 0.12, (0.18, 0.06, 0.2), 0.03, A["PLATE"],
                           axes=(np.cross(dd, n), unit(n * 0.8 + dd)), k=0.02)
            else:  # a long gouge torn across the plate
                gd = unit(t1 * rng.uniform(-1, 1) + Z * 0.6)
                pts = [sc.surface(q + gd * t + n * 2, -n, reach=4) for t in np.linspace(-r * 2.2, r * 2.2, 5)]
                pts = [p_ for p_ in pts if p_ is not None]
                if len(pts) > 1:
                    sc.chain(pts, [0.1, 0.16, 0.18, 0.16, 0.1][:len(pts)], None, op="s", k=0.03)
                    with sc.detail(0.05):
                        sc.chain([p_ - n * 0.12 for p_ in pts], [0.06] * len(pts), BARE, k=0.02, sharp=1.0)
        q = sc.surface(sh + Z * 2.0 + X * 0.8, -Z, reach=4)  # the left pauldron split, its top plate cracked open
        if q is not None:
            sc.box(q + Z * 0.05, (0.12, 1.6, 0.7), 0.02, None, axes=(X, Y), op="s", k=0.03)
            star_burst(sc, q + Z * 0.3 - Y * 0.6, SPARK, count=5, r_in=0.1, r_out=0.7, rad=0.06, seed=seed + 2,
                       min_z=-1.0)
        # the sputtering reactor: a spark from the drum rim
        rc = f.t(0, 4.95, 22.6)
        star_burst(sc, rc, SPARK, count=6, r_in=0.15, r_out=0.9, rad=0.07, seed=seed + 1, min_z=-1.0)
    return f

def pa_necromancer(sc):
    """Techno-necromancer: a plain domed helm whose eye slit burns a ghastly green, a necklace of little skulls
    strung round the gorget, two skulls hung at the hips like potion flasks (stoppered, green light seeping from
    the sockets), a tall staff crowned by a glass reliquary holding a glowing relic skull, feed tubes from the
    reliquary into the reactor, and a wired servo-skull held up on his open right palm."""
    seed = 37
    NEC, BONE = "#7dff8a", "#cfc6ad"
    with suit(sc, seed, POISED, drop=0.6, lean=0.08, twist=0.25, head_turn=-0.35, head_tilt=0.05) as f:
        sc.material("glow", NEC)
        sc.material("clear", "#cfe8e0")
        sc.material("matte", BONE)
        gp = f.J["shoulderL"] + rot(f, (1.8, -2.2, -3.2))
        mr.grip_on(f, L, gp, Z, rot(f, (1, 0, 0)), pole=(1, 0.3, -1))
        hp = f.J["shoulderR"] + rot(f, (-3.4, -3.6, 1.4))          # the relic skull, held up on the open palm
        place_hand(f, R, hp, unit(rot(f, (-0.45, -1, 0.1))), Z, "open", pole=(-1, 0.4, -1))
        dr = hp + Z * 1.3
        finish(sc, f, helm_kind=None, tabard=True)
        H, hc_ = head_frame(f)
        helm(sc, H, hc_, "std", glow=NEC)  # a regular helm, the slit lit a ghastly green
        from bards import skull
        fwd_ = rot(f, (0, -1, 0))
        # two skulls hung at the hips like potion flasks: a strap through a ring, a stopper in the crown
        for x in (-2.7, 2.5):
            q = sc.surface(f.t(x, -6, 16.6), -fwd_, reach=7)
            if q is None:
                continue
            sc.torus(q + fwd_ * 0.15, unit(rot(f, (np.sign(x), 0, 0))), 0.3, 0.09, colour=A["BRONZE"], k=0.02)
            c = q + fwd_ * 0.75 - Z * 1.15
            sc.capsule(q + fwd_ * 0.2, c + Z * 0.7, 0.12, None, A["LEATHER"], k=0.04)
            skull(sc, c, unit(fwd_ + rot(f, (np.sign(x) * 0.35, 0, 0))), Z, s=0.62, bone=BONE)
            sc.cylinder(c + Z * 0.78, Z, 0.24, 0.2, 0.05, A["LEATHER"], k=0.03)        # the stopper
            sc.cylinder(c + Z * 0.62, Z, 0.3, 0.08, 0.03, A["BRONZE"], k=0.02)
            for sx in (-1, 1):  # green light in the sockets
                sc.sphere(c + unit(fwd_ + rot(f, (np.sign(x) * 0.35, 0, 0))) * 0.42
                          + np.cross(unit(fwd_ + rot(f, (np.sign(x) * 0.35, 0, 0))), Z) * sx * 0.22, 0.12, NEC,
                          k=0.02, mat="glow")
        # a necklace of little skulls on a cord round the gorget, hanging over the breastplate
        cord = []
        for a in np.linspace(-1.05, 1.05, 9):
            q = sc.surface(f.t(2.2 * np.sin(a), -6, 24.4 - 2.2 * np.cos(a)), -fwd_, reach=7)
            if q is not None:
                cord.append(q - fwd_ * 0.05)
        if len(cord) > 2:
            sc.chain(cord, [0.1] * len(cord), "#3a3226", k=0.04)
            for i in (1, 3, 4, 5, 7):
                if i < len(cord):
                    skull(sc, cord[i] + fwd_ * 0.38 - Z * 0.3, fwd_, Z, s=0.36 if i != 4 else 0.46, bone=BONE)
        # the staff
        g = f.J["gripL"]
        b0, top = np.array([g[0], g[1], 3.0]), np.array([g[0], g[1], 30.0])
        sc.capsule(b0, top, 0.3, 0.28, A["GUN"], k=0.04)
        for z in (g[2] - 1.6, g[2] + 1.6, 26.0, 28.5):
            sc.torus(np.array([g[0], g[1], z]), Z, 0.34, 0.09, colour=A["BRONZE"], sharp=1.0, k=0.02)
        rc = top + Z * 2.2                                           # the reliquary
        sc.cylinder(top + Z * 0.3, Z, 1.05, 0.3, 0.1, A["BRONZE"], k=0.05)
        sc.cylinder(rc + Z * 2.0, Z, 1.05, 0.3, 0.1, A["BRONZE"], k=0.05)
        sc.capsule(rc + Z * 2.2, rc + Z * 3.6, 0.7, 0.08, A["PLATE_DK"], k=0.05)                     # finial
        for a in np.arange(0, 2 * np.pi, np.pi / 3):  # cage bars
            o = np.array([np.cos(a), np.sin(a), 0]) * 0.95
            sc.capsule(rc + o - Z * 1.9, rc + o + Z * 1.9, 0.1, None, A["GUN"], k=0.02)
        sc.capsule(top, rc - Z * 0.3, 0.25, None, A["GUN"], k=0.05)    # relic post
        sc.sphere(rc - Z * 0.3, 0.75, NEC, k=0.1, mat="glow")         # its glow
        sc.sphere(rc + Z * 0.5, 0.62, BONE, k=0.05)                   # the relic skull
        for x in (-1, 1):
            sc.sphere(rc + Z * 0.6 + np.array([x * 0.24, -0.52, 0]), 0.16, NEC, k=0.02, mat="glow")
        for i, x in enumerate((-0.5, 0.5)):  # feed tubes from the reliquary into the reactor
            a0 = top + Z * 0.2 + rot(f, (x, 0.7, 0))
            sc.chain([a0, a0 + rot(f, (0.6, 1.6, -1.2)), f.t(2.4 + x * 0.4, 4.0, 26.0), f.t(1.4 + x * 0.6, 4.5, 23.4)],
                     [0.16] * 4, ("#3a4a3a", "#2a2f34")[i], k=0.06)
        # the servo-skull drone
        sc.sphere(dr, 1.3, BONE, k=0.1)
        sc.box(dr + rot(f, (0, -0.45, -0.85)), (0.65, 0.45, 0.35), 0.15, BONE, axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))),
               k=0.1)                                                                                   # jaw
        for x in (-1, 1):
            q = sc.surface(dr + rot(f, (x * 0.45, -3.5, 0.2)), rot(f, (0, 1, 0)), reach=4)
            if q is not None:
                with sc.detail(0.05):
                    sc.ellipsoid(q, (0.36, 0.36, 0.06), "#101112", axes=(rot(f, (1, 0, 0)), Z), k=0.02, sharp=1.0)
                    sc.sphere(q - rot(f, (0, 0.06, 0)), 0.18, NEC if x > 0 else A["VISOR"], k=0.02, sharp=1.0,
                              mat="glow")
        sc.cylinder(dr - Z * 1.05, Z, 0.75, 0.22, 0.08, A["BRONZE"], k=0.06)                   # its brass collar
        for x in (-0.25, 0.25):  # cables from the pack down the arm into the skull's collar
            sc.chain([f.t(-1.5 + x, 4.3, 23.0), f.J["shoulderR"] + rot(f, (-0.6 + x, 0.9, 0.9)),
                      f.J["elbowR"] + rot(f, (x, 0.5, 0.4)), dr + rot(f, (x, 0.9, -1.0))], [0.16] * 4, "#202224",
                     k=0.06)
    return f


def medkit(sc, f):
    sat = f.J["hipR"] + rot(f, (-1.9, 0.3, -0.6))
    sc.box(sat, (0.8, 1.4, 1.2), 0.3, A["CLOTH_LT"], k=0.12)
    cross_patch(sc, sat + rot(f, (-0.85, 0, 0.1)), rot(f, (-1, 0, 0)), size=0.7)


MEDIC = dict(PLATE="#d4d2ca", PLATE_DK="#4c535a", PLATE_LT="#9a2a22")


def pa_medic(sc):
    """Field surgeon in white-and-red plate on one knee over a fallen brother's helm: the auto-injector gauntlet (a
    drum of glowing vials) driving its needle into the helm's neck seal, two surgical servo arms from the pack
    reaching over his shoulders (clamp and cauteriser), a vital-sign reader held up in the other hand; healer's crosses
    (the house dark-magenta cross, not the protected emblem) on the right pauldron, the helm crown and the satchel."""
    GRN = "#6ad0a0"
    old = dict(A)
    A.update(MEDIC)
    try:
        with suit(sc, 11, KNEEL, drop=KNEEL_DROP, lean=0.35, twist=-0.35, head_turn=0.35, head_tilt=0.25) as f:
            sc.material("clear", "#cfe8e0")
            sc.material("glow", GRN)
            tgt = np.array([-1.2, -6.8, 4.6])
            b0 = unit(tgt - f.J["shoulderR"])
            place_hand(f, R, tgt - b0 * 3.0, b0, rot(f, (0.4, 0, -1)), "fist", pole=(-1, 0.6, -0.2))
            place_hand(f, L, f.J["shoulderL"] + rot(f, (0.6, -4.0, 0.6)), (0, 0.1, 1), rot(f, (-0.5, -0.6, 0)),
                       "grip", pole=(1, 0.3, -0.8))
            finish(sc, f, helm_kind="med", stacks=False, marks=0)
            # the auto-injector: a housing on the forearm, a revolving drum of three vials, a long needle
            el, wr = f.J["elbowR"], f.J["wristR"]
            b = unit(wr - el)
            top = unit(Z - b * np.dot(Z, b))
            u_ = np.cross(b, top)
            c = el + b * 1.3 + top * 1.0
            sc.box(c, (0.7, 1.3, 0.5), 0.22, A["PLATE_LT"], axes=(u_, b), k=0.1)
            dc = c + b * 2.2 + top * 0.1
            sc.cylinder(dc, b, 0.85, 0.75, 0.15, A["PLATE_DK"], k=0.06)                               # vial drum
            for a in (0.0, 2.1, 4.2):
                o = top * np.cos(a) + u_ * np.sin(a)
                sc.capsule(dc + o * 0.62 - b * 0.6, dc + o * 0.62 + b * 0.6, 0.28, None, "#cfe8e0", k=0.03,
                           mat="clear")
                sc.capsule(dc + o * 0.62 - b * 0.45, dc + o * 0.62 + b * 0.45, 0.2, None, GRN, k=0.02, mat="glow")
            sc.capsule(dc + b * 0.7, dc + b * 1.4, 0.3, 0.16, A["GUN"], k=0.04)
            sc.capsule(dc + b * 1.4, tgt + Z * 0.2, 0.12, 0.06, A["BLADE"], k=0.02)                    # needle
            # surgical servo arms over the shoulders: a clamp and a cauteriser, both reaching to the patient
            for x, tool, pts in ((-1, "claw", [(-2.6, 1.6, 27.4), (-3.0, -2.6, 27.0)]),
                                 (1, "torch", [(2.6, 1.6, 27.4), (2.6, -2.8, 26.6)])):
                root = f.t(x * 1.4, 3.6, 23.6)
                sc.box(root, (0.6, 0.6, 0.6), 0.2, A["PLATE_DK"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.1)
                P_ = [f.t(*p) for p in pts]
                end = tgt + np.array([x * 1.5, -0.2, 5.0])
                servo_arm(sc, root, P_ + [end], None, unit(tgt - end), tool, colour=A["GUN_LT"])
            cross_patch(sc, f.J["shoulderR"] + rot(f, (-4, 0, 0.35)), rot(f, (-1, 0, 0.3)), up=(0, 0, 1),
                        size=0.6)
            sat = f.J["hipR"] + rot(f, (-1.9, 0.3, -0.6))
            sc.box(sat, (0.8, 1.4, 1.2), 0.3, A["PLATE_LT"], k=0.12)
            cross_patch(sc, sat + rot(f, (-0.85, 0, 0.1)), rot(f, (-1, 0, 0)), size=0.6)
            g = f.J["gripL"]
            n = unit(rot(f, (-0.6, -0.5, 0.3)))
            sc.box(g + Z * 0.9, (0.65, 0.25, 0.9), 0.15, A["PLATE_DK"], axes=(np.cross(Z, n), n), k=0.06)  # reader
            sc.box(g + Z * 1.0 + n * 0.22, (0.5, 0.05, 0.65), 0.04, GRN, axes=(np.cross(Z, n), n), k=0.02,
                   mat="glow")
    finally:
        A.clear()
        A.update(old)
    H, hc = obj_frame(np.array([-1.3, -7.6, 4.9]), (0.3, -0.6, 1.0), (0.2, 0.8, 0.5))
    with sc.part("figure"):  # a dropped helm stands up off the ground: figure part (impostor)
        helm(sc, H, hc, glow=False)
    return f


# ---------------------------------------------------------------- support
def pa_radio(sc):
    """Signaller on the move: a big vox set on the pack with a tall whip and a olive key-pennant; handset at the
    helm, pistol low in the other hand."""
    with suit(sc, 12, STRIDE, drop=0.9, lean=0.08, twist=0.25, head_turn=-0.2, head_tilt=-0.05) as f:
        hc = f.J["head"]
        hx = unit(f.hp(1, 0, 0) - hc)
        ear = f.hp(2.2, -0.2, -0.3)
        mr.grip_on(f, L, ear + np.array([0, -0.2, -0.9]), unit((0.1, -0.3, 1)), -hx, pole=(1, -0.5, -1))
        aim = unit(rot(f, (-0.1, -1, -0.35)))
        place_hand(f, R, f.J["hipR"] + rot(f, (-1.6, -2.0, 0.4)), aim, rot(f, (1, 0, 0)), "grip", pole=(-1, 0.4, -0.6))
        gax = f.J["gripaxisR"] if f.J["gripaxisR"][2] >= 0 else -f.J["gripaxisR"]
        pistol(sc, f.J["gripR"], gax, aim)
        finish(sc, f, stacks=False)
        g = f.J["gripL"]
        sc.capsule(g - Z * 0.6, g + Z * 0.9, 0.36, 0.4, A["GUN"], k=0.05)                            # handset
        X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
        b = f.t(0, 5.0, 21.8)
        sc.box(b, (2.0, 1.0, 2.6), 0.35, A["PLATE_DK"], axes=(X, Y), k=0.15)
        sc.box(b + Y * 1.0, (1.5, 0.08, 1.9), 0.06, A["GUN_LT"], axes=(X, Y), k=0.03)
        for i in range(3):
            sc.cylinder(b + Y * 1.05 + X * (-0.8 + 0.8 * i) + Z * 1.1, Y, 0.25, 0.12, 0.04, A["BRONZE"], k=0.03)
        sc.box(b + Y * 1.07 + Z * -0.6, (1.1, 0.05, 0.35), 0.03, A["VISOR"], axes=(X, Y), k=0.02, mat="glow")
        m0 = b - X * 1.4 + Z * 2.4
        mast = [m0 + np.array([0, 0.4 * t * t, 14.0 * t]) for t in np.linspace(0, 1, 6)]
        sc.chain(mast, [0.18, 0.15, 0.13, 0.12, 0.11, 0.1], A["GUN_LT"], k=0.03)
        key_sigil(sc, mast[-1] + Z * 0.7, (0, -1, 0), size=0.6, probe=False)
        sc.chain([g - Z * 0.6, g + np.array([0.8, 0.6, -2.2]), b + X * 2.0 - Z * 1.0], [0.11] * 3, A["GUN"], k=0.05)
    return f


def axe_face(sc, f):
    fw = unit(f.hp(0, -1, 0) - f.J["head"])
    hx = unit(f.hp(1, 0, 0) - f.J["head"])
    with sc.dense(2.0):
        sc.ellipsoid(f.hp(0, -1.7, -1.15), (0.45, 0.42, 0.5), None, axes=(hx, fw), op="s", k=0.05)
        sc.ellipsoid(f.hp(0, -1.2, -1.15), (0.42, 0.28, 0.45), "#2a0c0e", axes=(hx, fw), sharp=0.97, k=0.03)
        sc.box(f.hp(0, -1.38, -0.8), (0.3, 0.08, 0.05), 0.03, "#e8e0cc", axes=(hx, fw), sharp=0.97, k=0.02)


def pa_axe(sc):
    """Berserk: helm torn away, shaven and scarred, screaming, leaping into a lunge with the power axe swung
    high overhead in both gauntlets; the broken helm lies on the ground."""
    with suit(sc, 13, LUNGE, drop=1.9, lean=0.15, twist=-0.4, head_turn=0.25, head_tilt=-0.25) as f:
        h = unit(rot(f, (0.15, 0.55, 0.82)))
        g1 = f.J["head"] + rot(f, (-0.9, -3.0, 2.6))
        mr.grip_on(f, R, g1, h, rot(f, (-1, 0, 0)), pole=rot(f, (-1, 0.2, -0.4)))
        mr.grip_on(f, L, g1 + h * 1.4, h, rot(f, (1, 0, 0)), pole=rot(f, (1, 0.2, -0.4)))
        power_axe(sc, f.J["gripR"], h, rot(f, (0, -1, 0.3)), L=10.0)
        finish(sc, f, helm_kind=None)
        bare_head(sc, f, 13, style=None)
        axe_face(sc, f)
    H, hc = obj_frame(np.array([5.0, 3.6, 4.6]), (0.6, 0.3, -0.75), (0.3, -0.9, 0.3))
    with sc.part("figure"):  # a dropped helm stands up off the ground: figure part (impostor)
        helm(sc, H, hc, glow=False)
    return f


def pa_cursed_blade(sc):
    """Charging in a deep lunge, the living blade raised high over his head for a downward cleave, the left
    gauntlet thrust out ahead clawing at the enemy: a blade grown into his bloodstream, black veins bursting the
    vambrace and running as blood tendrils into the fleshy hilt; blood drips on the flagstones."""
    seed = 14
    with suit(sc, seed, LUNGE, drop=1.6, lean=0.3, twist=0.3, head_turn=-0.2, head_tilt=-0.15) as f:
        h = unit((0.3, 0.5, 0.8))
        mr.grip_on(f, R, f.J["shoulderR"] + np.array([-1.0, -1.2, 4.4]), h, (0.4, -1, 0), pole=(-1, 0.3, -0.4))
        g = f.J["gripR"]
        gc, s_ = mr.cursed_blade(sc, g, h, (-0.5, -1, 0), cam=(-0.5, -1, 0), L=8.0)
        place_hand(f, L, f.J["shoulderL"] + np.array([0.4, -5.4, -0.6]), (0.05, -1, 0.1), (-0.3, -0.2, -1), "open",
                   pole=(1, 0.4, -1))
        finish(sc, f, readout=None)
        el, wr = f.J["elbowR"], f.J["wristR"]
        a = unit(wr - el)
        top = unit(Z - a * a[2])
        side = np.cross(a, top)
        ends = []
        for k_, a0 in enumerate((-0.7, 0.0, 0.7)):
            path = [(t, a0 + 0.25 * np.sin(t * 9 + k_)) for t in np.linspace(-0.05, 0.75, 7)]
            q = mr.on_limb(sc, el, wr, path, mr.CURSE_DK, [0.18] * 7, sink=0.05)
            if q:
                ends.append(q[-1])
        for i, q in enumerate(ends):
            tgt = (g - h * 0.6, gc - unit(np.cross(h, s_)) * 0.4, gc + s_ * 0.2)[i % 3]
            mid = (q + tgt) / 2 + top * 0.9 + side * (i - 1) * 0.3
            sc.chain([q, mid, tgt], [0.18, 0.17, 0.16], mr.CURSE, k=0.05, mat="gloss")
        for t, e in ((0.4, 1), (0.6, -1)):  # vambrace plates burst outward
            p = el + (wr - el) * t + side * e * 1.0
            dd = unit(side * e + top * 0.8)
            sc.box(p + dd * 0.25, (0.1, 0.35, 0.28), 0.04, A["PLATE"], axes=(np.cross(a, dd), dd), k=0.03)
        for t in (1.4, 2.8, 4.2):  # blood running back down the raised blade
            bb = unit(np.array([-0.5, -1, 0]) - h * np.dot((-0.5, -1, 0), h))
            p = g + h * t + bb * (0.8 - 0.06 * t)
            sc.chain([p, p - h * 0.5 + bb * 0.1, p - h * 0.9 - Z * 0.3], [0.16, 0.13, 0.16], mr.CURSE, k=0.05,
                     mat="gloss")
    with sc.part("base"):
        rng = np.random.default_rng(seed)
        for i in range(9):
            x, y = -3.5 + rng.uniform(-2.0, 2.5), 2.0 + rng.uniform(-2.5, 2.5)
            r = rng.uniform(0.3, 0.8)
            sc.ellipsoid((x, y, 3.15), (r, r * rng.uniform(0.5, 1.0), 0.1), mr.CURSE, k=0.05, mat="gloss")
    return f


PSY = WISPS


def pa_psycho(sc):
    """Psyker in a psy-hood helm, its slit cracked and pouring blue-white light; one gauntlet clawing at the side
    of the helm, the other flung out with wisps tearing from the fingers and coiling up from the ground."""
    seed = 15
    with suit(sc, seed, BRACED, drop=1.0, lean=-0.15, twist=0.3, head_turn=0.3, head_tilt=-0.35) as f:
        sc.material("glow", *WISPS)
        place_hand(f, L, f.hp(2.3, -0.2, 0.2), (0, 0.1, 1), (-1, 0, 0), "open", pole=(1, 0.5, -1))
        place_hand(f, R, f.J["shoulderR"] + rot(f, (-5.0, -2.4, 2.4)), rot(f, (-0.8, -0.4, 0.5)), rot(f, (0, -1, 0.3)),
                   "open", pole=(-0.5, 0.5, -1))
        finish(sc, f, helm_kind="psy")
        hc = f.J["head"]
        hf = unit(f.hp(0, -1, 0) - hc)
        hn = unit(f.hp(0, 0, 1) - hc)
        hx = unit(f.hp(1, 0, 0) - hc)
        rng = np.random.default_rng(seed)
        e = f.hp(0, -2.0, 0.15)
        for j in range(4):
            dd = unit(hf * 0.8 + hn * (0.3 + 0.35 * j) + hx * (j - 1.5) * 0.5)
            wisp(sc, e, e + dd * (2.6 + 0.5 * j), WISPS[j % 5], seed=60 + j, curl=0.4, r0=0.16, r1=0.1)
        g = f.J["gripR"]
        o = unit(g - f.J["wristR"])
        for j in range(8):
            dd = unit(o * 1.2 + rng.normal(0, 0.5, 3) + Z * 0.1)
            wisp(sc, g, g + dd * rng.uniform(3.0, 4.8), WISPS[j % 5], seed=70 + j, curl=0.6, r0=0.18, r1=0.1)
        for sd in (R, L):
            an = f.J["ankle" + sd]
            for j in range(2):
                a0 = np.array([an[0] + (j - 0.5) * 4.4 + sgn(sd) * 1.5, an[1] + 2.4 * (j - 0.5), 3.1])
                wisp(sc, a0, an + Z * 2.5, WISPS[(j * 2 + (sd == L)) % 5], seed=80 + j + 3 * (sd == L), curl=0.7,
                     r0=0.16, r1=0.12)
        with sc.detail(0.05):  # cracks across the helm leaking light
            for pts in (((0.3, -1.9, 0.4), (0.6, -1.7, 1.0), (0.5, -1.2, 1.7)), ((-0.4, -1.9, 0.0), (-0.9, -1.7, -0.4))):
                q = [sc.surface(f.hp(*p) + (f.hp(*p) - hc) * 1.5, -unit(f.hp(*p) - hc), reach=4) for p in pts]
                q = [x for x in q if x is not None]
                if len(q) > 1:
                    sc.chain(q, [0.09] * len(q), WISPS[3], k=0.02, mat="glow")
    return f


def pa_hypnotist(sc):
    """Mesmerist of the order: a heavy olive key-roundel pendulum swung mid-arc on a chain from the raised gauntlet's
    fingers, the other hand splayed toward the viewer; violet spiral rings ripple off the pendulum and the palm.
    The carbine is mag-locked across the back."""
    seed = 24
    VIO, MAG, GLD = "#9a5aff", "#e04ad8", "#ffd27a"
    with suit(sc, seed, POISED, drop=0.6, lean=0.05, twist=0.2, head_turn=-0.1, head_tilt=0.08) as f:
        sc.material("glow", VIO, MAG, GLD)
        place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.3, -4.2, 3.6)), (0, -0.2, 1), rot(f, (0, -1, 0)), "relaxed",
                   pole=(-1, 0.3, -0.8))
        place_hand(f, L, f.J["shoulderL"] + rot(f, (2.0, -5.0, 1.0)), rot(f, (0.2, -0.2, 1)), rot(f, (0.1, -1, 0)),
                   "open", pole=(1, 0.3, -1))
        finish(sc, f)
        # carbine mag-locked diagonally across the pack
        dback = unit(rot(f, (1, 0.05, 0.75)))
        uback = unit(np.cross(dback, rot(f, (0, 1, 0))))
        if uback[1] < 0 and False:
            uback = -uback
        mag_lock(sc, f, x=0.2)
        # pendulum: chain from the fingertips, swung toward the viewer's left
        fr = f.J["gripR"]
        top = fr + Z * 0.15
        swing = unit(rot(f, (0.55, -0.2, -1)))
        n_ = 9
        links = [top + swing * 0.62 * i for i in range(n_)]
        for i in range(n_ - 1):
            a, b = links[i], links[i + 1]
            nrm = rot(f, (0, 1, 0)) if i % 2 else rot(f, (1, 0, 0))
            sc.torus((a + b) / 2, unit(np.cross(b - a, nrm)) if np.linalg.norm(np.cross(b - a, nrm)) > 0.1 else nrm,
                     0.32, 0.08, Rv=0.22, colour=A["BRONZE"], sharp=1.0, k=0.03)
        w = links[-1] + swing * 1.4
        face = rot(f, (0.2, -1, 0))
        sc.capsule(links[-1], w, 0.12, None, A["BRONZE"], k=0.04)
        sc.cylinder(w, face, 1.35, 0.25, 0.12, A["BRONZE"], k=0.06)
        sc.cylinder(w + face * 0.05, face, 1.05, 0.26, 0.08, A["PLATE_DK"], k=0.04)
        key_sigil(sc, w + face * 0.32, face, up=-swing, size=0.75, colour=GLD, probe=False, mat="glow", ring=False)
        sc.octa(w + swing * 1.4, 0.45, 1.6, A["BRONZE"], k=0.04)
        hc = f.J["head"]
        u_, v_ = perp_frame(face)
        for i, col in enumerate((VIO, MAG)):  # spirals unwinding forward off the bob
            pts = [w + face * (0.35 + 0.22 * t) + (u_ * np.cos(t + i * np.pi) + v_ * np.sin(t + i * np.pi)) *
                   (0.5 + 0.28 * t) for t in np.linspace(0, 3.2 * np.pi, 40)]
            pts[0] = w + face * 0.1
            sc.chain(pts, [0.13] * len(pts), col, k=0.03, mat="glow")
        g = f.J["gripL"]
        pf = unit(rot(f, (0, -1, 0.15)))
        p1, p2 = perp_frame(pf)
        for i, col in enumerate((MAG, GLD)):  # and off the splayed palm
            pts = [g + pf * (0.2 + 0.25 * t) + (p1 * np.cos(t + i * np.pi) + p2 * np.sin(t + i * np.pi)) *
                   (0.15 + 0.22 * t) for t in np.linspace(0, 3.0 * np.pi, 36)]
            pts = [g - pf * 0.5] + pts
            sc.chain(pts, [0.12] * len(pts), col, k=0.03, mat="glow")
        with sc.detail(0.05):  # the visor slit burns violet
            for x in (-0.7, 0.0, 0.7):
                q = sc.surface(f.hp(x, -4, 0.15), unit(f.hp(0, 1, 0) - f.hp(0, 0, 0)), reach=5)
                if q is not None:
                    sc.sphere(q, 0.15, VIO, k=0.03, mat="glow")
    return f


def mag_lock(sc, f, ws=1.15, x=0.2):
    """The carbine clamped diagonally across the reactor pack. Returns nothing."""
    d = unit(rot(f, (1, 0.05, 0.75)))
    carbine(sc, f.t(x, 6.0, 20.4), d, rot(f, (0, 1, 0)), ws=ws)
    sc.box(f.t(x, 5.2, 20.4), (0.5, 0.6, 0.5), 0.1, A["BRONZE_DK"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))),
           k=0.05)


# ---------------------------------------------------------------- engineer
def power_wrench(sc, g, h, b, *a, **kw):
    with sc.scaled(MS, pivot=g):
        return _power_wrench(sc, g, h, b, *a, **kw)


def _power_wrench(sc, g, h, b, L=9.0):
    """Huge power wrench through the fist at g: a long banded shaft, an open jaw toward the end with a glowing
    servo collar, a counterweight below the fist."""
    h, b = unit(h), unit(b)
    b = unit(b - h * np.dot(b, h))
    s = np.cross(h, b)
    sc.capsule(g - h * 1.6, g + h * L, 0.32, 0.3, A["GUN"], k=0.04)
    sc.box(g - h * 1.9, (0.55, 0.55, 0.55), 0.15, A["BRONZE"], axes=(b, h), k=0.05)
    for t in (1.2, L * 0.5):
        sc.torus(g + h * t, h, 0.34, 0.1, colour=A["BRONZE"], sharp=1.0, k=0.02)
    c = g + h * (L - 0.4)
    sc.cylinder(c - h * 0.8, h, 0.6, 0.45, 0.12, A["PLATE"], k=0.05)
    sc.torus(c - h * 0.8, h, 0.62, 0.1, colour=A["VISOR"], k=0.02, mat="glow")
    sc.box(c + h * 0.5, (1.1, 0.7, 0.42), 0.18, A["BRONZE"], axes=(b, h), k=0.06)          # jaw block
    for e in (-1, 1):
        sc.box(c + h * 1.6 + b * e * 0.85, (0.32, 0.95, 0.4), 0.12, A["BRONZE"], axes=(b, h), k=0.05)  # jaws
        sc.box(c + h * 2.45 + b * e * 0.6, (0.3, 0.2, 0.4), 0.1, A["BRONZE_DK"], axes=(b, h), k=0.04)


def servo_arm(sc, root, pts, tool, tool_dir, kind, colour=None):
    """A segmented mechanical arm from root through pts, ending in a tool."""
    chain = [root] + list(pts)
    for a, b in zip(chain, chain[1:]):
        sc.capsule(a, b, 0.45, 0.38, colour or A["PLATE"], k=0.06)
        sc.sphere(b, 0.55, A["BRONZE_DK"], k=0.05)
    sc.sphere(root, 0.55, A["BRONZE_DK"], k=0.08)
    e = chain[-1]
    d = unit(tool_dir)
    u_, v_ = perp_frame(d)
    if kind == "claw":
        for a in (0, 2.1, 4.2):
            o = u_ * np.cos(a) + v_ * np.sin(a)
            sc.chain([e, e + d * 0.6 + o * 0.5, e + d * 1.3 + o * 0.2], [0.18, 0.14, 0.07], A["GUN_LT"], k=0.03)
    elif kind == "torch":
        sc.capsule(e, e + d * 1.6, 0.3, 0.14, A["GUN"], k=0.04)
        sc.sphere(e + d * 1.8, 0.28, A["CORE"], k=0.05, mat="glow")
        star_burst(sc, e + d * 1.85, A["VISOR"], count=9, r_in=0.2, r_out=1.2, rad=0.09, seed=3, min_z=-1.0)
    else:  # drill
        sc.cylinder(e + d * 0.3, d, 0.45, 0.3, 0.1, A["BRONZE"], k=0.04)
        sc.capsule(e + d * 0.6, e + d * 2.0, 0.3, 0.05, A["BLADE"], k=0.03, noise=(0.03, 10, 2))


def claw_arm(sc, root, elb, end, tgt, via=()):
    """A chunky two-segment servo arm (piston along the upper segment) ending in a three-fingered grabby claw
    closing on tgt. `via`: extra knuckle joints between root and elb (the arm bends round them)."""
    P, PD, G = A["PLATE"], A["PLATE_DK"], A["GUN"]
    sc.box(root, (0.7, 0.7, 0.7), 0.25, PD, k=0.1)
    for v in via:
        v = np.asarray(v, float)
        sc.capsule(root, v, 0.58, 0.55, P, k=0.08)
        sc.sphere(v, 0.68, A["BRONZE"], k=0.06)
        root = v
    sc.capsule(root, elb, 0.55, 0.45, P, k=0.08)
    sc.capsule(root + (elb - root) * 0.2 + Z * 0.5, elb - (elb - root) * 0.25 + Z * 0.45, 0.2, None, G, k=0.04)  # piston
    sc.sphere(elb, 0.65, A["BRONZE"], k=0.06)
    sc.capsule(elb, end, 0.45, 0.38, P, k=0.08)
    sc.sphere(end, 0.55, A["BRONZE"], k=0.06)
    d = unit(tgt - end)
    u_, v_ = perp_frame(d)
    sc.cylinder(end + d * 0.4, d, 0.55, 0.3, 0.1, PD, k=0.05)                                        # wrist
    for a in (0.0, 2.1, 4.2):
        o = u_ * np.cos(a) + v_ * np.sin(a)
        k1 = end + d * 0.7 + o * 0.45
        k2 = k1 + d * 0.8 + o * 0.45
        k3 = k2 + d * 0.7 - o * 0.35
        sc.chain([k1, k2, k3], [0.24, 0.2, 0.12], G, k=0.04)


def repair_bot(sc, c, yaw=0.6):
    """A small boxy servitor drone, downed on its side on the base, a panel open on its back (base part)."""
    with sc.part("base"):
        c = np.asarray(c, float)
        X_ = np.array([np.cos(yaw), np.sin(yaw), 0.0])
        Y_ = np.cross(Z, X_)
        sc.box(c, (1.4, 1.1, 0.9), 0.35, A["PLATE_DK"], axes=(X_, Y_), k=0.1)
        sc.box(c + Z * 0.85, (0.9, 0.7, 0.08), 0.05, "#141414", axes=(X_, Y_), k=0.03)              # open panel
        sc.box(c + Z * 1.25 + Y_ * 0.85, (0.9, 0.08, 0.6), 0.05, A["PLATE"], axes=(X_, Y_), k=0.03)  # lid propped up
        for i in range(3):
            sc.capsule(c + Z * 0.85 + X_ * (-0.5 + 0.5 * i), c + Z * 1.3 + X_ * (-0.3 + 0.5 * i) - Y_ * 0.4, 0.08,
                       None, ("#b03a2a", "#3a6ab0", A["BRONZE"])[i], k=0.02)
        sc.cylinder(c - Y_ * 1.15 + Z * 0.1, -Y_, 0.5, 0.15, 0.05, A["BRONZE"], k=0.03)
        sc.sphere(c - Y_ * 1.3 + Z * 0.1, 0.32, "#3a2a10", k=0.02)
        for e in (-1, 1):  # stubby rotor arms
            sc.capsule(c + X_ * e * 1.2, c + X_ * e * 2.2 + Z * 0.3, 0.2, None, A["GUN"], k=0.04)
            sc.cylinder(c + X_ * e * 2.3 + Z * 0.4, Z, 0.9, 0.08, 0.04, A["GUN_LT"], k=0.03)
    return c + Z * 0.9


def pa_engineer(sc):
    """Forge-tech stooped over a downed servitor drone: a huge power wrench in the right hand, three servo arms
    from the pack (claw, welding torch, drill) reaching over his shoulders, the carbine mag-locked behind."""
    seed = 25
    bot = repair_bot(sc, (-0.8, -6.6, 4.1), yaw=0.3)
    with suit(sc, seed, BRACED, drop=1.6, lean=0.32, twist=0.25, head_turn=-0.1, head_tilt=0.4) as f:
        tgt = bot / PS + np.array([0, 0, 3.0 * (1 - 1 / PS)])  # drone point in the suit's unscaled frame
        g0 = f.J["shoulderR"] + rot(f, (0.4, -3.2, -3.6))
        h = unit(tgt + Z * 2.2 - g0)
        side = unit(np.cross(h, Z))
        mr.grip_on(f, R, g0, h, -side, pole=(-1, 0.4, -0.6))
        mr.grip_on(f, L, g0 + h * 2.6, h, side, pole=(1, 0.4, -0.6))
        power_wrench(sc, f.J["gripR"], h, side, L=7.6)
        finish(sc, f, stacks=False, tabard=False)
        mag_lock(sc, f, x=0.0)
        for x in (-1, 1):  # two heavy grabby-claw arms swung round the sides of the body, clamping the drone
            root = f.t(x * 2.4, 4.0, 20.6)                     # out of the pack's flanks, under the pauldrons
            via = [f.t(x * 5.6, 1.4, 17.4)]                    # a knuckle out wide beside the hip
            elb = np.array([x * 5.3, -4.6, 11.4])              # swung forward, clear of the thighs
            end = tgt + np.array([x * 2.3, 0.2, 1.4])
            claw_arm(sc, root, elb, end, tgt + Z * 0.6, via=via)
    return f


# ---------------------------------------------------------------- magic and faith
ARC, ARC_LT = "#46f0c8", "#d8fff2"
HOLY, HOLY_LT = "#ffd36b", "#fff1b8"


def tome(sc, c, n, up, w=1.6, h=2.1, colour=None):
    """A heavy open book, its pages toward n."""
    n, up = unit(n), unit(up)
    x = np.cross(up, n)
    colour = colour or A["CLOTH"]
    for e in (-1, 1):
        q = c + x * e * w * 0.5 - n * 0.1 * abs(e)
        sc.box(q, (w * 0.5, 0.08, h * 0.5), 0.04, colour, axes=(unit(x + n * e * 0.18), unit(n - x * e * 0.18)), k=0.04)
        sc.box(q + n * 0.16, (w * 0.46, 0.1, h * 0.46), 0.03, "#e2d8bc", axes=(unit(x + n * e * 0.18),
                                                                              unit(n - x * e * 0.18)), k=0.03)
    sc.capsule(c - up * h * 0.5 - n * 0.1, c + up * h * 0.5 - n * 0.1, 0.16, None, A["BRONZE"], k=0.03)


def pa_arcanist(sc):
    """Lorekeeper: a chained tome open in the left hand, the right gauntlet thrust forward hurling a lopsided sheaf
    of violet arcane bolts, more of the magic coiling up the whole right arm from the shoulder to the palm; a black
    cowl over the helm and a long tabard."""
    seed = 16
    VIO, VIO_LT = "#9a4cff", "#ead8ff"  # his magic burns violet
    with suit(sc, seed, LUNGE, drop=1.2, lean=0.12, twist=-0.35, head_turn=0.15, head_tilt=0.05) as f:
        sc.material("glow", VIO, VIO_LT)
        place_hand(f, R, f.J["shoulderR"] + rot(f, (0.6, -6.0, 0.8)), rot(f, (0, -1, 0.1)), rot(f, (0, -1, 0.2)),
                   "open", pole=(-1, 0.3, -0.7))
        place_hand(f, L, f.J["shoulderL"] + rot(f, (0.4, -3.4, -2.6)), rot(f, (-0.4, -0.5, 0.6)), (0, 0, 1), "open",
                   pole=(1, 0.3, -0.7))
        finish(sc, f)
        hc = f.J["head"]
        g = f.J["gripL"]
        n = unit(rot(f, (-0.2, -0.6, 0.8)))
        tome(sc, g + n * 0.4, n, unit(rot(f, (0, 1, 0.5))))
        sc.chain([g, f.J["hipL"] + rot(f, (0.8, -1.0, -1.0)), f.t(1.6, -1.4, 17.2)], [0.1] * 3, A["BRONZE"], k=0.05)
        gr = f.J["gripR"]
        fw = rot(f, (0, -1, 0.1))
        # two ribbons of the magic spiralling up the right arm, shoulder to wrist: each probed onto the plate and lifted
        # off it in loops, dipping back to touch the armour every half turn so nothing floats
        rng = np.random.default_rng(seed)
        segs = [(f.J["shoulderR"], f.J["elbowR"]), (f.J["elbowR"], f.J["wristR"])]
        for k_, ph in enumerate((0.0, np.pi)):
            pts, rads = [], []
            for si, (a0, a1) in enumerate(segs):
                ax = unit(a1 - a0)
                uu, vv = perp_frame(ax)
                for t in np.linspace(0.0 if si == 0 else 0.1, 1.0, 9):
                    ang = ph + (si + t) * 2.6 * np.pi
                    o = uu * np.cos(ang) + vv * np.sin(ang)
                    c = a0 + (a1 - a0) * t
                    q = sc.surface(c + o * 4.0, -o, reach=4.5)
                    if q is None:
                        continue
                    lift = 0.05 + 0.55 * abs(np.sin((si + t) * 2.6 * np.pi * 2)) + rng.uniform(0, 0.1)
                    pts.append(q + o * lift)
                    rads.append(0.17 - 0.04 * (si + t) / 2)
            if len(pts) > 2:
                sc.chain(pts, rads, VIO if k_ == 0 else VIO_LT, k=0.06, sharp=1.0, mat="glow")
        sc.sphere(gr + fw * 0.6, 0.55, VIO_LT, k=0.1, sharp=0.6, mat="glow")
        thrust_rays(sc, gr + fw * 0.4, fw, VIO, count=10, length=5.0, spread=0.6, bias=rot(f, (0.2, 0, 0.15)),
                    seed=seed, rad=0.17)
        for j in range(4):
            q = g + n * 0.45
            wisp(sc, q, q + unit(n + rot(f, ((j - 1.5) * 0.4, 0, 0.3))) * 2.4, VIO, seed=30 + j, curl=0.4, r0=0.12,
                 r1=0.08)
    return f


def key_staff(sc, g, top_z, colour=None, r=0.28):
    """A tall olive-shod staff through g, crowned with a great key (bow ring up top, bit to one side)."""
    colour = colour or A["GUN"]
    lo, hi = np.array([g[0], g[1], 3.3]), np.array([g[0], g[1], top_z])
    sc.capsule(lo, hi, r, r * 0.9, colour, k=0.04)
    for z in (g[2] + 1.2, g[2] - 1.2, top_z - 3.4):
        sc.torus(np.array([g[0], g[1], z]), Z, r + 0.05, 0.09, colour=A["BRONZE"], sharp=1.0, k=0.02)
    sc.torus(hi + Z * 1.5, (0, 1, 0), 1.3, 0.3, colour=A["BRONZE"], sharp=1.0, k=0.05)
    sc.capsule(hi - Z * 3.2, hi + Z * 0.3, r * 1.2, None, A["BRONZE"], k=0.05)
    for t, w in ((2.9, 1.1), (2.0, 0.8)):
        sc.box(hi - Z * t + np.array([0.3 + w * 0.5, 0, 0]), (w * 0.5, 0.22, 0.3), 0.08, A["BRONZE"], k=0.05)
    return hi + Z * 1.5


def pa_chaplain(sc):
    """War-priest in a olive-masked helm and a long black surplice over the plate, the great key-staff planted in the
    left hand, the right gauntlet raised in benediction with a burst of gold light."""
    seed = 17
    with suit(sc, seed, POISED, drop=0.4, lean=-0.04, twist=0.15, head_turn=-0.1, head_tilt=-0.12) as f:
        sc.material("glow", HOLY, HOLY_LT)
        mr.grip_on(f, L, f.J["shoulderL"] + rot(f, (1.6, -2.4, 0.2)), (0.03, -0.05, 1), rot(f, (-1, 0, 0)),
                   pole=(1, 0.3, -1))
        place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.9, -3.2, 4.2)), (0, -0.1, 1), (0, -1, 0.1), "open",
                   pole=(-1, 0.3, -0.6))
        w = f.J["pelvis"]
        tc = f.t(0, 0.15, 18.0)
        sc.cone(w[0], w[1] + 0.4, 3.6, tc[2], 4.3, 2.3 * f.w, A["CLOTH"], folds=8, famp=0.35, shell=0.22, expo=0.8,
                squash=1.2, k=0.5, lean=(tc[0] - w[0], tc[1] - w[1] - 0.4),
                clip=(unit(rot(f, (0, -1, -0.15))), f.t(0, -1.6, 10)), clipk=0.2)
        finish(sc, f, helm_kind="mask", tabard=False)
        key_sigil(sc, f.t(0, -6, 12.5), rot(f, (0, -1, 0)), size=0.9, disc=A["CLOTH"])
        key_staff(sc, f.J["gripL"], 36.0)
        c = f.J["gripR"] + rot(f, (0, -0.8, 0.8))
        sc.sphere(c, 0.5, HOLY_LT, k=0.1, sharp=0.6, mat="glow")
        star_burst(sc, c, HOLY, count=16, r_in=0.5, r_out=2.4, rad=0.13, seed=21, min_z=-0.6)
    return f


def war_horn(sc, mouth, d, up, L=9.0):
    """A great olive war-horn from the mouthpiece along d, curving up into a wide bell."""
    d, up = unit(d), unit(up)
    pts = [mouth + d * L * t + up * (2.6 * t ** 2.2) for t in np.linspace(0, 1, 9)]
    rads = [0.22 + 0.5 * t ** 1.6 for t in np.linspace(0, 1, 9)]
    sc.chain(pts, rads, A["BRONZE"], k=0.1)
    tip, prev = pts[-1], pts[-2]
    bd = unit(tip - prev)
    sc.cylinder(tip + bd * 0.4, bd, 1.6, 0.45, 0.2, A["BRONZE"], k=0.15, shell=0.18)
    sc.torus(tip + bd * 0.85, bd, 1.6, 0.16, colour=A["BRONZE_DK"], k=0.04)
    sc.cylinder(tip + bd * 0.5, bd, 1.35, 0.3, 0.05, "#2a1e10", k=0.04)
    for t in (0.25, 0.55):
        p = mouth + d * L * t + up * (2.6 * t ** 2.2)
        sc.torus(p, d, 0.35 + 0.5 * t ** 1.6, 0.1, colour=A["PLATE"], k=0.03)
    key_sigil(sc, pts[5] + up * 0.9, up, up=d, size=0.4, probe=True)
    return pts


def war_guitar(sc, gb, nd, n, L=7.2):
    """Angular armoured war-guitar: a faceted body with an olive bevel and an orange chevron, a long neck along nd
    to a blocky headstock, cyan-lit strings. n: the face's normal."""
    nd = unit(nd)
    n = unit(n - nd * np.dot(n, nd))
    w = np.cross(nd, n)
    ax = (w, nd)
    sc.box(gb, (1.55, 1.2, 0.35), 0.35, A["PLATE_DK"], axes=ax, k=0.1)                                 # body
    sc.box(gb - nd * 0.9 + w * 0.9, (0.6, 0.7, 0.33), 0.25, A["PLATE_DK"], axes=(unit(w + nd * 0.6), nd), k=0.1)
    sc.box(gb + n * 0.3, (1.25, 0.95, 0.06), 0.25, A["BRONZE"], axes=ax, k=0.05)                       # bevel face
    with sc.detail(0.06):
        for e in (-1, 1):
            sc.box(gb + n * 0.4 - nd * 0.55 + w * e * 0.45, (0.5, 0.07, 0.03), 0.02, A["CHEV"],
                   axes=(unit(w * e + nd * 0.5), n), k=0.02, sharp=1.0, mat="glow")
    sc.box(gb + n * 0.42 + nd * 0.3, (0.6, 0.12, 0.05), 0.03, A["GUN"], axes=ax, k=0.02)               # bridge
    top = gb + nd * (L + 0.8)
    sc.box((gb + top) / 2 + nd * 0.4, (0.32, L / 2, 0.24), 0.1, A["GUN"], axes=ax, k=0.04)            # neck
    sc.box(top + nd * 0.7, (0.55, 0.8, 0.26), 0.15, A["PLATE"], axes=ax, k=0.05)                       # headstock
    with sc.detail(0.05):
        for e in (-0.18, -0.06, 0.06, 0.18):  # strings
            sc.capsule(gb + n * 0.45 + nd * 0.3 + w * e, top + n * 0.25 + w * e * 0.6, 0.06, None, A["CORE"],
                       k=0.01, mat="glow")
    return top


def pa_bard(sc):
    """War-singer of the company: a heavy armoured war-guitar slung across the plate, the right gauntlet raking
    the cyan strings, the left hand high on the neck, an amplifier stack bolted to the reactor pack; helm thrown
    back, a crest of white horsehair."""
    seed = 18
    with suit(sc, seed, STRIDE, drop=0.9, lean=-0.12, twist=0.3, head_turn=-0.2, head_tilt=-0.3) as f:
        nd = unit(rot(f, (1.0, -0.35, 0.6)))
        n = rot(f, (0, -1, 0.15))
        gb = f.t(-0.9, -3.8, 18.4)
        place_hand(f, R, gb + rot(f, (0.1, -0.85, 0.5)), unit(rot(f, (0.25, 0.1, -1))), rot(f, (0, 1, 0)), "relaxed",
                   pole=(-1, 0.5, -0.4))
        mr.grip_on(f, L, gb + nd * 6.0 - rot(f, (0, 0.05, 0)), nd, rot(f, (0, -0.3, 1)), pole=(1, 0.2, -1))
        finish(sc, f, crest="#e8e2d0", stacks=False)
        war_guitar(sc, gb, nd, n)
        sc.chain([gb - nd * 1.3 + rot(f, (0, 0.2, 0)), f.t(-2.6, 0.5, 18.4), f.t(-2.2, 2.2, 22.0)], [0.16] * 3,
                 A["LEATHER"], k=0.06)                                                                   # strap
        sc.chain([gb + nd * 1.6, f.t(1.4, -2.6, 24.6), f.t(1.6, 0.4, 26.0)], [0.16] * 3, A["LEATHER"], k=0.06)
        X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
        for x in (-1, 1):  # the amp: twin speaker cabs on the pack
            c = f.t(x * 1.5, 4.6, 24.4)
            sc.box(c, (1.05, 0.8, 1.0), 0.2, A["PLATE_DK"], axes=(X, Y), k=0.1)
            sc.cylinder(c + Y * 0.8, Y, 0.75, 0.08, 0.05, A["GUN"], k=0.03)
            sc.cylinder(c + Y * 0.85, Y, 0.3, 0.06, 0.03, A["GUN_LT"], k=0.02)
    return f


def electric_clarinet(sc, mouth, d, front, L=9.0):
    """Armoured electric clarinet from the mouthpiece along d: a black beak, a gunmetal body in olive-banded
    joints, cyan-lit key pads down the front, a flared olive bell with a glowing pickup ring and a jack socket.
    Returns the bell's jack point."""
    d = unit(d)
    front = unit(front - d * np.dot(front, d))
    side = np.cross(d, front)
    sc.capsule(mouth - d * 0.2, mouth + d * 1.0, 0.16, 0.3, "#151617", k=0.05)                       # mouthpiece
    sc.cylinder(mouth + d * 1.25, d, 0.4, 0.25, 0.08, A["BRONZE"], k=0.03)                            # barrel ring
    sc.capsule(mouth + d * 1.3, mouth + d * (L - 1.6), 0.36, 0.42, A["GUN"], k=0.05)                  # body
    for t in (0.35, 0.62):
        sc.torus(mouth + d * L * t, d, 0.44, 0.1, colour=A["BRONZE"], sharp=1.0, k=0.02)             # joints
    with sc.detail(0.05):
        for i, t in enumerate(np.linspace(0.22, 0.78, 7)):  # key pads, every other one lit
            p = mouth + d * L * t + front * 0.38 + side * (0.12 if i % 2 else -0.12)
            sc.cylinder(p, front, 0.16, 0.06, 0.03, A["CORE"] if i % 2 == 0 else A["GUN_LT"], k=0.02,
                        mat="glow" if i % 2 == 0 else None)
        sc.capsule(mouth + d * L * 0.25 + side * 0.4, mouth + d * L * 0.7 + side * 0.42, 0.07, None, A["GUN_LT"],
                   k=0.02)                                                                            # key rod
    b0 = mouth + d * (L - 1.7)
    sc.cylinder(b0 + d * 0.8, d, 0.75, 0.8, 0.2, A["BRONZE"], k=0.25)                                 # bell flare
    sc.cylinder(b0 + d * 1.45, d, 1.15, 0.25, 0.12, A["BRONZE"], k=0.1)
    sc.cylinder(b0 + d * 1.7, d, 0.8, 0.3, 0.05, None, op="s", k=0.05)
    sc.torus(b0 + d * 1.2, d, 0.98, 0.09, colour=A["CORE"], k=0.02, sharp=1.0, mat="glow")         # pickup ring
    jack = b0 + d * 0.6 + side * 0.85
    sc.cylinder(jack, side, 0.2, 0.15, 0.04, A["GUN_LT"], k=0.02)
    return jack


def pa_bard_b(sc):
    """The company's second war-singer, on an armoured electric clarinet: leaning back into a long wailing note,
    helm tipped up, the clarinet's beak plugged into the jaw guard, both gauntlets working the cyan-lit keys; a
    coiled lead from the bell to a twin-horn loudspeaker bolted to the reactor pack; an orange horsehair crest."""
    seed = 21
    with suit(sc, seed, BRACED, drop=0.9, lean=-0.18, twist=-0.25, head_turn=0.15, head_tilt=-0.35) as f:
        X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
        mouth = f.hp(0, -2.35, -1.0)
        d = unit(rot(f, (0.08, -0.6, -1.0)))
        front = rot(f, (0, -1, 0.4))
        mr.grip_on(f, L, mouth + d * 3.0 + Y * 0.45, d, rot(f, (0.2, -1, 0)), pole=(1, 0.3, -1))
        mr.grip_on(f, R, mouth + d * 6.2 + Y * 0.45, d, rot(f, (-0.2, -1, 0)), pole=(-1, 0.3, -1))
        finish(sc, f, crest=A["ACC"], stacks=False)
        jack = electric_clarinet(sc, mouth, d, front, L=12.6)
        for x in (-1, 1):  # twin loudspeaker horns on the pack, flaring up and out
            c = f.t(x * 1.4, 4.7, 24.0)
            sc.box(c, (0.9, 0.8, 0.9), 0.2, A["PLATE_DK"], axes=(X, Y), k=0.1)
            hd = unit(X * x * 0.6 + Z * 1.0 + Y * 0.3)
            sc.cylinder(c + hd * 0.9, hd, 0.45, 0.6, 0.1, A["GUN"], k=0.08)
            sc.cylinder(c + hd * 1.9, hd, 1.2, 0.45, 0.15, A["BRONZE"], k=0.2)
            sc.cylinder(c + hd * 2.15, hd, 0.95, 0.35, 0.04, None, op="s", k=0.05)
            sc.torus(c + hd * 2.2, hd, 1.15, 0.08, colour=A["CORE"], k=0.02, sharp=1.0, mat="glow")
        rng = np.random.default_rng(seed)  # the coiled lead from the bell round the hip to the pack
        pts = [jack, jack + X * 0.6 - Z * 0.8]
        for t in np.linspace(0, 1, 7):
            a = t * 2 * np.pi * 2.5
            p = f.t(-2.6 - 0.3 * t, -0.5 + 4.2 * t, 16.0 + 5.0 * t) + (X * np.cos(a) + Z * np.sin(a)) * 0.35
            pts.append(p + rng.normal(0, 0.05, 3))
        pts.append(f.t(-1.4, 4.4, 22.4))
        sc.chain(pts, [0.12] * len(pts), "#151617", k=0.05)
    return f


def pa_druid(sc):
    """A warden the wood has claimed: moss heavy on the pauldrons, ivy up the greaves and across the breastplate,
    roots from the boots into the ground, a sapling breaking out of a vent stack, the visor slit and an open palm
    glowing green; the old power axe has rooted and leafed where he planted it."""
    import druids as dr
    seed = 19
    with suit(sc, seed, POISED, drop=0.5, lean=0.04, twist=-0.25, head_turn=0.3, head_tilt=0.1) as f:
        dr.materials(sc)
        GLOW = "#b8ffa0"
        sc.material("glow", GLOW)
        gs = f.J["shoulderR"] + rot(f, (-1.8, -2.4, -1.5))
        mr.grip_on(f, R, gs, (-0.03, -0.05, 1), rot(f, (1, 0, 0)), pole=(-1, 0.3, -1))
        place_hand(f, L, f.J["shoulderL"] + rot(f, (0.6, -4.6, -1.0)), rot(f, (0.1, -0.6, 0.8)), (0, 0, 1), "open",
                   pole=(1, 0.3, -1))
        finish(sc, f)
        rng = np.random.default_rng(seed)
        g = f.J["gripR"]
        lo = np.array([g[0], g[1], 3.2])
        power_axe(sc, lo + Z * 1.2, Z, rot(f, (-1, 0, 0)), L=g[2] + 1.0, below=1.0)
        for i, (z, a) in enumerate(((g[2] + 3.0, 0.5), (g[2] + 4.5, 2.4), (g[2] + 5.5, 4.0))):
            p0 = np.array([g[0], g[1], z])
            dd = np.array([np.cos(a), np.sin(a), 0.9])
            dr.vine(sc, [p0, p0 + dd * 1.2, p0 + dd * 2.4 + Z * 0.3], r=0.13, rng=rng, size=0.8, start=1)
        for k_ in range(3):
            a = k_ * 2.1 + 0.4
            dr.vine(sc, [lo + Z * 1.0, lo + np.array([np.cos(a), np.sin(a), 0.2]), lo + np.array([np.cos(a) * 2, np.sin(a) * 2, -0.1])],
                    r=0.2, colour=dr.ROOT, rng=rng, leaves=dr.LEAVES, every=3, size=0.5)
        for sd in (R, L):
            kn, an = f.J["knee" + sd], f.J["ankle" + sd]
            dr.wrap_vine(sc, an + Z * -0.4, kn + Z * 0.6, 1.35, turns=1.2, phase=rng.uniform(0, 6), rng=rng, size=0.6,
                         every=2)
            for k_ in range(2):
                a = rng.uniform(0, 2 * np.pi)
                p0 = an + Z * -0.6
                sc.chain([p0, p0 + np.array([np.cos(a) * 1.8, np.sin(a) * 1.8, -0.6]),
                          np.array([an[0] + np.cos(a) * 3.0, an[1] + np.sin(a) * 3.0, 3.05])], [0.26, 0.2, 0.13],
                         dr.ROOT, k=0.06)
        spots = [(f.J["shoulder" + sd] + np.array([sgn(sd) * 1.0, 0, 4]), (0, 0, -1)) for sd in (R, L)]
        spots += [(f.t(x, -6, z), rot(f, (0, 1, 0))) for x, z in ((-1.4, 22.5), (1.0, 20.0), (-0.6, 18.4))]
        dr.moss(sc, spots, rng, size=0.85, hang=0.9)
        pts = []
        for t in np.linspace(0, 1, 9):
            q = sc.surface(f.t(-2.0 + 3.8 * t, -6, 18.6 + 4.2 * t + 0.4 * np.sin(t * 7)), rot(f, (0, 1, 0)))
            if q is not None:
                pts.append(q + rot(f, (0, -0.1, 0)))
        if len(pts) > 2:
            dr.vine(sc, pts, r=0.14, rng=rng, outs=[rot(f, (0, -1, 0))] * len(pts), size=0.65)
        st = f.t(1.85, 3.7, 25.4)  # sapling from the left vent stack
        dr.vine(sc, [st, st + np.array([0.3, 0.4, 2.0]), st + np.array([0.9, 0.6, 4.0]), st + np.array([1.2, 1.2, 5.4])],
                r=0.22, colour=dr.OAK, rng=rng, size=0.9)
        # antlers of living oak forking up out of the helm, leafing at the tips
        hc = f.J["head"]
        hfw = unit(f.hp(0, -1, 0) - hc)
        for s_ in (-1, 1):
            p_out = f.hp(s_ * 4.0, 0.1, 0.9)
            q = sc.surface(p_out, unit(hc - p_out), reach=5)
            if q is None:
                continue
            o = unit(f.hp(s_ * 1, 0, 0) - hc)
            a0 = q - o * 0.25
            a1 = a0 + o * 0.9 + Z * 0.7
            a2 = a1 + o * 0.45 + Z * 1.3 - hfw * 0.15
            a3 = a2 + o * 0.1 + Z * 1.2 - hfw * 0.35
            sc.chain([a0, a1, a2, a3], [0.27, 0.22, 0.17, 0.09], dr.OAK, k=0.08, noise=(0.02, 9, 1))
            for b0, b1 in ((a1, a1 + o * 0.2 + Z * 0.8 + hfw * 0.7), (a2, a2 + o * 0.85 + Z * 0.55)):  # tines
                sc.chain([b0, (b0 + b1) / 2 + Z * 0.1, b1], [0.17, 0.12, 0.07], dr.OAK, k=0.06)
                dr.leaf(sc, b1, unit(b1 - b0 + Z * 0.5), np.cross(unit(b1 - b0), Z) + 0.01, 0.55, dr.LEAF_LT)
            dr.leaf(sc, a3, unit(a3 - a2), np.cross(unit(a3 - a2), o) + 0.01, 0.6, dr.LEAF)
        # a crow perched on the mossy right pauldron, looking out past the axe
        q = sc.surface(f.J["shoulderR"] + np.array([-1.0, 0.3, 4.0]), (0, 0, -1), reach=8)
        if q is not None:
            dr.crow(sc, q - Z * 0.15, rot(f, (-1, -0.45, 0)), s=0.62)
        # red-capped toadstools in the moss on the left pauldron
        q = sc.surface(f.J["shoulderL"] + np.array([1.2, 0.5, 4.0]), (0, 0, -1), reach=8)
        if q is not None:
            dr.shroom(sc, q, (0.25, 0.1, 1), h=0.7, r=0.42, spots="#f0e8d8")
            dr.shroom(sc, q + rot(f, (0.45, 0.4, 0)), (0.5, 0.2, 1), h=0.45, r=0.28, spots="#f0e8d8")
        # shelf fungi stepping up the axe haft
        for z, a in ((g[2] - 6.2, 0.3), (g[2] - 5.4, 1.9), (g[2] - 3.4, 0.9)):
            dd = np.array([np.cos(a), -np.sin(a) * 0.6 - 0.4, 0])
            q = sc.surface(np.array([g[0], g[1], z]) + dd * 3.0, -dd, reach=4)
            if q is not None:
                dr.bracket(sc, q, dd, w=0.6)
        # on the belt: a bronze sickle hung on the left hip, a bunch of mistletoe tied on the right
        fw = rot(f, (0, -1, 0))
        q = sc.surface(f.t(2.4, -6, 16.4), -fw, reach=7)
        if q is not None:
            side = rot(f, (1, 0, 0))
            h0 = q + fw * 0.3
            sc.capsule(h0 + Z * 0.15, h0 - Z * 1.5, 0.2, 0.18, dr.OAK_DK, k=0.04)
            sc.torus(h0 - Z * 1.55, fw, 0.18, 0.07, colour="#8a6a3a", k=0.02, mat="metal")
            cc = h0 + side * 1.2 + Z * 0.2
            arc = [cc + side * np.cos(t) * 1.2 + Z * np.sin(t) * 1.2 + fw * 0.1 for t in np.linspace(np.pi, 0.25, 9)]
            sc.chain(arc, list(np.linspace(0.2, 0.05, 9)), "#8a6a3a", k=0.03, mat="metal")  # old bronze
        q = sc.surface(f.t(-2.3, -6, 16.6), -fw, reach=7)
        if q is not None:
            sc.torus(q + fw * 0.05, fw, 0.3, 0.08, colour=dr.ROOT, k=0.02)  # twine tie
            dr.mistletoe(sc, q + fw * 0.2 - Z * 0.3, unit(fw - Z * 0.8), rng, n=7, reach=1.2)
        # a leafy vine twining up the axe haft from the roots to above his fist
        hz0, hz1 = lo[2] + 1.3, g[2] + 3.2
        dr.wrap_vine(sc, np.array([g[0], g[1], hz0]), np.array([g[0], g[1], hz1]), 0.42, turns=3.2, phase=0.8,
                     rng=rng, n=30, r=0.13, size=0.55, every=2)
        # a heavy slab pistol holstered on the outside of the left thigh, grip raked back for the draw
        hip, kn = f.J["hipL"], f.J["kneeL"]
        ax_ = unit(kn - hip)
        o = rot(f, (1, 0, 0))
        o = unit(o - ax_ * np.dot(o, ax_))
        mid = hip + (kn - hip) * 0.42
        q = sc.surface(mid + o * 5, -o, reach=6)
        if q is not None:
            back = unit(np.cross(ax_, o))
            back = back if np.dot(back, rot(f, (0, 1, 0))) > 0 else -back
            ws_ = 1.4
            hc = q + o * 0.5 + ax_ * 0.2
            sc.box(hc, (0.55, 0.62, 1.55), 0.18, A["LEATHER"], axes=(o, back), k=0.08)            # holster
            sc.box(hc + o * 0.5 + ax_ * 0.4, (0.08, 0.35, 0.5), 0.05, A["LEATHER"], axes=(o, back), k=0.04)  # flap
            gp = hc - ax_ * 0.25 - (back * 0.75 + ax_ * 0.75) * ws_
            pistol(sc, gp, back, ax_, ws=ws_)
            rr = np.linalg.norm((q - mid) - ax_ * np.dot(q - mid, ax_)) + 0.12
            for t in (0.2, 0.62):  # thigh straps
                sc.torus(hip + (kn - hip) * t, ax_, rr, 0.13, colour=A["LEATHER"], k=0.04)
        w = f.J["gripL"]
        c = w + np.array([0, -0.3, 1.0])
        sc.sphere(c, 0.6, GLOW, k=0.15, sharp=0.6, mat="glow")
        sc.capsule(w, c, 0.22, 0.3, GLOW, k=0.1, mat="glow")
        for i in range(5):
            dd = unit(np.array([np.cos(i * 1.3), np.sin(i * 1.3) - 0.4, 1.2]))
            dr.leaf(sc, c + dd * 0.55, dd, np.cross(dd, Z) + 0.01, 0.7, dr.LEAF_LT, mat="glow")
        with sc.detail(0.05):
            for x in (-0.6, 0.0, 0.6):
                q = sc.surface(f.hp(x, -4, 0.15), unit(f.hp(0, 1, 0) - f.hp(0, 0, 0)), reach=5)
                if q is not None:
                    sc.sphere(q, 0.15, GLOW, k=0.03, mat="glow")
    return f


def pa_martial(sc):
    """Close-combat master, empty-handed: a driving straight punch, the right gauntlet's power field crackling
    orange, the other fist chorangeed at the hip; the power sword stays sheathed across the pack."""
    seed = 20
    with suit(sc, seed, LUNGE, drop=1.9, lean=0.22, twist=-0.55, head_turn=0.4, head_tilt=0.1) as f:
        place_hand(f, R, f.J["shoulderR"] + rot(f, (1.2, -6.4, -0.2)), rot(f, (0.1, -1, 0)), rot(f, (1, 0, 0)), "fist",
                   pole=(-1, 0.5, -0.5))
        place_hand(f, L, f.J["hipL"] + rot(f, (0.4, 0.2, 2.4)), rot(f, (0, -1, 0)), rot(f, (0, 0, 1)), "fist",
                   pole=(1, 1, -0.3))
        finish(sc, f)
        g = f.J["gripR"]
        b = unit(g - f.J["wristR"])
        u_, _ = perp_frame(b)
        sc.box(f.J["wristR"] + b * 0.6 + Z * 0.55, (0.75, 0.8, 0.3), 0.2, A["BRONZE"], axes=(u_, b), k=0.08)  # knuckle plate
        star_burst(sc, g + b * 0.9, A["CORE"], count=12, r_in=0.4, r_out=1.8, rad=0.1, seed=seed, min_z=-1.0)
        X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
        top = f.t(-2.4, 5.2, 25.2)
        dd = unit(rot(f, (1, 0.1, -1.1)))
        sc.capsule(top + dd * 0.3, top + dd * 9.0, 0.55, 0.45, A["CLOTH"], k=0.06)                     # scabbard
        sc.torus(top + dd * 8.4, dd, 0.55, 0.12, colour=A["BRONZE"], sharp=1.0, k=0.03)
        power_sword(sc, top - dd * 1.0, -dd, X, L=0.6)                                                   # hilt only
    return f


def _device(layout, x, y, w, h):
    """The banner's painted device at (x, y) mm from the banner's centre (y up): a colour hex or None.
    Each colour scheme has its own layout; the hexes still pass through that scheme's colour rules."""
    OL, AC = A["PLATE_LT"], A["ACC"]
    if min(x + w / 2, w / 2 - x, y + h / 2, h / 2 - y) < 0.62:  # the border, all round
        return OL
    r = np.hypot(x, y - 1.0)
    if layout == "glacier":  # a six-armed frost star over a ringed boss, two bars along the foot
        a = np.arctan2(y - 1.0, x)
        arm = np.abs(((a + np.pi / 2) % (np.pi / 3)) - np.pi / 6)  # angular distance to the nearest arm
        if r < 3.3 and r * np.sin(arm) < 0.3 * (1 - r / 3.6) + 0.06:
            return AC
        if 0.85 < r < 1.15 or r < 0.45:
            return OL
        if abs(abs(r * np.sin(arm)) - 0.75) < 0.14 and 1.5 < r < 2.3:  # side-branches on each arm
            return AC
        if -5.0 < y < -4.4 or -3.9 < y < -3.5:
            return OL if abs(x) < 3.6 else None
        return None
    if layout == "oathsworn":  # an ivory chief across the top, two keys crossed in saltire under it
        if y > h / 2 - 3.0:
            return OL
        for s_ in (-1, 1):
            c, sn = np.cos(s_ * 0.7), np.sin(s_ * 0.7)
            ux, uy = c * x + sn * (y + 0.8), -sn * x + c * (y + 0.8)  # along each key
            if abs(ux) < 0.22 and -2.9 < uy < 1.9:
                return AC
            if abs(np.hypot(ux, uy - 2.55) - 0.68) < 0.2:
                return AC
            if -2.85 < uy < -2.2 and 0.0 < ux * s_ < 0.85 or -2.05 < uy < -1.6 and 0.0 < ux * s_ < 0.6:
                return AC
        return None
    if layout == "blight":  # a weeping eye: an almond lid, a slit pupil, three runs dripping from it
        ex, ey = x / 3.4, (y - 1.2) / 1.6
        lid = ey * ey + ex * ex
        if abs(abs(y - 1.2) - 1.6 * (1 - ex * ex)) < 0.22 and abs(ex) <= 1.0:
            return AC
        if abs(x) < 0.32 * (1 - abs(y - 1.2) / 1.5) + 0.04 and abs(y - 1.2) < 1.5:
            return AC
        if lid < 0.2 and abs(x) > 0.6:
            return OL
        for dx, ln in ((-1.6, 3.6), (0.2, 4.8), (1.7, 3.0)):
            if abs(x - dx) < 0.2 + 0.12 * (y < -0.4 - ln) and -0.4 - ln - 0.2 < y < -0.4:
                return AC
        return None
    # the order's own: the great key upright in a ring, three lozenges along the foot
    s = 2.9
    if abs(r - 0.92 * s) < 0.1 * s:
        return AC
    ky = y - 1.0
    if abs(np.hypot(x, ky - 0.42 * s) - 0.2 * s) < 0.08 * s:
        return AC
    if abs(x) < 0.085 * s and -0.62 * s < ky < 0.22 * s:
        return AC
    for t, bw in ((0.58, 0.2), (0.36, 0.14)):
        if abs(ky + s * t) < 0.07 * s and abs(x - s * (0.05 + bw * 0.6)) < s * bw * 0.6:
            return AC
    for cx, cy in ((-3.06, -4.29), (0.0, -4.68), (3.06, -4.29)):
        if abs(x - cx) / 0.6 + abs(y - cy) / 0.7 < 1.0:
            return OL
    return None


def banner_device(sc, at, across, n, w, h, layout=None, step=0.11):
    """Paint the banner's device onto the cloth from sup.cloth (paint only: no geometry, so every colour scheme can
    lay out its own). Points sit on the front face of the strip they fall on."""
    across = unit(across)
    for x in np.arange(-w / 2 + step / 2, w / 2, step):
        u = x / w + 0.5
        uc = (np.floor(u * n) + 0.5) / n
        for y in np.arange(-h / 2 + step / 2, h / 2, step):
            col = _device(layout, x, y, w, h)
            if col is not None:  # probed onto the real (smooth-unioned) cloth surface, or the cloth buries it
                p, nrm = at(uc, 0.5 - y / h)
                p = p + across * (u - uc) * w
                q = sc.surface(p + nrm * 0.6, -nrm, reach=1.2)
                if q is not None:  # dense: keep the flat cloth's mesh fine enough to carry the device
                    sc.point(q, col, sharp=1.0, density=2.0)


def pa_bearer(sc):
    """Standard bearer striding on: a tall pole crowned with a olive key-in-ring, a long banner with its device
    painted on (bordered, the great orange key in a ring; each colour scheme carries its own device), the other fist
    on the carbine sling."""
    import support as sup
    seed = 21
    with suit(sc, seed, STRIDE, drop=0.6, lean=0.04, head_turn=0.2, head_tilt=-0.1) as f:
        g = sup.pole_arm(f)
        place_hand(f, L, f.J["shoulderL"] + np.array([0.8, -4.6, -3.4]), (0, -1, -0.2), (-1, 0, 0), "fist",
                   pole=(1, 0.3, -0.7))
        finish(sc, f, crest="#7a1e1a")
        lo, hi = sup.pole(sc, g, 49.0, A["GUN"], r=0.32)
        for z in (g[2] + 1.0, g[2] - 1.0, 12.0):
            sc.torus(np.array([g[0], g[1], z]), Z, 0.34, 0.09, colour=A["BRONZE"], sharp=1.0, k=0.02)
        key_sigil(sc, hi + Z * 2.1, (0, -1, 0), size=2.0, probe=False)
        sc.capsule(hi, hi + Z * 1.0, 0.3, None, A["BRONZE"], k=0.04)
        bar = hi - Z * 0.8
        sc.capsule(bar, bar + np.array([10.4, 0, 0]), 0.24, None, A["GUN"], k=0.04)
        sc.sphere(bar + np.array([10.5, 0, 0]), 0.4, A["BRONZE"], k=0.03)
        with sc.dense(2.0):  # fine, even mesh over the cloth (a slight cockle in the weave), so it can carry paint
            at = sup.cloth(sc, bar + np.array([0.15, 0, -0.1]), (1, 0, 0), 10.2, 13.0, A["CLOTH"], seed=6, amp=0.4,
                           n=20, thick=0.14, noise=(0.04, 5, 0))
        # the device is painted on, not modelled: each colour scheme lays out its own (banner_device)
        with sc.tag("banner_device"):
            banner_device(sc, at, (1, 0, 0), 20, 10.2, 13.0, sc.scheme)
        for u in (0.1, 0.5, 0.9):
            q, n = at(u, 1.0)
            sc.capsule(q, q - Z * 1.2, 0.16, 0.24, A["BRONZE"], k=0.04)
    return f


# ---------------------------------------------------------------- heavy weapons
def flamer_gun(sc, P0, d, u, ws=1.5):
    """Heavy flamer: a fat gunmetal barrel shroud over a olive fuel line, a pilot-lit nozzle, top fuel cell."""
    with scaled(sc, P0, d, u, ws):
        d, u, v = frame(d, u)
        ax = (v, d)
        g = unit(u - d * 0.25)
        sc.capsule(P0 - u * 0.3, P0 - g * 0.98, 0.27, 0.25, A["GUN"], k=0.05)
        sc.box(P0 + d * 0.4, (0.5, 1.6, 0.7), 0.18, A["GUN"], axes=ax, k=0.05)
        sc.capsule(P0 + d * 1.6, P0 + d * 5.4, 0.55, 0.48, A["PLATE"], k=0.05)
        for t in (2.4, 3.6, 4.8):
            sc.torus(P0 + d * t, d, 0.55, 0.1, colour=A["BRONZE"], sharp=1.0, k=0.03)
        sc.cylinder(P0 + d * 5.8, d, 0.42, 0.45, 0.1, A["BRONZE"], k=0.04)
        sc.cylinder(P0 + d * 6.15, d, 0.26, 0.2, 0.03, None, op="s", k=0.02)
        sc.capsule(P0 + d * 5.6 - u * 0.5, P0 + d * 6.2 - u * 0.55, 0.12, None, A["GUN_LT"], k=0.02)
        sc.sphere(P0 + d * 6.3 - u * 0.55, 0.16, A["CORE"], k=0.02, mat="glow")
        sc.capsule(P0 + d * 0.0 + u * 0.95, P0 + d * 2.2 + u * 0.95, 0.38, 0.38, A["BRONZE"], k=0.05)
        sc.capsule(P0 + d * 3.0 - u * 0.5, P0 + d * 3.0 - u * 1.3, 0.24, 0.22, A["GUN"], k=0.05)
    return scaled_pt(P0, d * 6.3, d, u, ws)


def pa_flamer(sc):
    """Purger braced against the gout: twin olive fuel tanks on the pack, the heavy flamer at the hip, a roll of
    fire licking out."""
    seed = 22
    with suit(sc, seed, BRACED, drop=1.0, lean=0.1, twist=-0.4, head_tilt=0.05) as f:
        P0, d, u = mr.hip_ready(f, pitch=0.12)
        P0 = P0 + rot(f, (0.3, 0.0, 1.0))
        hold(f, P0, d, u, fore=3.0, scale=1.5, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
        tip = flamer_gun(sc, P0, d, u)
        fire_gout(sc, tip, d, Z, length=5.0, r1=1.5, seed=seed)
        finish(sc, f, stacks=False)
        X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
        for x in (-1.0, 1.0):
            b = f.t(x * 1.05, 5.0, 21.2)
            sc.capsule(b - Z * 2.6, b + Z * 2.3, 1.0, 1.0, A["BRONZE"], k=0.1)
            sc.sphere(b + Z * 2.5, 0.75, A["BRONZE_DK"], k=0.15)
            for z in (-1.4, 0.6):
                sc.torus(b + Z * z, Z, 1.02, 0.12, colour=A["PLATE_DK"], k=0.03)
        hp_ = scaled_pt(P0, -d * 0.4 - u * 0.2, d, u, 1.5)
        sc.chain([f.t(0, 5.4, 18.2), f.J["hipR"] + rot(f, (-2.0, 1.2, -1.2)), f.J["hipR"] + rot(f, (-2.0, -1.2, -0.6)), hp_],
                 [0.26] * 4, A["GUN"], k=0.08, noise=(0.03, 12, 2))
    sc.material("glow", "#ffd060", "#e8641e")
    return f


def pa_rocket(sc):
    """Rocket trooper with a four-tube pod on the right shoulder, braced and sighting along it."""
    seed = 23
    with suit(sc, seed, BRACED, drop=1.0, lean=0.05, twist=-0.45, head_turn=-0.05, head_tilt=0.05) as f:
        d = mr.aim_dir(f.twist, 0.05)
        u = unit(Z - d * d[2])
        P0 = f.J["shoulderR"] + rot(f, (-0.7, -2.3, 0.2))
        hold(f, P0, d, u, fore=2.4, scale=1.45, poleR=(-1, 0.4, -0.6), poleL=(0.6, -0.2, -1))
        launcher(sc, P0, d, u)
        finish(sc, f)
    return f


def bulwark(sc, cy, width=8.4):
    """An armoured field barricade: gunmetal plates on olive-banded stanchions. Returns its top z."""
    with sc.part("base"):
        sc.box((0, cy + 0.6, 3.5), (width / 2 + 0.3, 1.6, 0.5), 0.2, "#5a5650", k=0.1)
    for i, x in enumerate(np.linspace(-width / 2 + 1.0, width / 2 - 1.0, 4)):
        sc.box((x, cy, 7.2), (1.15, 0.45, 3.9), 0.25, A["PLATE"] if i % 2 else shade(A["PLATE"], 0.9),
               axes=((1, 0, 0), (0, 1, 0.12)), k=0.08)
    sc.box((0, cy + 0.4, 11.3), (width / 2, 0.55, 0.3), 0.15, A["BRONZE_DK"], k=0.06)
    for x in (-width / 2 + 0.2, width / 2 - 0.2):
        sc.capsule((x, cy + 0.8, 3.4), (x, cy + 0.6, 11.4), 0.35, None, A["GUN"], k=0.05)
    key_sigil(sc, (0, cy - 2, 8.0), (0, -1, 0.12), size=1.2, disc=A["PLATE_DK"])
    return 11.6


def twin_gun(sc, P0, d, u, top, s=1.3, ybar=None):
    import specialists as sp
    with sc.scaled(s, pivot=P0):
        d, u, v = frame(d, u)
        ax = (v, d)
        sc.box(P0 + d * 1.3, (0.95, 1.6, 0.75), 0.2, A["PLATE"], axes=ax, k=0.06)
        for e in (-1, 1):
            sc.capsule(P0 + d * 2.4 + v * e * 0.48, P0 + d * 9.0 + v * e * 0.48, 0.28, 0.26, A["GUN"], k=0.03)
            sc.cylinder(P0 + d * 9.1 + v * e * 0.48, d, 0.4, 0.3, 0.08, A["BRONZE"], k=0.03)
            sc.cylinder(P0 + d * 3.2 + v * e * 0.48, d, 0.45, 0.5, 0.1, A["PLATE_DK"], k=0.03)
        sc.box(P0 + d * 1.0 + v * 1.25 - u * 0.2, (0.45, 0.7, 0.6), 0.1, A["PLATE_DK"], axes=ax, k=0.04)
        sc.box(P0 + d * 1.2 + u * 0.95, (0.2, 0.55, 0.25), 0.06, A["GUN"], axes=ax, k=0.03)
        sc.sphere(P0 + d * 1.8 + u * 0.95, 0.18, A["VISOR"], k=0.02, mat="glow")
        sp.spade_grips(sc, P0, d, u, A["GUN"], A["BRONZE_DK"])
    if ybar is None:
        sp.tripod(sc, P0, d, u, top, A["GUN"], s=s)
        return
    d, u, v = frame(d, u)  # tripod standing on the bulwark's top bar: three padded feet along it
    pv = P0 + (d * 2.4 - u * 0.9) * s
    sc.capsule(pv, P0 + (d * 2.4 - u * 0.35) * s, 0.3, None, A["GUN"], k=0.05)                        # cradle
    sc.sphere(pv, 0.42, A["GUN"], k=0.05)
    for foot in (np.array([pv[0] - 2.2, ybar - 0.15, top]), np.array([pv[0] + 2.2, ybar - 0.15, top]),
                 np.array([pv[0], ybar + 0.3, top])):
        sc.capsule(pv, foot + Z * 0.2, 0.22, 0.2, A["GUN"], k=0.05)
        sc.cylinder(foot + Z * 0.1, Z, 0.45, 0.12, 0.05, A["GUN"], k=0.05)                          # foot pad


def pa_emplacement(sc):
    """Gunner kneeling behind an armoured bulwark at a twin-linked heavy gun on a tripod."""
    import specialists as sp
    seed = 26
    with suit(sc, seed, KNEEL, drop=KNEEL_DROP, head_tilt=0.25, lean=0.2) as f:
        top = bulwark(sc, -8.4)
        P0, d, u = sp.gun_frame(f, top)
        P0 = P0 + np.array([0, 0.6, -0.6])
        sp.man_the_gun(f, P0, d, u)
        finish(sc, f)
        twin_gun(sc, P0, d, u, top, ybar=-8.4 + 0.4)
    return f


STRIPS = ("#6a6658", "#58554a", "#7a7462", "#4a4a40", "#62604e")


def pa_ghillie(sc):
    """Camouflaged marksman prone on a wide base, propped on his elbows behind the long rifle, one knee drawn up;
    the suit, pack and helm buried under a deep shag of ash and dun strips and matted clumps trailing back toward
    the boots and down onto the ground."""
    seed = 27
    materials(sc)
    pa_base(sc, seed, radius=12.5, slabs=False)
    sc.material("matte", *STRIPS)
    a, yaw = 1.3, -0.85
    c_, s_ = np.cos(a), np.sin(a)
    Rm = np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]])
    q_pel = np.array([0, 0.1, 16.9])
    Pp = np.array([0, 1.0, 5.6])  # where the pelvis lands (pre-yaw world)
    M = (np.eye(3) - Rm)[1:, 1:]
    pv = np.zeros(3)
    pv[1:] = np.linalg.solve(M, (Pp - Rm @ q_pel)[1:])
    W = lambda p: pv + Rm @ (q_pel + PS * (np.asarray(p, float) - q_pel) - pv)  # noqa: E731  figure -> world
    B = lambda p: q_pel + (pv + Rm.T @ (np.asarray(p, float) - pv) - q_pel) / PS  # noqa: E731  world -> figure
    Bd = lambda v: Rm.T @ np.asarray(v, float)  # noqa: E731
    with sc.rotated((0, 0, 1), yaw):
        with sc.rotated((1, 0, 0), a, pivot=pv):
            with sc.scaled(PS, pivot=q_pel):
                f = Figure(sc, SKINS[seed % len(SKINS)], build="heavy", drop=0.0, head_tilt=-1.05, head_turn=-0.12)
                f._seed, f._face = seed, f.skin
                f.skin = A["UNDER"]
                hR, hL = W(f.J["hipR"]), W(f.J["hipL"])
                knR = hR + np.array([-4.8, 4.6, 0]); knR[2] = 4.4
                anR = knR + np.array([2.4, 5.2, 0]); anR[2] = 4.5
                knL = hL + np.array([1.4, 6.4, 0]); knL[2] = 4.4
                anL = knL + np.array([1.3, 5.4, 0]); anL[2] = 4.6
                toes = {R: unit((-0.7, 0.7, -0.2)), L: unit((0.7, 0.7, -0.2))}
                for sd, kn, an in ((R, knR, anR), (L, knL, anL)):
                    f.leg(sd, B(kn), B(an), foot=Bd(toes[sd]), grounded=False)
                for sd in (R, L):
                    boot(sc, f, sd, lifted=True, toe=Bd(toes[sd]))
                f.torso(colour=A["UNDER"], chest=False)
                f.skin = A["PLATE_DK"]
                u_w = np.array([0, 0, 1.0])
                butt = W(f.J["shoulderR"] + np.array([0.9, -0.9, -0.1])) + u_w * 0.3
                eye = W(f.hp(-0.6, -2.4, 0.0)) + np.array([0, -1.0, 0]) - u_w * 1.1
                d_w = unit(eye - butt)
                P0_w = butt + d_w * 3.6
                P0, d, u = B(P0_w), Bd(d_w), Bd(u_w)
                hold(f, P0, d, u, fore=3.0, scale=1.3, poleR=Bd((-1, 0.2, -1.2)), poleL=Bd((1, 0.2, -1.2)))
                long_rifle(sc, P0, d, u, ws=1.3)
                finish(sc, f, helm_kind="sniper", tabard=False, stacks=False)
        # the shag: strips laid over everything that faces the sky, trailing back toward the feet
        rng = np.random.default_rng(seed)
        n = 0
        for _ in range(4000):  # a deep shag: rays from overhead and slanting in from both sides
            if n >= 460:
                break
            x, y = rng.uniform(-7.0, 7.0), rng.uniform(-7.5, 13.0)
            dv = unit(np.array([rng.uniform(-0.7, 0.7), rng.uniform(-0.2, 0.2), -1.0]))
            q = sc.surface(np.array([x, y, 22.0]) - dv * 2, dv, reach=26)
            if q is None or q[2] < 4.2:
                continue
            n += 1
            Lr = rng.uniform(1.8, 3.8)
            sd_ = np.sign(q[0] + 1e-6) * rng.uniform(0, 0.8)
            e = q + np.array([rng.normal(0, 0.5) + sd_, Lr, -Lr * 0.55])
            e[2] = max(e[2], 3.2)
            sc.chain([q - Z * 0.15, (q + e) / 2 + Z * 0.25, e], [0.34, 0.28, 0.16], STRIPS[n % len(STRIPS)], k=0.1,
                     noise=(0.03, 10, 1))
            if n % 4 == 0:  # a matted clump where the strips bunch
                sc.ellipsoid(q + Z * 0.15, (0.75, 0.9, 0.4), STRIPS[(n // 4) % len(STRIPS)], k=0.25,
                             noise=(0.05, 9, 1))
    cz, sz = np.cos(yaw), np.sin(yaw)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    f.J = {k: Rz @ W(v) for k, v in f.J.items() if "axis" not in k and not k.startswith("foot")}
    return f


# ---------------------------------------------------------------- rider: an armoured bike
def bike(sc, yaw=0.0):
    """Heavy armoured bike, front toward -Y: two deep tyres, a gunmetal fairing with the key, twin guns, exhausts.
    Returns handlebar grip points (R, L) and footpegs."""
    T, P, PD, B, G = "#18191a", A["PLATE"], A["PLATE_DK"], A["BRONZE"], A["GUN"]
    X = np.array([1.0, 0, 0])
    for y, r in ((6.0, 3.4), (-7.0, 3.3)):
        c = np.array([0, y, 3.0 + r - 0.15])
        sc.cylinder(c, X, r, 0.95, 0.5, T, k=0.1)
        for i in range(18):
            a = i * 2 * np.pi / 18
            sc.box(c + np.array([0, np.cos(a), np.sin(a)]) * (r - 0.05), (0.9, 0.18, 0.12), 0.05, T,
                   axes=(X, np.array([0, -np.sin(a), np.cos(a)])), k=0.04)
        sc.cylinder(c, X, 1.5, 1.05, 0.2, B, k=0.06)
        sc.cylinder(c, X, 0.6, 1.2, 0.1, G, k=0.04)
        sc.ellipsoid(c + np.array([0, 0.2 if y > 0 else -0.3, 0.6]), (1.4, r + 0.6, r + 0.35), P, shell=0.22, k=0.1,
                     clip=((0, 0, -1), c + np.array([0, 0, 0.9])), clipk=0.05)                         # mudguard
    sc.box((0, -0.2, 8.6), (1.7, 5.0, 2.0), 0.6, PD, k=0.2)                                             # engine/chassis
    sc.box((0, 0.6, 7.0), (1.9, 2.6, 1.6), 0.5, G, k=0.15)                                              # engine block
    for i in range(4):
        sc.box((0, -1.2 + 0.7 * i, 7.0), (2.0, 0.12, 1.3), 0.05, PD, k=0.03)                            # fins
    sc.box((0, -3.6, 11.0), (1.8, 2.6, 1.4), 0.7, P, k=0.2)                                             # tank
    sc.box((0, 1.5, 10.8), (1.6, 2.4, 0.5), 0.35, A["LEATHER"], k=0.15)                                 # seat
    sc.box((0, 4.2, 11.0), (1.5, 1.2, 0.8), 0.4, P, k=0.15)                                             # tail
    fp = np.array([0, -7.3, 12.6])                                                                     # fairing
    sc.box(fp, (2.3, 1.2, 2.2), 0.8, P, axes=(X, unit((0, 1, 0.55))), k=0.2)
    sc.box(fp + np.array([0, 0.3, 2.1]), (1.6, 0.12, 0.9), 0.1, "#2a3a3a", axes=(X, unit((0, 1, 0.9))), k=0.05)  # screen
    sc.sphere(fp + np.array([0, -1.45, -0.5]), 0.55, A["VISOR"], k=0.05, mat="glow")                    # headlamp
    sc.torus(fp + np.array([0, -1.3, -0.5]), (0, -1, 0), 0.6, 0.14, colour=B, sharp=1.0, k=0.03)
    key_sigil(sc, fp + np.array([0, -2, 0.9]), (0, -1, 0.5), size=0.75, probe=True)
    for e in (-1, 1):
        sc.capsule(fp + np.array([e * 1.3, 0.6, -1.0]), np.array([e * 1.25, -7.0, 6.2]), 0.4, 0.35, G, k=0.06)  # fork
        gb = np.array([e * 2.5, -6.6, 11.0])                                                           # twin guns
        sc.box(gb, (0.45, 1.3, 0.5), 0.15, PD, k=0.06)
        sc.capsule(gb + np.array([0, -1.0, 0]), gb + np.array([0, -4.0, 0]), 0.24, None, G, k=0.03)
        sc.cylinder(gb + np.array([0, -4.1, 0]), (0, -1, 0), 0.34, 0.2, 0.05, B, k=0.03)
        sc.capsule(np.array([e * 1.6, 2.0, 6.8]), np.array([e * 1.9, 7.8, 9.4]), 0.45, 0.5, B, k=0.08)  # exhausts
        sc.cylinder(np.array([e * 1.9, 8.0, 9.5]), unit((0, 1, 0.4)), 0.38, 0.1, 0.03, "#141414", k=0.02)
        sc.box(np.array([e * 2.1, -3.4, 6.0]), (0.6, 0.5, 0.15), 0.08, G, k=0.04)                      # footpegs
    bars = [np.array([e * 3.0, -7.2, 14.6]) for e in (-1, 1)]
    sc.capsule(bars[0], bars[1], 0.24, None, G, k=0.04)
    sc.capsule(fp + np.array([0, 0.3, 1.0]), (bars[0] + bars[1]) / 2, 0.3, None, G, k=0.04)
    return bars, [np.array([e * 2.1, -3.4, 6.3]) for e in (-1, 1)]


def pa_rider(sc):
    """Outrider on a heavy armoured bike, leaning over the bars: left gauntlet on the grip, the heavy pistol levelled
    out to the right at arm's length; twin guns in the fairing, the orange chevron lit across its nose."""
    seed = 28
    LEGS = (((-2.9, -5.6, 11.4), (-2.6, -3.9, 6.0), (0, -1, -0.3)), ((2.9, -5.6, 11.4), (2.6, -3.9, 6.0), (0, -1, -0.3)))
    with suit(sc, seed, LEGS, drop=4.6, lean=0.45, twist=-0.2, head_tilt=-0.3, head_turn=-0.35, lifted=(R, L),
              radius=15, slabs=False, toes={R: (0, -1, -0.3), L: (0, -1, -0.3)}) as f:
        bars, pegs = bike(sc)
        for e in (-1, 1):  # the chevron, probed onto the fairing's nose
            pts = []
            for t in np.linspace(0, 1.8, 6):
                q = sc.surface(np.array([e * t * 0.8, -12.0, 13.4 - t * 0.35]), (0, 1, 0), reach=8)
                if q is not None:
                    pts.append(q)
            if len(pts) > 1:
                with sc.detail(0.06):
                    sc.chain(pts, [0.15] * len(pts), A["CHEV"], k=0.03, sharp=1.0, mat="glow")
        mr.grip_on(f, L, bars[1] + np.array([-0.6, 0, 0]), (1, 0, 0), (0, -0.4, -1), pole=(1, 0.6, -0.6))
        aim = unit((-1.0, -0.6, 0.05))
        place_hand(f, R, f.J["shoulderR"] + aim * 6.0, aim, (0, 0, -1), "grip", pole=(-0.4, 1, -1))
        gax = f.J["gripaxisR"] if f.J["gripaxisR"][2] >= 0 else -f.J["gripaxisR"]
        tip = pistol(sc, f.J["gripR"], gax, aim)
        muzzle(sc, tip, aim, seed)
        finish(sc, f, tabard=False)
    return f


# ---------------------------------------------------------------- packrat and flyer
def pa_packrat(sc):
    """Pack mule of the company, bent forward under a towering frame pack lashed onto the reactor: ammo crates, a
    rack of spare reactor cells, an orange toolbox, a folded drone, ration cases, a rolled tarp on top. Both fists
    clench the shoulder straps, the carbine hangs slung at the right hip; the suit strains, one foot dragging."""
    seed = 34
    with suit(sc, seed, STRIDE, drop=1.3, lean=0.42, twist=0.12, head_turn=-0.15, head_tilt=0.3) as f:
        o = f.t(0, 0, 0)
        Xt, Yt, Zt = (unit(f.t(*v) - o) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
        ax = (Xt, Yt)
        for sd in (R, L):  # both fists on the shoulder straps
            x = sgn(sd)
            place_hand(f, sd, f.t(x * 1.75, -3.5, 21.4), Zt, Yt, "fist", pole=(x, 0.3, -1))
        finish(sc, f, tabard=False)
        for x in (-1, 1):  # shoulder straps from the frame over the pauldrons, down the chest to the belt
            sc.chain([f.t(x * 1.9, 3.0, 24.6), f.t(x * 2.1, -0.8, 25.0), f.t(x * 1.75, -2.85, 21.8),
                      f.t(x * 1.6, -2.4, 17.6)], [0.22] * 4, A["LEATHER"], k=0.08)
        with sc.scaled(1.3, pivot=f.t(0, 4.6, 16.5)):  # the load, towering
            # the frame
            for x in (-1, 1):
                sc.capsule(f.t(x * 2.3, 5.5, 16.2), f.t(x * 2.3, 5.9, 33.6), 0.27, None, A["GUN"], k=0.05)
            for z in (16.8, 24.6, 33.2):
                sc.capsule(f.t(-2.3, 5.6, z), f.t(2.3, 5.6, z), 0.24, None, A["GUN"], k=0.05)
            for z in (19.0, 23.5):
                sc.box(f.t(0, 5.0, z), (1.2, 0.7, 0.3), 0.1, A["PLATE_DK"], axes=ax, k=0.08)           # pack clamps
            # the load, bottom to top
            for x in (-1, 1):
                c = f.t(x * 1.15, 6.6, 18.3)
                sc.box(c, (1.1, 1.15, 1.1), 0.15, A["BRONZE"], axes=ax, k=0.06)                         # ammo crates
                with sc.detail(0.07):
                    sc.box(c + Yt * 1.16, (0.8, 0.04, 0.12), 0.02, A["ACC"], axes=ax, k=0.02, sharp=1.0)
            sc.box(f.t(0, 6.4, 20.55), (2.3, 1.0, 0.25), 0.08, A["PLATE_DK"], axes=ax, k=0.05)             # cell rack
            for x in (-1.5, -0.5, 0.5, 1.5):  # spare reactor cells
                c = f.t(x, 6.5, 21.4)
                sc.cylinder(c, Zt, 0.42, 0.65, 0.12, A["GUN_LT"], k=0.05)
                sc.cylinder(c, Zt, 0.44, 0.12, 0.04, A["CORE"], k=0.02, mat="glow")
            sc.box(f.t(0, 6.4, 22.3), (2.3, 1.0, 0.25), 0.08, A["PLATE_DK"], axes=ax, k=0.05)
            tb = f.t(-1.05, 6.6, 23.35)
            sc.box(tb, (1.15, 0.95, 0.8), 0.12, A["ACC"], axes=ax, k=0.06)                               # toolbox
            sc.capsule(tb + Zt * 0.85 - Xt * 0.5, tb + Zt * 0.85 + Xt * 0.5, 0.12, None, A["GUN"], k=0.05)
            for z in (23.3, 25.0):
                sc.box(f.t(1.15, 6.6, z), (1.05, 1.0, 0.82), 0.15, A["CLOTH_LT"], axes=ax, k=0.06)       # ration cases
            dc = f.t(-1.0, 6.5, 25.05)
            sc.box(dc, (1.1, 0.9, 0.72), 0.3, A["PLATE_DK"], axes=ax, k=0.1)                            # folded drone
            for x in (-1, 1):
                sc.cylinder(dc + Xt * x * 1.0 + Yt * 0.95, Yt, 0.65, 0.07, 0.03, A["GUN_LT"], k=0.03)
            sc.sphere(dc + Yt * 0.95 + Zt * 0.1, 0.18, A["VISOR"], k=0.02, mat="glow")
            sc.box(f.t(0, 6.6, 27.0), (1.9, 1.15, 0.95), 0.15, A["BRONZE"], axes=ax, k=0.06)           # big ammo crate
            with sc.detail(0.07):
                sc.box(f.t(0, 6.6, 27.0) + Yt * 1.16, (1.4, 0.04, 0.12), 0.02, A["ACC"], axes=ax, k=0.02, sharp=1.0)
            tc = f.t(0, 6.2, 29.0)
            sc.capsule(tc - Xt * 2.5, tc + Xt * 2.5, 1.05, None, A["CLOTH"], k=0.1, noise=(0.03, 6, 1))   # rolled tarp
            for x in (-1.5, 1.5):
                sc.torus(tc + Xt * x, Xt, 1.08, 0.12, colour=A["LEATHER"], k=0.03)
            for x in (-0.6, 0.6):  # lashings down the load
                sc.capsule(f.t(x, 7.8, 28.4), f.t(x, 7.8, 17.4), 0.13, None, A["LEATHER"], k=0.05)
        # carbine slung at the right hip on its sling
        d = unit(f.t(0.1, -0.45, -1) - o)
        P0 = f.J["hipR"] + Xt * -2.0 - Yt * 0.6 + Zt * 0.6
        carbine(sc, P0, d, -Xt, ws=1.15)
        sc.chain([P0 + d * 2.0, f.t(-2.9, -1.6, 23.4), f.t(-2.6, 0.4, 25.0)], [0.12] * 3, A["LEATHER"], k=0.05)
        sc.chain([P0 - d * 1.6, f.t(-2.6, 0.8, 18.0)], [0.12] * 2, A["LEATHER"], k=0.05)
    return f


def jump_pack(sc, f):
    """Twin thruster nacelles clamped to the reactor, nozzles down and back, pouring orange thrust plumes."""
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    nd = unit(rot(f, (0, 0.45, -1)))
    for x in (-1, 1):
        top = f.t(x * 1.9, 5.0, 24.5)
        sc.box(f.t(x * 1.2, 4.6, 22.5), (0.9, 0.9, 1.0), 0.3, A["PLATE_DK"], axes=(X, Y), k=0.15)     # clamp
        sc.capsule(top, top + nd * 4.2, 1.05, 0.9, A["PLATE"], k=0.12)                                  # nacelle
        with sc.detail(0.07):
            sc.torus(top + nd * 1.2, nd, 1.02, 0.14, colour=A["BRONZE"], sharp=1.0, k=0.03)
        sc.box(top + nd * 1.6 + Y * 0.95, (0.12, 0.08, 1.2), 0.04, A["ACC"], axes=(X, Y), k=0.02)
        noz = top + nd * 4.6
        sc.cylinder(noz, nd, 0.95, 0.55, 0.12, A["GUN"], k=0.06)                                        # nozzle bell
        sc.sphere(noz + nd * 0.2, 0.7, A["CELL"], k=0.1, mat="glow")
        pts = [noz + nd * (0.3 + 1.0 * i) + Y * 0.12 * i * i for i in range(6)]
        sc.chain(pts, [0.75, 0.68, 0.55, 0.42, 0.28, 0.12], A["CHEV"], k=0.25, mat="glow",
                 noise=(0.05, 6, 1))                                                                    # plume


def pa_flyer(sc):
    """Assault trooper mid-leap on the jump pack's twin orange plumes, held up on a clear flight stand: knees
    tucked, a carbine shouldered and fired down at the enemy below as he drops on them."""
    seed = 36
    LEAP = (((-2.2, -4.0, 18.6), (-2.4, -2.6, 13.3), (0, -1, -0.6)),
            ((2.3, 1.8, 16.6), (2.5, 5.2, 13.2), (0, 0.4, -1)))
    with suit(sc, seed, LEAP, drop=-6.0, lean=0.3, twist=-0.2, head_turn=0.1, head_tilt=0.25, lifted=(R, L),
              radius=12, toes={R: (0, -1, -0.6), L: (0, 0.4, -1)}) as f:
        P0, d, u = shoulder(f, mr.aim_dir(f.twist + 0.15, -0.55))
        hold(f, P0, d, u, fore=2.8, scale=WS, poleR=(-1, 0.6, -0.4), poleL=(0.6, -0.2, -1))
        tip = carbine(sc, P0, d, u)
        muzzle(sc, tip, d, seed)
        finish(sc, f, tabard=False, stacks=False)
        jump_pack(sc, f)
        flight_stand(sc, f.t(0, 0.4, 16.8), foot=(0.0, 1.5), r=0.55)
    return f


def pa_cavalry(sc):
    """Knight of the company on an armoured warhorse at the walk: gunmetal peytral, crinet and crupper, olive flank
    plates with the orange chevron, a faceplate with red eye slits; the rider holds the reins low and raises the
    power sword."""
    from mounts import horse, saddle, bridle, reins, rein_hand, peytral, crinet, chanfron, crupper, SEAT, SEAT_LEGS
    seed = 28
    materials(sc)
    pa_base(sc, seed, radius=15, slabs=False)
    COAT, MANE = "#2e2e30", "#121212"
    sc.material("satin", COAT, MANE)
    J = horse(sc, COAT, MANE, hoof=A["GUN"], sock=A["GUN_LT"])
    peytral(sc, J, A["PLATE"], th=0.26)
    crinet(sc, J, A["PLATE_DK"], th=0.24)
    chanfron(sc, J, A["PLATE"], eyes=A["VISOR"])
    crupper(sc, J, A["PLATE"], th=0.26)
    for x in (-1, 1):  # olive flank plates with the chevron
        c = J["saddle"] + np.array([x * 3.75, 0.4, -4.0])
        sc.box(c, (0.16, 3.2, 1.8), 0.1, A["BRONZE"], k=0.1)
        with sc.detail(0.06):
            for e in (-1, 1):
                sc.box(c + np.array([x * 0.17, e * 0.75, 0.3 - 0.0]), (0.05, 0.85, 0.12), 0.03, A["CHEV"],
                       axes=((1, 0, 0), unit((0, e, 0.55))), k=0.02, sharp=1.0, mat="glow")
    saddle(sc, J, A["PLATE_DK"])
    rings = bridle(sc, J, A["UNDER"], A["GUN_LT"])
    f = Figure(sc, SKINS[seed % len(SKINS)], build="heavy", drop=SEAT, head_turn=-0.2, lean=0.05)
    f._seed, f._face = seed, f.skin
    f.skin = A["UNDER"]
    for sd in (R, L):
        kn, an = SEAT_LEGS[sd]
        f.leg(sd, kn, an, foot=(sgn(sd) * 0.1, -1, 0), grounded=False)
        boot(sc, f, sd, lifted=True, toe=(sgn(sd) * 0.1, -1, 0))
    f.torso(colour=A["UNDER"], chest=False)
    f.skin = A["PLATE_DK"]
    hand = rein_hand(f)
    h = mr.grip_on(f, R, f.J["shoulderR"] + np.array([-1.6, -2.4, 0.6]), unit((-0.15, -0.35, 1.0)), (1, 0, 0),
                   pole=(-1, 0.3, -0.6))
    finish(sc, f, tabard=False)
    power_sword(sc, f.J["gripR"], h, (0, -1, 0.1), L=8.0)
    reins(sc, rings, hand, A["LEATHER"])
    return f


# ---------------------------------------------------------------- vehicles (no base; front -Y, ground z = 0)
def _vstyle():
    return dict(body=A["PLATE"], dark=A["PLATE_DK"], trim=A["BRONZE"], metal=A["GUN"], glass="#14181c",
                tyre="#18191a", accent=A["ACC"], mark=A["ACC"], light=A["CHEV"], spokes=False)


def _vmat(sc):
    import vehicles as vh
    S = _vstyle()
    vh.materials(sc, S)
    materials(sc)
    return S, vh


def vent_stacks(sc, c, lat, gap=2.4, h=3.0, r=0.8):
    """The order's twin louvred vent stacks (as on every reactor pack), standing on a deck at c."""
    c, lat = np.asarray(c, float), unit(lat)
    bk = np.cross(Z, lat) * -1
    for e in (-1, 1):
        b = c + lat * e * gap / 2 + Z * h / 2
        sc.box(b, (r, r, h / 2 + 0.2), 0.3, A["PLATE"], axes=(lat, bk), k=0.1)
        sc.cylinder(b + Z * (h / 2 + 0.25), Z, r * 0.9, 0.25, 0.1, A["BRONZE"], k=0.05)
        sc.cylinder(b + Z * (h / 2 + 0.5), Z, r * 0.55, 0.1, 0.04, "#141414", k=0.03)
        for i in range(4):
            sc.box(b + bk * (r + 0.02) + Z * (h / 2 - 0.5 - 0.55 * i), (r * 0.8, 0.08, 0.1), 0.03, A["PLATE_DK"],
                   axes=(lat, bk), k=0.02)


def trim_line(sc, a, b, r=0.22):
    sc.capsule(a, b, r, None, A["BRONZE"], k=0.05)


def side_sigils(sc, c, size=1.6, xs=(-1, 1), disc=True):
    for s in xs:
        c_ = np.asarray(c, float)
        q = sc.surface(np.array([s * 16.0, c_[1], c_[2]]), (-s, 0, 0), reach=16.0)
        if q is not None:
            key_sigil(sc, q, (s, 0, 0), size=size, disc=A["PLATE_DK"] if disc else None, probe=False)


# ---------------------------------------------------------------- vehicle kit: rivets, stowage, tools, aerials
def rivets(sc, a, b, n, r=0.14):
    import vehicles as vh
    vh.rivet_line(sc, a, b, n, A["PLATE_DK"], r)


def v_jerrycan(sc, c, lat, colour=None):
    """An upright olive jerrycan, its flat face toward lat, the triple handle on top."""
    c, lat = np.asarray(c, float), unit(lat)
    fw = np.cross(Z, lat)
    col = colour or A["CLOTH_LT"]
    sc.box(c, (0.4, 0.95, 1.25), 0.15, col, axes=(lat, fw), k=0.05)
    sc.box(c + lat * 0.42, (0.03, 0.6, 0.8), 0.05, shade(col, 0.8), axes=(lat, fw), k=0.02)   # pressed X panel
    sc.capsule(c + Z * 1.45 - fw * 0.5, c + Z * 1.45 + fw * 0.3, 0.13, None, col, k=0.04)
    sc.cylinder(c + Z * 1.3 + fw * 0.7, unit(Z + fw), 0.18, 0.15, 0.04, A["GUN"], k=0.03)       # spout


def stow_box(sc, c, half, lat):
    """A bolted-on stowage bin: lid seam, two olive latches."""
    c, lat = np.asarray(c, float), unit(lat)
    fw = np.cross(Z, lat)
    sc.box(c, half, 0.15, A["PLATE_DK"], axes=(lat, fw), k=0.05)
    sc.box(c + Z * (half[2] * 0.55), (half[0] + 0.04, half[1] + 0.04, 0.05), 0.02, None, axes=(lat, fw), op="s",
           k=0.02)
    for e in (-0.5, 0.5):
        sc.box(c + fw * half[1] * e + lat * (half[0] + 0.05) + Z * half[2] * 0.35, (0.06, 0.18, 0.3), 0.03,
               A["BRONZE"], axes=(lat, fw), k=0.02)


def bedroll(sc, a, b, r=0.55):
    sc.capsule(a, b, r, None, A["CLOTH"], k=0.08, noise=(0.03, 6, 0))
    d = np.asarray(b, float) - np.asarray(a, float)
    for t in (0.22, 0.78):
        sc.torus(np.asarray(a) + d * t, unit(d), r + 0.02, 0.08, colour=A["LEATHER"], k=0.02)


def shovel(sc, a, b, blade=True):
    """A shovel (or a pick) clamped flat: handle from a to b, its head at b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    lat = unit(np.cross(Z, d)) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    sc.capsule(a, b, 0.18, 0.2, A["LEATHER"], k=0.03)
    if blade:
        sc.box(b + d * 0.9, (0.7, 0.9, 0.1), 0.12, A["GUN_LT"], axes=(lat, d), k=0.04)
        sc.capsule(a - d * 0.2 + lat * 0.35, a - d * 0.2 - lat * 0.35, 0.12, None, A["LEATHER"], k=0.03)  # D-grip
    else:
        sc.capsule(b - lat * 1.5, b + lat * 1.5, 0.2, 0.06, A["GUN_LT"], k=0.04)
    for t in (0.25, 0.75):  # clamps
        sc.box(a + (b - a) * t, (0.32, 0.18, 0.28), 0.05, A["BRONZE"], axes=(lat, d), k=0.03)


def tow_cable(sc, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    sc.capsule(a, b, 0.2, None, A["GUN"], k=0.04, noise=(0.02, 14, 2))
    for p in (a, b):
        sc.torus(p, unit(np.cross(d, Z)) if abs(d[2]) < 0.9 else (1, 0, 0), 0.5, 0.16, u=d, colour=A["GUN"], k=0.04)
    for t in (0.33, 0.66):
        sc.box(a + (b - a) * t, (0.3, 0.25, 0.3), 0.05, A["PLATE_DK"], k=0.03)


def track_links(sc, c, lat, along, n, w=0.65, h=0.95):
    """Spare track links hung on a plate: n links side by side along lat, their face normal = lat x along."""
    c, lat, along = np.asarray(c, float), unit(lat), unit(along)
    for i in range(n):
        p = c + lat * (i - (n - 1) / 2) * (2 * w + 0.12)
        sc.box(p, (w, h, 0.2), 0.08, A["GUN"], axes=(lat, along), k=0.03)
        sc.box(p + np.cross(lat, along) * 0.2, (w * 0.25, h * 0.85, 0.08), 0.03, A["GUN_LT"], axes=(lat, along),
               k=0.02)                                                                                 # guide horn
    sc.capsule(c - lat * n * (w + 0.06), c + lat * n * (w + 0.06), 0.12, None, A["BRONZE"], k=0.02)  # retaining bar


def aerial(sc, base, h=8.0, pennant=False):
    base = np.asarray(base, float)
    sc.cylinder(base + Z * 0.2, Z, 0.45, 0.25, 0.08, A["PLATE_DK"], k=0.05)
    sc.capsule(base + Z * 0.4, base + Z * h, 0.12, 0.1, A["GUN_LT"], k=0.02)
    sc.sphere(base + Z * h, 0.18, A["GUN_LT"], k=0.02)
    if pennant:
        sc.box(base + Z * (h - 1.0) + np.array([0.0, 0.9, 0]), (0.06, 0.85, 0.55), 0.04, A["CLOTH"], k=0.04)


def grab_rail(sc, a, b, out, h=0.5):
    a, b, out = np.asarray(a, float), np.asarray(b, float), unit(out)
    sc.chain([a, a + out * h, b + out * h, b], [0.1] * 4, A["GUN"], k=0.03)


def periscope(sc, c, d):
    c, d = np.asarray(c, float), unit(d)
    lat = unit(np.cross(Z, d))
    sc.box(c, (0.45, 0.35, 0.35), 0.08, A["PLATE_DK"], axes=(lat, d), k=0.04)
    sc.box(c + d * 0.34 + Z * 0.05, (0.34, 0.04, 0.16), 0.02, "#14181c", axes=(lat, d), k=0.01)


def pa_tank(sc):
    """Power-armour battle tank: a slab-sided hull with a steep glacis and olive edge bands, armoured track skirts, a
    blocky turret with a long olive-braked cannon and coaxial gun, the key on the turret flanks, and the twin vent
    stacks of the order on the engine deck."""
    S, vh = _vmat(sc)
    P, PD, B = A["PLATE"], A["PLATE_DK"], A["BRONZE"]
    r, w = 3.4, 3.2
    for x in (-8.6, 8.6):
        vh.track(sc, x, -14.5, 15.0, r, w, S, n=6)
    vh.body_box(sc, (0, 0.5, 7.8), (7.4, 15.8, 2.8), 0.3, P, k=0.12)
    sc.box((0, -16.4, 5.6), (7.0, 1.8, 1.8), 0.2, PD, k=0.12)
    gn = vh.slab(sc, (0, -19.6, 6.8), (0, -15.0, 10.4), 7.2, 0.45, P, inset=2.4, k=0.12)
    vh.slab(sc, (0, -16.0, 3.4), (0, -19.6, 6.8), 7.0, 0.45, PD, inset=1.6, k=0.12)
    trim_line(sc, (-7.2, -19.6, 6.8), (7.2, -19.6, 6.8), 0.3)
    for s in (-1, 1):
        sc.box((s * 10.6, 0.3, 5.4), (0.35, 15.4, 2.2), 0.2, P, k=0.08)                                   # skirts
        trim_line(sc, (s * 10.95, -15.0, 7.5), (s * 10.95, 15.6, 7.5))
        for y in np.linspace(-12, 12, 4):
            sc.box((s * 10.98, y, 4.6), (0.1, 0.3, 1.2), 0.05, PD, k=0.02)
        sc.box((s * 9.0, 0.3, 7.7), (2.2, 16.0, 0.22), 0.12, PD, k=0.1)                                    # fenders
        trim_line(sc, (s * 7.4, -15.2, 10.6), (s * 7.4, 16.2, 10.6))
        vh.lamp(sc, (s * 5.2, -16.6, 10.0), (0, -1, 0.3), 0.55, S, rim=B)
        sc.box((s * 5.8, 16.35, 8.8), (0.7, 0.1, 0.25), 0.04, A["CHEV"], k=0.02, mat="glow")
    key_sigil(sc, (0, -21, 8.6), gn, up=(0, 0.6, 0.8), size=1.6, disc=PD)
    vent_stacks(sc, (0, 12.0, 10.4), (1, 0, 0), gap=6.0, h=2.4)
    for y in np.linspace(8.0, 15.0, 6):
        sc.box((0, y, 10.65), (2.0, 0.15, 0.1), 0.03, PD, k=0.02)
    d = vh.aim(0.45)
    Lf, lt, bk = vh.turret_frame((0, 1.0, 10.4), d)
    ax = (lt, bk)
    sc.cylinder(Lf(0, 0.5, 0.4), Z, 5.0, 0.6, 0.2, PD, k=0.1)
    sc.box(Lf(0, 0.8, 2.6), (5.2, 6.0, 2.4), 0.5, P, axes=ax, k=0.15)
    vh.slab(sc, Lf(0, -7.2, 0.8), Lf(0, -5.0, 4.9), 4.8, 0.4, P, lat=lt, inset=1.6, k=0.12)
    for s in (-1, 1):
        trim_line(sc, Lf(s * 5.25, -5.0, 5.0), Lf(s * 5.25, 6.8, 5.0))
        key_sigil(sc, Lf(s * 8.0, 0.8, 2.6), lt * s, size=1.5, disc=PD)
        sc.box(Lf(s * 3.4, 6.9, 3.2), (1.2, 0.3, 1.4), 0.15, PD, axes=ax, k=0.05)                      # smoke racks
    trim_line(sc, Lf(-5.2, -5.0, 5.0), Lf(5.2, -5.0, 5.0))
    m = Lf(0, -7.0, 2.4)
    dv = np.cross(d, Z)
    sc.box(m, (2.4, 1.0, 1.6), 0.3, PD, axes=(dv, d), k=0.1)                                           # mantlet
    sc.capsule(m, m + d * 13.0, 0.75, 0.62, A["GUN"], k=0.04)
    sc.cylinder(m + d * 6.5, d, 0.95, 1.0, 0.25, P, k=0.04)
    sc.box(m + d * 13.4, (0.95, 0.9, 0.95), 0.25, B, axes=(dv, d), k=0.05)                             # brake
    for e in (-1, 1):
        sc.box(m + d * 13.4 + dv * e * 0.95, (0.08, 0.3, 0.6), 0.03, None, axes=(dv, d), op="s", k=0.02)
    sc.cylinder(m + d * 14.35, d, 0.4, 0.3, 0.03, None, op="s", k=0.02)
    sc.capsule(m + dv * 1.6, m + dv * 1.6 + d * 3.0, 0.24, None, A["GUN"], k=0.03)
    cu = Lf(2.4, 2.0, 5.2)
    sc.cylinder(cu, Z, 1.6, 0.5, 0.15, PD, k=0.08)
    sc.torus(cu + Z * 0.5, Z, 1.6, 0.14, colour=B, sharp=1.0, k=0.03)
    g = cu + Z * 1.4
    sc.capsule(cu, g, 0.3, None, A["GUN"], k=0.04)
    sc.box(g, (0.55, 1.4, 0.55), 0.1, A["GUN"], axes=(dv, d), k=0.04)
    for e in (-1, 1):
        sc.capsule(g + d * 0.8 + dv * e * 0.3, g + d * 5.0 + dv * e * 0.3, 0.2, None, A["GUN"], k=0.03)
    eye = Lf(-2.6, -4.4, 5.3)
    sc.box(eye, (0.7, 0.7, 0.5), 0.15, PD, axes=ax, k=0.05)
    sc.sphere(eye - bk * 0.75, 0.3, A["VISOR"], k=0.02, mat="glow")
    # field kit: spare track on the glacis, tools and tow cables on the decks, turret bins, aerials, periscopes
    XV = np.array([1.0, 0, 0])
    a_, b_ = np.array([0, -19.6, 6.8]), np.array([0, -15.0, 10.4])
    gv = unit(b_ - a_)
    for s in (-1, 1):
        track_links(sc, a_ + (b_ - a_) * 0.7 + gn * 0.2 + XV * s * 4.6, XV, gv, 2)
    shovel(sc, (9.0, -7.0, 8.05), (9.0, 1.0, 8.05))
    shovel(sc, (-9.0, -5.0, 8.05), (-9.0, 2.5, 8.05), blade=False)
    for s in (-1, 1):
        tow_cable(sc, (s * 6.4, -13.5, 10.78), (s * 6.4, 5.0, 10.78))
        rivets(sc, (s * 7.42, -14.0, 9.3), (s * 7.42, 15.0, 9.3), 16)
        sc.cylinder((s * 4.2, 16.7, 8.6), XV, 0.85, 1.6, 0.3, A["GUN"], k=0.08)                         # mufflers
        for t in (-1.0, 0.0, 1.0):
            sc.torus((s * 4.2 + t, 16.7, 8.6), XV, 0.9, 0.08, colour=PD, k=0.02)
        sc.box((s * 4.2, 16.2, 8.6), (0.3, 0.5, 0.3), 0.05, PD, k=0.03)
        sc.torus((s * 4.8, -18.4, 5.2), XV, 0.55, 0.18, colour=A["GUN"], k=0.04)                      # tow hooks
        sc.torus((s * 4.8, 16.6, 6.0), XV, 0.55, 0.18, colour=A["GUN"], k=0.04)
        for e in (-1, 1):                                                                              # lamp guards
            sc.capsule((s * 5.2 + e * 0.8, -15.9, 9.3), (s * 5.2 + e * 0.6, -17.4, 10.6), 0.09, None, A["GUN"],
                       k=0.02)
        stow_box(sc, Lf(s * 5.65, 4.6, 2.6), (0.45, 1.3, 0.9), lt * s)                                 # turret bins
        grab_rail(sc, Lf(s * 5.25, -3.6, 4.2), Lf(s * 5.25, -1.2, 4.2), lt * s, 0.4)
        rivets(sc, Lf(s * 5.22, -4.6, 0.9), Lf(s * 5.22, 6.4, 0.9), 12)
        aerial(sc, Lf(s * 3.8, 5.6, 5.0), h=9.0 if s < 0 else 7.0, pennant=s < 0)
    for a in (0.6, 1.9, 3.2, 4.5):                                                                     # cupola
        periscope(sc, cu + Z * 0.55 + np.array([np.cos(a), np.sin(a), 0]) * 1.45, (np.cos(a), np.sin(a), 0))
    dh = np.array([-3.6, -12.6, 10.7])                                                                 # driver
    sc.cylinder(dh, Z, 1.2, 0.2, 0.08, PD, k=0.05)
    periscope(sc, dh + np.array([0, -1.3, 0.25]), (0, -1, 0))
    sc.box((3.2, -12.0, 10.85), (1.5, 0.9, 0.6), 0.15, PD, k=0.05)                                    # ammo box
    v_jerrycan(sc, (5.6, 13.6, 11.85), XV)
    v_jerrycan(sc, (5.6, 11.4, 11.85), XV)
    vh.ground_cut(sc)
    from characters2 import _beast_fig
    return _beast_fig({"head": eye})


def pa_jeep(sc):
    """Armoured scout car: a wedge-nosed open-topped hull on four deep tyres, olive-banded, a pintle twin gun, a
    whip aerial with the key pennant, the twin vent stacks behind the crew."""
    S, vh = _vmat(sc)
    P, PD, B = A["PLATE"], A["PLATE_DK"], A["BRONZE"]
    r, w = 3.0, 2.4
    WY = (-9.5, 8.5)
    for x in (-6.4, 6.4):
        for y in WY:
            vh.tyre(sc, (x, y, vh.wheel_z(r)), r, w, S)
            vh.fender(sc, (x, y, vh.wheel_z(r)), r, w, P)
    vh.running_gear(sc, 5.6, WY, vh.wheel_z(r), 4.8, S)
    vh.body_box(sc, (0, -0.5, 6.0), (5.0, 12.5, 2.2), 0.3, P, k=0.12)
    vh.slab(sc, (0, -14.4, 5.0), (0, -9.0, 8.6), 4.8, 0.4, P, inset=1.6, k=0.12)                     # wedge nose
    for s in (-1, 1):
        sc.box((s * 4.8, 1.0, 9.0), (0.35, 6.4, 1.0), 0.15, P, k=0.08)                                  # crew walls
        trim_line(sc, (s * 4.85, -5.4, 10.0), (s * 4.85, 7.4, 10.0))
        trim_line(sc, (s * 5.05, -12.0, 8.0), (s * 5.05, 11.8, 8.0))
        vh.lamp(sc, (s * 3.2, -13.6, 7.0), (0, -1, 0.5), 0.5, S, rim=B)
        sc.box((s * 3.8, 12.05, 6.6), (0.6, 0.08, 0.2), 0.03, A["CHEV"], k=0.02, mat="glow")
    sc.box((0, -5.6, 9.4), (4.6, 0.3, 1.0), 0.1, P, k=0.06)                                            # cowl
    for s in (-1, 1):
        vh.slit(sc, (s * 2.2, -5.95, 9.6), (0, -1, 0), 1.4, S)
    side_sigils(sc, (0, 1.5, 6.0), size=1.4)
    vent_stacks(sc, (0, 10.0, 8.2), (1, 0, 0), gap=5.0, h=2.2, r=0.7)
    post = np.array((0.0, 2.0, 7.5))
    g = post + Z * 4.6
    sc.capsule(post, g, 0.38, 0.3, A["GUN"], k=0.05)
    sc.cylinder(post + Z * 0.2, Z, 1.1, 0.2, 0.08, A["GUN"], k=0.04)
    d = vh.aim(0.6, 0.06)
    dv = np.cross(d, Z)
    sc.box(g, (0.75, 1.6, 0.6), 0.15, P, axes=(dv, d), k=0.05)
    for e in (-1, 1):
        sc.capsule(g + d * 1.2 + dv * e * 0.4, g + d * 7.0 + dv * e * 0.4, 0.24, None, A["GUN"], k=0.03)
        sc.cylinder(g + d * 7.1 + dv * e * 0.4, d, 0.34, 0.25, 0.05, B, k=0.03)
    sc.box(g + d * 1.6 + Z * 1.0, (1.6, 0.15, 1.0), 0.1, P, axes=(dv, d), k=0.05)                     # gun shield
    sg = g + Z * 0.75 - d * 0.6
    sc.sphere(sg, 0.2, A["VISOR"], k=0.02, mat="glow")
    m0 = np.array((-3.6, 9.0, 8.0))
    mast = [m0 + np.array([0, 0.5 * t * t, 13.0 * t]) for t in np.linspace(0, 1, 5)]
    sc.chain(mast, [0.16, 0.13, 0.11, 0.1, 0.09], A["GUN_LT"], k=0.03)
    key_sigil(sc, mast[-1] + Z * 0.6, (0, -1, 0), size=0.7, probe=False)
    _pa_jeep_detail(sc, S, vh, g, d, dv, m0)
    vh.ground_cut(sc)
    from characters2 import _beast_fig
    return _beast_fig({"head": sg})


def _pa_jeep_detail(sc, S, vh, g, d, dv, m0):
    """The scout car's working kit: riveted plate seams and appliqué panels, a brush guard and tow eyes on the nose,
    a searchlight on the cowl, grab handles on the crew walls, pioneer tools and a jerrycan rack on the flanks, a
    spare wheel on the tail, a rolled tarp between the vent stacks, an ammo box on the pintle, an aerial base."""
    P, PD, B, G = A["PLATE"], A["PLATE_DK"], A["BRONZE"], A["GUN"]
    for s in (-1, 1):
        x = s * 5.05
        vh.rivet_line(sc, (x, -12.2, 7.75), (x, 11.6, 7.75), 22, PD, r=0.13)                         # top seam
        vh.rivet_line(sc, (x, -6.2, 4.35), (x, 5.2, 4.35), 10, PD, r=0.13)                            # bottom seam
        vh.plate(sc, (x + s * 0.05, -3.2, 6.4), (1.3, 1.0), (s, 0, 0), PD, rivets=A["WORN"])         # appliqué panels
        vh.plate(sc, (x + s * 0.05, 4.2, 5.4), (0.9, 0.85), (s, 0, 0), PD, rivets=A["WORN"])
        for y in (-3.6, 4.6):                                                                          # grab handles
            sc.chain([(s * 5.1, y - 0.9, 9.4), (s * 5.55, y - 0.8, 9.4), (s * 5.55, y + 0.8, 9.4),
                      (s * 5.1, y + 0.9, 9.4)], [0.12] * 4, G, k=0.03)
        # brush guard over the wedge nose and its lamps, tow eyes below
        sc.chain([(s * 4.3, -13.0, 4.6), (s * 4.3, -15.0, 5.0), (s * 4.3, -14.6, 8.0), (s * 4.3, -10.0, 8.2)],
                 [0.2] * 4, G, k=0.04)
        sc.capsule((s * 3.2, -14.95, 5.0), (s * 3.2, -14.6, 8.0), 0.11, None, G, k=0.03)               # lamp bars
        sc.capsule((s * 3.2, -13.4, 6.9), (s * 3.2, -12.6, 5.9), 0.22, None, G, k=0.04)               # lamp stalks
        sc.torus((s * 2.0, -15.1, 4.6), (1, 0, 0), 0.42, 0.13, colour=G, k=0.03)
        sc.box((s * 2.0, -13.9, 4.6), (0.3, 0.95, 0.3), 0.08, PD, k=0.04)
    for z in (5.0, 8.0):
        sc.capsule((-4.3, -14.95 if z < 6 else -14.6, z), (4.3, -14.95 if z < 6 else -14.6, z), 0.2, None, G, k=0.04)
    # searchlight on the cowl
    sl = np.array((-3.3, -5.4, 11.0))
    sc.capsule(sl - Z * 0.9, sl, 0.18, None, G, k=0.03)
    vh.searchlight(sc, sl + Z * 0.35, (0, -1, 0.1), S, s=0.6)
    # +X flank: shovel and crowbar in brackets; -X flank: two jerrycans in a rack
    X_ = 5.35
    sc.capsule((X_, -6.0, 5.2), (X_, -1.6, 5.2), 0.16, None, "#5a4a36", k=0.03)                       # shovel haft
    sc.box((X_, -0.95, 5.2), (0.08, 0.65, 0.5), 0.06, A["WORN"], k=0.03, mat="metal")                # blade
    sc.capsule((X_, -6.2, 4.75), (X_, -1.2, 4.6), 0.12, None, A["WORN"], k=0.03, mat="metal")           # crowbar
    for y in (-5.0, -2.4):
        sc.box((5.15, y, 4.95), (0.3, 0.18, 0.55), 0.05, G, k=0.03)                                     # brackets
    for y in (-4.9, -2.5):
        vh.jerrycan(sc, (-5.5, y, 5.1), A["CLOTH_LT"])
    sc.box((-5.4, -3.7, 3.5), (0.6, 2.4, 0.12), 0.05, G, k=0.03)                                        # rack shelf
    sc.capsule((-6.0, -6.2, 5.9), (-6.0, -1.2, 5.9), 0.1, None, G, k=0.03)                              # rack strap
    # spare wheel on the tail, a rolled tarp strapped between the vent stacks
    vh.spare(sc, (0, 12.4, 6.0), 2.0, 1.0, S)
    sc.capsule((-1.7, 10.0, 8.85), (1.7, 10.0, 8.85), 0.75, None, A["CLOTH"], k=0.08, noise=(0.04, 5, 0))
    for x in (-1.0, 1.0):
        sc.torus((x, 10.0, 8.85), (1, 0, 0), 0.78, 0.08, colour=A["LEATHER"], k=0.02)
    # ammo box hung on the left of the twin gun's cradle, the belt running in
    ab = g + dv * 1.15 - Z * 0.5 + d * 0.2
    sc.box(ab, (0.45, 0.8, 0.55), 0.08, A["CLOTH_LT"], axes=(dv, d), k=0.04)
    sc.chain([ab + Z * 0.55, ab + Z * 0.8 - dv * 0.4, g + dv * 0.6 + Z * 0.2], [0.14, 0.14, 0.12], B, k=0.04)
    # aerial base
    sc.cylinder(m0 + Z * 0.2, Z, 0.45, 0.35, 0.1, G, k=0.04)


def pa_apc(sc):
    """Tracked transport: a tall slab-sided box on armoured tracks, a big rear ramp with the key, side hatch,
    a roof cupola with a twin gun, vision blocks, the vent stacks on the front deck."""
    S, vh = _vmat(sc)
    P, PD, B = A["PLATE"], A["PLATE_DK"], A["BRONZE"]
    r, w = 3.0, 3.0
    for x in (-8.0, 8.0):
        vh.track(sc, x, -13.0, 13.5, r, w, S, n=6, skirt=P)
    vh.body_box(sc, (0, 0.6, 10.0), (7.0, 14.6, 5.2), 0.35, P, k=0.12)
    vh.slab(sc, (0, -17.0, 6.0), (0, -12.0, 13.0), 6.8, 0.4, P, inset=2.4, k=0.12)
    sc.box((0, -14.4, 4.6), (6.6, 1.6, 1.6), 0.2, PD, k=0.1)
    for s in (-1, 1):
        trim_line(sc, (s * 7.1, -13.4, 15.2), (s * 7.1, 15.2, 15.2))
        trim_line(sc, (s * 7.1, -13.4, 7.6), (s * 7.1, 15.2, 7.6))
        for y in (-6.0, 0.0, 6.0):
            vh.slit(sc, (s * 7.25, y, 13.2), (s, 0, 0), 0.8, S)
        sc.box((s * 7.2, 3.0, 10.6), (0.12, 2.6, 2.6), 0.1, PD, k=0.03)                                 # side hatch
        vh.lamp(sc, (s * 5.4, -15.2, 10.2), (0, -1, 0.4), 0.55, S, rim=B)
    trim_line(sc, (-7.0, -17.0, 6.0), (7.0, -17.0, 6.0), 0.3)
    side_sigils(sc, (0, 3.0, 10.6), size=1.6, disc=False)
    sc.box((0, 15.3, 9.8), (6.0, 0.4, 4.6), 0.2, PD, k=0.06)                                           # rear ramp
    key_sigil(sc, (0, 18, 10.4), (0, 1, 0), size=2.6, disc=P)
    vent_stacks(sc, (0, -9.0, 14.6), (1, 0, 0), gap=8.0, h=2.0, r=0.75)
    cu = np.array((-2.6, 2.0, 15.4))
    sc.cylinder(cu - Z * 0.6, Z, 1.8, 1.2, 0.2, PD, k=0.08)                                           # cupola, sunk in
    sc.torus(cu + Z * 0.6, Z, 1.8, 0.15, colour=B, sharp=1.0, k=0.03)
    d = vh.aim(0.45, 0.05)
    dv = np.cross(d, Z)
    g = cu + Z * 1.25
    sc.cylinder(cu + Z * 0.6, Z, 0.5, 0.5, 0.1, A["GUN"], k=0.05)                                       # pintle
    sc.box(g, (1.0, 1.4, 0.7), 0.2, P, axes=(dv, d), k=0.05)
    for e in (-1, 1):
        sc.capsule(g + d * 1.0 + dv * e * 0.4, g + d * 6.5 + dv * e * 0.4, 0.24, None, A["GUN"], k=0.03)
        sc.cylinder(g + d * 6.6 + dv * e * 0.4, d, 0.34, 0.25, 0.05, B, k=0.03)
    eye = g + d * 0.8 + Z * 0.75
    sc.sphere(eye, 0.24, A["VISOR"], k=0.02, mat="glow")
    sc.box((3.0, 6.0, 15.3), (2.0, 2.0, 0.3), 0.15, PD, k=0.05)                                       # roof hatch
    # field kit: spare track on the glacis, roof racks of cans, bins and bedrolls, tools and firing ports on the
    # flanks, ramp hinges and handles, aerials, rivet rows
    XV = np.array([1.0, 0, 0])
    a_, b_ = np.array([0, -17.0, 6.0]), np.array([0, -12.0, 13.0])
    gv = unit(b_ - a_)
    gnn = np.cross(XV, gv)
    for t in (0.3, 0.52):
        track_links(sc, a_ + (b_ - a_) * t + gnn * 0.2, XV, gv, 4)
    for s in (-1, 1):
        for y in (-4.0, 13.0):                                                                         # roof rack
            sc.capsule((s * 6.4, y, 15.1), (s * 6.4, y, 16.4), 0.12, None, A["GUN"], k=0.03)
        sc.capsule((s * 6.4, -4.0, 16.4), (s * 6.4, 13.0, 16.4), 0.12, None, A["GUN"], k=0.03)
        rivets(sc, (s * 7.05, -13.0, 14.4), (s * 7.05, 14.6, 14.4), 18)
        rivets(sc, (s * 7.05, -13.0, 8.4), (s * 7.05, 14.6, 8.4), 18)
        shovel(sc, (s * 7.3, -11.5, 10.6), (s * 7.3, -4.0, 10.6), blade=(s > 0))
        for y in (-8.5, 9.0, 12.4):                                                                    # firing ports
            sc.cylinder((s * 7.1, y, 11.6), (s, 0, 0), 0.55, 0.15, 0.06, PD, k=0.03)
            sc.sphere((s * 7.28, y, 11.6), 0.15, A["BRONZE"], k=0.02)
        grab_rail(sc, (s * 7.05, 13.4, 13.6), (s * 7.05, 13.4, 9.6), (s, 0, 0), 0.4)
        sc.capsule((s * 4.2, 15.6, 5.4), (s * 1.8, 15.6, 5.4), 0.35, None, A["GUN"], k=0.04)        # ramp hinges
        sc.chain([(s * 4.9, 15.5, 11.2), (s * 4.9, 16.0, 11.2), (s * 4.9, 16.0, 12.8), (s * 4.9, 15.5, 12.8)],
                 [0.12] * 4, A["GUN"], k=0.03)                                                          # ramp handles
        sc.torus((s * 4.6, -16.4, 4.6), XV, 0.55, 0.18, colour=A["GUN"], k=0.04)                      # tow hooks
        aerial(sc, (s * 5.6, 14.0, 15.2), h=9.0 if s > 0 else 7.0, pennant=s > 0)
    for y in (-2.6, 0.2):  # the roof load: cans, a bin and a bedroll on each side
        v_jerrycan(sc, (5.5, y, 16.45), XV)
    stow_box(sc, (5.4, 9.5, 15.9), (0.6, 1.8, 0.7), XV)
    bedroll(sc, (-5.4, -3.2, 15.75), (-5.4, 0.2, 15.75))
    stow_box(sc, (-5.4, 7.0, 15.9), (0.6, 1.6, 0.7), -XV)
    v_jerrycan(sc, (-5.5, 11.2, 16.45), -XV)
    # the flat faces: bolted applique plates down the flanks, ribbed track skirts, a splash board and the driver's
    # periscopes on the glacis, caged headlamps, smoke dischargers on the front corners, a louvred engine grille and
    # tread plate on the roof, a framed and riveted rear ramp with tail lights
    for s in (-1, 1):
        for y in (-10.6, -7.4, -4.2, 7.6, 10.8):
            c_ = np.array((s * 7.1, y, 9.4))
            sc.box(c_, (0.12, 1.45, 0.75), 0.08, PD, k=0.03)
            for dy in (-1.2, 1.2):
                for dz in (-0.5, 0.5):
                    sc.sphere(c_ + (s * 0.13, dy, dz), 0.12, A["GUN_LT"], k=0.02, sharp=1.0)
        for y in np.linspace(-11.5, 12.0, 10):
            q = sc.surface((s * 13.0, y, 6.4), (-s, 0, 0), reach=6)
            if q is not None:
                sc.box(q + (s * 0.06, 0, 0), (0.1, 0.16, 1.1), 0.05, PD, k=0.03)                      # skirt ribs
        lc, ln = np.array((s * 5.4, -15.2, 10.2)), unit((0, -1, 0.4))
        sc.torus(lc + ln * 0.3, ln, 0.9, 0.09, colour=A["GUN"], k=0.02)                                 # lamp cage
        for o in (-0.45, 0.0, 0.45):
            sc.capsule(lc + ln * 0.75 + XV * o - Z * 0.75, lc + ln * 0.75 + XV * o + Z * 0.75, 0.07, None, A["GUN"],
                       k=0.02)
        b0 = np.array((s * 5.8, -12.4, 15.35))                                                          # smoke dischargers
        sc.box(b0, (0.75, 0.6, 0.2), 0.08, PD, k=0.04)
        for i in range(3):
            dn = unit((s * 0.45, -0.6, 0.55 + 0.15 * i))
            sc.cylinder(b0 + XV * s * (i - 1) * 0.42 + Z * 0.35 + dn * 0.3, dn, 0.22, 0.45, 0.05, A["GUN"], k=0.03)
        periscope(sc, (s * 2.4, -13.5, 15.45), (0, -1, 0))
        sc.box((s * 6.5, 15.35, 13.6), (0.35, 0.12, 0.25), 0.05, A["ACC"], k=0.02)                     # tail lights
        sc.box((s * 5.85, 15.78, 9.8), (0.16, 0.1, 4.4), 0.05, P, k=0.02)                               # ramp frame
        rivets(sc, (s * 5.85, 15.9, 6.4), (s * 5.85, 15.9, 13.4), 8)
    sc.box(a_ + (b_ - a_) * 0.8 + gnn * 0.25, (5.6, 0.12, 0.35), 0.06, PD, axes=(XV, gnn), k=0.03)        # splash board
    sc.box((0, -9.0, 15.25), (2.4, 1.6, 0.08), 0.05, PD, k=0.03)                                        # engine grille
    for x in np.linspace(-2.0, 2.0, 9):
        sc.box((x, -9.0, 15.36), (0.07, 1.4, 0.06), 0.02, A["GUN"], k=0.01)
    for i, x in enumerate(np.linspace(-3.0, 3.0, 13)):                                                 # tread plate
        for j, y in enumerate(np.linspace(-12.3, -11.0, 4)):
            a = 0.6 if (i + j) % 2 else -0.6
            dd = np.array((np.cos(a), np.sin(a), 0)) * 0.22
            sc.capsule(np.array((x, y, 15.25)) - dd, np.array((x, y, 15.25)) + dd, 0.05, None, A["GUN_LT"], k=0.01)
    for z in (6.1, 14.2):
        sc.box((0, 15.78, z), (6.0, 0.1, 0.18), 0.05, P, k=0.02)
        rivets(sc, (-5.2, 15.9, z), (5.2, 15.9, z), 12)
    sc.box((0, 15.78, 13.6), (0.9, 0.08, 0.35), 0.05, "#14181c", k=0.02)                             # ramp vision slit
    vh.ground_cut(sc)
    from characters2 import _beast_fig
    return _beast_fig({"head": eye})


def pa_car(sc):
    """Commander's armoured staff car: a long blocky saloon with slit windows, olive grille and bands, key
    pennants on both front wings, a spare on the boot."""
    S, vh = _vmat(sc)
    P, PD, B = A["PLATE"], A["PLATE_DK"], A["BRONZE"]
    r, w = 2.6, 2.0
    WY = (-9.0, 8.4)
    for x in (-5.8, 5.8):
        for y in WY:
            vh.tyre(sc, (x, y, vh.wheel_z(r)), r, w, S)
            vh.fender(sc, (x, y, vh.wheel_z(r)), r, w, P)
    vh.running_gear(sc, 5.0, WY, vh.wheel_z(r), 4.4, S)
    vh.body_box(sc, (0, 0, 5.4), (4.8, 13.0, 1.9), 0.4, P, k=0.15)
    vh.body_box(sc, (0, -8.6, 7.6), (4.3, 4.0, 0.6), 0.3, P, k=0.1)                                    # bonnet
    vh.body_box(sc, (0, 2.0, 9.6), (4.3, 6.2, 2.4), 0.6, P, k=0.15)                                    # cabin
    vh.body_box(sc, (0, 10.4, 7.4), (4.3, 2.8, 0.6), 0.3, P, k=0.1)                                    # boot
    for s in (-1, 1):
        for y in (-0.6, 4.2):
            vh.slit(sc, (s * 4.35, y, 10.4), (s, 0, 0), 1.4, S, h=0.35)
        trim_line(sc, (s * 4.9, -12.6, 6.9), (s * 4.9, 12.8, 6.9))
        vh.lamp(sc, (s * 3.2, -13.0, 6.0), (0, -1, 0), 0.55, S, rim=B)
        pole = np.array((s * 4.2, -11.0, 8.2))
        sc.capsule(pole, pole + Z * 4.2, 0.12, None, B, k=0.03)                                        # pennants
        sc.box(pole + Z * 3.4 + np.array([s * 1.2, 0, 0]), (1.2, 0.08, 0.7), 0.05, A["CLOTH"], k=0.05)
        key_sigil(sc, pole + Z * 3.4 + np.array([s * 1.2, -0.12, 0]), (0, -1, 0), size=0.5, probe=False)
    vh.slit(sc, (0, -4.15, 10.4), unit((0, -1, 0.3)), 3.2, S, h=0.4)
    sc.box((0, -13.0, 5.6), (2.4, 0.15, 1.1), 0.1, B, k=0.05)                                         # grille
    for x in np.linspace(-2.0, 2.0, 7):
        sc.box((x, -13.2, 5.6), (0.08, 0.06, 0.95), 0.02, PD, k=0.02)
    side_sigils(sc, (0, 2.0, 7.2), size=1.3)
    vh.spare(sc, (0, 13.6, 6.4), 2.0, 1.2, S)
    eye = np.array((0, -12.0, 8.2))
    key_sigil(sc, eye, (0, -1, 0.5), size=0.8)
    # coachwork: door seams and handles, armoured shutters over the slits, mirrors, running boards with tread ribs,
    # louvres down the bonnet, a bumper and bull bar with tow hooks, guarded headlamps, a roof rack with a bin, a
    # spotlight and an aerial, tail lights and a rear bumper, rivets along the cabin sill
    XV = np.array([1.0, 0, 0])
    for s in (-1, 1):
        for y in (-3.4, 1.8, 6.9):
            sc.box((s * 4.3, y, 9.6), (0.12, 0.04, 2.0), 0.02, None, op="s", k=0.02)                   # door seams
        for y in (-2.3, 3.0):
            sc.capsule((s * 4.38, y - 0.3, 9.1), (s * 4.38, y + 0.3, 9.1), 0.09, None, A["GUN_LT"], k=0.02)
        for y in (-0.6, 4.2):
            sc.box((s * 4.45, y, 10.95), (0.22, 1.55, 0.08), 0.04, PD, k=0.02)                         # slit shutters
        sc.capsule((s * 4.3, -3.6, 10.4), (s * 5.2, -3.9, 10.8), 0.08, None, A["GUN"], k=0.02)          # mirrors
        sc.box((s * 5.35, -3.9, 10.8), (0.1, 0.4, 0.5), 0.06, PD, k=0.02)
        sc.box((s * 5.15, -0.3, 3.7), (0.55, 5.4, 0.12), 0.05, PD, k=0.03)                              # running boards
        for y in np.linspace(-5.2, 4.6, 12):
            sc.box((s * 5.15, y, 3.84), (0.45, 0.05, 0.04), 0.02, A["GUN_LT"], k=0.01)
        for y in (-4.0, 1.0, 4.4):
            sc.capsule((s * 4.6, y, 4.0), (s * 5.4, y, 3.7), 0.1, None, A["GUN"], k=0.02)
        for y in np.linspace(-11.0, -6.6, 5):
            sc.box((s * 2.9, y, 8.25), (0.9, 0.12, 0.06), 0.03, PD, k=0.02)                            # bonnet louvres
        sc.capsule((s * 1.9, -13.8, 4.5), (s * 1.9, -14.1, 7.4), 0.16, None, A["GUN"], k=0.03)          # bull bar
        sc.torus((s * 2.8, -14.0, 4.0), XV, 0.4, 0.12, colour=A["GUN"], k=0.02)                          # tow hooks
        for z in (5.7, 6.3):
            sc.capsule((s * 2.6, -13.55, z), (s * 3.8, -13.55, z), 0.07, None, A["GUN"], k=0.02)          # lamp guards
        sc.box((s * 3.6, 13.3, 6.6), (0.45, 0.1, 0.3), 0.04, A["ACC"], k=0.02)                          # tail lights
        sc.capsule((s * 3.2, -1.5, 12.55), (s * 3.2, 6.5, 12.55), 0.1, None, A["GUN"], k=0.02)          # roof rack
        for y in (-1.5, 2.5, 6.5):
            sc.capsule((s * 3.2, y, 12.0), (s * 3.2, y, 12.55), 0.1, None, A["GUN"], k=0.02)
        rivets(sc, (s * 4.35, -3.8, 7.6), (s * 4.35, 7.8, 7.6), 14)
    sc.box((0, -13.7, 4.5), (4.4, 0.3, 0.4), 0.12, A["GUN"], k=0.04)                                  # front bumper
    sc.capsule((-1.9, -14.1, 7.4), (1.9, -14.1, 7.4), 0.16, None, A["GUN"], k=0.03)
    sc.capsule((-1.9, -14.0, 6.0), (1.9, -14.0, 6.0), 0.12, None, A["GUN"], k=0.03)
    sc.box((0, 13.5, 4.1), (4.4, 0.3, 0.35), 0.12, A["GUN"], k=0.04)                                   # rear bumper
    for x in (-3.2, 3.2):
        sc.capsule((x, -1.5, 12.55), (x, 6.5, 12.55), 0.1, None, A["GUN"], k=0.02)
    for y in (-1.5, 6.5):
        sc.capsule((-3.2, y, 12.55), (3.2, y, 12.55), 0.1, None, A["GUN"], k=0.02)
    stow_box(sc, (1.4, 3.6, 13.1), (1.1, 1.5, 0.45), XV)
    sc.cylinder((-2.2, -1.0, 12.7), Z, 0.3, 0.25, 0.05, A["GUN"], k=0.03)                              # spotlight
    vh.lamp(sc, (-2.2, -1.3, 13.3), (0, -1, 0.1), 0.42, S, rim=B)
    aerial(sc, (-3.0, 7.4, 12.0), h=7.0)
    vh.ground_cut(sc)
    from characters2 import _beast_fig
    return _beast_fig({"head": eye})


def pa_tanker(sc):
    """Fuel and coolant hauler: an armoured cab, a long gunmetal tank with olive bands and the key, six deep wheels,
    a hose reel, the vent stacks behind the cab."""
    S, vh = _vmat(sc)
    P, PD, B = A["PLATE"], A["PLATE_DK"], A["BRONZE"]
    r, w = 2.8, 2.2
    WY = (-11.5, 4.0, 10.0)
    for x in (-6.0, 6.0):
        for y in WY:
            vh.tyre(sc, (x, y, vh.wheel_z(r)), r, w, S)
    vh.running_gear(sc, 5.2, WY, vh.wheel_z(r), 4.8, S)
    sc.box((0, 0.5, 4.8), (4.6, 14.0, 0.8), 0.2, PD, k=0.08)                                           # chassis
    for y in WY:
        for s in (-1, 1):
            vh.fender(sc, (s * 6.0, y, vh.wheel_z(r)), r, w, P)
    vh.body_box(sc, (0, -11.0, 8.6), (4.8, 3.4, 3.6), 0.5, P, k=0.12)                                  # cab
    vh.slab(sc, (0, -14.6, 6.4), (0, -13.2, 11.6), 4.6, 0.35, P, inset=1.0, k=0.1)
    vh.slit(sc, (0, -14.5, 10.6), unit((0, -1, 0.25)), 3.2, S, h=0.35)
    for s in (-1, 1):
        vh.slit(sc, (s * 4.85, -11.0, 10.6), (s, 0, 0), 1.4, S)
        vh.lamp(sc, (s * 3.4, -14.7, 7.0), (0, -1, 0.2), 0.5, S, rim=B)
        trim_line(sc, (s * 4.9, -14.0, 12.0), (s * 4.9, -7.8, 12.0))
    vent_stacks(sc, (0, -6.6, 5.6), (1, 0, 0), gap=6.6, h=6.2, r=0.7)
    c0 = np.array((0, 4.0, 9.6))
    sc.capsule(c0 - np.array([0, 8.6, 0]), c0 + np.array([0, 8.6, 0]), 4.0, 4.0, P, k=0.1)             # tank
    for s in (-1, 1):  # a capsule's round ends carry one tip sample: paint them, or the bands and hose flood them
        e = c0 + np.array([0, s * 8.6, 0])
        for th in np.arange(0.06, np.pi / 2, 0.075):
            ph = np.linspace(0, 2 * np.pi, max(6, int(2 * np.pi * 4.0 * np.sin(th) / 0.3)), endpoint=False)
            for a_ in ph:
                sc.point(e + 4.0 * np.array([np.cos(a_) * np.sin(th), s * np.cos(th), np.sin(a_) * np.sin(th)]), P)
    for y in (-6.0, -1.0, 4.0, 8.6):
        sc.torus(c0 + np.array([0, y, 0]), (0, 1, 0), 4.05, 0.22, colour=B, sharp=1.0, k=0.04)
    for s in (-1, 1):
        sc.box((s * 2.6, 4.0, 4.9), (0.6, 8.0, 0.8), 0.2, PD, k=0.06)                                  # cradle
    side_sigils(sc, (0, 1.5, 9.6), size=2.0)
    sc.cylinder(c0 + np.array([0, 13.0, 0]), (0, 1, 0), 1.4, 0.4, 0.2, B, k=0.05)
    for y in (-3.0, 6.0):
        sc.cylinder(c0 + np.array([0, y, 4.0]), Z, 0.9, 0.4, 0.15, PD, k=0.06)                         # filler caps
    sc.capsule((-4.0, 13.3, 6.8), (4.0, 13.3, 6.8), 1.1, None, "#1a1a1a", k=0.05)                      # hose reel
    sc.box((0, 13.0, 6.8), (4.2, 0.5, 0.4), 0.1, A["GUN"], k=0.05)
    sc.box((3.8, 14.25, 5.6), (0.6, 0.08, 0.2), 0.03, A["CHEV"], k=0.02, mat="glow")
    sc.box((-3.8, 14.25, 5.6), (0.6, 0.08, 0.2), 0.03, A["CHEV"], k=0.02, mat="glow")
    # fittings: a railed walkway and handwheels along the top, a side ladder, rivet rings at the bands, outlet
    # valves at the back, warning plates; on the cab a roof hatch, periscope, aerial and mirrors; a toolbox and
    # extinguisher on the chassis, mud flaps
    XV = np.array([1.0, 0, 0])
    sc.box(c0 + np.array([0, 1.5, 4.05]), (1.15, 8.0, 0.1), 0.05, PD, k=0.05)                       # walkway
    for x in np.linspace(-0.9, 0.9, 4):
        sc.box(c0 + np.array([x, 1.5, 4.17]), (0.05, 7.8, 0.04), 0.02, A["GUN_LT"], k=0.01)           # treads
    for s in (-1, 1):
        posts = [c0 + np.array([s * 1.25, y, 3.85]) for y in (-5.5, -1.0, 4.0, 9.0)]
        for p in posts:
            sc.capsule(p, p + Z * 1.6, 0.11, None, A["GUN"], k=0.03)
        sc.capsule(posts[0] + Z * 1.6, posts[-1] + Z * 1.6, 0.11, None, A["GUN"], k=0.03)            # rail
    for y in (-3.0, 6.0):
        h = c0 + np.array([0, y, 4.6])
        sc.capsule(h - Z * 0.3, h + Z * 0.3, 0.12, None, A["GUN"], k=0.02)
        sc.torus(h + Z * 0.3, Z, 0.65, 0.1, colour=B, sharp=1.0, k=0.02)                             # handwheels
        for a in (0, np.pi / 2):
            sc.capsule(h + Z * 0.3 + np.array([np.cos(a), np.sin(a), 0]) * 0.6,
                       h + Z * 0.3 - np.array([np.cos(a), np.sin(a), 0]) * 0.6, 0.06, None, B, k=0.02)
    for y in (-4.6, -3.4):  # ladder up the left flank to the walkway
        sc.chain([np.array([4.45, y, 5.6]), np.array([4.45, y, 9.6]), np.array([3.6, y, 12.0]),
                  np.array([2.0, y, 13.6])], [0.12] * 4, A["GUN"], k=0.03)
    for z in np.linspace(6.2, 12.0, 6):
        x = 4.45 if z <= 9.6 else 4.45 - (z - 9.6) / 2.4 * 0.85
        sc.capsule(np.array([x, -4.6, z]), np.array([x, -3.4, z]), 0.09, None, A["GUN_LT"], k=0.02)
    for y in (-6.0, -1.0, 4.0, 8.6):  # rivet rings beside each band
        for a in np.linspace(0.15, np.pi - 0.15, 9):
            sc.sphere(c0 + np.array([np.cos(a) * 4.02, y + 0.45, np.sin(a) * 4.02]), 0.13, PD, k=0.02, sharp=1.0)
    for s in (-1, 1):
        o = c0 + np.array([s * 1.8, 8.6, -3.4])  # outlet pipes and valves under the back of the tank
        sc.chain([o, o + np.array([0, 1.8, -0.6]), o + np.array([0, 3.0, -0.6])], [0.3] * 3, A["GUN"], k=0.05)
        sc.torus(o + np.array([0, 2.0, 0.0]), Z, 0.5, 0.08, colour=A["ACC"], k=0.02, sharp=1.0)
        sc.capsule(o + np.array([0, 2.0, -0.6]), o + np.array([0, 2.0, 0.0]), 0.08, None, A["GUN"], k=0.02)
        q = sc.surface(c0 + np.array([s * 8.0, 9.4, 0.4]), (-s, 0, 0), reach=6)                          # warning plates
        if q is not None:
            sc.box(q, (0.1, 1.0, 0.75), 0.06, A["ACC"], k=0.03)
            sc.box(q + XV * s * 0.08, (0.06, 0.45, 0.45), 0.02, A["PLATE_DK"],
                   axes=(XV, unit((0, 1, 1))), k=0.01)
        sc.box((s * 6.0, 13.3, 3.6), (1.0, 0.1, 1.3), 0.1, "#18191a", k=0.04)                         # mud flaps
        sc.capsule((s * 4.4, 13.2, 4.8), (s * 6.8, 13.2, 4.8), 0.12, None, A["GUN"], k=0.02)
        sc.capsule((s * 4.85, -13.4, 11.2), (s * 6.0, -13.6, 11.6), 0.1, None, A["GUN"], k=0.02)       # mirrors
        sc.box((s * 6.15, -13.6, 11.4), (0.12, 0.45, 0.65), 0.08, PD, k=0.03)
        rivets(sc, (s * 4.85, -13.8, 7.0), (s * 4.85, -8.2, 7.0), 8)
    stow_box(sc, (5.0, -2.6, 5.1), (0.5, 2.2, 0.9), XV)                                                # toolbox
    sc.capsule((-5.0, -2.6, 4.6), (-5.0, -2.6, 6.6), 0.45, None, A["ACC"], k=0.05)                   # extinguisher
    sc.cylinder((-5.0, -2.6, 6.85), Z, 0.22, 0.2, 0.04, A["GUN"], k=0.02)
    sc.box((-4.6, -2.6, 5.5), (0.3, 0.6, 0.15), 0.04, A["GUN"], k=0.02)
    sc.cylinder((1.8, -11.0, 12.3), Z, 1.1, 0.2, 0.08, PD, k=0.05)                                    # cab hatch
    periscope(sc, (-1.6, -12.6, 12.5), (0, -1, 0))
    aerial(sc, (-3.4, -9.0, 12.2), h=8.0, pennant=True)
    # the front end: a heavy bumper with tow hooks, a number plate and fog lamps, a grille over the lower glacis
    # behind a bull bar, an armoured windscreen shutter propped open over the vision slit, air horns on the roof
    sc.box((0, -15.3, 4.7), (5.2, 0.4, 0.5), 0.12, A["GUN"], k=0.04)                                   # bumper
    sc.box((0, -15.72, 4.75), (1.0, 0.05, 0.3), 0.03, "#d8d2c0", k=0.01)                              # number plate
    for i, x in enumerate(np.linspace(-0.7, 0.7, 5)):
        sc.box((x, -15.78, 4.75), (0.07, 0.03, 0.18), 0.01, A["BAND"], k=0.005)
    q = sc.surface((0, -18.0, 7.6), (0, 1, 0), reach=6)
    if q is not None:                                                                                 # grille
        sc.box(q + (0, -0.05, 0), (2.2, 0.1, 0.85), 0.05, B, k=0.02)
        for x in np.linspace(-1.9, 1.9, 9):
            sc.box(q + (x, -0.17, 0), (0.07, 0.06, 0.75), 0.02, PD, k=0.01)
    for s in (-1, 1):
        sc.torus((s * 3.4, -15.8, 4.4), XV, 0.45, 0.14, colour=A["GUN"], k=0.02)                       # tow hooks
        vh.lamp(sc, (s * 4.4, -15.75, 5.55), (0, -1, 0), 0.3, S, rim=B)                              # fog lamps
        sc.capsule((s * 2.6, -15.4, 5.1), (s * 2.6, -15.9, 9.0), 0.15, None, A["GUN"], k=0.03)          # bull bar
        sc.capsule((s * 2.8, -14.6, 10.0), (s * 2.8, -15.55, 11.9), 0.08, None, A["GUN"], k=0.02)       # shutter props
        sc.capsule((s * 3.6, -12.8, 12.55), (s * 3.6, -13.9, 12.65), 0.17, None, B, k=0.03)            # air horns
        sc.cylinder((s * 3.6, -14.05, 12.65), (0, 1, 0), 0.38, 0.15, 0.04, B, k=0.02)
    sc.capsule((-2.6, -15.9, 9.0), (2.6, -15.9, 9.0), 0.15, None, A["GUN"], k=0.03)
    sc.capsule((-2.6, -15.65, 7.0), (2.6, -15.65, 7.0), 0.12, None, A["GUN"], k=0.03)
    sv = unit((0, -1, 0.35))
    sc.capsule((-3.2, -14.4, 11.65), (3.2, -14.4, 11.65), 0.15, None, A["GUN"], k=0.03)                 # shutter hinge
    sc.box(np.array((0, -14.4, 11.65)) + sv * 0.95, (3.3, 0.9, 0.1), 0.06, PD, axes=(XV, sv), k=0.03)
    eye = np.array((0, -14.6, 10.6))
    vh.ground_cut(sc)
    from characters2 import _beast_fig
    return _beast_fig({"head": eye})


def _mkv(fn):
    import vehicles as vh
    return vh._mk(fn)


POWER_ARMOUR = {
    "pa_rifleman": pa_rifleman, "pa_kneeling": pa_kneeling, "pa_officer": pa_officer, "pa_sergeant": pa_sergeant,
    "pa_gunner": pa_gunner, "pa_sniper": pa_sniper, "pa_scout": pa_scout, "pa_grenadier": pa_grenadier,
    "pa_shotgunner": pa_shotgunner, "pa_sword_pistol": pa_sword_pistol,
    "pa_power_knight": pa_power_knight, "pa_hostage": pa_hostage, "pa_wounded": pa_wounded, "pa_necromancer": pa_necromancer, "pa_medic": pa_medic, "pa_radio": pa_radio,
    "pa_axe": pa_axe, "pa_cursed_blade": pa_cursed_blade, "pa_psycho": pa_psycho, "pa_hypnotist": pa_hypnotist,
    "pa_engineer": pa_engineer, "pa_arcanist": pa_arcanist, "pa_chaplain": pa_chaplain, "pa_bard": pa_bard,
    "pa_bard_b": pa_bard_b,
    "pa_druid": pa_druid, "pa_martial": pa_martial, "pa_bearer": pa_bearer, "pa_flamer": pa_flamer,
    "pa_rocket": pa_rocket, "pa_emplacement": pa_emplacement, "pa_ghillie": pa_ghillie, "pa_cavalry": pa_cavalry,
    "pa_rider": pa_rider, "pa_packrat": pa_packrat, "pa_flyer": pa_flyer,
    "pa_tank": _mkv(pa_tank), "pa_jeep": _mkv(pa_jeep), "pa_apc": _mkv(pa_apc), "pa_car": _mkv(pa_car),
    "pa_tanker": _mkv(pa_tanker),
}
