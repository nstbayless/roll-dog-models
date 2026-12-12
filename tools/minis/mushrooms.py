"""Armed mushroom folk: the mushroom_folk body (bulbous stalk, stubby legs, face under the cap) rebuilt at human
scale so the squad IK (place_hand / hold) can put real hands on big, crude, woodland-made weapons; the whole
figure is then scaled down. Each has its own cap species, build and pose:
mushroom_sword (fly agaric, planted greatsword), mushroom_rifle (porcini, shouldered long rifle),
mushroom_rocket (shaggy inkcap, log tube firing a puffball), mushroom_crossbow (chanterelle, antler-prod crossbow).
"""
import numpy as np

from body import Figure, base, scale_joints, R, L
from scene import unit, shade
from characters2 import std_material, socket_eye, BONE
from squad import hold, place_hand
from specialists import frame
from variants import fl_rifle, fl_crossbow, fl_launcher, _yaw

MYCEL = "#e6dfcc"  # mycelium wraps and threads
OLD_IRON, WOOD_M, WOOD_MD = "#5c5750", "#6e4e30", "#4a3424"


def mush_body(sc, stalk, cap_z, girth=1.0, build="avg", lean=0.0, twist=0.0, feet=((-1.9, 0.4), (1.9, -0.6)),
              eye="#141210"):
    """Stalk body at human scale (cap underside at cap_z). Returns a Figure whose shoulders sit on the stem, for
    place_hand/hold; arms are added by those. Call cap and face helpers next, before the arms."""
    sc.texture((0.04, 3.0, 0), stalk)
    f = Figure(sc, stalk, build=build, lean=lean, twist=twist)
    for (x, y) in feet:  # stubby legs ending in rounded feet with a few mycelium threads into the ground
        s = np.sign(x)
        hip = f.t(s * 1.5, 0.3, 11.5)
        an = np.array([x, y, 4.3])
        kn = (hip + an) / 2 + (s * 0.35, -0.3, 0)
        sc.chain([hip, kn, an], [1.45 * girth, 1.2 * girth, 1.05 * girth], stalk, k=0.4)
        sc.ellipsoid(an + (s * 0.15, -0.7, -0.75), (1.15 * girth, 1.6 * girth, 0.62), stalk, k=0.35)
        for a in (0.4, 2.0, 3.6, 5.0):
            d = np.array([np.cos(a + x), np.sin(a + x), 0])
            p = an + d * 0.9 * girth + (0, 0, -0.9)
            sc.chain([p, p + d * 0.9 + (0, 0, -0.45), p + d * 1.7 + (0, 0, -0.7)], [0.14, 0.1, 0.05], MYCEL, k=0.08)
    sc.ellipsoid(f.t(0, 0.3, 14.6), (3.3 * girth, 3.0 * girth, 5.0), stalk, k=0.8)  # bulbous body
    sc.capsule(f.t(0, 0.3, 17.0), f.t(0, 0.3, cap_z + 0.5), 2.45 * girth, 2.1 * girth, stalk, k=0.7)  # stem
    for s in (R, L):
        f.J["shoulder" + s] = f.t((-1 if s == R else 1) * (2.2 * girth + 0.3), 0.3, 20.6)
    f.J["chest"] = f.t(0, 0.3, 19.5)
    f.J["head"] = f.t(0, -1.2, 22.6)
    f._eye = eye
    return f


def face(sc, f, eye="#141210", z=22.6, frown=False):
    """Eyes, brow and mouth carved into the front of the stem (probe before any arms exist)."""
    with sc.dense(1.6):
        inward = unit(f.t(0, 0, z) - f.t(0, -1, z))  # follows the twist, so both eyes land on the stem's front
        qs = [sc.surface(f.t(x, -9, z), inward, reach=12) for x in (-0.85, 0.85)]
        for x, q in zip((-1, 1), qs):
            if q is None:
                continue
            socket_eye(sc, q + (0, 0.15, 0), 0.45, eye, mat="gloss")
            a = q + (x * 0.75, 0.05, 0.7 + (0.0 if frown else 0.12))
            b = q + (-x * 0.3, -0.1, 0.5 if frown else 0.7)
            sc.capsule(a, b, 0.22, None, shade(f.skin, 0.9), k=0.15)  # brow
        qm = sc.surface(f.t(0, -9, z - 1.4), inward, reach=12)
        if qm is not None:
            sc.ellipsoid(qm, (0.6, 0.3, 0.14 if frown else 0.2), None, op="s", k=0.06)


