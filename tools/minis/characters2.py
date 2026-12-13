"""Second wave: 30 heroes, humanoid monsters and creatures. Shared weapon/armour helpers at the top.
Read NOTES.md before adding more."""
import numpy as np

from body import Figure, base, sgn, scale_joints, flight_stand, R, L
from monsters import Frame, beast_head, wing, tail, quadruped, spider, eyes
from scene import unit, shade, perp_frame

STEEL, IRON, BRASS, GOLD, SILVER = "#a9adb3", "#5d6166", "#c49a3a", "#d4a72c", "#c3c7cf"
WOOD, WOOD_DK, LEATHER, LEATHER_DK = "#6b4a2c", "#4a3320", "#6b4426", "#3f2a1a"
BONE, IVORY = "#d9cfb4", "#e8dfc8"

# ---------------------------------------------------------------- poses
IDLE = (((-1.7, -0.2, 10.4), (-2.0, 0.2, 4.1), (-0.25, -1, 0)), ((1.8, -0.5, 10.4), (2.1, -0.2, 4.1), (0.25, -1, 0)))
WIDE = (((-2.4, 0.3, 10.4), (-2.9, 0.8, 4.1), (-0.3, -1, 0)), ((2.5, -1.0, 10.4), (3.0, -1.4, 4.1), (0.3, -1, 0)))
STRIDE = (((-1.8, 1.0, 10.2), (-2.0, 2.6, 4.3), (-0.15, -1, -0.15)), ((1.8, -2.2, 10.0), (2.0, -2.3, 4.1), (0.3, -1, 0)))


def legs(f, pose=IDLE):
    for side, (kn, an, ft) in zip((R, L), pose):
        f.leg(side, kn, an, foot=ft)


def std_material(sc):
    sc.material("metal", STEEL, IRON, BRASS, GOLD, SILVER)
    sc.material("leather", LEATHER, LEATHER_DK)
    sc.material("satin", WOOD, WOOD_DK, BONE, IVORY)


def arm_down(f, side, style="relaxed", out=0.0):
    x = sgn(side)
    f.arm(side, (x * (3.5 + out), 0.4, 19.7), (x * (3.8 + out * 1.6), -0.2, 16.2), style, palm=(-x, 0, 0))


def arm_staff(f, side):
    """Hand at shoulder height out to the side, gripping a vertical shaft."""
    x = sgn(side)
    f.arm(side, (x * 4.3, 1.1, 20.0), (x * 5.0, -2.4, 20.8), "grip", palm=(-x, 0, 0))


def arm_guard(f, side, fwd=(0.2, -0.75, -0.6)):
    """One-handed weapon held forward, blade up and forward along +gripaxis."""
    x = sgn(side)
    f.arm(side, (x * 4.2, -0.6, 20.0), (x * 3.2, -3.4, 20.6), "grip", palm=(-x, 0, 0), fwd=(x * -fwd[0] * -1, fwd[1], fwd[2]))


def arm_shield(f, side):
    """Shield arm: forearm laid across the body behind the shield (never pointing through it), fist on the grip.
    Returns the forearm midpoint and the shield's facing, angled a little outward."""
    x = sgn(side)
    sh = f.J["shoulder" + side]
    el = sh + np.array([x * 0.65, -1.35, -3.5])
    wr = el + np.array([-x * 2.45, -2.4, 0.3])
    fa = unit(wr - el)
    f.arm(side, el, wr, "fist", palm=(0, 1, 0), fwd=fa)
    n = unit(np.array([x * 0.5, -1, 0.05]))
    n = unit(n - fa * np.dot(n, fa))  # face square to the forearm
    return el + (wr - el) * 0.5, n


# ---------------------------------------------------------------- props
def blade_frame(d):
    w = unit(np.cross(d, (0, 0, 1)) if abs(d[2]) < 0.9 else np.cross(d, (1, 0, 0)))
    return w, d


def sword(sc, g, d, length=7.0, width=0.26, blade=STEEL, hilt=BRASS, grip=LEATHER_DK, guard=1.0, curved=0.0, face=None, thick=0.055):
    """`face`: optional direction the blade's edge should lie along (so the flat shows to the camera)."""
    d = unit(d)
    w, _ = blade_frame(d)
    if face is not None:
        w = unit(np.asarray(face, float) - d * np.dot(face, d))
    sc.capsule(g - d * 0.65, g + d * 0.6, 0.17, None, grip, k=0.04, noise=(0.02, 12, 2))
    sc.sphere(g - d * 0.8, 0.24, hilt, k=0.04, sharp=1.0)
    sc.box(g + d * 0.72, (0.6 * guard, 0.1, 0.13), 0.05, hilt, axes=(w, d), k=0.04, sharp=1.0)
    base_ = g + d * 0.8
    if curved:
        n = unit(np.cross(w, d))
        pts = [base_ + d * length * t + w * curved * length * t * t for t in np.linspace(0, 1, 5)]
        for i in range(4):
            seg = pts[i + 1] - pts[i]
            sc.box((pts[i] + pts[i + 1]) / 2, (width * (1 - 0.15 * i), np.linalg.norm(seg) / 2 + 0.05, thick), 0.03,
                   blade, axes=(np.cross(unit(seg), n), unit(seg)), k=0.03, sharp=1.0)
    else:
        sc.box(base_ + d * length * 0.45, (width, length * 0.45, thick), 0.03, blade, axes=(w, d), k=0.03, sharp=1.0)
        sc.ellipsoid(base_ + d * length * 0.9, (width, length * 0.12, thick), blade, axes=(w, d), k=0.03, sharp=1.0,
                     clip=(-d, base_ + d * length * 0.9))
        sc.box(base_ + d * length * 0.42, (0.05, length * 0.38, thick + 0.015), 0.02, shade(blade, 0.8), axes=(w, d), k=0.02)


def shaft(sc, g, d, below, above, r=0.2, colour=WOOD):
    d = unit(d)
    sc.capsule(g - d * below, g + d * above, r, r * 0.92, colour, k=0.05, noise=(0.025, 7, 1))
    return g - d * below, g + d * above


def round_shield(sc, c, n, R=2.6, face=WOOD, rim=IRON, boss=IRON, emblem=None):
    n = unit(n)
    sc.cylinder(c, n, R, 0.14, 0.12, face, k=0.05, noise=(0.02, 5, 1))
    sc.torus(c + n * 0.08, n, R, 0.16, colour=rim, k=0.05, sharp=1.0)
    sc.sphere(c + n * 0.15, R * 0.24, boss, k=0.08, sharp=1.0)
    if emblem:
        u, v = perp_frame(n)
        for t in np.linspace(-R * 0.75, R * 0.75, 9):
            for a in (u, v):
                q = sc.surface(c + n * 3 + a * t, -n)
                if q is not None:
                    sc.point(q, emblem)


def kite_shield(sc, c, n, H=4.4, Wd=2.4, face="#e9e2d0", rim=STEEL, emblem="#8a1f1f"):
    n = unit(n)
    up = unit(np.array([0, 0, 1.0]) - n * n[2])
    sc.ellipsoid(c, (Wd, H, 0.6), face, axes=(np.cross(up, n), up), shell=0.12, k=0.05, sharp=0.95,
                 clip=(-n, c + n * 0.25), clipk=0.05)
    sc.capsule(c + up * H * 0.7, c - up * H * 0.75, 0.2, None, emblem, k=0.05, sharp=1.0)
    sc.capsule(c + up * H * 0.25 - np.cross(up, n) * Wd * 0.7, c + up * H * 0.25 + np.cross(up, n) * Wd * 0.7, 0.2,
               None, emblem, k=0.05, sharp=1.0)
    return up


def shield_heraldry(sc, c, n, up, H=4.4, Wd=2.4, gilt="#c9a227", rim=STEEL, bordure="#9a2121"):
    """Heraldry laid on a kite_shield's face (opt-in): a steel rim with a ring of rivet studs, a narrow red
    bordure inside it, and a gilt sun in splendour (a domed boss with alternating straight and wavy rays)."""
    n, up = unit(n), unit(up)
    rt = np.cross(up, n)

    def on(u, v, lift=0.0):
        p = c + rt * u + up * v
        q = sc.surface(p + n * 3.0, -n, reach=5.0)
        return None if q is None else q + n * lift

    def ring(fr, m):
        pts = [on(fr * Wd * np.cos(a), fr * H * np.sin(a)) for a in np.linspace(0, 2 * np.pi, m, endpoint=False)]
        return [p for p in pts if p is not None]

    with sc.detail(0.06):
        rp = ring(0.86, 48)
        sc.chain(rp + rp[:1], [0.17] * (len(rp) + 1), rim, k=0.06, sharp=0.97)              # steel rim
        for p in ring(0.75, 18):
            sc.sphere(p, 0.15, rim, k=0.04, sharp=0.97)                                      # rivet studs
        bp = ring(0.64, 44)
        sc.chain(bp + bp[:1], [0.09] * (len(bp) + 1), bordure, k=0.04, sharp=0.97)          # bordure
        v0 = H * 0.12
        b = on(0, v0)
        if b is not None:
            sc.ellipsoid(b, (0.58, 0.58, 0.34), gilt, axes=(rt, up), k=0.08, sharp=0.97)    # domed boss
            sc.torus(b, n, 0.66, 0.08, colour=gilt, k=0.05, sharp=0.97)                    # its collar
        for i in range(16):
            a = np.pi / 2 + i * np.pi / 8
            d2 = np.array([np.cos(a), np.sin(a)])
            Lr = 1.4 if i % 2 == 0 else 1.0
            sc_ = np.array([0.9, 1.25])                                                     # the sun spreads up the kite
            ts = np.linspace(0.8, Lr, 6)
            pts = []
            for j, t in enumerate(ts):
                wob = 0.0 if i % 2 == 0 else 0.1 * np.sin(j * 2.2)                           # wavy rays between
                w2 = d2 * t * sc_ + np.array([-d2[1], d2[0]]) * wob
                p = on(w2[0], v0 + w2[1])
                if p is not None:
                    pts.append(p)
            if len(pts) >= 2:
                rr = list(np.linspace(0.17 if i % 2 == 0 else 0.12, 0.05, len(pts)))
                sc.chain(pts, rr, gilt, k=0.05, sharp=0.97)


def plate(sc, c, r, n, cut, colour, axes=None, th=0.15, k=0.1):
    n = unit(n)
    sc.ellipsoid(c, r, colour, axes=axes, shell=th, k=k, sharp=0.95, clip=(-n, np.asarray(c) + n * cut), clipk=0.05)


def cplate(sc, a, b, ra, rb, n, cut, colour, th=0.13):
    n = unit(n)
    m = (np.asarray(a) + b) / 2
    sc.capsule(a, b, ra, rb, colour, shell=th, k=0.1, sharp=0.95, clip=(-n, m + n * cut), clipk=0.05)


def plate_armour(sc, f, metal, trim=None, legs_=True, arms=True, breast=True):
    """Medieval plate: breastplate, pauldrons, couters, vambraces, gauntlet cuffs, cuisses, poleyns, greaves."""
    ch = f.J["chest"]
    if breast:
        plate(sc, ch + (0, -0.1, -0.2), (2.75, 2.0, 2.6), (0, -1, 0), 0.25, metal)
        plate(sc, ch + (0, 0.25, 0.0), (2.7, 1.9, 2.4), (0, 1, 0), 0.45, metal)
        sc.box(ch + (0, -2.1, 0.0), (0.12, 0.15, 1.6), 0.08, shade(metal, 0.85), k=0.2)
    for sd in (R, L):
        o = np.array([sgn(sd), 0, 0])
        sh = f.J["shoulder" + sd]
        if arms and "elbow" + sd in f.J:
            el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
            plate(sc, sh + o * 0.45 + (0, 0, 0.3), (1.55, 1.5, 1.0), o * 0.6 + (0, 0, 1), -0.1, metal, th=0.15)
            plate(sc, sh + o * 0.7 + (0, 0, -0.3), (1.4, 1.4, 0.8), o, 0.15, trim or metal, th=0.13)
            sc.sphere(el, 0.68, metal, k=0.1, sharp=0.95)
            b = unit(wr - el)
            sc.capsule(el + b * 0.6, wr - b * 0.3, 0.7, 0.6, metal, k=0.1, sharp=0.95)
        if legs_ and "knee" + sd in f.J:
            hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
            cplate(sc, hip + (kn - hip) * 0.2, kn - (kn - hip) * 0.12, 1.55, 1.1, (sgn(sd) * 0.4, -1, 0), -0.2, metal)
            sc.sphere(kn + (0, -0.35, 0), 0.85, metal, k=0.12, sharp=0.95)
            sc.capsule(kn + (an - kn) * 0.15, an + (kn - an) * 0.05, 0.92, 0.7, metal, k=0.15, sharp=0.95)


def robe(sc, f, colour, hem=3.05, r0=5.4, folds=7, famp=0.4, feet=None, trim=None, z1=20.4, r1=2.6, expo=1.7,
         k=0.2):
    """z1/r1: where the skirt cone meets the body. The default top (20.4, 2.6) stands proud of the waist like a
    hoop; pass a lower, narrower top (e.g. 18.2, 1.9) plus f.shirt(colour) for a robe that flows into the torso."""
    for s, x in ((R, -1.3), (L, 1.4)):
        f.J["ankle" + s], f.J["foot" + s] = np.array([x, -0.6, 4.0]), unit((0.2 * np.sign(x), -1, 0))
        f.foot(s, feet or LEATHER_DK, 1.05)
    sc.cone(0, 0.1, hem, z1, r0, r1, colour, folds=folds, famp=famp, expo=expo, k=k)
    if trim:
        sc.torus((0, 0.1, hem + 0.35), (0, 0, 1), r0 - 0.05, 0.25, Rv=(r0 - 0.05) / 1.15, colour=trim, k=0.15)
    f.torso(colour=colour, chest=False)


def mantle(sc, f, colour, thick=0.26, k=0.4, noise=None):
    """Cloth laid over the shoulder tops, trapezius and upper back, so a cape or coat hanging behind clings to the
    shoulders instead of standing off them like a board. Call after f.torso()."""
    w, m, ch = f.w, f.m, f.J["chest"]
    for s in (R, L):
        sh = f.J["shoulder" + s]
        sc.capsule(f.t(sgn(s) * 0.7, 0.45, 24.6), sh + (0, 0.15, 0.3), 0.72 * min(m, 1.2) + thick, 0.72 + thick,
                   colour, sharp=0.9, k=k, noise=noise)
        sc.ellipsoid(sh + (sgn(s) * 0.2, 0.2, 0.15), (0.85 * m + thick, 0.9 * m + thick, 0.75 + thick), colour,
                     sharp=0.9, k=k, noise=noise, clip=((0, 0, -1), sh + (0, 0, -0.25)), clipk=0.25)
    sc.ellipsoid(ch, (2.4 * w + thick, 1.55 * min(m, 1.12) + thick, 2.1 + thick), colour, sharp=0.9, k=k + 0.2,
                 noise=noise, clip=((0, -1, 0), ch + (0, 0.25, 0)), clipk=0.4)
    for s in (-1, 1):  # over the shoulder blades
        sc.ellipsoid(f.t(s * 1.15 * w, 1.35, 22.6), (0.95 * w + thick, 0.45 + thick, 1.25 + thick), colour,
                     sharp=0.9, k=k, noise=noise)


def cape(sc, f, colour, z0=4.0, r0=5.6, collar=True, high=False, lining=None):
    """lining: colour for a thin inner face just inside the cape, following its shape (never poking out)."""
    # the top is gathered narrow and flat across the upper back (squash) and sinks under a mantle over the
    # shoulders, so the cloth clings there; it follows the torso's lean and widens to the hem
    top = f.t(0, 0.45, 23.6)
    bot = np.array([0.0, 0.5 + max(0.0, f.lean) * 1.5, z0])
    sc.cone(bot[0], bot[1], z0, top[2], r0, 2.9, colour, folds=6, famp=0.45, shell=0.28, expo=1.35, squash=1.6,
            lean=(top[0] - bot[0], top[1] - bot[1]), clip=((0, -1, 0), (0, -0.35, 0)), clipk=0.3, k=0.45)
    if lining:
        sc.cone(bot[0], bot[1], z0 + 0.2, top[2] - 0.3, r0 - 0.3, 2.6, lining, folds=6, famp=0.45, shell=0.08,
                expo=1.35, squash=1.6, lean=(top[0] - bot[0], top[1] - bot[1]), clip=((0, -1, 0), (0, -0.2, 0)),
                clipk=0.3, k=0.2)
    mantle(sc, f, colour)
    if collar and not high:
        sc.torus(f.t(0, 0.45, 24.4), (0, 0.3, 1), 1.75, 0.5, Rv=1.5, colour=colour, k=0.3)
    if high:  # tall standing collar framing the head
        hc = f.J["head"]
        sc.ellipsoid(hc + (0, 0.9, -1.0), (2.4, 1.6, 2.4), colour, shell=0.12, k=0.2, sharp=0.9,
                     clip=((0, -1, 0.2), hc + (0, 0.5, 0)), clip2=((0, 0, -1), hc + (0, 0, -2.6)), clipk=0.1)


def skirt(sc, f, z_top, z_bot, r_top, r_bot, colour, **kw):
    """Skirt/coat-tail cone that follows the torso's lean and drop: z_top/z_bot are body-space heights (as for
    f.t). Make r_top a touch smaller than the body there so the top edge sinks into it all the way round."""
    top, bot = f.t(0, 0.1, z_top), f.t(0, 0.1, z_bot)
    kw.setdefault("expo", 1.0)
    sc.cone(bot[0], bot[1], bot[2], top[2], r_bot, r_top, colour, lean=(top[0] - bot[0], top[1] - bot[1]), **kw)


def ribbon(sc, f, path, width, colour, back=False, thick=0.08, hang=True, k=0.12, **kw):
    """Cloth strip (stole, tabard, sash end) laid on the body: each (x, z) of `path` (body space, top first) is
    probed onto the front (or back) surface. hang=True: below a bulge the strip falls straight instead of
    following the body back in. Returns the surface points."""
    out = np.array([0.0, 1.0 if back else -1.0, 0.0])
    pts, best = [], None
    for x, z in path:
        p = f.t(x, 6.0 if back else -6.0, z)
        q = sc.surface(p, -out, reach=8.0)
        if q is None:
            if not (hang and pts):
                continue
            q = p + out * (best - np.dot(p, out))  # nothing behind: keep falling straight
        if hang and best is not None and np.dot(q, out) < best:
            q = q + out * (best - np.dot(q, out))
        best = np.dot(q, out) if best is None else max(best, np.dot(q, out))
        pts.append(q)
    if len(pts) > 2:  # smooth the probed path: probe jitter on noisy cloth made the strip a stair of ridges
        P = np.array(pts)
        for _ in range(3):
            P[1:-1] = np.maximum(P[1:-1] @ out, (P[:-2] + 2 * P[1:-1] + P[2:]) @ out / 4)[:, None] * out + \
                (P[1:-1] - (P[1:-1] @ out)[:, None] * out)
        pts = list(P)
    for a, b in zip(pts, pts[1:]):
        d = unit(b - a)
        across = unit(np.cross(d, out))
        sc.box((a + b) / 2 + out * (thick * 0.4), (width / 2, np.linalg.norm(b - a) / 2 + thick + 0.1, thick),
               thick * 0.9, colour, axes=(across, d), k=k, **kw)
    return pts


def hood_up(sc, f, colour):
    opening = unit(f.hp(0, -1, -0.55) - f.J["head"])
    sc.ellipsoid(f.hp(0, 0.2, 0.35), (1.85, 2.2, 2.1), colour, shell=0.18, k=0.25, sharp=0.95,
                 clip=(opening, f.hp(0, -1.4, 0.35)), clip2=((0, 0, -1), f.hp(0, 0, -1.35)), clipk=0.15)
    sc.capsule(f.hp(0, 1.7, 0.6), f.hp(0, 2.5, -1.1), 0.55, 0.2, colour, k=0.4)


def hood_down(sc, f, colour):
    """Hood thrown back: a cowl of soft folds round the neck and the empty hood lying on the upper back, its
    mouth open upwards; draw the hair after it so long hair drapes over it."""
    sc.torus(f.t(0, 0.45, 24.3), unit((0, 0.35, 1)), 1.8, 0.5, Rv=1.6, colour=colour, k=0.35, noise=(0.04, 5, 0))
    c = f.t(0, 1.85, 22.9)
    sc.ellipsoid(c, (1.75, 0.95, 1.75), colour, shell=0.16, k=0.35, noise=(0.04, 5, 0),
                 clip=(unit((0, 0.45, 1)), c + (0, 0.1, 0.55)), clipk=0.15)
    sc.ellipsoid(c + (0, -0.55, 0.2), (1.7, 0.6, 1.6), colour, k=0.5)  # where it lies against the back
    sc.capsule(c + (0, 0.55, -1.2), c + (0, 0.75, -3.0), 0.5, 0.14, colour, k=0.3)  # the hood's point


def socket_eye(sc, p, r, colour, out=(0, -1, 0), mat="glow"):
    """Carve an eye socket and paint its floor: probe the carved surface so the paint lands inside the hole."""
    p, out = np.asarray(p, float), unit(out)
    sc.sphere(p, r, None, op="s", k=0.05)
    q = sc.surface(p + out * 3, -out)
    if q is None:
        q = p - out * r * 0.5
    u, v = perp_frame(out)
    with sc.detail(r * 0.25):
        for o in ((0, 0), (0.4, 0), (-0.4, 0), (0, 0.4), (0, -0.4)):
            sc.point(q + (u * o[0] + v * o[1]) * r, colour, mat=mat)


def head_frame(f, size):
    c = f.J["head"]
    return Frame(c + (f.hp(0, 0.2, 0) - c), f.hp(0, -1, 0) - c, f.hp(0, 0, 1) - c, size)


def pointy_ears(sc, f, skin, length=1.3):
    for s in (-1, 1):
        sc.capsule(f.hp(s * 1.45, -0.05, -0.05), f.hp(s * (1.45 + length), 0.35, 0.45), 0.32, 0.05, skin, k=0.2)


def glossy_eye(sc, c, out, r, iris, pupil="#0c0a08", slit=False, mat="gloss"):
    """A glossy eyeball of radius r at c looking along out: iris colour, a round or slit pupil and a catchlight."""
    c, out = np.asarray(c, float), unit(out)
    sc.sphere(c, r, iris, k=0.02, sharp=1.0, mat=mat)
    u, v = perp_frame(out)  # u across, v down (for a level gaze)
    q = sc.surface(c + out * 3, -out)
    if q is None:
        return
    with sc.detail(max(0.025, r * 0.12)):
        for b in ((-0.3, -0.15, 0, 0.15, 0.3) if slit else (-0.12, 0, 0.12)):
            for a in ((0,) if slit else (-0.12, 0, 0.12)):
                sc.point(q + (u * a + v * b) * r, pupil, mat="gloss")
        sc.point(q + (u * 0.32 - v * 0.38) * r, "#f6f2ea", mat="gloss")  # the catchlight, high on the eye