def spots(sc, centre, pts, colour, r=(0.5, 0.75), top=40):
    """Warts dropped onto the cap from above."""
    with sc.detail(0.12):
        for i, (x, y) in enumerate(pts):
            q = sc.surface(centre + (x, y, top - centre[2]), (0, 0, -1), reach=top)
            if q is not None:
                sc.sphere(q, r[0] + (r[1] - r[0]) * ((i * 0.618) % 1), colour, k=0.12, sharp=1.0)


def wraps(sc, a, b, r, n=4, colour=MYCEL):
    """Rings of fibrous mycelium bound round a shaft from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    for t in np.linspace(0, 1, n):
        sc.torus(a + (b - a) * t, d, r, 0.11, colour=colour, k=0.05, noise=(0.03, 9, 1))


# ---------------------------------------------------------------- fly agaric with a planted greatsword
def mushroom_sword(sc):
    STALK, CAP, WART, GILL = "#ece4d0", "#b8281e", "#f4efe2", "#e2d6bc"
    std_material(sc); sc.material("satin", CAP); sc.material("metal", OLD_IRON)
    base(sc, ground="#4a4c34", tufts=[(-6, 4.5, 6, 1.2), (6.5, 3.5, 5, 1.1)], grass="#5a7a33",
         rocks=[(6.5, -4.5, 1.2, 1.0, 0.5)])
    S = 0.66
    with sc.scaled(S):
        f = mush_body(sc, STALK, 27.0, girth=0.9, build="slim", lean=0.06, twist=-0.18,
                      feet=((-2.4, 0.9), (2.3, -1.0)))
        C = f.t(0, 0.3, 27.0)
        sc.ellipsoid(C + (0, 0, 0.9), (6.4, 6.2, 4.3), CAP, k=0.2, clip=((0, 0, -1), C), clipk=0.15)
        sc.ellipsoid(C, (6.1, 5.9, 0.5), GILL, k=0.2)
        spots(sc, C, [(0, 0), (2.6, 1.2), (-2.4, 1.6), (1.2, -2.8), (-1.8, -2.3), (3.4, -1.6), (-3.6, -0.6),
                      (0.6, 3.4), (-0.8, -4.6), (4.6, 0.4), (-4.3, 2.6), (2.4, 4.0), (3.0, -3.8), (-3.2, -3.4),
                      (1.0, 1.6), (-1.0, 0.4)], WART)
        # the ring (annulus) hanging round the stem like a little skirt
        sc.cone(C[0], C[1], 24.9, 26.7, 2.75, 1.9, GILL, folds=9, famp=0.25, shell=0.14, expo=1.0, k=0.25)
        face(sc, f, z=23.4, frown=True)
        # greatsword planted point-down in front, both hands stacked on the long grip, nearly its own height
        up = unit(np.array([0.1, 0.18, 1.0]))  # blade leans a touch forward and to its right
        gR = f.t(-2.6, -4.2, 21.6)  # hands raised high on the grip, beside the body so the face stays clear
        gL = gR - up * 1.35
        fwd = unit(np.array([0, -1.0, 0]) - up * up[1])
        place_hand(f, R, gR, fwd, np.cross(up, fwd), pole=(-1, 0.4, -1))
        place_hand(f, L, gL, fwd, -np.cross(up, fwd), pole=(1, 0.4, -1))
        for s in (R, L):
            f.wraps(s, MYCEL, 0.55)
        v = unit(np.cross(up, (0, 1, 0)))  # blade's width runs across the figure, flat to the front
        guard = gL - up * 1.0
        tip = guard - up * ((guard[2] - 2.7) / up[2])
        sc.capsule(guard - up * 0.1, gR + up * 1.6, 0.4, 0.36, WOOD_MD, k=0.05)          # long grip
        wraps(sc, gL - up * 0.6, gR + up * 1.2, 0.43, n=6)
        sc.ellipsoid(gR + up * 2.15, (0.8, 0.8, 0.85), BONE, axes=(v, up), k=0.08)      # knucklebone pommel
        sc.chain([guard - v * 3.9 + up * 0.8, guard - v * 2.0, guard + v * 2.0, guard + v * 3.9 + up * 0.8],
                 [0.36, 0.58, 0.58, 0.36], BONE, k=0.12)                                  # antler crossguard
        L_ = np.linalg.norm(tip - guard)
        w_ = unit(np.cross(v, up))
        for i in range(5):  # broad, crude old-iron blade, narrowing in steps to the point
            t0, t1 = i / 5, (i + 1) / 5
            a, b = guard - up * L_ * t0, guard - up * L_ * t1
            hw = 2.6 - 0.9 * t1 if i < 4 else 1.4  # a broad slab
            if i < 4:
                sc.box((a + b) / 2, (hw, np.linalg.norm(b - a) / 2 + 0.1, 0.3), 0.1, OLD_IRON, axes=(v, up), k=0.06,
                       sharp=1.0)
            else:
                sc.ellipsoid((a + b) / 2 + up * 0.2, (hw, np.linalg.norm(b - a) / 2 + 0.6, 0.3), OLD_IRON,
                             axes=(v, up), k=0.06, sharp=1.0)
        sc.box(guard - up * L_ * 0.4, (0.25, L_ * 0.33, 0.36), 0.08, shade(OLD_IRON, 0.75), axes=(v, up), k=0.03)  # fuller
        for t, sd in ((0.2, 1), (0.47, -1), (0.66, 1)):  # chips knocked out of the edges
            sc.sphere(guard - up * L_ * t + v * sd * (2.6 - 0.9 * t), 0.45, None, op="s", k=0.04)
    scale_joints(f, S)
    return f


# ---------------------------------------------------------------- porcini with a long rifle
def mushroom_rifle(sc):
    STALK, CAP, PORE = "#dccba4", "#6e4024", "#cdb86a"
    std_material(sc); sc.material("satin", CAP)
    base(sc, ground="#4f4a36", rocks=[(-6.5, 4.5, 1.6, 1.2, 0.6), (6.5, 5, 1.0, 0.8, 0.4)], tufts=[(5, -5, 5, 1.0)])
    S = 0.6  # short and stout
    with sc.scaled(S):
        f = mush_body(sc, STALK, 25.4, girth=1.18, build="heavy", lean=0.12, twist=0.12,
                      feet=((-2.2, 1.6), (2.2, -1.8)))
        C = f.t(0, 0.3, 25.4)
        sc.ellipsoid(C + (0, 0, 1.5), (6.9, 6.6, 4.6), CAP, k=0.2, clip=((0, 0, -1), C + (0, 0, -0.3)), clipk=0.2,
                     noise=(0.05, 2.5, 0))  # fat bun cap
        sc.ellipsoid(C + (0, 0, -0.25), (6.6, 6.3, 0.6), PORE, k=0.2)
        face(sc, f, z=23.6)
        d = _yaw(unit((0.04, -1, 0.03)), -0.4)  # shouldered, aim swung across the body
        u = np.array([0, 0, 1.0])
        ws = 2.1
        butt = f.J["shoulderR"] + np.array([0.6, -0.9, -0.3])
        P0 = butt + (d * 2.9 + u * 0.85) * ws
        hold(f, P0, d, u, fore=4.2, poleR=(-1, 0.3, -0.6), poleL=(0.5, -0.2, -1))
        for s in (R, L):
            f.wraps(s, MYCEL, 0.5)
        with sc.scaled(ws, pivot=P0):
            fl_rifle(sc, P0, d, u, WOOD_M, OLD_IRON, BONE, s=1.2)
            dd, uu, vv = frame(d, u)
            for t in (1.4, 3.6, 6.2):  # barrel lashed to the stock with mycelium
                sc.torus(P0 + dd * t - uu * 0.15, dd, 0.4, 0.1, colour=MYCEL, k=0.03, noise=(0.03, 9, 1))
            sc.capsule(P0 + dd * 8.8, P0 + dd * 10.3, 0.15, 0.02, BONE, k=0.04)  # bone bayonet
            sc.capsule(P0 + dd * 8.4 - uu * 0.1, P0 + dd * 9.0, 0.22, None, MYCEL, k=0.05)
    scale_joints(f, S)
    return f


# ---------------------------------------------------------------- shaggy inkcap with a log rocket tube
def mushroom_rocket(sc):
    STALK, CAP, SCALE, INK = "#efebe2", "#ece7dc", "#b6a68a", "#1c1a1f"
    std_material(sc); sc.material("satin", CAP); sc.material("gloss", INK)
    base(sc, ground="#45473a", rocks=[(6.5, 4.5, 1.5, 1.2, 0.6)], tufts=[(-6, -4.5, 5, 1.1)], grass="#5a7a33")
    S = 0.64  # tall and thin
    with sc.scaled(S):
        f = mush_body(sc, STALK, 26.5, girth=0.85, build="avg", lean=-0.05, twist=0.22,
                      feet=((-2.7, -0.6), (2.6, 1.2)))
        C = f.t(0, 0.3, 26.5)
        sc.ellipsoid(C + (0, 0, 4.2), (3.9, 3.8, 6.4), CAP, k=0.2, clip=((0, 0, -1), C), clipk=0.1)  # tall bell
        rng = np.random.default_rng(5)
        with sc.detail(0.15):
            for i in range(46):  # shaggy upturned scales over the bell
                a = rng.uniform(0, 2 * np.pi)
                z = rng.uniform(1.2, 9.0)
                rr = 3.9 * np.sqrt(max(0.05, 1 - ((z - 4.2) / 6.4) ** 2))
                p = C + (np.cos(a) * (rr + 2), np.sin(a) * (rr + 2), z)
                q = sc.surface(p, unit(C + (0, 0, z) - p), reach=4)
                if q is not None:
                    o = unit(q - (C + (0, 0, z)))
                    sc.capsule(q - o * 0.1, q + o * 0.35 + (0, 0, -0.55), 0.24, 0.06, SCALE, k=0.08)
        # the bell's lower edge blackens as it dissolves into ink: graded bands laid flush on the cap itself (no
        # separate ring), wavy-edged, with a few ink drips running off the edge
        for dz, grow, col in ((2.4, 0.03, "#b4aca2"), (1.4, 0.05, "#6e6862"), (0.6, 0.07, INK)):
            sc.ellipsoid(C + (0, 0, 4.2), (3.9 + grow, 3.8 + grow, 6.4 + grow), col, k=0.25,
                         clip=((0, 0, 1), C + (0, 0, dz)), clip2=((0, 0, -1), C), clipk=0.25, noise=(0.06, 1.5, 0))
        for a in np.linspace(0.3, 2 * np.pi + 0.3, 7, endpoint=False):
            p = C + (np.cos(a) * 2.9, np.sin(a) * 2.82, 0.12)  # the bell edge is narrower than its middle
            sc.capsule(p, p + (0, 0, -0.4 - 0.5 * ((a * 3) % 1)), 0.18, 0.1, INK, k=0.1)
        face(sc, f, z=24.4)
        # log tube on the right shoulder with a puffball warhead; both grips forward of it
        d = _yaw(unit((0.0, -1, 0.06)), -0.3)
        u = np.array([0, 0, 1.0])
        ws, r_ = 1.8, 0.95
        T = f.J["shoulderR"] + np.array([0.1, 0, 0.45 + r_ * ws]) + d * 1.4 * ws
        P0 = T - u * (0.4 + r_) * ws
        hold(f, P0, d, u, fore=2.2 * ws, poleR=(-1, 0.2, -1), poleL=(0.5, -0.3, -1))
        for s in (R, L):
            f.wraps(s, MYCEL, 0.6)
        with sc.scaled(ws, pivot=P0):
            fl_launcher(sc, P0, d, u, tube=WOOD_M, band=MYCEL, warhead="#d6cca8", grip=WOOD_MD, fuse="#b8ff8a",
                        r=r_)
            dd, uu, vv = frame(d, u)
            Tt = P0 + uu * (0.4 + r_)
            for t, a in ((-2.2, 0.5), (1.0, 2.4), (2.4, 4.0)):  # bark knots and a sprouting shelf fungus
                o = uu * np.cos(a) + vv * np.sin(a)
                sc.sphere(Tt + dd * t + o * r_, 0.22, WOOD_MD, k=0.1)
            o = -vv
            sc.ellipsoid(Tt - dd * 1.6 + o * (r_ + 0.25), (0.6, 0.45, 0.14), "#b07a3a", axes=(dd, o), k=0.1)
    scale_joints(f, S)
    return f


# ---------------------------------------------------------------- chanterelle with a heavy crossbow
def mushroom_crossbow(sc):
    STALK, CAP, RIDGE = "#e8bf6a", "#df9a2a", "#eab454"
    std_material(sc); sc.material("satin", CAP)
    base(sc, ground="#4b4a34", tufts=[(-6.5, -3.5, 6, 1.2), (6, 4.5, 5, 1.1)], grass="#5a7a33",
         rocks=[(-6, 5, 1.3, 1.0, 0.5)])
    S = 0.63
    with sc.scaled(S):
        f = mush_body(sc, STALK, 25.4, girth=1.0, build="muscular", lean=0.08, twist=-0.28,
                      feet=((-2.0, -1.6), (2.3, 1.4)))
        C = f.t(0, 0.3, 25.4)
        # chanterelle: a wavy, rolled-edge cap with a shallow dip on top, flaring out of the stem in a funnel
        # with blunt false gills running down it
        sc.cone(C[0], C[1], C[2] - 2.2, C[2] + 1.0, 2.1, 5.0, CAP, folds=9, famp=0.3, expo=0.7, k=0.6)
        sc.ellipsoid(C + (0, 0, 1.5), (5.9, 5.6, 1.6), CAP, k=0.6, noise=(0.22, 1.3, 0))
        sc.torus(C + (0, 0, 1.0), (0, 0, 1), 5.5, 0.55, Rv=5.2, colour=CAP, k=0.4, noise=(0.2, 1.4, 0))  # rolled rim
        sc.ellipsoid(C + (0, 0, 3.4), (4.2, 4.0, 1.3), None, op="s", k=0.6)
        for a in np.linspace(0, 2 * np.pi, 18, endpoint=False):
            o = np.array([np.cos(a), np.sin(a), 0])
            sc.capsule(C + o * 2.0 + (0, 0, -2.0), C + o * 4.6 + (0, 0, 0.5), 0.12, 0.1, RIDGE, k=0.25)
        face(sc, f, z=23.3, frown=True)
        # heavy crossbow at the hip, swung across the body: wide antler prod, bone and old iron
        ws = 2.1
        d = unit(np.array([0.35, -1, -0.1]))
        u = unit(np.array([0, 0, 1.0]) - d * d[2])
        P0 = f.t(-1.9, -4.2, 17.0)
        hold(f, P0, d, u, fore=2.1, poleR=(-1, 0.4, -0.8), poleL=(1, 0, -1))
        for s in (R, L):
            f.wraps(s, MYCEL, 0.55)
        with sc.scaled(ws, pivot=P0):
            fl_crossbow(sc, P0, d, u, WOOD_M, BONE, string=MYCEL, span=3.6)
            dd, uu, vv = frame(d, u)
            tip = P0 + dd * 2.9
            for s_ in (-1, 1):  # thick antler limbs over the prod, with a tine on each
                m_ = tip + vv * s_ * 3.6 * 0.6 - dd * 0.2
                sc.chain([tip, m_, tip + vv * s_ * 3.6 - dd * 0.9], [0.42, 0.32, 0.2], BONE, k=0.08)
                sc.capsule(m_, m_ + dd * 0.7 + uu * 0.5, 0.18, 0.05, BONE, k=0.06)
            sc.box(P0 + dd * 0.6, (0.36, 2.4, 0.4), 0.12, WOOD_M, axes=(vv, dd), k=0.08)  # heavier stock
            for t in (-1.0, 1.8):
                sc.torus(P0 + dd * t, dd, 0.36, 0.08, colour=MYCEL, k=0.03, noise=(0.03, 9, 1))
            sc.sphere(P0 + dd * 2.9, 0.32, OLD_IRON, k=0.05)  # iron cap where the prod is lashed on
    scale_joints(f, S)
    return f


MUSHROOMS = {"mushroom_sword": mushroom_sword, "mushroom_rifle": mushroom_rifle, "mushroom_rocket": mushroom_rocket,
             "mushroom_crossbow": mushroom_crossbow}