def ridge(sc, a, b, r, colour, k=0.12):
    """A heavy brow ridge (or any raised bar) from a to b, fattest in the middle."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = (a + b) / 2
    sc.chain([a, m, b], [r * 0.7, r, r * 0.6], colour, k=k, sharp=0.97)


def fur_tufts(sc, centre, dirs, colour, length=0.9, r=0.22, fall=(0, 0, -1), reach=10.0, seed=0, jitter=0.3,
              lift=0.25, maxdist=None):
    """Clumps of fur: from each direction in dirs, probe the surface round centre and lay a tapered tuft on it,
    combed along fall (tangent to the surface) and lifted a little off it."""
    rng = np.random.default_rng(seed)
    centre = np.asarray(centre, float)
    for d in dirs:
        d = unit(d)
        q = sc.surface(centre + d * reach, -d, reach=reach + 3)
        if q is None or (maxdist is not None and np.linalg.norm(q - centre) > maxdist):
            continue
        fd = np.asarray(fall, float) + rng.normal(size=3) * jitter
        t = fd - d * np.dot(fd, d)
        if np.linalg.norm(t) < 1e-6:
            continue
        ln = length * rng.uniform(0.75, 1.2)
        tip = q + unit(t) * ln + d * lift * ln
        sc.capsule(q - d * 0.12, tip, r, max(0.07, r * 0.3), colour, k=0.1, sharp=0.9)


def sphere_dirs(n, zlo=-1.0, zhi=1.0, alo=0.0, ahi=2 * np.pi, seed=0):
    """n roughly even directions on a band of the sphere (z between zlo and zhi, azimuth alo..ahi)."""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        z = zlo + (zhi - zlo) * (i + rng.uniform(0.2, 0.8)) / n
        a = alo + (ahi - alo) * ((i * 0.618034) % 1.0)
        s = np.sqrt(max(1 - z * z, 0.0))
        out.append(np.array([s * np.cos(a), s * np.sin(a), z]))
    return out


# ================================================================ heroes
def paladin(sc):
    SKIN, HAIR, PLATE, TABARD, TRIM = "#6b4330", "#141010", "#b8bcc2", "#f0ead8", "#c9a227"
    std_material(sc); sc.material("metal", PLATE, TRIM)
    base(sc, ground="#6d6455", rocks=[(-7, 4, 1.8, 1.4, 0.8), (7.5, 3.5, 1.2, 1.0, 0.6)])
    sc.box((0, 1.5, 3.05), (6.5, 3.0, 0.12), 0.05, "#7b766c", k=0.05)
    f = Figure(sc, SKIN, build="avg", female=True, head_turn=0.1)
    legs(f, WIDE)
    f.trousers("#2e2a28", thick=0.2, folds=False)
    f.boots(PLATE, height=0.3)
    f.torso(colour="#3a3532", chest=False)
    sc.cone(0, 0.1, 14.8, 17.6, 2.6, 2.2, PLATE, folds=0, famp=0, shell=0.14, expo=1.0, k=0.3)  # faulds
    plate_armour(sc, f, PLATE, trim=TRIM, arms=False)
    # tabard panels hang from under the belt over the faulds (laid on them, never cut by them), front and back;
    # probed before the arms and shield exist so nothing but the body shapes them
    zs = np.arange(17.9, 10.4, -0.4)
    with sc.tag("tabard"):  # tagged for colour schemes (the royal scheme quarters it)
        ribbon(sc, f, [(0.0, z) for z in zs], 2.3, TABARD, thick=0.1, noise=(0.03, 4, 0))
        ribbon(sc, f, [(0.0, z) for z in zs], 2.5, TABARD, back=True, thick=0.1)
    q = sc.surface(f.t(0, -6, 14.6))
    # layout branch (paint only): a herald's tabard is quartered by the scheme, and the cross is gilt over it
    CROSS = (TRIM, "metal") if sc.scheme == "royal" else ("#9a2121", None)
    if q is not None:  # red cross on the front panel
        with sc.tag("tabard", "charge"):
            sc.box(q + (0, -0.04, 0), (0.18, 0.06, 1.1), 0.03, CROSS[0], k=0.04, mat=CROSS[1])
            sc.box(q + (0, -0.04, 0.35), (0.7, 0.06, 0.18), 0.03, CROSS[0], k=0.04, mat=CROSS[1])
    f.belt(17.6, LEATHER_DK, TRIM)
    arm_guard(f, R)
    c, n = arm_shield(f, L)
    plate_armour(sc, f, PLATE, trim=TRIM, legs_=False, breast=False)
    sword(sc, f.J["gripR"], f.J["gripaxisR"], 7.5)
    up_ = kite_shield(sc, c + n * 0.75, n, emblem="#9a2121")
    shield_heraldry(sc, c + n * 0.75, n, up_, gilt=TRIM)
    f.head()
    f.brows(HAIR, 0.8)
    f.hair("bun", HAIR)
    return f


def cleric(sc):
    SKIN, HAIR, ROBE, VEST, SYM = "#a06a45", "#1e1612", "#e6dfcc", "#3c5a8a", "#ffd35c"
    std_material(sc); sc.material("glow", SYM)
    base(sc, ground="#6d6656", rocks=[(6.8, 5.0, 1.4, 1.1, 0.6)])
    f = Figure(sc, SKIN, build="avg", head_tilt=0.05, nose=1.1)
    # robe flows from the torso: the skirt starts inside the hips, a fitted bodice covers the join
    robe(sc, f, ROBE, trim=GOLD, z1=18.4, r1=1.85, expo=1.45, k=0.5)
    f.shirt(ROBE, thick=0.22, noise=(0.03, 4, 0))
    zs = np.arange(24.0, 10.9, -0.45)
    for sx in (-1, 1):  # stole: laid over the chest and robe from around the neck, both ends down the front
        with sc.detail(0.12):  # two separate, crisply painted strips with robe showing between them
            ribbon(sc, f, [(sx * (1.25 - 0.4 * (24.0 - z) / 13.0), z) for z in zs], 0.72, VEST, hang=False, k=0.1,
                   thick=0.12, sharp=0.97)
    sc.torus(f.t(0, 0.35, 24.15), unit((0, 0.3, 1)), 1.35, 0.26, Rv=1.15, colour=VEST, k=0.15)  # round the neck
    f.belt(18.6, LEATHER_DK, BRASS, rw=2.15, ry=1.7)
    arm_guard(f, R, fwd=(0.1, -0.45, -0.9))
    f.sleeve(R, ROBE, thick=0.2, flare=0.3, to=0.8, cuff=GOLD)
    f.arm(L, (4.4, -1.6, 20.4), (3.6, -4.6, 22.6), "open", palm=(0, -1, 0.2), fwd=(-0.1, -0.35, 0.93))
    f.sleeve(L, ROBE, thick=0.2, flare=0.3, to=0.8, cuff=GOLD)
    g, d = f.J["gripR"], f.J["gripaxisR"]
    shaft(sc, g, d, 0.8, 3.0, 0.18, WOOD_DK)
    h = g + unit(d) * 3.4
    sc.sphere(h, 0.6, IRON, k=0.05, sharp=1.0)
    for a in np.linspace(0, np.pi, 4, endpoint=False):
        u, v = perp_frame(unit(d))
        sc.box(h, (0.85, 0.08, 0.5), 0.05, IRON, axes=(u * np.cos(a) + v * np.sin(a), unit(d)), k=0.04, sharp=1.0)
    q = sc.surface(f.t(0, -5, 22.4))  # sun medallion
    sc.cylinder(q + (0, -0.08, 0), (0, -1, 0), 0.55, 0.08, 0.05, GOLD, k=0.04)
    sc.point(q + (0, -0.2, 0), SYM)
    f.head()
    f.brows(HAIR, 1.0)
    f.beard("short", HAIR)
    f.hair("short", HAIR)
    return f


def necromancer(sc):
    SKIN, HAIR, ROBE, ROBE_DK, GLOW = "#cfc3b8", "#e8e4e0", "#1d1a22", "#2c2433", "#7dff9a"
    std_material(sc); sc.material("glow", GLOW)
    base(sc, ground="#4a4640", rock="#5b5650", rocks=[(-7, 4.5, 1.4, 1.2, 0.6), (6.5, 5.5, 1.1, 0.9, 0.5)])
    for p in ((-5.5, -4.5), (6.0, -3.5)):  # bones on the ground
        sc.capsule((p[0], p[1], 3.2), (p[0] + 1.6, p[1] + 0.6, 3.25), 0.16, None, BONE, k=0.05)
    f = Figure(sc, SKIN, build="slim", female=True, head_tilt=0.08, eye="#5ad07a")
    robe(sc, f, ROBE, r0=5.0, folds=8, famp=0.5)
    cape(sc, f, ROBE_DK, z0=3.4, r0=5.8, collar=False)
    hood_down(sc, f, ROBE_DK)  # hood down, so her long hair falls over it
    f.belt(18.8, LEATHER_DK, SILVER, rw=2.5, ry=2.0)
    arm_staff(f, L)
    f.sleeve(L, ROBE, thick=0.22, flare=0.45, to=0.7)
    f.arm(R, (-4.6, -1.0, 20.0), (-4.4, -4.2, 21.2), "open", palm=(0, 0, -1), fwd=(-0.1, -1, 0.15))
    f.sleeve(R, ROBE, thick=0.22, flare=0.45, to=0.7)
    g = f.J["gripL"]
    shaft(sc, g, (0, 0, 1), g[2] - 3.1, 31.5 - g[2], 0.2, "#3b3430")
    top = np.array([g[0], g[1], 32.6])
    with sc.dense(1.4):
        beast_head(sc, "skull", Frame(top, (0, -1, 0), (0, 0, 1), 0.85), BONE, dark="#0c0c0c")
    sc.point(top + (0.3, -0.6, 0.05), GLOW); sc.point(top + (-0.3, -0.6, 0.05), GLOW)
    hand = f.J["wristR"] + np.array([0, -1.0, 0.6])  # orb resting on the back of the hand
    sc.sphere(hand, 0.6, GLOW, k=0.05, sharp=0.6, mat="glow")
    f.head()
    f.brows(HAIR, 0.7)
    f.hair("long", HAIR, length=1.1)
    return f


def pirate(sc):
    SKIN, HAIR, COAT, SHIRT, SASH, HAT = "#c68e5f", "#3a2316", "#6e1f22", "#e8e0cc", "#2f4f6a", "#22201f"
    std_material(sc); sc.material("satin", SASH)
    base(sc, ground="#8a7656", rocks=[(-6.5, 4.5, 1.2, 1.0, 0.5)])
    sc.cylinder((5.5, 3.5, 4.8), (0.2, 0.1, 1), 1.6, 1.8, 0.4, WOOD, k=0.1, noise=(0.03, 6, 1))  # barrel
    for z in (3.8, 5.8):
        sc.torus((5.5, 3.5, z), (0.2, 0.1, 1), 1.65, 0.12, colour=IRON, k=0.05)
    f = Figure(sc, SKIN, build="slim", female=True, head_turn=-0.2, lean=0.04)
    legs(f, STRIDE)
    f.trousers("#3a3430", thick=0.2)
    f.boots(LEATHER_DK, height=0.75, cuff=LEATHER_DK)
    f.torso(colour=SHIRT)
    f.shirt(SHIRT, thick=0.15, noise=(0.04, 4, 0))
    # long open coat: the body of the coat is fitted over the shoulders, back and sides (open at the front to
    # show the shirt), and the skirts hang from inside it, so nothing stands off the shoulders
    mantle(sc, f, COAT, thick=0.3)
    for z, rx, ry in ((19.6, 1.75, 1.3), (17.6, 1.95, 1.4)):
        sc.ellipsoid(f.t(0, 0.1, z), (rx * f.w + 0.3, ry + 0.3, 1.9), COAT, sharp=0.9, k=0.6,
                     clip=((0, -1, 0), f.t(0, -0.45, z)), clipk=0.3)
    skirt(sc, f, 18.6, 9.5, 1.6, 4.0, COAT, folds=7, famp=0.4, shell=0.2, expo=1.3, k=0.45,
          clip=((0, -1, 0), f.t(0, -1.1, 14)), clipk=0.25)
    sc.torus(f.t(0, 0.1, 17.6), (0, 0, 1), 1.9, 0.35, Rv=1.6, colour=SASH, k=0.15, noise=(0.04, 6, 2),
             clip=((0, 1, 0), f.t(0, 0.3, 17.6)), clipk=0.2)  # sash, seen in the coat's opening
    arm_guard(f, R)
    f.sleeve(R, COAT, thick=0.2, to=0.85, cuff=GOLD)
    arm_down(f, L, "grip")
    f.sleeve(L, COAT, thick=0.2, to=0.85, cuff=GOLD)
    sword(sc, f.J["gripR"], f.J["gripaxisR"], 6.0, width=0.32, curved=0.12, guard=1.3)
    g, d = f.J["gripL"], unit(f.J["gripaxisL"])  # flintlock pointing down
    sc.capsule(g - d * 0.4, g + d * 0.4, 0.2, None, WOOD_DK, k=0.05)
    b = g + d * 0.35
    fw = unit(np.cross(d, (1, 0, 0)))
    sc.capsule(b, b + fw * 2.6, 0.13, 0.12, IRON, k=0.04, sharp=1.0)
    f.head()
    f.brows(HAIR, 0.8)
    f.hair("ponytail", HAIR)
    hc = f.hp(0, 0.1, 1.45)  # tricorn
    sc.ellipsoid(hc, (1.6, 1.75, 0.8), HAT, k=0.2, clip=((0, 0, -1), hc + (0, 0, -0.2)))
    sc.brim(hc + (0, 0, -0.15), 2.7, 0.08, droop=-0.06, wave=0.45, phase=1.57, colour=HAT, k=0.15)
    sc.torus(hc + (0, 0, -0.2), (0, 0, 1), 1.62, 0.07, colour=GOLD, k=0.05)
    return f


def monk(sc):
    # wandering fist-monk: slate-blue drape and dark hair, not a saffron-robed bald boy
    SKIN, ROBE, SASH, HAIR, WRAP, BEAD = "#b98560", "#3f5068", "#6e5a3c", "#1a1512", "#d9d0bd", "#5a3424"
    std_material(sc); sc.material("satin", ROBE, SASH); sc.material("gloss", BEAD)
    base(sc, ground="#7a7064", rocks=[(-6.8, 4, 1.6, 1.2, 0.5)])
    f = Figure(sc, SKIN, build="avg", head_turn=0.2, drop=1.2, nose=0.95)
    f.leg(R, (-2.6, 0.6, 9.4), (-3.0, 1.8, 4.1), foot=(-0.5, -1, 0))
    f.leg(L, (2.4, -2.4, 9.2), (2.7, -2.6, 4.1), foot=(0.2, -1, 0))
    f.trousers("#2c2f34", thick=0.3)
    for s in (R, L):
        f.foot(s, LEATHER, 1.0)
        kn, an = f.J["knee" + s], f.J["ankle" + s]  # cloth shin bindings
        sc.capsule(an + (kn - an) * 0.05, an + (kn - an) * 0.42, 1.0, 1.12, WRAP, sharp=0.9, k=0.15,
                   noise=(0.05, 7.0, 2))
    f.torso()
    cut = (unit((-0.7, 0, 0.72)), f.t(-1.0, 0.2, 23.0))  # robe over the left shoulder, right shoulder bare
    sc.ellipsoid(f.J["chest"], (2.4 + 0.18, 1.55 + 0.18, 2.1 + 0.18), ROBE, k=0.7, sharp=0.75, clip=cut, clipk=0.15,
                 noise=(0.04, 4, 0))
    sc.ellipsoid(f.t(0, 0.05, 19.4), (1.75 + 0.18, 1.3 + 0.18, 2.0 + 0.18), ROBE, k=0.7, sharp=0.75, clip=cut,
                 clipk=0.15)
    sc.ellipsoid(f.J["pelvis"] + (0, 0, 0.2), (2.0 + 0.2, 1.45 + 0.2, 1.5 + 0.2), ROBE, k=0.6, sharp=0.75)
    sc.torus(f.t(-1.0, 0.2, 23.0), unit((-0.7, 0, 0.72)), 2.6, 0.28, Rv=1.85, colour=ROBE, k=0.3,
             noise=(0.04, 5, 2))  # rolled edge of the drape
    sc.torus(f.t(0, 0.1, 17.2), (0, 0, 1), 2.3, 0.4, Rv=1.75, colour=SASH, k=0.2, noise=(0.04, 6, 2))
    f.arm(R, (-4.4, 0.6, 21.5), (-4.6, -2.0, 23.6), "grip", palm=(1, 0, 0), fwd=(0, -0.35, 0.94))
    f.arm(L, (4.3, -1.8, 20.6), (2.6, -4.6, 21.0), "open", palm=(-1, 0, 0), fwd=(-0.4, -0.9, 0.2))
    f.sleeve(L, ROBE, thick=0.16, to=0.4)
    g = f.J["gripR"]
    shaft(sc, g, unit((0.25, -0.2, 1)), 7.0, 5.5, 0.17, WOOD)
    f.wraps(L, WRAP, 0.6); f.wraps(R, WRAP, 0.5)
    for i, t in enumerate(np.linspace(0.12, 0.88, 13)):  # string of dark wooden prayer beads over the drape
        x = -1.3 + 2.6 * t
        q = sc.surface(f.t(x, -5, 22.6 - 2.2 * np.sin(np.pi * t)))
        if q is not None:
            sc.sphere(q + (0, -0.05, 0), 0.24 if i != 6 else 0.34, BEAD, k=0.05, sharp=1.0)
    f.head()
    f.brows(HAIR, 0.9)
    f.hair("short", HAIR)
    f.hair("topknot", HAIR)
    f.beard("moustache", HAIR)
    return f


def duelist(sc):
    SKIN, HAIR, DOUBLET, CAPE, HAT, PLUME = "#b07c55", "#20150f", "#2f3e6a", "#8a1e2e", "#1e1e24", "#f2efe6"
    std_material(sc)
    base(sc, ground="#6e665a", rocks=[(6.8, 4.5, 1.3, 1.0, 0.5)])
    sc.box((0, 1, 3.05), (6.8, 3.4, 0.12), 0.05, "#77736a", k=0.05)
    f = Figure(sc, SKIN, build="slim", head_turn=-0.25, lean=0.05, nose=1.15)
    f.leg(R, (-2.0, -2.0, 10.0), (-2.2, -3.0, 4.2), foot=(-0.1, -1, 0))
    f.leg(L, (2.0, 1.4, 10.2), (2.4, 2.6, 4.1), foot=(0.9, -0.4, 0))
    f.trousers("#2a2726", thick=0.18)
    f.boots(LEATHER_DK, height=0.8, cuff=LEATHER)
    f.torso(colour=DOUBLET)
    f.shirt(DOUBLET, thick=0.16)
    for z in np.arange(18.4, 23.2, 0.7):
        q = sc.surface(f.t(0, -5, z))
        sc.sphere(q + (0, -0.02, 0), 0.12, SILVER, k=0.02, sharp=1.0)
    sc.cone(0, 0.1, 15.0, 17.6, 2.4, 2.1, DOUBLET, folds=6, famp=0.1, shell=0.14, expo=1.0, k=0.3)
    f.belt(17.4, LEATHER_DK, SILVER)
    f.arm(R, (-4.6, -1.8, 21.0), (-4.0, -5.4, 21.8), "grip", palm=(1, 0, 0), fwd=(0.15, -0.95, 0.25))
    f.sleeve(R, "#e8e1cf", thick=0.22, flare=0.2, to=0.9)
    f.arm(L, (4.6, 0.6, 22.0), (4.2, 1.2, 25.0), "open", palm=(0, -1, 0), fwd=(0, 0.2, 1))
    f.sleeve(L, "#e8e1cf", thick=0.22, flare=0.2, to=0.9)
    g, d = f.J["gripR"], unit(f.J["gripaxisR"])
    sw = unit(d + np.array([0, -1.2, 0]))
    sword(sc, g, sw, 8.0, width=0.1, guard=0.7)
    sc.torus(g + sw * 0.3, sw, 0.55, 0.05, colour=SILVER, k=0.03, sharp=1.0)  # swept hilt
    sc.cone(-1.8, 0.8, 12.0, 24.0, 2.6, 1.3, CAPE, folds=5, famp=0.3, shell=0.2, expo=1.2, lean=(0, 0),
            clip=((1, -0.3, 0), (-0.8, 0, 0)), clipk=0.3, k=0.35)  # short cape over the left... right shoulder
    f.head()
    f.brows(HAIR, 0.9)
    f.beard("moustache", HAIR)
    f.hair("short", HAIR)
    hc = f.hp(0, 0.1, 1.4)
    sc.ellipsoid(hc, (1.55, 1.65, 0.85), HAT, k=0.2, clip=((0, 0, -1), hc + (0, 0, -0.2)))
    sc.brim(hc + (0, 0, -0.2), 3.1, 0.07, droop=0.03, wave=0.25, phase=0.5, colour=HAT, k=0.15)
    sc.chain([hc + (1.0, 0.5, 0.3), hc + (2.2, 1.2, 1.2), hc + (2.8, 2.4, 1.6), hc + (2.6, 3.4, 1.2)],
             [0.35, 0.45, 0.3, 0.05], PLUME, k=0.2, noise=(0.06, 8, 1), sharp=0.9)
    return f


def android(sc):
    SHELL, JOINT, SEAM, EYE = "#e9ecef", "#3a3f46", "#4fe3ff", "#6cf0ff"
    std_material(sc); sc.material("gloss", SHELL); sc.material("metal", JOINT); sc.material("glow", SEAM, EYE)
    base(sc, ground="#5a5e66", rim="#24262b", rock="#7a7f88", rocks=[])
    with sc.part("base"):
        sc.box((0, 0, 3.08), (6.2, 6.2, 0.1), 0.05, "#6a6f78", k=0.05)
    for t in (-3, 0, 3):
        sc.box((t, 0, 3.15), (0.05, 6.2, 0.05), 0.02, "#3c4048", k=0.02)
    f = Figure(sc, SHELL, build="slim", female=True, head_turn=0.25, head_tilt=-0.05, eye=EYE, nose=0.8)
    sc.material("gloss", SHELL)
    legs(f, IDLE)
    f.torso()
    for s in (R, L):  # exposed joints
        for j in ("knee", "ankle"):
            sc.sphere(f.J[j + s], 0.62 if j == "knee" else 0.45, JOINT, k=0.1, sharp=1.0)
        sc.sphere(f.J["hip" + s], 0.9, JOINT, k=0.2)
    arm_down(f, R, "relaxed")
    f.arm(L, (4.0, -1.0, 20.0), (3.2, -4.0, 20.6), "open", palm=(0, 0, 1), fwd=(-0.2, -1, 0))
    for s in (R, L):
        sc.sphere(f.J["elbow" + s], 0.55, JOINT, k=0.1, sharp=1.0)
        sc.sphere(f.J["wrist" + s], 0.38, JOINT, k=0.08, sharp=1.0)
    sc.torus(f.J["neck"], (0, 0.1, 1), 0.68, 0.18, colour=JOINT, k=0.05)
    sc.torus(f.t(0, 0.05, 19.0), (0, 0, 1), 1.85, 0.08, Rv=1.35, colour=SEAM, k=0.03)  # glowing seams
    sc.torus(f.t(0, 0.1, 21.5), (0, 0.1, 1), 2.35, 0.08, Rv=1.6, colour=SEAM, k=0.03)
    q = sc.surface(f.t(0, -5, 22.3))
    sc.cylinder(q, (0, -1, 0), 0.4, 0.06, 0.03, SEAM, k=0.03)  # core
    f.head(ears=False)
    hc = f.J["head"]
    sc.torus(f.hp(0, 0.1, 0.9), unit(f.hp(0, 0.25, 1) - hc), 1.48, 0.06, colour=SEAM, k=0.03)
    for s in (-1, 1):
        sc.cylinder(f.hp(s * 1.45, 0.05, -0.1), (1, 0, 0), 0.4, 0.15, 0.08, JOINT, k=0.05)
    return f


def pilot(sc):
    SKIN, HAIR, SUIT, HARNESS, ACCENT, VISOR = "#e2b48d", "#121014", "#5f6a55", "#2f3236", "#b8402f", "#25303c"
    std_material(sc); sc.material("satin", SUIT); sc.material("metal", HARNESS); sc.material("gloss", VISOR)
    base(sc, ground="#55585e", rim="#25272b", rock="#70757d", rocks=[(-6.5, 5, 1.2, 1.0, 0.4)])
    sc.box((5.0, 4.0, 3.5), (1.4, 1.0, 0.6), 0.2, "#4a4e55", axes=((0.8, 0.6, 0), (-0.6, 0.8, 0)), k=0.1)
    f = Figure(sc, SKIN, build="slim", female=True, head_turn=-0.3)
    legs(f, IDLE)
    f.trousers(SUIT, thick=0.24)
    f.boots("#26282c", height=0.5)
    f.torso(colour=SUIT)
    f.shirt(SUIT, thick=0.2, noise=(0.03, 4, 0))
    for sx in (-1, 1):  # harness straps
        sc.torus(f.t(0, 0.15, 21.0), unit((sx * 0.55, 0.02, 0.83)), 2.8, 0.12, Rv=1.9, colour=HARNESS, k=0.06)
    c = f.belt(17.5, HARNESS, SILVER)
    sc.box(c + (-2.3, -0.2, -0.7), (0.3, 0.45, 0.6), 0.1, HARNESS, k=0.06)  # holster
    sc.box(f.t(-1.25, -5, 22.6) * 0 + sc.surface(f.t(-1.25, -5, 22.6)) + (0, -0.05, 0), (0.45, 0.08, 0.28), 0.05, ACCENT,
           k=0.05)  # patch
    arm_down(f, R, "relaxed")
    f.sleeve(R, SUIT, thick=0.2, to=0.88, cuff=HARNESS)
    f.arm(L, (4.4, -0.6, 19.6), (3.0, -1.6, 17.0), "grip", palm=(-1, 0, 0), fwd=(-0.6, -0.4, 0.7))
    f.sleeve(L, SUIT, thick=0.2, to=0.88, cuff=HARNESS)
    # helmet tucked under the left arm
    hc = f.J["gripL"] + np.array([0.6, -0.4, 0.9])
    sc.ellipsoid(hc, (1.6, 1.7, 1.7), "#e8e8e4", k=0.1, sharp=0.95, mat="gloss")
    sc.ellipsoid(hc + (0, -0.6, 0.2), (1.35, 1.25, 0.8), VISOR, k=0.05, sharp=1.0, clip=((0, 1, 0), hc + (0, -0.5, 0)))
    sc.capsule(hc + (-1.2, 0.2, 0.9), hc + (1.2, 0.2, 0.9), 0.15, None, ACCENT, k=0.05)
    f.head()
    f.brows(HAIR, 0.7)
    f.hair("ponytail", HAIR, length=0.8)
    return f


def dwarf(sc):
    SKIN, HAIR, TUNIC, MAIL = "#d8a27e", "#a2471c", "#355e3b", "#8e9298"
    std_material(sc); sc.material("metal", MAIL)
    base(sc, ground="#6a6152", rocks=[(-6.5, 4.5, 1.6, 1.3, 0.6), (6.2, -4.5, 1.1, 0.9, 0.4)])
    with sc.scaled(0.8):
        f = Figure(sc, SKIN, build="heavy", nose=1.35, head_tilt=0.04)
        for s in (R, L):  # shoulders in and down: a stocky slope from the neck, not knobs
            f.J["shoulder" + s] = f.t(sgn(s) * 2.65 * f.w, 0.3, 23.5)
        legs(f, WIDE)
        f.trousers("#4a3a2c", thick=0.25)
        f.boots(LEATHER_DK, height=0.45, cuff=LEATHER)
        f.torso(colour=TUNIC)
        f.shirt(MAIL, thick=0.22, noise=(0.05, 9, 0))  # mail shirt
        mantle(sc, f, MAIL, thick=0.34, noise=(0.05, 9, 0))  # mail drapes the shoulders in one rounded slope
        sc.cone(0, 0.1, 13.2, 17.8, 3.1, 2.6, MAIL, folds=8, famp=0.15, shell=0.16, expo=1.0, k=0.3,
                noise=(0.04, 9, 0))
        f.belt(17.6, LEATHER, BRASS, thick=0.45)
        arm_guard(f, R, fwd=(0.1, -0.5, -0.85))
        c, n = arm_shield(f, L)
        for s in (R, L):
            f.sleeve(s, MAIL, thick=0.18, to=0.6, noise=(0.04, 9, 0))
        g, d = f.J["gripR"], unit(f.J["gripaxisR"])
        shaft(sc, g, d, 0.9, 4.2, 0.2)
        sc.box(g + d * 4.6, (1.1, 0.65, 0.65), 0.12, IRON, axes=(blade_frame(d)[0], d), k=0.05, sharp=1.0)  # hammer
        round_shield(sc, c + n * 0.8, n, 2.9, face=WOOD, rim=BRASS, boss=BRASS)
        with sc.scaled(1.12, pivot=f.J["head"]):  # dwarves: big heads
            f.head()
            f.brows(HAIR, 1.4)
            f.beard("braided", HAIR, length=1.2)
            hc = f.hp(0, 0.15, 0.6)  # spangenhelm with nasal
            sc.ellipsoid(hc, (1.7, 1.9, 1.75), IRON, shell=0.12, k=0.15, sharp=0.97,
                         clip=((0, 0, -1), hc + (0, 0, -0.05)))
            sc.box(f.hp(0, -1.72, 0.25), (0.12, 0.08, 0.6), 0.04, IRON, k=0.05)
            sc.torus(hc + (0, 0, 0.05), unit(f.hp(0, 0, 1) - f.J["head"]), 1.66, 0.12, Rv=1.86, colour=BRASS, k=0.05)
    scale_joints(f, 0.8)
    return f


def halfling(sc):
    SKIN, HAIR, VEST, SHIRT, PANTS = "#e6b48e", "#5a3a1e", "#5b7a3a", "#efe6cf", "#7a5a38"
    std_material(sc)
    base(sc, ground="#6c6a42", tufts=[(-5.5, 3.5, 6, 1.3), (5.5, -4.0, 5, 1.2)], rocks=[(6.0, 4.5, 1.3, 1.0, 0.5)])
    with sc.scaled(0.68):
        f = Figure(sc, SKIN, build="avg", head_turn=0.25, nose=1.0, head_tilt=-0.05)
        legs(f, IDLE)
        f.trousers(PANTS, thick=0.22, to=0.7)
        for s in (R, L):
            f.foot(s, SKIN, 1.35)  # big bare feet
            for t in range(4):
                sc.sphere(f.J["ankle" + s] + (sgn(s) * 0.1 * (t - 1.5), -1.0, -0.6), 0.22, HAIR, k=0.1, sharp=0.6)
        f.torso(colour=SHIRT)
        f.shirt(VEST, thick=0.2, noise=(0.03, 5, 0))  # waistcoat; the sleeves stay white
        for z in (23.4, 23.0):  # shirt collar and front showing at the neck
            q = sc.surface(f.t(0, -5, z))
            sc.box(q + (0, 0.05, 0), (0.35, 0.12, 0.25), 0.08, SHIRT, k=0.1)
        for z in np.arange(18.4, 22.4, 0.75):
            q = sc.surface(f.t(0.15, -5, z))
            sc.sphere(q, 0.14, BRASS, k=0.02, sharp=1.0)
        f.belt(17.4, LEATHER, BRASS)
        # lute played across the body
        f.arm(L, (4.2, -1.4, 20.4), (2.0, -3.6, 22.4), "grip", palm=(-0.3, 0, -1), fwd=(-0.9, -0.2, 0.3))
        f.arm(R, (-3.8, -0.6, 19.4), (-1.6, -2.9, 18.6), "relaxed", palm=(0, 1, 0), fwd=(0.8, -0.3, -0.3))
        for s in (R, L):
            f.sleeve(s, SHIRT, thick=0.2, flare=0.2, to=0.75)
        body = np.array([-0.9, -3.0, 18.4])
        neck_end = f.J["gripL"] + np.array([0.9, 0.2, 0.5])
        sc.ellipsoid(body, (1.45, 0.55, 1.75), WOOD, axes=(unit(neck_end - body), (0, 1, 0)), k=0.1, mat="gloss")
        sc.box((body + neck_end) / 2 + unit(neck_end - body) * 1.0, (0.25, np.linalg.norm(neck_end - body) / 2, 0.12), 0.05,
               WOOD_DK, axes=((0, 1, 0), unit(neck_end - body)), k=0.05)
        sc.cylinder(body + (0, -0.56, 0), (0, -1, 0), 0.38, 0.03, 0.02, None, op="s", k=0.02)
        f.head()
        f.brows(HAIR, 0.9)
        f.hair("short", HAIR)  # a full cap under the curls, so no scalp shows between them
        with sc.detail(0.15):
            curls = [(-1.1, -0.6, 1.2), (0, -0.9, 1.5), (1.1, -0.5, 1.2), (-0.55, -0.75, 1.55), (0.55, -0.7, 1.55),
                     (-1.4, 0.4, 0.6), (1.4, 0.4, 0.6), (-1.45, -0.2, 0.75), (1.45, -0.2, 0.75),
                     (-0.6, 0.6, 1.6), (0.6, 0.6, 1.6), (0, 0.1, 1.85), (-0.9, 0.1, 1.55), (0.9, 0.1, 1.55),
                     (0, 1.3, 0.8), (-0.75, 1.25, 1.1), (0.75, 1.25, 1.1), (-1.0, 1.1, 0.0), (1.0, 1.1, 0.0),
                     (0, 1.55, -0.1), (-0.55, 1.45, -0.7), (0.55, 1.45, -0.7), (-1.3, 0.8, -0.5), (1.3, 0.8, -0.5)]
            for (x, y, z) in curls:
                sc.sphere(f.hp(x, y + 0.2, z), 0.55, HAIR, k=0.2, noise=(0.05, 8, 0), sharp=0.97)  # curls
    scale_joints(f, 0.68)
    return f


# ================================================================ humanoid monsters
def orc(sc):
    SKIN, HAIR, ARM, CLOTH = "#5f7340", "#16120f", "#6e6a62", "#4a3628"
    std_material(sc); sc.material("metal", ARM)
    base(sc, ground="#5e5444", rocks=[(-7, 4, 1.8, 1.4, 0.8), (6.8, 5.2, 1.4, 1.0, 0.6)])
    f = Figure(sc, SKIN, build="heavy", nose=1.45, head_tilt=0.12, lean=0.1, drop=0.6, eye="#c23a1a")
    for s in (R, L):  # shoulders pulled in and down a touch: massive, not knobbly
        f.J["shoulder" + s] = f.t(sgn(s) * 2.7 * f.w, 0.3, 23.6)
    legs(f, WIDE)
    f.trousers(CLOTH, thick=0.26)
    f.boots(LEATHER_DK, height=0.4, cuff="#6a5a48")
    f.torso(chest=False)  # smooth under the jerkin, so nothing pushes through it
    sc.capsule(f.J["neck"] + (0, 0.1, -0.3), f.hp(0, 0.3, -1.3), 1.2, 1.0, SKIN, sharp=0.8, k=0.6)  # bull neck
    # sleeveless leather jerkin fitted to the torso, heavy over the shoulders, laced up the front
    f.shirt(LEATHER, thick=0.2, to_hips=False, noise=(0.03, 5, 0))
    mantle(sc, f, LEATHER, thick=0.32, noise=(0.03, 5, 0))
    for z in np.arange(19.4, 23.0, 0.7):
        for sx in (-1, 1):
            q = sc.surface(f.t(sx * 0.3, -6, z), (0, 1, 0))
            if q is not None:
                sc.capsule(q, q + (-sx * 0.6, 0, 0.35), 0.07, None, LEATHER_DK, k=0.03, sharp=1.0)
    sc.torus(f.t(0, 0.35, 24.2), unit((0, 0.25, 1)), 1.75, 0.5, Rv=1.45, colour="#3a3026", k=0.3,
             noise=(0.04, 9, 0))  # fur collar
    for sx in (-1, 1):
        sc.torus(f.t(0, 0.2, 21.2), unit((sx * 0.62, 0.02, 0.78)), 3.1, 0.15, Rv=2.2, colour=LEATHER_DK, k=0.08)
    plate(sc, f.J["shoulderL"] + (0.6, 0, 0.4), (1.9, 1.8, 1.3), (0.6, 0, 1), -0.1, ARM, th=0.18)  # one pauldron
    for i in range(4):
        sc.capsule(f.J["shoulderL"] + (0.6 + 0.4 * i - 0.6, -0.4, 1.55), f.J["shoulderL"] + (0.6 + 0.4 * i - 0.6, -0.2, 2.6),
                   0.15, 0.02, ARM, k=0.05)  # spikes
    c = f.belt(17.4, LEATHER_DK, ARM, thick=0.5)
    sc.box(f.t(0, -1.9, 15.4), (1.2, 0.12, 1.8), 0.08, CLOTH, k=0.2, noise=(0.04, 4, 0))
    arm_guard(f, R, fwd=(0.2, -0.6, -0.75))
    arm_down(f, L, "fist", out=0.4)
    f.wraps(R, LEATHER, 0.6); f.wraps(L, LEATHER, 0.6)
    g, d = f.J["gripR"], unit(f.J["gripaxisR"])
    sc.capsule(g - d * 0.7, g + d * 0.7, 0.2, None, LEATHER_DK, k=0.04)
    w, _ = blade_frame(d)
    sc.box(g + d * 2.6 + w * 0.6, (1.0, 1.9, 0.08), 0.08, ARM, axes=(w, d), k=0.05, sharp=1.0)  # cleaver
    sc.sphere(g + d * 4.2 + w * 1.2, 0.25, None, op="s", k=0.05)
    with sc.dense(2.0):
        f.head(ears=False)
    pointy_ears(sc, f, SKIN, 0.9)
    for s in (-1, 1):  # tusks
        sc.capsule(f.hp(s * 0.38, -1.5, -1.25), f.hp(s * 0.46, -1.62, -0.7), 0.13, 0.04, IVORY, k=0.06, sharp=1.0)
    f.brows(HAIR, 1.6)
    f.hair("topknot", HAIR)
    return f


def goblin(sc):
    SKIN, RAGS, HAIR = "#8b9a3c", "#6b5a3e", "#2a2418"
    std_material(sc)
    base(sc, ground="#5f5a46", rocks=[(-6, 4, 1.8, 1.4, 0.7), (6, -3.5, 1.2, 1.0, 0.5)])
    with sc.scaled(0.62):
        f = Figure(sc, SKIN, build="slim", nose=1.8, lean=0.22, drop=1.3, head_tilt=-0.1, head_turn=0.3, eye="#e8c22a")
        f.leg(R, (-2.4, 0.4, 9.0), (-2.8, 1.8, 4.1), foot=(-0.45, -1, 0))
        f.leg(L, (2.4, -2.2, 9.3), (2.6, -2.3, 4.1), foot=(0.4, -1, 0))
        f.trousers(RAGS, thick=0.2, to=0.55)
        for s in (R, L):
            f.foot(s, SKIN, 1.25)
        f.torso()
        f.shirt(RAGS, thick=0.16, noise=(0.06, 5, 0))
        skirt(sc, f, 17.9, 13.4, 1.75, 2.7, RAGS, folds=9, famp=0.35, shell=0.15, k=0.35,
              noise=(0.06, 5, 0))  # ragged tunic skirt, following the hunch so it meets the back too
        f.belt(17.6, LEATHER_DK, None)
        f.arm(R, (-4.4, -0.6, 20.4), (-4.2, -3.4, 22.0), "grip", palm=(1, 0, 0), fwd=(0.1, -0.4, -0.9))
        f.arm(L, (4.2, -1.8, 19.4), (3.2, -4.6, 19.0), "open", palm=(0, 0, -1), fwd=(-0.3, -1, 0.1))
        g, d = f.J["gripR"], unit(f.J["gripaxisR"])
        shaft(sc, g, d, 6.0, 10.0, 0.36, WOOD)  # oversized spear: small folk, big weapons
        tip = g + d * 10.0
        wb, _ = blade_frame(d)  # leaf-shaped iron head along the shaft
        sc.ellipsoid(tip + d * 1.7, (0.78, 1.9, 0.2), IRON, axes=(wb, d), k=0.05, sharp=1.0)
        sc.capsule(tip + d * 3.0, tip + d * 4.1, 0.3, 0.03, IRON, k=0.15, sharp=1.0)
        for o in (0.0, 0.5):
            sc.torus(tip - d * o, d, 0.42, 0.12, colour=LEATHER, k=0.03)
        with sc.scaled(1.15, pivot=f.J["head"]):
            f.head(ears=False)
            pointy_ears(sc, f, SKIN, 2.3)
            f.brows(HAIR, 1.2)
    scale_joints(f, 0.62)
    return f


def ogre(sc):
    SKIN, HAIR, LOIN = "#a88a6a", "#2a1d14", "#5a4630"
    std_material(sc)
    base(sc, ground="#5d5547", radius=13.5, rocks=[(-8.5, 5, 2.2, 1.7, 0.9), (8, 6, 1.6, 1.3, 0.7)])
    with sc.scaled(1.28):
        f = Figure(sc, SKIN, build="heavy", nose=1.7, head_tilt=0.2, lean=0.15, drop=0.8, eye="#4a3a20")
        legs(f, WIDE)
        f.torso(chest=False)
        # one heavy, soft chest mass sagging over the belly (no sideways pec bulges), a shallow sternum dip
        sc.ellipsoid(f.t(0, -0.55, 22.2), (2.15 * f.w, 1.15, 1.35), SKIN, sharp=0.8, k=0.9)
        sc.capsule(f.t(0, -1.75, 23.0), f.t(0, -1.8, 21.2), 0.22, None, None, op="s", k=0.4)
        sc.ellipsoid(f.t(0, -0.6, 18.4), (2.7, 2.2, 2.6), SKIN, k=0.8)  # belly
        c = f.belt(17.0, LEATHER_DK, IRON, thick=0.5, rw=2.85, ry=2.45)
        sc.box(f.t(0, -2.4, 14.8), (1.4, 0.12, 2.0), 0.08, LOIN, k=0.2, noise=(0.05, 4, 0))
        sc.box(f.t(0, 2.0, 14.8), (1.6, 0.12, 2.0), 0.08, LOIN, k=0.2)
        for s in (R, L):
            f.foot(s, SKIN, 1.2)
        f.arm(R, (-4.8, 0.6, 21.6), (-5.2, -1.6, 24.4), "grip", palm=(1, 0, 0), fwd=(0, -0.4, 0.9))
        arm_down(f, L, "fist", out=0.6)
        g, d = f.J["gripR"], unit(f.J["gripaxisR"])
        club = unit(d + np.array([0.3, 1.0, 0.2]))
        sc.capsule(g - club * 0.8, g + club * 5.0, 0.25, 0.75, WOOD_DK, k=0.1, noise=(0.05, 4, 1))
        for t, a in ((3.5, 0.3), (4.2, 2.4), (4.6, 4.3), (3.9, 5.3)):
            u, v = perp_frame(club)
            dirn = u * np.cos(a) + v * np.sin(a)
            p = g + club * t + dirn * 0.6
            sc.capsule(p, p + dirn * 0.4, 0.08, 0.02, IRON, k=0.02, sharp=1.0)
        f.head()
        with sc.dense(1.6):  # a heavy bony brow shelf over small deep-set eyes
            ridge(sc, f.hp(-0.95, -1.38, 0.38), f.hp(0.95, -1.38, 0.38), 0.32, SKIN)
            for s in (-1, 1):
                sc.sphere(f.hp(s * 0.62, -1.05, 0.95), 0.4, SKIN, k=0.4)  # lumpy forehead
        f.brows(HAIR, 1.8)
        f.hair("short", HAIR)
        for s in (-1, 1):
            sc.capsule(f.hp(s * 0.42, -1.48, -1.2), f.hp(s * 0.5, -1.58, -0.85), 0.1, 0.04, IVORY, k=0.05, sharp=1.0)
            q = sc.surface(f.hp(s * 0.52, -3.5, 0.0), f.J["head"] - f.hp(0, -1, 0))
            if q is not None:  # a wet catchlight on each small eye
                with sc.detail(0.03):
                    sc.point(q + f.hp(s * 0.05, 0, 0.06) - f.J["head"], "#f6f2ea", mat="gloss")
        # warts and lumps on the face, shoulders and belly
        WART = shade(SKIN, 0.85)
        for p, r_ in ((f.hp(0.75, -1.25, -0.55), 0.14), (f.hp(-0.35, -1.62, 0.2), 0.11), (f.hp(-1.05, -0.6, -0.9), 0.12),
                      (f.t(-2.6, -0.4, 24.2), 0.16), (f.t(1.1, -2.2, 19.6), 0.15), (f.t(-1.7, -1.9, 17.9), 0.13)):
            d = unit(p - (f.J["head"] if p[2] > 25.5 else f.t(0, 0, p[2])))
            q = sc.surface(p + d * 3, -d)
            if q is not None:
                sc.sphere(q, r_, WART, k=0.06, sharp=0.9)
        q = sc.surface(f.t(0, -6, 17.9), (0, 1, 0))
        if q is not None:  # navel
            sc.sphere(q + (0, 0.1, 0), 0.22, None, op="s", k=0.12)
        # a scar across the chest, a pale rope of healed skin
        sc.chain([f.t(-1.9, -1.0, 23.1), f.t(-0.6, -1.45, 22.3), f.t(0.8, -1.4, 21.2)], [0.09, 0.11, 0.08],
                 shade(SKIN, 1.12), k=0.04, sharp=0.97)
        # a cord necklace of big teeth
        nk = []
        for a in np.linspace(-0.95, 0.95, 9):  # draped round the base of the neck, sitting on the skin
            dn = np.array([np.sin(a), -np.cos(a), 0.0])
            q = sc.surface(f.t(0, 0.3, 24.0 - 1.0 * np.cos(a)) + dn * 6, -dn, reach=7)
            if q is not None:
                nk.append(q + dn * 0.04)
        sc.chain(nk, [0.12] * len(nk), LEATHER_DK, k=0.06)
        for p in nk[1:-1:2]:  # big fangs hanging off it, standing clear of the chest
            sc.chain([p, p + (0, -0.35, -0.3), p + (0, -0.45, -0.85)], [0.17, 0.13, 0.05], IVORY, k=0.03, sharp=1.0,
                     mat="satin")
        # belt trophies: a lumpy sack and a gnawed thigh bone tied on with rope
        sc.ellipsoid(f.t(2.4, -1.5, 15.9), (0.75, 0.55, 0.9), "#6a5a40", k=0.25, noise=(0.06, 4, 0))
        sc.torus(f.t(2.4, -1.5, 16.6), (0, 0, 1), 0.38, 0.09, colour=LEATHER_DK, k=0.04)
        sc.capsule(f.t(-2.5, -1.4, 16.6), f.t(-2.9, -1.0, 13.8), 0.17, 0.15, BONE, k=0.05)
        for e in (f.t(-2.5, -1.4, 16.6), f.t(-2.9, -1.0, 13.8)):
            sc.sphere(e, 0.3, BONE, k=0.08)
        sc.torus(f.t(-2.55, -1.35, 16.3), unit((0.1, 0.15, 1)), 0.25, 0.08, colour="#8a7a58", k=0.03)
        # the loincloth: a ragged hem and a patch stitched on
        for x in (-1.0, -0.45, 0.15, 0.7, 1.15):
            sc.box(f.t(x, -2.42, 12.75 - 0.15 * (x % 0.4)), (0.22, 0.1, 0.32), 0.06, LOIN, k=0.15)
        sc.box(f.t(0.35, -2.55, 15.2), (0.5, 0.06, 0.45), 0.05, "#7a6040", k=0.04)
        with sc.detail(0.05):
            for t in np.linspace(-0.45, 0.45, 6):
                for zz in (14.72, 15.68):
                    q = sc.surface(f.t(0.35 + t, -4.0, zz), (0, 1, 0))
                    if q is not None:
                        sc.point(q, "#2a1d14")
        f.wraps(L, LEATHER, 0.4)  # a wrist wrap on the free arm
        # rag bindings on the club's grip and a crack down its head
        for t in (0.6, 1.0, 1.4):
            sc.torus(g + club * (t - 0.4), club, 0.34, 0.1, colour="#8a7a58", k=0.04)
        u, v = perp_frame(club)
        sc.capsule(g + club * 3.2 + u * 0.62, g + club * 4.8 + u * 0.78, 0.07, None, None, op="s", k=0.02)
        for s in (R, L):  # thick yellowed toenails
            an, fd = f.J["ankle" + s], f.J["foot" + s]
            fh = unit(fd - [0, 0, fd[2]])
            sd = np.cross(fh, (0, 0, 1))
            for o in (-0.45, 0.0, 0.42):
                q = sc.surface(an + fh * 4.0 + sd * o + (0, 0, -an[2] + 3.6), -fh, reach=4)
                if q is not None:
                    sc.ellipsoid(q + (0, 0, 0.12), (0.22, 0.12, 0.1), "#c8b48a", axes=(sd, fh), k=0.04, sharp=1.0)
    scale_joints(f, 1.28)
    return f


def minotaur(sc):
    SKIN, FUR, LOIN, HORN = "#5a3a26", "#3a251a", "#7a2a1e", "#d8ccb0"
    std_material(sc)
    sc.texture((0.06, 6.0, 1), SKIN)
    base(sc, ground="#6a5d4a", radius=13.5, rocks=[(-8.5, 4.5, 2.0, 1.6, 0.8), (8.5, 4.5, 1.6, 1.3, 0.6)])
    with sc.scaled(1.22):
        f = Figure(sc, SKIN, build="muscular", head_tilt=0.15, lean=0.08, drop=0.6)
        legs(f, WIDE)
        for s in (R, L):
            an = f.J["ankle" + s]
            sc.capsule(an, an + (0, -0.3, -0.7), 0.7, 0.75, "#1e1612", k=0.2, mat="satin")  # hooves
            sc.box(an + (0, -0.6, -0.95), (0.7, 0.85, 0.2), 0.15, "#1e1612", k=0.15)
        f.torso()
        f.belt(17.3, LEATHER_DK, BRASS, thick=0.45)
        sc.box(f.t(0, -2.0, 15.0), (1.3, 0.12, 2.1), 0.08, LOIN, k=0.2, noise=(0.04, 4, 0))
        sc.box(f.t(0, 2.0, 15.0), (1.5, 0.12, 2.1), 0.08, LOIN, k=0.2)
        d0 = unit((0.55, -0.04, 0.83))
        fr, fl = unit((0.3, -0.85, 0.2)), unit((-0.2, -0.9, 0.3))
        f.arm(R, (-4.8, 0.0, 19.4), (-3.6, -2.3, 16.9), "grip", palm=np.cross(d0, fr), fwd=fr)
        f.arm(L, (3.6, -2.0, 19.8), (0.8, -2.9, 21.8), "grip", palm=np.cross(fl, d0), fwd=fl)
        for s in (R, L):
            sc.torus(f.J["wrist" + s] + unit(f.J["elbow" + s] - f.J["wrist" + s]) * 0.7,
                     f.J["elbow" + s] - f.J["wrist" + s], 0.65, 0.16, colour=BRASS, k=0.05)
        gr, gl = f.J["gripR"], f.J["gripL"]
        d = unit(gl - gr)
        A, B = gr - d * 1.6, gl + d * 6.4
        sc.capsule(A, B, 0.28, 0.3, WOOD_DK, k=0.1, noise=(0.02, 8, 1))
        perp = unit((-d[2], 0, d[0]))
        if perp[0] < 0:
            perp = -perp
        for sgn_ in (1, -1):  # double-bladed axe
            sc.ellipsoid(B + perp * sgn_ * 1.7, (1.9, 2.3, 0.2), STEEL, axes=(perp, d), k=0.15,
                         clip=(-perp * sgn_, B + perp * sgn_ * 0.4), clipk=0.1)
        sc.box(B, (0.5, 0.7, 0.45), 0.12, IRON, axes=(perp, d), k=0.08)
        n3 = unit(np.cross(perp, d))
        for a_, b_ in ((1, 1), (1, -1), (-1, 1), (-1, -1)):  # rivets through the socket
            sc.sphere(B + n3 * a_ * 0.5 + d * b_ * 0.4, 0.13, BRASS, k=0.03, sharp=1.0)
        sc.capsule(B + d * 0.5, B + d * 1.9, 0.27, 0.04, IRON, k=0.06, sharp=1.0)  # top spike
        for sgn_, t in ((1, 0.9), (1, -1.2), (-1, 0.3)):  # chips hacked out of the edges
            sc.sphere(B + perp * sgn_ * 3.5 + d * t, 0.24, None, op="s", k=0.03)
        for t in (-0.9, -0.6, -0.3):  # rawhide binding under the head
            sc.torus(B - d * (0.4 - t), d, 0.33, 0.08, colour=LEATHER, k=0.03)
        Fm = head_frame(f, 1.65)
        s_ = Fm.s
        with sc.dense(2.0):
            beast_head(sc, "bull", Fm, SKIN, horn=HORN, eye="#c0301e", glow_eyes=False)
            for x in (-1, 1):
                ridge(sc, Fm(x * 0.82, 0.5, 0.42), Fm(x * 0.22, 0.78, 0.36), 0.15 * s_, SKIN)  # brow over the eye
                glossy_eye(sc, Fm(x * 0.5, 0.74, 0.15), Fm.d(x * 0.55, 1, 0.05), 0.15 * s_, "#8a1e14")
                hp_ = [Fm(x * 0.7, -0.05, 0.55), Fm(x * 1.45, 0.05, 0.75), Fm(x * 1.95, 0.3, 1.35)]
                for i, t in enumerate((0.2, 0.45, 0.7, 0.95, 1.25, 1.55)):  # growth rings round the horns
                    j = min(int(t), 1)
                    a_, b_ = hp_[j], hp_[j + 1]
                    p = a_ + (b_ - a_) * (t - j)
                    rr = (0.32 - 0.08 * t) * s_
                    sc.torus(p, b_ - a_, rr * 0.98, 0.035 * s_, colour=shade(HORN, 0.78), k=0.02)
                sc.sphere(Fm(x * 0.98, 0.25, -0.95), 0.12 * s_, SKIN, k=0.05)  # lumps of the jaw muscle
        sc.ellipsoid(f.J["neck"] + (0, 0.2, 0.6), (1.9, 1.6, 1.4), SKIN, k=0.6)  # bull neck hump
        # a shaggy mane over the hump and the back of the skull
        fur_tufts(sc, f.J["neck"] + (0, 0.4, 1.0), sphere_dirs(22, -0.15, 0.85, -0.35, np.pi + 0.35, seed=2), FUR,
                  length=1.2, r=0.3, fall=(0, 0.35, -1), seed=5, maxdist=2.5)
        for s in (R, L):  # feathering above the hooves and a cleft in each
            an = f.J["ankle" + s]
            fur_tufts(sc, an + (0, 0, 0.7), sphere_dirs(9, -0.3, 0.3, seed=7), FUR, length=0.8, r=0.24, reach=4,
                      seed=8 if s == R else 9)
            sc.box(an + (0, -1.25, -0.85), (0.07, 0.4, 0.5), 0.03, None, op="s", k=0.03)
        tl = tail(sc, f.J["pelvis"] + (0, 1.6, -0.4), (0, 1, -0.7), 6.5, 0.35, SKIN, droop=0.3, curl=0.6)
        for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):  # the switch of hair at its tip
            u, v = perp_frame(tl[-1] - tl[-2])
            dd = unit((tl[-1] - tl[-2]) * 1.2 + (u * np.cos(a) + v * np.sin(a)) * 0.35 + np.array([0, 0, -0.4]))
            sc.capsule(tl[-2], tl[-1] + dd * 1.4, 0.24, 0.08, FUR, k=0.1)
        # a leather harness over the right shoulder to the left hip, studded, a brass ring at the crossing
        pts = []
        for t in np.linspace(0, 1, 9):
            p = f.t(-2.3 + 4.6 * t, -2.6, 24.0 - 6.4 * t)
            q = sc.surface(p, (0, 1, 0), reach=3.5)
            if q is not None:
                pts.append(q + (0, -0.08, 0))
        if len(pts) > 2:
            sc.chain(pts, [0.17] * len(pts), LEATHER_DK, k=0.08)
            for p in pts[1::2]:
                sc.sphere(p + (0, -0.12, 0), 0.13, BRASS, k=0.03, sharp=1.0)
            sc.torus(pts[len(pts) // 2] + (0, -0.15, 0), (0, -1, 0), 0.45, 0.11, colour=BRASS, k=0.04)
        back = []
        for t in np.linspace(0, 1, 7):
            p = f.t(-2.3 + 4.6 * t, 3.2, 24.0 - 6.4 * t)
            q = sc.surface(p, (0, -1, 0), reach=3.0)
            if q is not None:
                back.append(q + (0, 0.08, 0))
        if len(back) > 2:
            sc.chain(back, [0.17] * len(back), LEATHER_DK, k=0.08)
        for x in np.linspace(-1.1, 1.1, 6):  # a ragged fringe on the loincloth
            sc.capsule(f.t(x, -2.0, 13.2), f.t(x * 1.05, -2.05, 12.3 - 0.2 * (abs(x * 7) % 1.0)), 0.13, 0.09, LOIN,
                       k=0.05)
    scale_joints(f, 1.22)
    return f


def werewolf(sc):
    FUR, FUR_LT, PANTS = "#4d4038", "#7d6e60", "#3a3d4a"
    std_material(sc)
    sc.texture((0.08, 5.5, 1), FUR, FUR_LT)
    base(sc, ground="#54503f", rocks=[(-7, 4.5, 1.7, 1.4, 0.7), (7, -4, 1.2, 1.0, 0.5)],
         tufts=[(6, 5, 5, 1.2)], grass="#4d5a33")
    f = Figure(sc, FUR, build="muscular", lean=0.28, drop=1.6, head_tilt=-0.2, head_turn=0.15)
    f.leg(R, (-2.6, -0.4, 9.2), (-3.0, 2.6, 5.2), foot=(-0.3, -1, -0.3))
    f.leg(L, (2.6, -2.2, 9.0), (2.9, 0.6, 5.0), foot=(0.3, -1, -0.3))
    for s in (R, L):  # digitigrade feet
        an = f.J["ankle" + s]
        sc.capsule(an, an + (0, -1.0, -1.6), 0.55, 0.45, FUR, k=0.3)
        sc.ellipsoid(an + (0, -1.6, -1.8), (0.7, 1.0, 0.4), FUR, k=0.2)
    f.trousers(PANTS, thick=0.25, to=0.55)
    f.torso()
    sc.ellipsoid(f.t(0, 0.3, 23.6), (2.8, 2.0, 1.6), FUR, k=0.8)  # hunched shoulders
    sc.ellipsoid(f.t(0, -1.2, 21.5), (1.9, 1.0, 1.6), FUR_LT, k=0.6)  # pale chest ruff
    f.arm(R, (-5.0, -1.0, 20.0), (-4.8, -4.0, 18.0), "open", palm=(0.6, 0, -1), fwd=(0, -0.8, -0.5))
    f.arm(L, (5.0, -1.6, 20.4), (4.4, -4.6, 19.0), "open", palm=(-0.6, 0, -1), fwd=(0, -0.9, -0.3))
    CLAW = "#2e2824"
    for s, fw, pm in ((R, (0, -0.8, -0.5), (0.6, 0, -1)), (L, (0, -0.9, -0.3), (-0.6, 0, -1))):  # hooked claws
        w, fd = f.J["wrist" + s], unit(fw)
        pm = np.asarray(pm, float)
        n = unit(pm - fd * pm.dot(fd))
        sd = np.cross(fd, n) * (1 if s == R else -1)
        for off in (0.3, 0.1, -0.1, -0.29):  # at each fingertip of the open hand (Figure.hand's finger table)
            tip = w + fd * 2.05 + sd * off * 1.1 + n * 0.12
            cd = unit(fd + n * 0.7)
            sc.chain([tip - fd * 0.15, tip + cd * 0.45, tip + cd * 0.7 + n * 0.25], [0.12, 0.09, 0.05], CLAW, k=0.03,
                     sharp=1.0, mat="satin")
    for s in (R, L):  # three hooked toe claws on each digitigrade foot
        an = f.J["ankle" + s]
        for x in (-0.4, 0.0, 0.4):
            p = an + (x, -2.4, -1.75)
            sc.chain([p, p + (x * 0.2, -0.45, -0.05), p + (x * 0.25, -0.75, -0.3 - (an[2] - 5.0))], [0.17, 0.12, 0.05],
                     CLAW, k=0.03, sharp=1.0, mat="satin")
    F = head_frame(f, 1.55)
    s_ = F.s
    with sc.dense(2.0):
        beast_head(sc, "wolf", F, FUR, dark="#141010", eye="#ffcc33", snarl=True, glow_eyes=True)
        for x in (-1, 1):
            ridge(sc, F(x * 0.66, 0.52, 0.48), F(x * 0.16, 0.82, 0.42), 0.14 * s_, FUR)  # heavy brow over the eye
            glossy_eye(sc, F(x * 0.4, 0.8, 0.2), F.d(x * 0.45, 1, 0.1), 0.12 * s_, "#ffcc33", mat="glow")
            sc.ellipsoid(F(x * 0.52, -0.2, 0.95), (0.12 * s_, 0.05 * s_, 0.28 * s_), "#5a3a34", axes=(F.r, F.f),
                         k=0.03)  # inside the ear
        # cheek ruff and a mane down the back of the neck
        fur_tufts(sc, F(0, -0.1, -0.2), [F.d(x, y, z) for x, y, z in ((-1, 0.1, -0.2), (1, 0.1, -0.2), (-1, -0.3, 0.1),
                  (1, -0.3, 0.1), (-0.9, 0.3, -0.5), (0.9, 0.3, -0.5), (-0.5, -1, 0.4), (0.5, -1, 0.4), (0, -1, 0.6))],
                  FUR, length=0.8, r=0.22, fall=-F.f * 1.0 - F.u * 0.5, seed=11)
    # shaggy clumps over the hunched shoulders and upper back
    fur_tufts(sc, f.t(0, 0.3, 23.4), sphere_dirs(28, -0.1, 0.95, -0.25, np.pi + 0.25, seed=12), FUR, length=1.1,
              r=0.28, fall=(0, 0.45, -1), seed=13)
    for s in (R, L):  # fur along the backs of the forearms
        el, wr = f.J["elbow" + s], f.J["wrist" + s]
        b = unit(wr - el)
        for t in (0.15, 0.4, 0.65):
            c = el + (wr - el) * t
            fur_tufts(sc, c, [unit(np.array([sgn(s) * 1.0, 0.3, 0.6]) + b * 0.1), unit((sgn(s) * 0.3, 0.6, 1.0))], FUR,
                      length=0.7, r=0.2, fall=b * 1.0 + np.array([0, 0, -0.3]), reach=4, seed=int(t * 20) + (s == L))
    tl = tail(sc, f.J["pelvis"] + (0, 1.6, -0.3), (0, 1, -0.2), 7.0, 0.8, FUR, droop=0.25, curl=0.5)
    for i, p in enumerate(tl[2:-1]):  # bushy along the top of the tail
        fur_tufts(sc, p, [(0, 0, 1), (-0.8, 0, 0.5), (0.8, 0, 0.5)], FUR, length=0.7, r=0.2,
                  fall=tl[min(i + 3, len(tl) - 1)] - p, reach=3, seed=30 + i)
    # the trousers: a rope belt, ragged hems torn at mid-shin, a patched knee, claw rips on the right thigh
    f.belt(17.1, "#7a6a48", None, thick=0.26)
    for s in (R, L):
        kn, an = f.J["knee" + s], f.J["ankle" + s]
        b = unit(an - kn)
        hc = kn + (an - kn) * 0.55
        u, v = perp_frame(b)
        for i, a in enumerate(np.linspace(0, 2 * np.pi, 8, endpoint=False)):
            o = u * np.cos(a) + v * np.sin(a)
            p = hc + o * 0.85
            sc.capsule(p - b * 0.1, p + b * (0.35 + 0.25 * (i % 3)) + o * 0.08, 0.17, 0.06, PANTS, k=0.08)
    hl, kl = f.J["hipL"], f.J["kneeL"]
    q = sc.surface(kl + (0, -4, 0.9), (0, 1, 0))
    if q is not None:
        sc.box(q + (0, 0.05, 0), (0.6, 0.08, 0.55), 0.05, "#5a5040", k=0.05)
        with sc.detail(0.05):
            for t in np.linspace(-0.5, 0.5, 6):
                for dz in (-0.5, 0.5):
                    qq = sc.surface(q + (t, -2, dz), (0, 1, 0))
                    if qq is not None:
                        sc.point(qq, "#1e1c1a")
    hr, kr = f.J["hipR"], f.J["kneeR"]
    with sc.detail(0.06):
        for o in (-0.35, 0.0, 0.35):
            for t in np.linspace(0.25, 0.7, 10):
                p = hr + (kr - hr) * t + np.array([o + 0.3 * t, 0, 0])
                qq = sc.surface(p + (0, -4, 0), (0, 1, 0))
                if qq is not None:
                    sc.point(qq, FUR, 1.0)
    return f


def lizardfolk(sc):
    SKIN, BELLY, CREST, CLOTH = "#4f7a4a", "#b8b07a", "#c04a2a", "#6b5236"
    std_material(sc)
    sc.texture((0.05, 9.0, 0), SKIN)
    base(sc, ground="#4f5a40", rocks=[(-7, 4, 1.8, 1.4, 0.7)], tufts=[(6, -4, 6, 1.5), (-5, -5, 5, 1.2)],
         grass="#5a7a33")
    f = Figure(sc, SKIN, build="muscular", lean=0.12, head_turn=0.2, head_tilt=-0.05, eye="#e0b020")
    legs(f, WIDE)
    f.torso(chest=False)
    for s in (R, L):  # sturdy reptile limbs: heavy thighs and calves, not sticks
        hip, kn, an = f.J["hip" + s], f.J["knee" + s], f.J["ankle" + s]
        sc.capsule(hip + (kn - hip) * 0.1, kn - (kn - hip) * 0.15, 1.5, 1.05, SKIN, sharp=0.97, k=0.5)
        sc.ellipsoid(kn + (an - kn) * 0.3 + (0, 0.35, 0), (0.95, 0.95, 1.6), SKIN, axes=perp_frame(unit(an - kn)),
                     sharp=0.97, k=0.5)
    sc.ellipsoid(f.t(0, -1.0, 20.3), (1.6, 0.9, 2.8), BELLY, k=0.6)
    f.belt(17.4, LEATHER, BONE, thick=0.35)
    sc.box(f.t(0, -1.9, 15.6), (1.1, 0.12, 1.6), 0.08, CLOTH, k=0.2)
    arm_staff(f, R)
    c, n = arm_shield(f, L)
    g = f.J["gripR"]
    shaft(sc, g, (0, 0, 1), g[2] - 3.2, 30.5 - g[2], 0.18, WOOD)
    sc.octa(np.array([g[0], g[1], 31.6]), 0.45, 2.5, "#d6d1c4", k=0.05, mat="satin")  # bone spearhead
    round_shield(sc, c + n * 0.75, n, 2.5, face="#7a5a36", rim=LEATHER_DK, boss=BONE)
    F = head_frame(f, 1.95)  # a big, heavy-jawed head on a thick neck
    sc.capsule(f.J["neck"] + (0, 0.1, -0.4), F(0, -0.1, -0.25), 1.05, 0.95, SKIN, sharp=0.97, k=0.6)
    with sc.dense(2.0):
        sc.ellipsoid(F(0, -0.15, 0.05), (0.82 * F.s, 0.95 * F.s, 0.72 * F.s), SKIN, axes=(F.r, F.f), k=0.35 * F.s)
        for x in (-1, 1):  # jowls (before the head, so its eye sockets cut them too)
            sc.ellipsoid(F(x * 0.45, 0.35, -0.38), (0.4 * F.s, 0.65 * F.s, 0.36 * F.s), SKIN, axes=(F.r, F.f),
                         k=0.25 * F.s)
        beast_head(sc, "lizard", F, SKIN, eye="#e0b020")
        s_ = F.s
        for x in (-1, 1):
            ridge(sc, F(x * 0.64, 0.55, 0.44), F(x * 0.3, 1.08, 0.3), 0.11 * s_, SKIN)  # bony plate over the eye
            glossy_eye(sc, F(x * 0.42, 0.88, 0.18), F.d(x * 0.6, 1, 0.05), 0.11 * s_, "#e0b020", slit=True)
            for y in np.linspace(0.75, 2.05, 7):  # a row of small peg teeth along the closed mouth
                wy = 0.48 * np.sqrt(max(1 - ((y - 1.35) / 1.15) ** 2, 0.0))
                sc.capsule(F(x * wy * 0.88, y, -0.28), F(x * wy * 0.9, y, -0.46), 0.055 * s_, 0.025 * s_, IVORY,
                           k=0.02, sharp=1.0)
    for i in range(6):  # head crest, running back from the brow
        p = F(0, 0.35 - 0.38 * i, 0.62 - 0.1 * i)
        sc.capsule(p, p + F.d(0, -0.45, 1) * (0.75 - 0.06 * i) * F.s, 0.12 * F.s, 0.02, CREST, k=0.06)
    tl = tail(sc, f.J["pelvis"] + (0, 1.6, -0.6), (0, 1, -0.5), 9.0, 1.1, SKIN, droop=0.15, curl=0.8)
    SCUTE, CLAW = shade(SKIN, 0.72), "#2a2620"
    # keeled scutes down the spine and along the top of the tail
    for i, z in enumerate(np.linspace(24.6, 17.6, 9)):
        q = sc.surface(f.t(0, 5, z), (0, -1, 0))
        if q is not None:
            sc.capsule(q - (0, 0.15, 0), q + (0, 0.4, 0.22), 0.24 - 0.01 * i, 0.06, SCUTE, k=0.05, sharp=0.95)
    for i, p in enumerate(tl[1:-2]):
        q = sc.surface(p + (0, 0, 3), (0, 0, -1), reach=4)
        if q is not None:
            d = unit(tl[i + 2] - tl[i + 1])
            sc.capsule(q - (0, 0, 0.12), q + d * 0.3 + (0, 0, 0.35 * (1 - i / 10)), 0.2 * (1 - i / 12), 0.05, SCUTE,
                       k=0.05, sharp=0.95)
    # the pale belly in overlapping plates: shallow grooves across it
    for z in np.arange(18.2, 22.8, 0.65):
        q = sc.surface(f.t(0, -6, z), (0, 1, 0))
        if q is not None:
            sc.capsule(q + (-1.5, 0.02, 0), q + (1.5, 0.02, 0), 0.09, None, None, op="s", k=0.03)
    # larger scutes down the fronts of the shins and the outside of the spear arm
    for s in (R, L):
        kn, an = f.J["knee" + s], f.J["ankle" + s]
        for t in (0.15, 0.35, 0.55, 0.75):
            q = sc.surface(kn + (an - kn) * t + (0, -3, 0), (0, 1, 0))
            if q is not None:
                sc.ellipsoid(q, (0.38, 0.3, 0.1), SCUTE, axes=((1, 0, 0), (0, 0, 1)), k=0.05, sharp=0.95)
    sh, el = f.J["shoulderR"], f.J["elbowR"]
    for t in (0.3, 0.55, 0.8):
        q = sc.surface(sh + (el - sh) * t + (-3, 0, 0.3), (1, 0, -0.1))
        if q is not None:
            sc.ellipsoid(q, (0.36, 0.3, 0.1), SCUTE, axes=((0, 1, 0), (0, 0, 1)), k=0.05, sharp=0.95)
    for s in (R, L):  # three clawed toes on each foot
        an, fd = f.J["ankle" + s], f.J["foot" + s]
        fh = unit(fd - [0, 0, fd[2]])
        sd = np.cross(fh, (0, 0, 1))
        for o in (-0.5, 0.0, 0.5):
            p = an + fh * 1.95 + sd * o * (1.1 - abs(o) * 0.3)
            p = np.array([p[0], p[1], 3.35])
            d = unit(fh + sd * o * 0.3)
            sc.capsule(p, p + d * 0.75, 0.27, 0.19, SKIN, k=0.15)
            sc.chain([p + d * 0.8 + (0, 0, 0.05), p + d * 1.15 + (0, 0, 0.0), p + d * 1.35 + (0, 0, -0.3)],
                     [0.15, 0.1, 0.05], CLAW, k=0.03, sharp=1.0, mat="satin")
    # gear: a strap from the left shoulder to the right hip with a pouch, a tooth necklace, a wrist wrap
    pts = []
    for t in np.linspace(0, 1, 9):
        q = sc.surface(f.t(2.3 - 4.6 * t, -2.8, 24.0 - 6.4 * t), (0, 1, 0), reach=3.5)
        if q is not None:
            pts.append(q + (0, -0.06, 0))
    if len(pts) > 2:
        sc.chain(pts, [0.16] * len(pts), LEATHER_DK, k=0.08)
    back = []
    for t in np.linspace(0, 1, 7):
        q = sc.surface(f.t(2.3 - 4.6 * t, 3.4, 24.0 - 6.4 * t), (0, -1, 0), reach=3.5)
        if q is not None:
            back.append(q + (0, 0.06, 0))
    if len(back) > 2:
        sc.chain(back, [0.16] * len(back), LEATHER_DK, k=0.08)
    sc.ellipsoid(f.t(-2.35, -1.0, 16.3), (0.6, 0.45, 0.75), LEATHER, k=0.2)  # pouch on the belt
    sc.box(f.t(-2.4, -1.35, 16.8), (0.55, 0.15, 0.3), 0.08, LEATHER_DK, k=0.05)  # its flap
    nk = []
    for a in np.linspace(-0.9, 0.9, 9):
        dn = np.array([np.sin(a), -np.cos(a), 0.0])
        q = sc.surface(f.t(0, 0.2, 24.0 - 0.9 * np.cos(a)) + dn * 6, -dn, reach=7)
        if q is not None:
            nk.append(q + dn * 0.04)
    if len(nk) > 2:
        sc.chain(nk, [0.09] * len(nk), LEATHER_DK, k=0.06)
        for i, p in enumerate(nk[1:-1]):  # teeth and beads strung on it
            if i % 2:
                sc.capsule(p, p + (0, -0.12, -0.6), 0.14, 0.04, IVORY, k=0.03, sharp=1.0, mat="satin")
            else:
                sc.sphere(p + (0, -0.05, -0.1), 0.2, CREST, k=0.04, sharp=1.0)
    f.wraps(R, LEATHER, 0.35)
    for zz in (30.2, 30.5):  # sinew binding under the spearhead, two crest feathers hanging from it
        sc.torus(np.array([g[0], g[1], zz]), (0, 0, 1), 0.24, 0.08, colour=LEATHER, k=0.03)
    for o in (-1, 1):
        a_ = np.array([g[0], g[1], 30.3]) + (o * 0.2, -0.1, 0)
        sc.chain([a_, a_ + (o * 0.35, -0.2, -0.9), a_ + (o * 0.4, -0.25, -1.8)], [0.12, 0.22, 0.08], CREST, k=0.06)
    sc_ = c + n * 0.75
    u, v = perp_frame(n)
    with sc.detail(0.08):  # a painted zigzag ring on the shield face and bone studs round the rim
        for a in np.linspace(0, 2 * np.pi, 120, endpoint=False):
            rr = 1.35 + 0.28 * (1 if (a * 12 / np.pi) % 2 < 1 else -1) * (((a * 12 / np.pi) % 1) - 0.5) * 2
            q = sc.surface(sc_ + n * 3 + (u * np.cos(a) + v * np.sin(a)) * rr, -n)
            if q is not None:
                sc.point(q, CREST)
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        q = sc.surface(sc_ + n * 3 + (u * np.cos(a) + v * np.sin(a)) * 2.05, -n)
        if q is not None:
            sc.sphere(q, 0.16, BONE, k=0.03, sharp=1.0)
    return f


def skeleton_body(sc, f, pose=WIDE, colour=BONE):
    """Bones for a Figure: legs posed by `pose` (legs() format), pelvis, spine, ribs, collarbones, neck.
    Replaces f.arm with a bone arm, so arms posed afterwards (f.arm, place_hand, hold) come out as bones."""
    BONE = colour  # noqa: N806
    J = f.J

    def bone(a, b, r, k=0.08):  # long bone: shaft with knobbed ends
        a, b = np.asarray(a, float), np.asarray(b, float)
        sc.capsule(a, b, r * 0.7, r * 0.6, BONE, k=k)
        d = unit(b - a)
        sc.sphere(a + d * r * 0.6, r * 1.1, BONE, k=k)
        sc.sphere(b - d * r * 0.5, r, BONE, k=k)

    def bone_arm(side, elbow, wrist, hand="fist", palm=None, fwd=None, skin=True):
        sh, el, wr = J["shoulder" + side], np.asarray(elbow, float), np.asarray(wrist, float)
        J["elbow" + side], J["wrist" + side] = el, wr
        bone(sh, el, 0.34)
        x = np.cross(unit(wr - el), (0, 0, 1)) * 0.12
        sc.capsule(el + x, wr + x, 0.17, 0.15, BONE, k=0.06)  # radius and ulna
        sc.capsule(el - x, wr - x, 0.15, 0.17, BONE, k=0.06)
        f.hand(side, wr, fwd if fwd is not None else unit(wr - el), palm, hand)
    f.arm = bone_arm

    for side, (kn, an, ft) in zip((R, L), pose):
        J["knee" + side], J["ankle" + side], J["foot" + side] = np.array(kn), np.array(an), unit(ft)
        bone(J["hip" + side], J["knee" + side], 0.42)
        sc.capsule(J["knee" + side], an, 0.24, 0.2, BONE, k=0.1)
        sc.capsule(J["knee" + side] + (sgn(side) * 0.25, 0.15, 0), np.array(an) + (sgn(side) * 0.25, 0.15, 0), 0.12,
                   0.1, BONE, k=0.1)
        f.foot(side, BONE, 0.85)
    pv_ = J["pelvis"]
    for s_ in (-1, 1):  # iliac wings and the hip sockets
        sc.ellipsoid(pv_ + (s_ * 1.0, 0.3, 0.6), (0.9, 0.35, 0.9), BONE, axes=((1, s_ * 0.6, 0), (-s_ * 0.6, 1, 0)), k=0.2)
        sc.capsule(pv_ + (s_ * 1.0, 0.3, 0.3), J["hip" + ("L" if s_ > 0 else "R")], 0.35, 0.4, BONE, k=0.2)
    sc.capsule(pv_ + (-0.6, -0.6, -0.4), pv_ + (0.6, -0.6, -0.4), 0.22, None, BONE, k=0.2)  # pubic arch
    for s_ in (-1, 1):  # tied to the hip sockets
        sc.capsule(pv_ + (s_ * 0.6, -0.6, -0.4), J["hip" + ("L" if s_ > 0 else "R")], 0.24, 0.3, BONE, k=0.2)
    sc.ellipsoid(pv_ + (0, 0.55, 0.45), (0.95, 0.45, 1.0), BONE, k=0.2)  # sacrum: ties the spine to both wings
    spine = [pv_ + (0, 0.7, 0.4)] + [f.t(0, 1.25 - 0.04 * (z - 18), z) for z in np.linspace(18.0, 24.4, 11)]
    for i, p_ in enumerate(spine):
        sc.sphere(p_, 0.36 if i < 5 else 0.3, BONE, k=0.15)
    sc.chain(spine, [0.24] * len(spine), BONE, k=0.15)
    for i, z in enumerate(np.linspace(19.6, 23.6, 6)):  # ribs, joined to the spine behind
        Rw = 2.0 - 0.06 * abs(i - 3.5) ** 1.5
        sc.torus(f.t(0, 0.15, z), unit((0, -0.25, 1)), Rw, 0.14, Rv=1.15, colour=BONE, k=0.08,
                 clip=((0, -1, 0), f.t(0, -0.75, z)), clipk=0.05)
    sc.box(f.t(0, -0.95, 21.9), (0.22, 0.14, 1.7), 0.1, BONE, k=0.15)  # sternum
    for s_ in (R, L):  # clavicles and shoulder blades tie the arms to the trunk
        sc.capsule(f.t(sgn(s_) * 0.3, -0.8, 23.7), J["shoulder" + s_] + (0, -0.1, 0.1), 0.17, None, BONE, k=0.1)
        sc.ellipsoid(f.t(sgn(s_) * 1.5, 1.3, 22.8), (0.8, 0.18, 1.1), BONE, k=0.2)
        sc.capsule(J["shoulder" + s_], f.t(sgn(s_) * 1.5, 1.3, 23.0), 0.25, 0.2, BONE, k=0.15)
    sc.chain([spine[-1], J["neck"], f.hp(0, 0.4, -1.3)], [0.28, 0.26, 0.26], BONE, k=0.15)  # neck vertebrae
    return f


def skeleton(sc):
    RUST, SHIELD, GHOST = "#7a5a3a", "#5a4a38", "#5effc8"
    std_material(sc); sc.material("satin", BONE); sc.material("metal", RUST); sc.material("glow", GHOST)
    base(sc, ground="#4d4a44", rocks=[(-7, 4.5, 1.7, 1.3, 0.6), (6.5, 5, 1.2, 1.0, 0.5)])
    f = Figure(sc, BONE, build="slim", head_tilt=0.1, head_turn=-0.15)
    J = f.J
    skeleton_body(sc, f, WIDE)
    arm_guard(f, R, fwd=(0.2, -0.7, -0.65))
    c, n = arm_shield(f, L)
    sword(sc, J["gripR"], J["gripaxisR"], 6.0, blade=RUST, hilt=IRON, grip=LEATHER_DK)
    round_shield(sc, c + n * 0.7, n, 2.4, face=SHIELD, rim=RUST, boss=RUST)
    sc.sphere(c + n * 0.9 + (0.9, -0.2, 0.9), 0.7, None, op="s", k=0.1)  # broken edge
    with sc.dense(2.0):
        beast_head(sc, "skull", head_frame(f, 1.55), BONE, dark="#0d0d0d")
    fwd = unit(f.hp(0, -1, 0) - J["head"])
    for s_ in (-1, 1):  # witch-lights deep in the sockets
        p_ = f.hp(s_ * 0.5, -1.0, 0.1)
        q = sc.surface(p_ + fwd * 3, -fwd)
        sc.sphere((q if q is not None else p_) - fwd * 0.25, 0.22, "#140f0c", k=0.02, sharp=1.0)  # dark socket, no glow
    sc.ellipsoid(f.hp(0, 0.1, 0.9), (1.55, 1.7, 1.1), RUST, shell=0.1, k=0.1, clip=((0, 0, -1), f.hp(0, 0, 0.6)))  # helm
    return f


def zombie(sc):
    SKIN, SHIRT, PANTS = "#8e9a80", "#8a8170", "#3d4048"
    std_material(sc)
    base(sc, ground="#4f4a3c", rocks=[(-6.5, 5, 1.4, 1.1, 0.5)], tufts=[(6.5, 4, 5, 1.1)], grass="#5a5a33")
    sc.box((5.5, -3.5, 3.6), (1.6, 0.9, 0.7), 0.15, "#7d786e", axes=((0.9, 0.4, 0), (-0.4, 0.9, 0)), k=0.1)  # gravestone
    sc.box((5.7, -3.2, 5.6), (1.3, 0.4, 2.0), 0.35, "#8a857a", axes=((0.9, 0.4, 0), (-0.4, 0.9, 0)), k=0.1)
    f = Figure(sc, SKIN, build="avg", lean=0.18, head_tilt=0.3, head_turn=0.35, eye="#e6e8c0", drop=0.5)
    f.leg(R, (-1.8, 0.6, 10.2), (-2.0, 1.8, 4.2), foot=(-0.4, -1, -0.1))
    f.leg(L, (1.8, -1.4, 10.4), (2.2, -1.6, 4.1), foot=(0.5, -1, 0))
    f.trousers(PANTS, thick=0.22, to=0.7)
    f.boots(LEATHER_DK, height=0.3)
    f.torso()
    f.shirt(SHIRT, thick=0.17, noise=(0.07, 4, 0))
    for p in ((1.2, -2.2, 20.2, 0.7), (-0.9, -2.1, 18.5, 0.55), (-1.8, 1.8, 22.0, 0.8)):  # torn holes
        sc.sphere(f.t(*p[:3]), p[3], None, op="s", k=0.1)
    f.arm(R, (-3.6, -2.6, 22.0), (-3.2, -5.9, 22.6), "relaxed", palm=(0, 0, -1), fwd=(0.05, -1, -0.1))
    f.arm(L, (3.6, -2.2, 21.4), (3.0, -5.6, 21.0), "open", palm=(0, 0, -1), fwd=(-0.05, -1, -0.2))
    f.sleeve(R, SHIRT, thick=0.15, to=0.4, noise=(0.07, 4, 0))
    f.sleeve(L, SHIRT, thick=0.15, to=0.6, noise=(0.07, 4, 0))
    f.head()
    f.brows("#3a3a30", 0.6)
    f.hair("short", "#3a3228")
    sc.sphere(f.hp(0.9, -0.6, 0.9), 0.55, None, op="s", k=0.1)  # scalp wound
    from risen import sunk_sockets
    sunk_sockets(sc, f, SKIN)  # deep dark sockets, dull eyes sunk far back
    return f


def vampire(sc):
    SKIN, HAIR, CAPE, LINING, VEST = "#e9ddd6", "#0f0d10", "#141216", "#7a0f1c", "#3a1420"
    std_material(sc); sc.material("satin", CAPE, LINING, VEST)
    base(sc, ground="#4a4646", rock="#62605e", rocks=[(-7, 4.5, 1.5, 1.2, 0.6)])
    sc.box((0, 1, 3.05), (6.6, 3.4, 0.12), 0.05, "#5e5a58", k=0.05)
    f = Figure(sc, SKIN, build="slim", head_turn=0.15, head_tilt=-0.05, eye="#d01020", nose=1.15, lips="#8a2a2e")
    legs(f, IDLE)
    f.trousers("#1b1a1e", thick=0.18)
    f.boots("#0e0e10", height=0.4)
    f.torso(colour=VEST)
    f.shirt(VEST, thick=0.15)
    q = sc.surface(f.t(0, -6, 23.0), (0, 1, 0))  # cravat, laid on the shirt front
    sc.box(q + (0, -0.05, 0), (0.35, 0.15, 0.8), 0.1, "#f0ece4", k=0.15, noise=(0.03, 6, 0))
    cape(sc, f, CAPE, z0=3.3, r0=6.0, high=True, lining=LINING)  # red lining just inside
    f.belt(17.6, "#0e0e10", SILVER)
    arm_down(f, R, "relaxed")
    f.arm(L, (4.4, -1.2, 21.0), (4.0, -3.8, 23.4), "open", palm=(0, -1, 0), fwd=(0, -0.3, 1))
    for s in (R, L):
        f.sleeve(s, "#1b1a1e", thick=0.16, to=0.88, cuff="#f0ece4")
    f.head()
    f.brows(HAIR, 0.9)
    f.hair("short", HAIR)
    sc.ellipsoid(f.hp(0, 0.4, 0.9), (1.55, 1.75, 1.0), HAIR, k=0.2, sharp=0.97, mat="gloss")  # slicked back
    for s in (-1, 1):
        sc.capsule(f.hp(s * 0.18, -1.62, -1.0), f.hp(s * 0.18, -1.63, -1.2), 0.05, 0.01, IVORY, k=0.02)  # fangs
    return f


def grin(sc, f, width=0.68, lift=0.26, gum="#1a1216", teeth="#e9e4d2"):
    """Too-wide carved smile: an upturned groove across the mouth, little teeth inside, cheeks pushed up."""
    hc = f.J["head"]
    inward = unit(hc - f.hp(0, -1, 0))
    for s_ in (-1, 1):  # smiling cheeks bunch up and out
        sc.sphere(f.hp(s_ * 0.72, -1.22, -0.62), 0.3, f.skin, k=0.25, sharp=0.8)
    curve = [(t * width, -1.02 + lift * t * t) for t in np.linspace(-1, 1, 13)]
    floor = []
    with sc.dense(2.0), sc.detail(0.04):
        for x, z in curve:
            q = sc.surface(f.hp(x, -3.5, z), inward)
            if q is not None:
                floor.append((x, z, q))
        for (x0, z0, q0), (x1, z1, q1) in zip(floor, floor[1:]):  # one continuous groove, tapering at the corners
            r0, r1 = (0.1 - 0.045 * abs(x) / width for x in (x0, x1))
            sc.capsule(q0 + inward * 0.03, q1 + inward * 0.03, r0, r1, None, op="s", k=0.03)
        for i, (x, z, q) in enumerate(floor):  # teeth: small pale nubs set in the groove, dark gaps between
            if 0 < i < len(floor) - 1:
                sc.ellipsoid(q + inward * 0.05, (0.045, 0.03, 0.065), teeth, axes=(np.cross(inward, (0, 0, 1)), inward),
                             k=0.01, sharp=1.0, mat="gloss")
        for x, z, q in floor:
            for dz in (-0.07, -0.09):  # dark gum line under the teeth
                p_ = sc.surface(f.hp(x, -3.5, z + dz), inward)
                if p_ is not None:
                    sc.point(p_, gum)
            if abs(x) > 0.8 * width:
                p_ = sc.surface(f.hp(x, -3.5, z), inward)
                if p_ is not None:
                    sc.point(p_, gum)


def ghost(sc):
    SKIN, SHIRT, COAT, PANTS, HAIR, GLOW, CHAIN = "#b4cdd1", "#d4e2e3", "#5d7177", "#47555b", "#8ea3a8", "#e8ffff", "#6a7178"
    std_material(sc); sc.material("satin", COAT, SHIRT); sc.material("metal", CHAIN); sc.material("glow", GLOW)
    sc.texture((0.04, 4, 0), COAT, PANTS)
    base(sc, ground="#3e4446", rock="#5a6062", rocks=[(-6.5, 4.5, 1.6, 1.2, 0.6), (6.5, -4, 1.1, 0.9, 0.4)])
    DZ = 2.4  # hovering: the whole body is lifted, toes hang pointed down above the ground
    f = Figure(sc, SKIN, build="slim", head_tilt=0.24, head_turn=0.22, lean=0.07, eye="#0c0a0e", lips=SKIN,
               nose=1.1, drop=-DZ)
    BOOT = "#2f3a3e"
    for s_, kn, an, fd in ((R, (-1.45, -0.7, 10.6), (-1.65, 0.5, 5.0), (-0.1, -0.45, -1)),
                           (L, (1.6, -0.2, 11.0), (1.95, 1.3, 5.6), (0.2, -0.25, -1))):
        f.leg(s_, np.array(kn) + (0, 0, DZ), np.array(an) + (0, 0, DZ), foot=fd, grounded=False)
    f.trousers(PANTS, thick=0.2, folds=True)
    for s_ in (R, L):  # limp boots, toes pointing at the ground
        an, kn, fd = f.J["ankle" + s_], f.J["knee" + s_], unit(f.J["foot" + s_])
        sc.capsule(an - (kn - an) * 0.04, an + (kn - an) * 0.24, 0.66, 0.74, BOOT, sharp=0.9, k=0.3)
        sc.capsule(an, an + fd * 1.45, 0.62, 0.42, BOOT, sharp=0.9, k=0.35)
        sc.ellipsoid(an + fd * 1.0 + (0, -0.25, 0), (0.55, 0.75, 0.42), BOOT, axes=((1, 0, 0), unit(fd + (0, -0.6, 0))),
                     sharp=0.9, k=0.3)
    for s_, an in ((R, f.J["ankleR"]), (L, f.J["ankleL"])):  # frayed hems dissolve into trailing wisps
        for i, a in enumerate(np.linspace(0, 2 * np.pi, 5, endpoint=False)):
            d = np.array([np.cos(a), np.sin(a), 0])
            top = an + d * 0.7 + (0, 0, 1.0)
            sc.chain([top, top + d * 0.4 + (0, 0.5, -1.0), top + d * 0.8 + (0.2 * i - 0.4, 1.4, -1.7)], [0.22, 0.15, 0.1],
                     PANTS, k=0.15, noise=(0.05, 4, 0))
    flight_stand(sc, f.t(0, 0.3, 16.6), foot=(0.0, 0.9))  # clear rod up between the legs into the hips
    f.torso(colour=COAT)
    f.shirt(COAT, thick=0.22, noise=(0.03, 4, 0))  # fitted frock coat body
    for z in np.arange(19.0, 23.6, 0.2):  # shirt front showing in the V of the lapels
        w = 0.08 + 0.16 * (z - 19.0)
        q = sc.surface(f.t(0, -5, z))
        if q is not None:
            sc.box(q + (0, 0.06, 0), (w, 0.09, 0.12), 0.04, SHIRT, k=0.08)
    for s_ in (-1, 1):  # lapels folded back along the V
        top, bot = f.t(s_ * 1.0, 0, 23.6), f.t(s_ * 0.25, 0, 19.2)
        qt, qb = sc.surface(top + (0, -5, 0)), sc.surface(bot + (0, -5, 0))
        if qt is not None and qb is not None:
            sc.capsule(qt + (s_ * 0.3, -0.02, 0), qb + (s_ * 0.15, -0.02, 0), 0.32, 0.12, COAT, k=0.1, sharp=0.95)
    q = sc.surface(f.t(0, -5, 23.4))
    sc.ellipsoid(q + (0, -0.1, -0.2), (0.45, 0.22, 0.5), SHIRT, k=0.12, noise=(0.04, 6, 0))  # limp cravat
    sc.torus(f.J["neck"] + (0, -0.05, -0.25), (0, 0.15, 1), 0.9, 0.16, colour=SHIRT, k=0.08)  # collar
    for z in (18.2, 19.0):
        q = sc.surface(f.t(-0.55, -5, z))
        sc.sphere(q, 0.13, CHAIN, k=0.02, sharp=1.0)
    # coat tails: top edge sunk inside the hips all the way round (no gap at the back), open at the front
    skirt(sc, f, 17.9, 10.6, 1.6, 3.0, COAT, folds=6, famp=0.3, shell=0.17, expo=1.3, k=0.35,
          clip=((0, -1, 0), f.t(0, -0.5, 14)), clipk=0.2)
    sc.box(f.t(0, 2.6, 12.6), (0.12, 0.6, 2.0), 0.05, None, op="s", k=0.05)  # rear vent
    for x in (-2.0, 1.7):  # ragged bites out of the hem
        sc.sphere(f.t(x, 1.6, 10.6), 0.55, None, op="s", k=0.12)
    f.belt(17.5, "#2f3a3e", CHAIN)
    up = np.array([0, 0, DZ])
    f.arm(R, (-3.9, 0.3, 19.6) + up, (-4.2, -0.4, 16.0) + up, "relaxed", palm=(1, 0, 0))  # dead weight
    f.arm(L, (4.0, -1.0, 19.8) + up, (3.4, -3.8, 20.2) + up, "relaxed", palm=(0, 0, 1), fwd=(-0.15, -1, 0.15))  # beckoning
    for s_ in (R, L):
        f.sleeve(s_, COAT, thick=0.2, to=0.82, noise=(0.04, 4, 0))
    w = f.J["wristR"] + unit(f.J["elbowR"] - f.J["wristR"]) * 0.7  # manacle and a few links of broken chain
    sc.torus(w, f.J["elbowR"] - f.J["wristR"], 0.72, 0.15, colour=CHAIN, k=0.04)
    for i in range(3):
        sc.torus(w + np.array([-0.15, 0.1 * i, -0.7 * (i + 1)]), (1, 0, 0) if i % 2 else (0, 1, 0), 0.32, 0.09,
                 colour=CHAIN, k=0.03)
    f.head()
    grin(sc, f)
    fwd = unit(f.hp(0, -1, 0) - f.J["head"])
    for s_ in (-1, 1):  # pinpoint lights in the dark eyes
        q = sc.surface(f.hp(s_ * 0.52, -3.5, 0.0), -fwd)
        if q is not None:
            sc.sphere(q - fwd * 0.02, 0.05, GLOW, k=0.01, sharp=1.0, mat="glow")
    f.brows(HAIR, 0.8)
    f.hair("short", HAIR)
    for (x, z) in ((-0.9, 1.4), (0.3, 1.7), (1.0, 1.3)):  # unkempt strands
        sc.capsule(f.hp(x, -0.6, z), f.hp(x * 1.2, -1.1, z - 0.6), 0.14, 0.03, HAIR, k=0.1, sharp=0.95)
    return f


def imp(sc):
    SKIN, HORN, WING = "#a3302a", "#2a1a14", "#6a1e1a"
    std_material(sc)
    base(sc, ground="#3d3632", rock="#5c4a40", rocks=[(-6, 4, 2.0, 1.6, 1.2), (5.5, -4.5, 1.4, 1.1, 0.6)])
    for (x, y) in ((-3, -4), (4, 3), (-1, 5)):
        sc.point((x, y, 3.25), "#ff7a1a", mat="glow")  # embers
    with sc.scaled(0.58):
        f = Figure(sc, SKIN, build="slim", nose=1.3, head_tilt=-0.12, head_turn=0.3, eye="#ffd21a", lean=0.15)
        f.leg(R, (-2.2, -1.6, 10.8), (-2.6, 0.2, 5.6), foot=(-0.2, -1, -0.4))
        f.leg(L, (2.0, -0.4, 10.6), (2.4, 1.4, 4.1), foot=(0.3, -1, 0))
        f.torso()
        f.arm(R, (-4.4, -0.6, 21.4), (-4.4, -2.6, 24.0), "grip", palm=(1, 0, 0), fwd=(0, -0.3, 0.95))
        f.arm(L, (4.2, -1.6, 20.6), (3.4, -4.4, 21.6), "open", palm=(0, -1, 0.3), fwd=(-0.2, -0.6, 0.8))
        g, d = f.J["gripR"], unit(f.J["gripaxisR"])
        shaft(sc, g, (0, 0, 1), 4.0, 6.0, 0.14, IRON)
        top = g + np.array([0, 0, 6.0])
        for x in (-0.6, 0, 0.6):  # trident
            sc.capsule(top + (x, 0, 0), top + (x * 1.2, 0, 1.6 - abs(x)), 0.12, 0.02, IRON, k=0.05)
        sc.capsule(top + (-0.65, 0, 0), top + (0.65, 0, 0), 0.12, None, IRON, k=0.05)
        sc.point(f.J["wristL"] + np.array([0, -1.3, 1.0]), "#ff9a2a", mat="glow")
        for s in (-1, 1):
            root = f.t(s * 0.9, 1.2, 22.8)
            wing(sc, root, (s, 0.3, 0.35), (0, 0.2, 1), (0, 1, -0.2), 12.0, WING, SKIN, folded=0.1)
        tail(sc, f.J["pelvis"] + (0, 1.4, -0.5), (0, 1, -0.6), 7.5, 0.4, SKIN, droop=0.0, curl=1.2, tip="spade")
        f.head(ears=False)
        pointy_ears(sc, f, SKIN, 1.4)
        f.brows(HORN, 1.2)
        for s in (-1, 1):
            sc.chain([f.hp(s * 0.7, -0.6, 1.2), f.hp(s * 1.2, -0.4, 2.0), f.hp(s * 1.3, 0.2, 2.7)], [0.32, 0.2, 0.04],
                     HORN, k=0.1, mat="satin")
    scale_joints(f, 0.58)
    return f


# ================================================================ creatures
def dire_wolf(sc):
    FUR, BELLY = "#5b5650", "#a49c90"
    std_material(sc)
    sc.texture((0.04, 8.0, 1), FUR, BELLY)
    base(sc, ground="#59584a", radius=11.5, rocks=[(-9, 6, 2.0, 1.6, 0.8), (9, -6, 1.6, 1.2, 0.6)],
         tufts=[(8, 6, 6, 1.4), (-8, -6, 5, 1.2)], grass="#57663a")  # snug base: the wolf fills it
    J = quadruped(sc, 7.6, 7.0, 2.35, FUR, belly=BELLY, head="wolf", head_size=1.7, leg_r=0.62, stride=1.3,
                  tail_len=5.6, tail_r=0.85, neck_up=0.2,
                  head_kw=dict(dark="#111111", eye="#e8b020", snarl=True, glow_eyes=False))
    sc.ellipsoid(J["neck"] + (0, 0.5, -0.3), (2.0, 2.0, 2.0), FUR, k=0.8)  # neck ruff
    return _beast_fig(J)


def bear(sc):
    FUR = "#4a3426"
    std_material(sc)
    sc.texture((0.02, 14.0, 0), FUR)  # fine and lumpy: regular strands at low frequency read as a ripple
    base(sc, ground="#5c5a48", radius=15, rocks=[(-10, 5, 2.4, 1.8, 1.0), (9.5, 6, 1.6, 1.3, 0.6)],
         tufts=[(-8, -7, 6, 1.4)], grass="#57663a")
    J = quadruped(sc, 7.2, 7.4, 3.4, FUR, head="bear", head_size=2.0, leg_r=1.0, stride=0.8, tail_len=1.6,
                  tail_r=0.6, neck_up=0.05, head_kw=dict(dark="#120e0c", eye="#2e1a10", glow_eyes=False))  # small dark natural eyes
    sc.ellipsoid(J["shoulder"] + (0, 0.6, 2.2), (2.4, 2.4, 1.6), FUR, k=1.0)  # shoulder hump
    return _beast_fig(J)


def giant_spider(sc):
    BODY, ACCENT = "#2b2622", "#8a2a1c"
    std_material(sc); sc.material("satin", BODY)
    sc.texture((0.05, 7.0, 1), BODY)
    base(sc, ground="#45403a", radius=15, rock="#5a554e", rocks=[(-10, 7, 2.0, 1.6, 0.9), (10, 8, 1.6, 1.2, 0.6)])
    WEB = "#d8d4cc"
    with sc.part("base"):  # web spread over the ground: radial spokes cross-stitched by polygonal rings
        n_sp = 8
        ang = np.linspace(0, 2 * np.pi, n_sp, endpoint=False) + 0.2
        rad = (12.6 + 0.8 * np.sin(np.arange(n_sp) * 2.3))
        def web_pt(i, r):
            a = ang[i % n_sp]
            return np.array([r * np.cos(a), r * np.sin(a), 2.65 + 0.62 * np.sqrt(max(0.0, 1 - (r / 14.7) ** 2))])
        for i in range(n_sp):
            sc.capsule(web_pt(i, 0.0), web_pt(i, rad[i]), 0.09, None, WEB, k=0.02)
        for j, r in enumerate((2.0, 3.6, 5.3, 7.1, 9.0, 11.0)):
            for i in range(n_sp):
                a, b = web_pt(i, r * (1 + 0.04 * np.sin(i + j))), web_pt(i + 1, r * (1 + 0.04 * np.sin(i + 1 + j)))
                m = (a + b) / 2 * 0.93  # a slight sag toward the hub, as real webs have
                m[2] = web_pt(0, np.hypot(m[0], m[1]))[2]
                sc.chain([a, m, b], [0.07, 0.07, 0.07], WEB, k=0.02)
    J = spider(sc, 4.6, BODY, ACCENT, raise_front=0.9)
    return _beast_fig(J)


def slime(sc):
    GOO, GOO_DK, BUBBLE = "#62b84a", "#3c7d2e", "#b8f0a0"
    std_material(sc); sc.material("gloss", GOO, GOO_DK, BUBBLE)
    base(sc, ground="#4a4a40", rocks=[(-7, 5, 1.4, 1.1, 0.5)])
    sc.ellipsoid((0, 0, 6.6), (5.0, 4.6, 4.0), GOO, k=1.0, noise=(0.25, 0.9, 0), sharp=0.4)
    for (x, y, z, r) in ((-3.5, -2.5, 4.2, 1.9), (3.2, -3.0, 4.0, 1.6), (2.5, 3.0, 4.5, 2.0), (-2.6, 3.2, 4.2, 1.7)):
        sc.sphere((x, y, z), r, GOO_DK, k=1.5, sharp=0.3)
    sc.chain([(0.5, -3.5, 7.5), (0.8, -6.2, 6.2), (0.6, -7.6, 3.8)], [1.6, 1.0, 1.1], GOO, k=0.8)  # pseudopod
    for (x, y, z, r) in ((1.5, -2.6, 9.5, 0.45), (-2.2, -2.2, 8.4, 0.35), (2.8, -1.0, 7.9, 0.3), (-0.6, -3.6, 6.4, 0.38),
                         (0.3, -1.0, 10.6, 0.3)):
        sc.sphere((x, y, z), r, BUBBLE, k=0.15, sharp=1.0)
    with sc.dense(1.4):
        beast_head(sc, "skull", Frame((-1.4, -3.6, 5.4), (-0.3, -1, 0.3), (0, 0, 1), 0.75), BONE, dark="#101010")
    sword(sc, np.array([1.8, 1.0, 10.6]), unit((0.3, 0.2, -1)), 5.0, blade=STEEL, hilt=IRON)  # swallowed sword
    return _beast_fig({"head": np.array([0, -1, 8.0])})


def fire_elemental(sc):
    CORE, MID, OUTER, TIP, EYE = "#fff1a0", "#ffae3a", "#e8561c", "#9e1f10", "#ffffff"
    std_material(sc)
    sc.material("glow", CORE, MID, OUTER, TIP, EYE)
    base(sc, ground="#2f2a28", rock="#4a3a34", rocks=[(-7, 4.5, 1.5, 1.2, 0.6), (6.8, -4, 1.1, 0.9, 0.4)])
    with sc.part("base"):
        sc.ellipsoid((0, 0, 3.0), (5.2, 5.2, 0.35), "#1c1514", k=0.2)  # scorch
    sc.cone(0, 0, 3.05, 12.5, 2.8, 1.2, OUTER, folds=9, famp=0.6, expo=1.2, sharp=0.2, noise=(0.15, 1.5, 0))
    sc.ellipsoid((0, 0, 15.2), (2.4, 1.9, 3.4), MID, k=1.0, sharp=0.2, noise=(0.25, 1.2, 0))
    sc.ellipsoid((0, -0.2, 18.8), (3.3, 2.1, 1.9), MID, k=1.0, sharp=0.2, noise=(0.2, 1.2, 0))
    sc.ellipsoid((0, -0.6, 17.0), (1.3, 1.0, 2.2), CORE, k=0.8, sharp=0.2)
    # head: a heavy brow over white-hot eyes, and a mane of flame tongues swept up and back (no party-hat spike)
    sc.ellipsoid((0, -0.45, 22.2), (1.35, 1.45, 1.5), MID, k=0.8, sharp=0.2)
    sc.ellipsoid((0, -1.2, 21.3), (0.95, 0.75, 0.6), MID, k=0.6, sharp=0.2)  # jaw
    mane = ((-1.0, 2.0, -0.5), (-0.55, 3.1, 0.3), (-0.1, 3.9, -0.2), (0.35, 3.3, 0.4), (0.8, 2.6, -0.3),
            (1.05, 1.7, 0.2), (-0.3, 2.5, 0.6), (0.5, 2.2, -0.6))
    for i, (x, h, w) in enumerate(mane):
        b = np.array([x * 1.05, -0.5 + 0.35 * abs(x), 23.1 - 0.4 * abs(x)])
        sway = np.array([x * 0.35 + w * 0.5, 0, 0])
        sc.chain([b, b + sway * 0.5 + (0, 0.8, h * 0.45), b + sway + (0, 1.6 + 0.25 * h, h)],
                 [0.62 - 0.05 * abs(x), 0.4, 0.04], (OUTER, MID)[i % 2], k=0.45, sharp=0.2, noise=(0.08, 2.0, 0))
        tip = b + sway + (0, 1.6 + 0.25 * h, h)
        sc.capsule(tip - (sway * 0.2 + (0, 0.5, 0.9)), tip, 0.18, 0.03, TIP, k=0.15, sharp=0.2)
    for s in (-1, 1):
        sh = np.array([s * 3.2, 0.0, 19.0])
        el = np.array([s * 5.3, -1.0, 16.8])
        hd = np.array([s * 5.6, -3.0, 19.0 + (1.6 if s > 0 else 0)])
        sc.chain([sh, el, hd], [1.2, 0.85, 0.7], OUTER, k=0.6, sharp=0.2, noise=(0.15, 1.6, 0))
        sc.sphere(hd, 0.9, MID, k=0.5, sharp=0.2)
        for i in range(3):
            a = hd + np.array([s * 0.3 * (i - 1), -0.2, 0.4])
            sc.capsule(a, a + np.array([s * 0.4 * (i - 1), 0.2 * i, 1.6 + 0.4 * i]), 0.35, 0.03, TIP, k=0.3, sharp=0.2)
        sc.capsule((s * 1.05, -1.5, 23.05), (s * 0.12, -1.95, 22.6), 0.3, 0.22, OUTER, k=0.3, sharp=0.2)  # brow
        socket_eye(sc, (s * 0.5, -1.82, 22.25), 0.24, EYE)
    rng = np.random.default_rng(7)
    for i in range(16):  # flame tongues licking upward
        a = rng.uniform(0, 2 * np.pi)
        z = rng.uniform(6, 20)
        r = 2.2 + 0.6 * np.sin(z / 3)
        p = np.array([r * np.cos(a), r * np.sin(a) * 0.8, z])
        q = p + np.array([0.6 * np.cos(a + 1), 0.6 * np.sin(a + 1), rng.uniform(1.8, 3.2)])
        sc.capsule(p, q, rng.uniform(0.35, 0.6), 0.03, TIP if i % 2 else OUTER, k=0.4, sharp=0.2)
    return _beast_fig({"head": np.array([0, -0.4, 22.3])})


def _bez(P, n):
    """n points on the Bezier curve through control points P."""
    P = np.asarray(P, float)
    out = []
    for t in np.linspace(0, 1, n):
        Q = P.copy()
        while len(Q) > 1:
            Q = Q[:-1] * (1 - t) + Q[1:] * t
        out.append(Q[0])
    return np.array(out)


def golem(sc):
    ROCK, ROCK_DK, MOSS, RUNE = "#857f74", "#6a645b", "#5d7036", "#5fe0ff"
    std_material(sc); sc.material("glow", RUNE)
    sc.texture((0.18, 1.6, 0), ROCK, ROCK_DK)
    base(sc, ground="#5a564c", radius=14, rocks=[(-9, 6, 2.0, 1.6, 0.9), (9, 6.5, 1.6, 1.3, 0.6),
                                                 (5.5, -7.5, 1.3, 1.0, 0.6)])

    def slab(a, b, r, colour, k=0.5, bulge=0.3):
        """Rock limb segment: a boulder stretched from a to b."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        sc.ellipsoid((a + b) / 2, (r, r * 0.88, np.linalg.norm(b - a) / 2 + r * bulge), colour,
                     axes=perp_frame(unit(b - a)), k=k)

    # idle and slouching: weight settled on the left leg (that hip a touch higher), the right knee eased
    # forward; the back hunched, shoulders dropped and rolled forward, arms hanging heavy to the knees
    for hip, kn, an, toe in (((2.1, 0.3, 12.5), (2.3, -0.4, 8.4), (2.4, 0.0, 4.7), (2.5, -0.7, 3.9)),
                             ((-1.9, 0.3, 11.9), (-2.6, -1.1, 8.0), (-3.0, -0.5, 4.7), (-3.2, -1.2, 3.85))):
        slab(hip, kn, 1.7, ROCK_DK)
        sc.sphere(kn, 1.25, ROCK, k=0.4)
        slab(kn, an, 1.35, ROCK)
        sc.ellipsoid(toe, (1.5, 2.0, 0.95), ROCK_DK, k=0.35)
    sc.ellipsoid((0.3, 0.3, 12.9), (2.9, 2.0, 2.0), ROCK_DK, k=0.8,
                 axes=((0.985, 0, 0.17), (0, 1, 0)))                   # pelvis, cocked up over the left leg
    sc.ellipsoid((0.1, -0.4, 16.3), (2.8, 2.1, 2.4), ROCK, k=0.8)          # midriff
    sc.ellipsoid((0, -1.3, 19.6), (4.3, 2.7, 2.6), ROCK, k=0.9,
                 axes=((1, 0, 0), (0, 0.9, 0.44)))                     # chest, sagging forward
    sc.ellipsoid((0, 0.9, 21.7), (3.4, 2.1, 1.9), ROCK, k=0.9)           # hunched upper back
    shR, shL = np.array([-4.3, -1.9, 20.6]), np.array([4.3, -2.0, 20.1])
    for sh in (shR, shL):
        sc.sphere(sh, 1.9, ROCK, k=0.5)
        sc.ellipsoid(sh + (0, 0, 1.2), (1.4, 1.2, 0.5), MOSS, k=0.4, noise=(0.1, 4, 0))
    elR, fistR = np.array([-5.8, -1.0, 15.6]), np.array([-5.5, -2.8, 10.4])   # hanging loose and heavy,
    elL, fistL = np.array([5.9, -1.2, 15.1]), np.array([5.5, -2.5, 9.9])      # knuckles down by the knees
    for sh, el, fist in ((shR, elR, fistR), (shL, elL, fistL)):
        slab(sh, el, 1.25, ROCK_DK)
        slab(el, fist, 1.5, ROCK)
        sc.sphere(fist, 1.65, ROCK_DK, k=0.5)
        a = unit(fist - el)
        u, _ = perp_frame(a)
        sc.capsule(fist + a * 1.1 + u * 0.8, fist + a * 1.1 - u * 0.8, 0.55, None, ROCK_DK, k=0.4)  # knuckles
    for c, r in (((-1.6, 2.6, 22.0), (1.5, 0.8, 1.2)), ((1.5, 2.7, 21.3), (1.3, 0.8, 1.1)),
                 ((0.0, 1.8, 17.5), (1.4, 0.7, 1.0))):  # heavy slabs of stone across the back
        sc.ellipsoid(c, r, ROCK, k=0.8)
    head = np.array([0, -3.6, 21.4])  # hanging forward and low, below the hunch of the back
    cp, sp = np.cos(0.28), np.sin(0.28)  # chin dipped

    def hd(x, y, z):
        return head + (x, y * cp - z * sp, z * cp + y * sp)
    sc.ellipsoid(head, (1.4, 1.35, 1.25), ROCK_DK, k=0.6)
    sc.capsule(hd(-1.05, -1.0, 0.55), hd(1.05, -1.0, 0.55), 0.4, None, ROCK_DK, k=0.3)  # brow
    for s in (-1, 1):
        socket_eye(sc, hd(s * 0.52, -1.25, 0.1), 0.3, RUNE)
    sc.box((0.4, -3.6, 18.7), (1.6, 0.4, 0.06), 0.02, None, axes=((0.8, 0, 0.6), (0, 1, 0)), op="s", k=0.04)  # crack
    for (x, z) in ((-1.6, 18.3), (-0.8, 18.7), (0.8, 18.7), (1.6, 18.3)):  # rune row across the chest
        q = sc.surface((x, -8, z))
        if q is not None:
            sc.point(q, RUNE, mat="glow")
    return _beast_fig({"head": head})


def treant(sc):
    BARK, BARK_DK, MOSS = "#5e4632", "#3d2d1f", "#66763a"
    LEAF, LEAF_LT, LEAF_DK, EYE = "#3e5426", "#56662e", "#2a381c", "#c8ff6a"  # sickly, dark foliage
    SPLINTER = "#a88a5e"
    std_material(sc); sc.material("glow", EYE)
    sc.texture((0.09, 3.5, 1), BARK, BARK_DK)
    sc.texture((0.14, 2.8, 0), LEAF, LEAF_LT, LEAF_DK)
    base(sc, ground="#4d5236", radius=14, tufts=[(-9, -6, 6, 1.4), (9, 5, 6, 1.5)], grass="#5a7a33",
         rocks=[(9, -6, 1.6, 1.2, 0.6)])
    rng = np.random.default_rng(11)
    LEAVES = (LEAF, LEAF_LT, LEAF_DK)

    def bough(P, r0, r1, colour=BARK, n=7, k=0.3):
        pts = _bez(P, n)
        sc.chain(list(pts), list(np.linspace(r0, r1, n)), colour, k=k)
        return pts

    def twigs(p, d, n, length, r, spread=0.7):
        """Spindly twig fingers fanning out from p around direction d, curling a little."""
        d = unit(d)
        u, v = perp_frame(d)
        for i in range(n):
            a = 2 * np.pi * i / n + 0.4
            side = (u * np.cos(a) + v * np.sin(a)) * spread
            L = length * (0.8 + 0.4 * ((i * 0.37) % 1))
            bough([p, p + (d + side) * L * 0.5, p + (d + side * 1.4) * L + (0, 0, -0.25 * L)], r, 0.04, BARK_DK,
                  n=4, k=0.1)

    def clump(c, r):
        """A bushy clump of foliage: one mass with smaller tufts breaking up its outline."""
        c = np.asarray(c, float)
        sc.sphere(c, r, LEAVES[rng.integers(3)], k=0.5)
        for _ in range(3):
            d = unit(rng.normal(size=3) + (0, 0, 0.6))
            sc.sphere(c + d * r * 0.8, r * rng.uniform(0.45, 0.6), LEAVES[rng.integers(3)], k=0.35)

    # root legs mid-stride: long and spindly, splaying into roots on the ground
    for hip, kn, an, fwd in (((1.3, 0.0, 13.0), (2.1, -1.9, 8.7), (2.3, -2.5, 4.4), (0.25, -1, 0)),
                             ((-1.3, 0.4, 13.0), (-1.7, 0.9, 8.5), (-2.2, 2.4, 4.4), (-0.2, -1, 0))):
        hip, kn, an = (np.asarray(v_, float) for v_ in (hip, kn, an))
        bough([hip, kn + (0.3, 0, 0.4), kn, an + (0, -0.2, 0.8), an], 1.05, 0.55, n=8, k=0.35)
        for a in (-1.2, -0.4, 0.4, 1.2, 2.8):  # roots for toes
            c_, s_ = np.cos(a), np.sin(a)
            d = np.array([fwd[0] * c_ - fwd[1] * s_, fwd[0] * s_ + fwd[1] * c_, 0])
            L = 2.4 if abs(a) < 2 else 1.6
            sc.chain([an, an + d * L * 0.5 + (0, 0, -0.7), an + d * L + (0, 0, -1.15)], [0.5, 0.3, 0.1], BARK_DK,
                     k=0.25)
    # trunk body leaning into the stride, barrel-chested, with twisting ridges of bark
    trunk = bough([(0, 0.2, 12.4), (0, 0.1, 17.0), (0, -0.9, 21.0), (0, -1.2, 24.8)], 1.9, 1.35, n=8, k=0.6)
    tr = np.linspace(1.9, 1.35, 8)
    sc.ellipsoid((0, -0.7, 20.6), (2.0, 1.6, 2.6), BARK, k=0.8)
    for j in range(7):
        a0 = 2 * np.pi * j / 7
        ridge = [trunk[i] + (tr[i] + 0.05) * np.array([np.cos(a0 + 0.35 * i), np.sin(a0 + 0.35 * i), 0])
                 for i in range(1, 7)]
        sc.chain(ridge, [0.22] * len(ridge), BARK_DK, k=0.3)
    # arms: long, thin, gnarled boughs ending in twig fingers; one reaching forward, one raised
    armR = bough([(-1.3, -1.0, 23.6), (-4.2, -1.2, 23.2), (-5.6, -3.4, 20.6), (-6.4, -5.2, 17.4)], 0.85, 0.32)
    armL = bough([(1.3, -1.0, 23.8), (4.2, -0.6, 25.2), (6.2, -1.6, 27.4), (7.0, -3.0, 30.0)], 0.85, 0.32)
    twigs(armR[-1], armR[-1] - armR[-2], 5, 3.2, 0.28, spread=0.85)  # long clawing twig fingers
    twigs(armL[-1], armL[-1] - armL[-2], 5, 3.0, 0.28, spread=0.85)
    # extra limbs: a lower pair groping forward from the ribs and a crooked one reaching over the shoulder from
    # behind, so it reads as many-armed and wrong
    armR2 = bough([(-1.5, -0.8, 19.8), (-3.6, -2.0, 19.6), (-4.6, -4.2, 16.8), (-3.9, -6.0, 13.6)], 0.7, 0.24)
    armL2 = bough([(1.5, -0.8, 19.4), (3.9, -1.4, 18.8), (5.4, -3.6, 17.2), (5.6, -6.0, 15.8)], 0.7, 0.24)
    armB = bough([(0.9, 1.3, 23.0), (2.8, 3.4, 24.8), (3.6, 4.4, 27.6), (2.2, 2.6, 31.6), (0.4, -0.8, 33.0)],
                 0.62, 0.2)
    armB2 = bough([(-1.0, 1.2, 21.6), (-3.4, 3.0, 22.0), (-5.6, 3.2, 20.2), (-7.0, 2.2, 17.6)], 0.6, 0.2)
    twigs(armR2[-1], armR2[-1] - armR2[-2], 5, 2.6, 0.22, spread=0.9)
    twigs(armL2[-1], armL2[-1] - armL2[-2], 5, 2.6, 0.22, spread=0.9)
    twigs(armB[-1], armB[-1] - armB[-2], 4, 2.2, 0.18, spread=0.9)
    twigs(armB2[-1], armB2[-1] - armB2[-2], 4, 2.2, 0.18, spread=0.9)
    for arm, sx in ((armR, -1), (armL, 1)):  # side shoots with leaves
        p = arm[3]
        tip = p + (sx * 1.2, 0.9, 1.6)
        bough([p, (p + tip) / 2 + (0, 0, 0.3), tip], 0.3, 0.12, n=4, k=0.15)
        clump(tip, 0.95)
        clump(arm[5] + (0, 0.4, 0.5), 0.75)
    # crown: branches spread from the top of the trunk into a big, bushy mass of foliage
    top = trunk[-1]
    for c in ((-3.2, 0.6, 28.4), (3.2, 0.8, 28.6), (0.2, 1.8, 30.4), (-1.4, -0.9, 29.8), (1.8, 1.1, 31.0)):
        bough([top, top + (0, 0.3, 2.0), c], 0.9, 0.35, n=5, k=0.35)
    C, RAD = np.array([0, 0.6, 29.3]), np.array([5.0, 4.2, 3.4])
    sc.ellipsoid(C, RAD * 0.78, LEAF_DK, k=0.8)
    n = 34
    g = np.pi * (3 - np.sqrt(5)) * np.arange(n)
    zz = 1 - 1.6 * (np.arange(n) + 0.5) / n  # cover the top and sides, a little below the equator
    for i in range(n):
        rr = np.sqrt(max(0.0, 1 - zz[i] ** 2))
        d = np.array([rr * np.cos(g[i]), rr * np.sin(g[i]), zz[i]])
        p = C + d * RAD
        if p[1] < -1.0 and p[2] < 27.5:
            continue  # keep the face clear
        if i % 4 == 3:
            continue  # gaps in the canopy
        clump(p, rng.uniform(1.1, 1.7))
    for j in range(9):  # dead, leafless snags clawing out of the canopy
        a = 2 * np.pi * j / 9 + 0.3
        d = unit((np.cos(a), np.sin(a) * 0.85, 0.35 + 0.3 * (j % 3)))
        p0 = C + d * RAD * 0.55
        p1 = C + d * RAD * 1.45 + (0, 0, 0.6 * (j % 2))
        sn = bough([p0, (p0 + p1) / 2 + (0, 0, 0.5), p1], 0.32, 0.1, BARK_DK, n=4, k=0.2)
        twigs(sn[-1], sn[-1] - sn[-2], 3, 1.2, 0.09, spread=1.0)
    for x in (-2.3, -1.2, 0.0, 1.1, 2.4):  # hanging moss, rooted inside the crown
        p = np.array([x, -0.8, 28.2 - 0.1 * abs(x)])
        L = rng.uniform(2.2, 3.2)
        sc.chain([p, p + (0.1, -0.9, -L * 0.5), p + (0.2 * x / 3, -1.0, -L)], [0.3, 0.2, 0.06], MOSS, k=0.2,
                 noise=(0.05, 6, 0))
    # face in the bark, under the crown
    with sc.dense(1.6):
        qs = [sc.surface((x, -8, 22.0), (0, 1, 0)) for x in (-0.75, 0.75)]
        qb = [sc.surface((x, -8, 22.65), (0, 1, 0)) for x in (-1.3, 0.0, 1.3)]
        if all(q is not None for q in qb):
            sc.chain([qb[0] + (0, 0.1, 0.25), qb[1] + (0, -0.05, -0.45), qb[2] + (0, 0.1, 0.25)], [0.34, 0.42, 0.34],
                     BARK_DK, k=0.3)  # heavy brow, knotted into a glare
        qn = sc.surface((0, -8, 21.2), (0, 1, 0))
        if qn is not None:
            sc.ellipsoid(qn + (0, -0.1, 0), (0.3, 0.45, 0.55), BARK, k=0.2)  # nose knot
        for q in qs:
            if q is not None:
                socket_eye(sc, q + (0, 0.1, 0), 0.46, EYE)
        qm = sc.surface((0, -8, 19.9), (0, 1, 0))
        if qm is not None:
            sc.ellipsoid(qm + (0, 0, -0.2), (0.95, 0.6, 0.65), None, op="s", k=0.15)  # gaping, split mouth
            for i, x in enumerate(np.linspace(-0.7, 0.7, 6)):  # splintered teeth
                top = i % 2 == 0
                p = qm + (x, 0.15, 0.6 if top else -1.0)  # rooted in the wood above / below the hole
                sc.capsule(p, p + (0.05 * x, -0.05, -0.6 if top else 0.55), 0.14, 0.02, SPLINTER, k=0.05)
            for x in (-0.5, 0.0, 0.45):  # mossy beard hanging from the chin
                p = qm + (x, 0.1, -0.5)
                sc.chain([p, p + (0.1 * x, -0.3, -1.2), p + (0.2 * x, -0.2, -2.3)], [0.24, 0.16, 0.05], MOSS, k=0.15,
                         noise=(0.04, 6, 0))
    return _beast_fig({"head": np.array([0, -2.0, 22.0])})


def mushroom_folk(sc):
    STALK, CAP, SPOT, GILL = "#e8dcc2", "#b23a28", "#f4efe2", "#c9b08a"
    std_material(sc); sc.material("satin", CAP)
    base(sc, ground="#4e5036", tufts=[(-5.5, 4, 6, 1.2), (6, -3.5, 5, 1.1)], grass="#5a7a33")
    sc.capsule((5.2, 3.6, 3.0), (5.3, 3.6, 4.8), 0.45, 0.4, STALK, k=0.15)  # small companion shroom
    sc.ellipsoid((5.3, 3.6, 5.0), (1.3, 1.3, 0.7), CAP, k=0.1, clip=((0, 0, -1), (0, 0, 4.8)))
    for s in (-1, 1):
        sc.capsule((s * 1.1, -0.2, 7.0), (s * 1.3, -0.6, 4.0), 0.55, 0.45, STALK, k=0.3)
        sc.ellipsoid((s * 1.35, -1.0, 3.6), (0.6, 0.9, 0.45), STALK, k=0.2)
    sc.ellipsoid((0, 0, 9.0), (2.1, 1.9, 3.4), STALK, k=0.6, noise=(0.04, 3, 0))
    sc.capsule((0, 0, 11.0), (0, 0, 13.0), 1.5, 1.3, STALK, k=0.5)
    sc.ellipsoid((0, 0, 14.0), (4.6, 4.6, 2.8), CAP, k=0.2, clip=((0, 0, -1), (0, 0, 13.0)), clipk=0.15)
    sc.ellipsoid((0, 0, 13.0), (4.4, 4.4, 0.4), GILL, k=0.2)
    with sc.detail(0.1):
        for (x, y) in ((0, 0), (2.2, 1.0), (-2.0, 1.4), (1.0, -2.4), (-1.4, -2.0), (2.6, -1.6), (-2.8, -0.8), (0.4, 2.8)):
            q = sc.surface((x, y, 22), (0, 0, -1))
            sc.sphere(q, 0.42 + 0.12 * ((x * 3 + y) % 2), SPOT, k=0.1, sharp=1.0)
    for s in (-1, 1):  # arms, one holding a little lantern of glowing spores
        sh = np.array([s * 1.9, -0.2, 10.4])
        hd = np.array([s * 3.0, -1.6, 8.6 + (1.8 if s > 0 else 0)])
        sc.chain([sh, (sh + hd) / 2 + (s * 0.3, 0, -0.3), hd], [0.42, 0.35, 0.3], STALK, k=0.2)
        sc.sphere(hd, 0.45, STALK, k=0.2)
    sc.capsule((3.0, -1.6, 10.6), (3.0, -1.6, 9.2), 0.06, None, WOOD_DK, k=0.02)
    sc.sphere((3.0, -1.6, 8.7), 0.5, "#b8ff8a", k=0.05, mat="glow")
    with sc.dense(1.6):
        for s in (-1, 1):
            socket_eye(sc, (s * 0.65, -1.95, 10.0), 0.2, "#141210", mat="gloss")
        sc.ellipsoid((0, -1.85, 9.2), (0.3, 0.12, 0.08), None, op="s", k=0.05)
    return _beast_fig({"head": np.array([0, -1, 10.0])})


class _BeastFig:
    def __init__(self, J):
        self.J = dict(J)


def _beast_fig(J):
    return _BeastFig(J)


MORE = {
    "paladin": paladin, "cleric": cleric, "necromancer": necromancer, "pirate": pirate, "monk": monk,
    "duelist": duelist, "android": android, "pilot": pilot, "dwarf": dwarf, "halfling": halfling,
    "orc": orc, "goblin": goblin, "ogre": ogre, "minotaur": minotaur, "wolfman": werewolf,
    "lizardfolk": lizardfolk, "skeleton": skeleton, "zombie": zombie, "vampire": vampire, "ghost": ghost,
    "imp": imp, "dire_wolf": dire_wolf, "bear": bear, "giant_spider": giant_spider,
    "slime": slime, "fire_elemental": fire_elemental, "golem": golem, "treant": treant, "mushroom_folk": mushroom_folk,
}
