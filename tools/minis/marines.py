"""The Marines: 1960s-style jungle troops in four-colour camouflage fatigues with dark armour pads, steel-pot
helmets in camo covers, and a harder-science-fiction kit layer (HUD monocles, smart sights, caseless rifles).
Every pose is meant to be in motion: twisting torsos (Figure twist), deep strides, crouches, throws.
Shared pieces: marine (body + fatigues + camo), camo, armour, webbing, helmet, face_paint; weapons mr_rifle,
mr_lmg, mr_shotgun, mr_smg, mr_pistol, riot_shield; stances STRIDE, BRACED, LUNGE, CROUCH, THROW.
"""
import numpy as np

from body import Figure, base, sgn, R, L, base_part
from scene import unit, shade, perp_frame, rot_point
from squad import place_hand, hold, cross_patch, KNEEL, KNEEL_DROP
from specialists import frame, star_burst, wisp, WISPS

M = dict(OLIVE="#56633a", BROWN="#6a5236", BLACK="#22231f", TAN="#7f8c52", ARMOR="#2b2e2a", ARMOR_LT="#3c403a",
         WEB="#6f6a48", BOOT="#1c1c1a", GUN="#262826", GUN_LT="#4a4d48", POLY="#3a3c34", LENS="#ff3a2a",
         GLOW="#ffb040", BRASS="#c49a3a", CLEAR="#cfe4ea")
SKINS = ("#8a5a3c", "#e0b48e", "#5a3a26", "#c99a72", "#f0c8a8", "#a8764e")
HAIRS = ("#1a1512", "#3a2a1a", "#1a1512", "#6a4a2a", "#a8783a", "#1a1512")

# stances: (knee, ankle, foot) for R then L
STRIDE = (((-2.2, 2.0, 9.8), (-2.5, 4.8, 4.4), (-0.3, -1, 0.25)), ((2.0, -3.8, 10.2), (2.3, -4.6, 4.1), (0.25, -1, 0)))
BRACED = (((-2.8, 1.4, 9.8), (-3.4, 3.4, 4.2), (-0.6, -1, 0)), ((2.6, -3.0, 9.8), (3.0, -3.6, 4.1), (0.3, -1, 0)))
LUNGE = (((-2.4, 3.0, 8.4), (-2.7, 6.0, 4.3), (-0.3, -1, 0.3)), ((2.2, -4.2, 8.8), (2.4, -4.8, 4.1), (0.2, -1, 0)))
CROUCH = (((-2.5, -2.2, 9.2), (-2.7, 1.0, 4.1), (-0.3, -1, 0)), ((2.5, -3.0, 9.6), (2.7, -0.6, 4.1), (0.3, -1, 0)))
THROW = (((-2.6, 2.6, 9.6), (-3.0, 5.4, 4.3), (-0.5, -1, 0.3)), ((2.4, -3.2, 9.8), (2.8, -4.4, 4.1), (0.3, -1, 0)))


WS = 1.4  # heroic weapon scale: guns and blades drawn ~1.4x real length and girth, scaled about the grip


def materials(sc):
    sc.material("metal", M["GUN"], M["GUN_LT"], M["BRASS"])
    sc.material("satin", M["ARMOR"], M["ARMOR_LT"], M["POLY"])
    sc.material("matte", M["OLIVE"], M["BROWN"], M["BLACK"], M["TAN"], M["WEB"])
    sc.material("gloss", M["BOOT"])
    sc.material("glow", M["LENS"], M["GLOW"])
    sc.material("clear", M["CLEAR"])


@base_part
def marine_base(sc, seed, radius=10.5, casings=True):
    rng = np.random.default_rng(300 + seed)
    rocks = [(rng.uniform(-8, 8), rng.choice([-1, 1]) * rng.uniform(4, 8), rng.uniform(1.0, 1.5), rng.uniform(0.8, 1.1),
              0.4)]
    base(sc, ground="#5a543a", rock="#6a6656", grass="#4f6a2e", rocks=rocks, radius=radius,
         tufts=[(rng.uniform(-7, 7), rng.uniform(4, 7), 5, 1.2), (rng.uniform(-7, 7), -rng.uniform(5, 7), 4, 1.0)])
    a = rng.uniform(0, 2 * np.pi)  # spent casings
    for i in range(4 if casings else 0):
        p = np.array([5.5 * np.cos(a) + rng.uniform(-1, 1), 5.5 * np.sin(a) + rng.uniform(-1, 1), 3.15])
        b = rng.uniform(0, np.pi)
        sc.capsule(p, p + (0.6 * np.cos(b), 0.6 * np.sin(b), 0), 0.13, None, M["BRASS"], k=0.02)


def aim_dir(twist, pitch=0.02):
    """Forward for a torso twisted by `twist` (same rotation Figure.t applies)."""
    return unit((np.sin(twist), -np.cos(twist), pitch))


def rot(f, v):
    """Rotate a torso-frame offset by the figure's twist (so offsets stay 'in front of the chest')."""
    c, s = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]])


# ---------------------------------------------------------------- the body
def marine(sc, seed, legs, drop=0.4, skin=None, build="muscular", female=False, lifted=None, casings=True, **kw):
    """Fatigues-clad body on its stance. lifted: side whose foot is off the ground (running), drawn as a boot."""
    materials(sc)
    marine_base(sc, seed, casings=casings)
    skin = skin or SKINS[seed % len(SKINS)]
    f = Figure(sc, skin, build=build, female=female, drop=drop, **kw)
    f._seed = seed
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft, grounded=(side != lifted))
    if legs is KNEEL:
        sc.ellipsoid(np.array(legs[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), M["OLIVE"], k=0.4)
    f.trousers(M["OLIVE"], thick=0.26)
    for sd in (R, L):  # jungle boots: black leather foot, canvas upper
        if sd == lifted:
            an, kn = f.J["ankle" + sd], f.J["knee" + sd]
            fd = unit(np.cross(unit(kn - an), (1, 0, 0)) * -1)
            sc.ellipsoid(an + fd * 0.9 + unit(an - kn) * 0.3, (0.7, 1.5, 0.6), M["BOOT"],
                         axes=(np.array([1.0, 0, 0]), fd), k=0.3, sharp=0.9)
    f.boots(M["BOOT"], height=0.5, cuff=M["OLIVE"])
    f.torso(chest=False)
    f.shirt(M["OLIVE"], thick=0.22)
    return f


def camo(sc, f, seed, n=70):
    """Four-colour jungle camo: irregular blotches painted over the fatigues (paint only, no relief)."""
    rng = np.random.default_rng(seed + 50)
    J = f.J
    segs = [(J["hipR"], J["kneeR"]), (J["hipL"], J["kneeL"]), (J["kneeR"], J["ankleR"]), (J["kneeL"], J["ankleL"]),
            (J["pelvis"], J["neck"]), (J["shoulderR"], J["shoulderL"]),
            (J["shoulderR"], J["elbowR"]), (J["shoulderL"], J["elbowL"]), (J["elbowR"], J["wristR"]),
            (J["elbowL"], J["wristL"])]
    cols = (M["BROWN"], M["BLACK"], M["TAN"], M["BROWN"])
    for i in range(n):
        a, b = segs[rng.integers(len(segs))]
        t = rng.uniform(0.05, 0.85)
        p = a + (b - a) * t
        ax = unit(b - a)
        u, v = perp_frame(ax)
        ang = rng.uniform(0, 2 * np.pi)
        d = u * np.cos(ang) + v * np.sin(ang)
        q = sc.surface(p + d * 3.5, -d, reach=3.5)
        if q is None:
            continue
        tu, tv = ax, np.cross(ax, d)
        col = cols[i % 4]
        rx, ry = rng.uniform(0.35, 0.75), rng.uniform(0.2, 0.4)
        rot_ = rng.uniform(0, np.pi)
        e1 = tu * np.cos(rot_) + tv * np.sin(rot_)
        e2 = -tu * np.sin(rot_) + tv * np.cos(rot_)
        for x in np.arange(-rx, rx + 0.01, 0.12):
            for y in np.arange(-ry, ry + 0.01, 0.12):
                if (x / rx) ** 2 + (y / ry) ** 2 <= 1.0 + 0.3 * np.sin(x * 9 + y * 7):
                    sc.point(q + e1 * x + e2 * y + d * 0.03, col, mat="matte")


PAD = 0.99  # paint sharpness of the armour pads: crisp edges, no bleed into the cloth around them


def _cut_ring(c, r, axes, n, p0, m=36):
    """Closed ring of points where the plane through p0 (normal n) cuts the ellipsoid (c, r, axes)."""
    c, r, n = np.asarray(c, float), np.asarray(r, float), unit(n)
    if axes is None:
        B = np.eye(3)
    else:
        u = unit(axes[0])
        v = unit(np.asarray(axes[1], float) - u * u.dot(axes[1]))
        B = np.stack([u, v, np.cross(u, v)], 1)
    mv = r * (B.T @ n)  # the plane in the unit-sphere frame: mv . s = h
    Lm = np.linalg.norm(mv)
    h = n.dot(np.asarray(p0, float) - c) / Lm
    if abs(h) > 0.97:
        return []
    mh = mv / Lm
    e1, e2 = perp_frame(mh)
    t = np.linspace(0, 2 * np.pi, m, endpoint=False)
    s_ = h * mh + np.sqrt(1 - h * h) * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2)
    pts = c + (s_ * r) @ B.T
    return list(pts) + [pts[0]]


def _fit(sc, c, r, axes, n, p0, margin, lim=1.15, q=90):
    """Grow the ellipsoid (c, r, axes) so that, over the cap on the n side of the plane through p0, the body built
    so far sits inside it with `margin` to spare (q-th percentile over the directions facing the pad's normal, at most
    `lim` x; edges are left alone, where rays run on into limbs and neighbours): the pad then
    stands proud of the fatigues instead of the cloth poking through it."""
    from sdf import eval_list
    c, r = np.asarray(c, float), np.asarray(r, float)
    if axes is None:
        B = np.eye(3)
    else:
        u = unit(axes[0])
        v = unit(np.asarray(axes[1], float) - u * u.dot(axes[1]))
        B = np.stack([u, v, np.cross(u, v)], 1)
    m = 160
    g = np.pi * (3 - np.sqrt(5)) * np.arange(m)
    zz = 1 - 2 * (np.arange(m) + 0.5) / m
    rr = np.sqrt(1 - zz * zz)
    s_ = np.stack([rr * np.cos(g), rr * np.sin(g), zz], 1)
    E = (s_ * r) @ B.T  # c + E = the ellipsoid surface
    E = E[((c + E - p0) @ unit(n) > 0.1) & (unit_rows(E) @ unit(n) > 0.35)]
    if not len(E):
        return r
    ts = np.arange(0.3, lim + 0.02, 0.02)
    pts = (c + E[:, None, :] * ts[None, :, None]).reshape(-1, 3).astype(np.float32)
    inside = (eval_list(sc.table, pts) < 0).reshape(len(E), len(ts))
    need = []
    for i, e in enumerate(E):
        if not inside[i, 0]:
            continue
        out = np.argmax(~inside[i]) if (~inside[i]).any() else len(ts) - 1
        need.append(ts[out] + margin / np.linalg.norm(e))
    if not need:
        return r
    k_ = float(np.clip(np.percentile(need, q), 1.0, lim)) - 1
    return r * (1 + k_ * (0.35 + 0.65 * np.abs(B.T @ unit(n))))  # grow mostly along the pad's normal


def unit_rows(a):
    return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-9)


def _fill(sc, c, r, th, axes=None, **clips):
    """Unpainted solid core filling a pad shell up to just under its outer face: the pad is one hard moulded piece,
    and the cloth (and its camo blotches) under the pad's wall can no longer paint through it."""
    sc.ellipsoid(c, np.asarray(r, float) + th * 0.85, None, axes=axes, k=0.02, clipk=0.02, **clips)


def _rim(sc, ring, rad, colour, th=0.18):
    """Chain a rim along the runs of `ring` that aren't buried in the body (the table as it is before the plate)."""
    if len(ring) < 3:
        return
    from sdf import eval_list
    ring = np.asarray(ring, float)
    vis = eval_list(sc.table, ring.astype(np.float32)) > -(th + 0.15)
    run = []
    for i in range(len(ring)):
        if vis[i] or (i + 1 < len(ring) and vis[i + 1]) or (i > 0 and vis[i - 1]):
            run.append(ring[i])
        elif run:
            if len(run) > 1:
                sc.chain(run, [rad] * len(run), colour, k=0.02, sharp=PAD)
            run = []
    if len(run) > 1:
        sc.chain(run, [rad] * len(run), colour, k=0.02, sharp=PAD)


def _bury_points(sc, r0, e0=0):
    """Drop hand-placed paint points (camo blotches) from index e0 that now lie under an armour pad (a pad shell's
    hollow counts as solid) or within 0.12 of a pad's face (rows from r0 on), so blotches on the cloth can't paint
    the pads or blur their edges."""
    if len(sc.extra) <= e0:
        return
    from sdf import eval_list
    solid = sc.table.copy()
    solid[:, 19] = 0.0
    pts = np.array([e[:3] for e in sc.extra[e0:]], np.float32)
    keep = (eval_list(solid, pts) > -0.02) & (eval_list(np.vstack(sc.rows[r0:]).astype(np.float32), pts) > 0.12)
    sc.extra[e0:] = [e for e, k_ in zip(sc.extra[e0:], keep) if k_]
    sc.extra_group[e0:] = [g for g, k_ in zip(sc.extra_group[e0:], keep) if k_]


def armour(sc, f, knees=True, elbows=False, collar=True, hips=True, vambraces=True):
    """Dark moulded composite pads (satin, a separate component standing proud of the fatigues, with a lighter
    rolled rim): chest and back plates, shoulder pads, knee (and elbow) pads, tassets over the hips, a kidney plate,
    a culet over the seat, thigh pads and forearm plates. A faint panel line and a tiny status light on the chest
    plate are the sci-fi touch."""
    A, AL = M["ARMOR"], M["ARMOR_LT"]
    ch = f.J["chest"]
    r0 = len(sc.rows)

    def plate(c, r, n, cut, colour=A, th=0.18, axes=None, clip2=None, rim=True, lim=1.15):
        n = unit(n)
        kw = dict(clip2=clip2) if clip2 is not None else {}
        r = _fit(sc, c, r, axes, n, np.asarray(c) + n * cut, th * 0.6, lim=lim)
        ring = _cut_ring(c, r, axes, n, np.asarray(c) + n * cut) if rim else []
        if clip2 is not None:
            ring = [q for q in ring if np.dot(q - clip2[1], unit(clip2[0])) < 0]
        sc.ellipsoid(c, r, colour, axes=axes, shell=th, k=0.03, sharp=PAD, clip=(-n, np.asarray(c) + n * cut),
                     clipk=0.02, **kw)
        _fill(sc, c, r, th, axes=axes, clip=(-n, np.asarray(c) + n * cut), **kw)
        _rim(sc, ring, th + 0.05, AL, th)  # rolled lighter rim along the cut edge: a moulded part, not the cloth

    with sc.detail(0.15):
        fw = rot(f, (0, -1, 0))
        up = unit((0, -f.lean, 1.0))  # the torso frame: turned with the twist and tilted with the lean
        tx = unit(rot(f, (1, 0, 0)) - up * np.dot(rot(f, (1, 0, 0)), up))
        tax = (tx, np.cross(up, tx))
        plate(ch + rot(f, (0, -0.05, 0.05)), (2.95, 2.1, 2.95), -tax[1], 0.25, axes=tax, lim=1.08)
        plate(ch + rot(f, (0, 0.3, 0.15)), (2.9, 2.0, 3.0), tax[1], 0.45, axes=tax, lim=1.08)
        for row, z in enumerate((-1.1, -0.2, 0.7)):  # horizontal ribbing on the front plate
            q = sc.surface(ch + rot(f, (0, -4, z)), fw)
            if q is not None:
                sc.box(q - fw * 0.05, (1.7, 0.08, 0.07), 0.03, AL, axes=(rot(f, (1, 0, 0)), fw), k=0.02, sharp=PAD)
        q = sc.surface(ch + rot(f, (1.35, -4, 1.3)), fw)  # status light on the wearer's left breast
        if q is not None:
            with sc.detail(0.06):
                sc.box(q - fw * 0.02, (0.26, 0.1, 0.17), 0.05, AL, axes=(rot(f, (1, 0, 0)), fw), k=0.02, sharp=PAD)
                sc.sphere(q + fw * 0.08, 0.11, M["GLOW"], k=0.01, sharp=1.0, mat="glow")
        if collar:
            sc.torus(f.J["neck"] + (0, 0, -0.5), unit(rot(f, (0, 0.15, 1))), 1.5, 0.38, colour=A, k=0.06, sharp=PAD)
        for sd in (R, L):
            sh = f.J["shoulder" + sd]
            a = unit(f.J["elbow" + sd] - sh)
            plate(sh + a * 0.4 + (0, 0, 0.35), (1.42, 1.47, 1.27), unit(a * -0.3 + np.array([0, 0, 1.0])), -0.2)
            if knees:
                kn = f.J["knee" + sd]
                kc, kr = kn + rot(f, (0, -0.6, 0.1)), (1.05, 0.8, 1.2)
                kr = _fit(sc, kc, kr, None, (0, -1.0, 0), kn + (0, 0.1, 0), 0.1, lim=1.1)
                ring = _cut_ring(kc, kr, None, (0, -1.0, 0), kn + (0, 0.1, 0))
                sc.ellipsoid(kc, kr, A, shell=0.16, k=0.04, sharp=PAD, clip=(np.array([0, 1.0, 0]), kn + (0, 0.1, 0)),
                             clipk=0.02)
                _fill(sc, kc, kr, 0.16, clip=(np.array([0, 1.0, 0]), kn + (0, 0.1, 0)))
                _rim(sc, ring, 0.2, AL, 0.16)
            if elbows:
                el = f.J["elbow" + sd]
                sc.sphere(el, 0.8, A, k=0.04, sharp=PAD)
        # kidney plate over the lower back, below the back plate (and any pack): the same dark composite
        bn = unit(f.t(0, 1, 18.7) - f.t(0, 0, 18.7))
        # a tall band, its top cut square at 19.4 and its bottom running down under the belt and culet
        plate(f.t(0, 0.15, 18.3), (2.5 * f.w, 1.8, 2.3), bn, 0.2, th=0.22, rim=False, lim=1.04,
              clip2=(unit(f.t(0, 0, 20) - f.t(0, 0, 19)), f.t(0, 0, 19.4)))
        with sc.detail(0.06):
            for z_ in (18.0, 19.1):  # rows of moulded studs along the top and bottom of the kidney plate
                for x_ in np.linspace(-1.75, 1.75, 7) * f.w:
                    o_ = f.t(x_, 0, z_)
                    q = sc.surface(o_ + bn * 4, -bn, reach=4)
                    if q is not None and np.linalg.norm(q - o_) < 2.4:
                        sc.sphere(q, 0.12, AL, k=0.02, sharp=PAD)
        if hips:
            hip_armour(sc, f)
            rear_armour(sc, f, plate)
        if vambraces:
            for sd in (R, L):
                vambrace(sc, f, sd)
    _bury_points(sc, r0)


def _perp(a, v):
    v = np.asarray(v, float)
    return v - a * np.dot(v, a)


def _on_limb(sc, axis_pt, n, reach=2.4, near=2.1):
    """Probe in along n onto the limb around axis_pt; None if it misses or lands on something else."""
    q = sc.surface(axis_pt + n * reach, -n, reach=reach)
    if q is None or np.linalg.norm(q - axis_pt) > near:
        return None
    return q


def hip_armour(sc, f):
    """Tassets hanging from the belt over the front and side of each hip, flaring a little, and a thigh pad lower
    down; every plate is probed onto the trouser leg and strapped up to the belt line so nothing floats."""
    A, AL = M["ARMOR"], M["ARMOR_LT"]
    for sd in (R, L):
        s = sgn(sd)
        hip, kn = f.J["hip" + sd], f.J["knee" + sd]
        a = unit(kn - hip)
        Ln = np.linalg.norm(kn - hip)
        nf = _perp(a, (s * 0.35, -1, 0))
        if np.linalg.norm(nf) < 0.5:  # thigh pointing forward (sitting): its front is the top
            nf = nf + _perp(a, (0, 0, 1))
        nf = unit(nf)
        ns = unit(_perp(a, (s, 0, 0)) + nf * 0.1)
        belt_pt = f.t(s * 1.25, 0.1, 17.25)
        for n, t, half in ((nf, 0.3, (0.95, 0.12, 1.15)), (ns, 0.27, (0.85, 0.12, 1.05))):
            p = hip + a * Ln * t
            q = _on_limb(sc, p, n)
            if q is None:
                continue
            n2 = unit(n - a * 0.22)  # flare: the bottom edge stands off the thigh
            u = unit(np.cross(n2, unit(np.cross(a, n2))))  # down the plate
            if np.dot(u, a) < 0:
                u = -u
            lat = unit(np.cross(u, n2))
            c = q + n2 * 0.14  # stands off the trouser leg: a separate hard tasset
            sc.box(c, (half[0], half[1], half[2]), 0.08, A, axes=(lat, n2), k=0.03, sharp=PAD)
            sc.box(c + n2 * 0.1 - u * (half[2] - 0.25), (half[0] * 0.92, 0.05, 0.08), 0.03, AL, axes=(lat, n2),
                   k=0.02, sharp=PAD)  # rolled top edge
            sc.box(c + u * (half[2] - 0.06), (half[0] * 0.98, half[1] + 0.03, 0.07), 0.03, AL, axes=(lat, n2),
                   k=0.02, sharp=PAD)  # lighter bevelled bottom edge
            top = c - u * half[2] + n2 * 0.05
            sc.capsule(top, belt_pt + n * 1.2, 0.13, 0.13, M["WEB"], k=0.06)  # hanging strap up to the belt
        p = hip + a * Ln * 0.62  # thigh pad
        q = _on_limb(sc, p, nf)
        if q is not None:
            lat = unit(np.cross(a, nf))
            sc.ellipsoid(q + nf * 0.14, (0.85, 0.3, 1.0), A, axes=(lat, nf), k=0.04, sharp=PAD)
            sc.capsule(q - lat * 0.95 + nf * 0.05, q + lat * 0.95 + nf * 0.05, 0.1, None, M["WEB"], k=0.04)


def rear_armour(sc, f, plate):
    """Culet over the seat (two overlapping bands hanging from the belt) and strapped plates on the backs of the
    upper thighs. Seated legs (thighs level, their backs on the seat) skip the lower band and the thigh plates."""
    P, PL = M["ARMOR"], M["ARMOR_LT"]  # the same dark composite as every other pad
    c0 = f.J["pelvis"] + np.array([0, 0, 0.2])
    w = f.w * (1.08 if f.female else 1.0)
    thigh = {sd: unit(f.J["knee" + sd] - f.J["hip" + sd]) for sd in (R, L)}
    seated = all(thigh[sd][2] > -0.55 for sd in (R, L))
    # culet: three overlapping lames across the seat, each lower one standing a little further out
    for i in range(1 if seated else 3):
        cz = -0.3 - 0.62 * i
        nn = unit((0, 1, -0.12 * i))
        top = 0.3 if i == 0 else 0.0  # the top lame reaches up under the belt, so no cloth shows between
        plate(c0 + (0, 0.1 + 0.1 * i, cz + top * 0.5), (2.35 * w + 0.06 * i, 1.68 + 0.05 * i, 0.72 + top * 0.5), nn,
              0.3 + 0.05 * i, colour=P, th=0.22, rim=False)
        edge = []
        for x_ in np.linspace(-1.75, 1.75, 9) * w:  # light rolled edge along the lame's lower rim
            o_ = c0 + np.array([x_, 0, cz - 0.42])
            q = sc.surface(o_ + nn * 4, -nn, reach=4)
            if q is not None and np.dot(q - c0, (0, 1, 0)) > 0.8:
                edge.append(q + nn * 0.02)
        if len(edge) > 2:
            sc.chain(edge, [0.11] * len(edge), PL, k=0.02, sharp=PAD)
    for sd in (R, L):
        s = sgn(sd)
        hip, kn = f.J["hip" + sd], f.J["knee" + sd]
        a = thigh[sd]
        Ln = np.linalg.norm(kn - hip)
        nb = _perp(a, (s * 0.25, 1, 0))
        if np.linalg.norm(nb) < 0.4:
            continue
        nb = unit(nb)
        if nb[2] < -0.6:  # the back of this thigh faces the ground (thigh raised forward): nothing to show
            continue
        p = hip + a * Ln * 0.42
        q = _on_limb(sc, p, nb)
        if q is None:
            continue
        lat = unit(np.cross(a, nb))
        r0 = np.linalg.norm(q - p)  # thigh radius here, measured: the shell's inner face lies right on it
        Ra, La, cut = r0 + 0.24, 3.1, 2.0  # curved plate wrapping the back half of the upper thigh
        sc.ellipsoid(p, (Ra, Ra, La), P, axes=(lat, nb), shell=0.24, k=0.03, sharp=PAD,
                     clip=(-nb, p - nb * 0.25), clip2=(a, p + a * cut), clipk=0.02)
        _fill(sc, p, (Ra, Ra, La), 0.24, axes=(lat, nb), clip=(-nb, p - nb * 0.25), clip2=(a, p + a * cut))

        def ring_at(t, ang):  # point on the plate's outer face at axial offset t, angle ang off the back
            rr = Ra * np.sqrt(max(0.0, 1 - (t / La) ** 2))
            return p + a * t + (nb * np.cos(ang) + lat * np.sin(ang)) * rr

        angs = np.linspace(-1.35, 1.35, 9)
        for t in (cut - 0.12, -1.9):  # light rolled rims, bottom and top
            sc.chain([ring_at(t, g_) for g_ in angs], [0.13] * len(angs), PL, k=0.02, sharp=PAD)
        spine = [ring_at(t, 0) + nb * 0.06 for t in np.linspace(-1.8, cut - 0.2, 6)]
        sc.chain(spine, [0.12] * len(spine), PL, k=0.02, sharp=PAD)  # raised central ridge
        for t in (-1.2, 0.4, cut - 0.5):  # rivets down both sides
            for g_ in (-1.15, 1.15):
                sc.sphere(ring_at(t, g_), 0.12, PL, k=0.02, sharp=PAD)
        for t_ in (-0.9, 1.2):  # two straps round the front of the thigh, ends tucked under the plate's edges
            ring = [ring_at(t_, -1.45) - nb * 0.05]
            for ang in np.linspace(-0.5, 0.5, 7) * np.pi:
                d_ = unit(-nb * np.cos(ang) + lat * np.sin(ang))
                hit = _on_limb(sc, p + a * t_, d_)
                if hit is not None:
                    ring.append(hit - d_ * 0.04)
            ring.append(ring_at(t_, 1.45) - nb * 0.05)
            if len(ring) > 3:
                sc.chain(ring, [0.13] * len(ring), M["WEB"], k=0.06)


def vambrace(sc, f, sd):
    """Armour plate on the outside of the forearm, strapped on."""
    A, AL = M["ARMOR"], M["ARMOR_LT"]
    el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
    a = unit(wr - el)
    mid = el + (wr - el) * 0.5
    n = _perp(a, mid - f.J["chest"])
    if np.linalg.norm(n) < 0.3:
        n = _perp(a, (sgn(sd), 0, 0))
    n = unit(n)
    q = _on_limb(sc, mid, n, reach=1.8, near=1.3)
    if q is None:
        return
    lat = unit(np.cross(a, n))
    sc.box(q + n * 0.1, (0.5, 0.1, 1.05), 0.06, A, axes=(lat, n), k=0.03, sharp=PAD)
    sc.box(q + n * 0.18, (0.12, 0.04, 0.85), 0.02, AL, axes=(lat, n), k=0.02, sharp=PAD)  # raised spine


def webbing(sc, f, pouches=3, canteen=True, grenades=0, pack=False):
    W = M["WEB"]
    c = f.belt(17.4, W, M["GUN_LT"], thick=0.4)
    fw = rot(f, (0, -1, 0))
    for i in range(pouches):
        x = (-1.9, 1.9, -2.5, 2.5)[i]
        sc.box(c + np.array([x, -1.0 if abs(x) < 2.2 else 0.3, -0.35]), (0.45, 0.32, 0.5), 0.12, W, k=0.08)
    for s_ in (-1, 1):  # Y-harness over the armour
        q = sc.surface(f.t(s_ * 1.05, -5, 22.5), fw)
        top = f.J["shoulder" + (L if s_ > 0 else R)] + (0, 0, 0.9)
        if q is not None:
            sc.capsule(q - fw * 0.05, top + rot(f, (-s_ * 0.6, -0.4, 0)), 0.16, None, W, k=0.05)
            sc.capsule(q - fw * 0.05, c + np.array([s_ * 1.3, -1.3, 0.2]), 0.16, None, W, k=0.05)
    if canteen:
        sc.cylinder(c + np.array([2.3, 1.0, -0.6]), (1, 0, 0), 0.65, 0.35, 0.2, M["OLIVE"], k=0.1)  # belt: no twist
    for i in range(grenades):
        q = sc.surface(f.t(-1.0 + 0.55 * i, -5, 21.2), fw)
        if q is not None:
            sc.ellipsoid(q - fw * 0.25, (0.32, 0.32, 0.42), "#3e4630", k=0.05)
            sc.box(q - fw * 0.2 + (0, 0, 0.45), (0.1, 0.12, 0.12), 0.03, M["GUN_LT"], k=0.02)
    if pack:  # ALICE-style rucksack with a rolled poncho
        b = f.t(0, 2.9, 21.2)
        sc.box(b, (1.9, 0.9, 2.0), 0.6, M["OLIVE"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.3)
        sc.capsule(b + rot(f, (-2.0, 0, 2.2)), b + rot(f, (2.0, 0, 2.2)), 0.6, 0.6, M["BROWN"], k=0.2)
        for s_ in (-1, 1):
            sc.box(b + rot(f, (s_ * 2.05, 0.2, -0.6)), (0.3, 0.6, 0.8), 0.15, M["OLIVE"], k=0.1)


def helmet(sc, f, seed=0, monocle=True, band_item=True):
    """Steel pot in a camo cover, elastic band, and the HUD monocle swung down over the right eye."""
    hp, H = f.hp, M["OLIVE"]
    f.head()
    rng = np.random.default_rng(seed + 9)
    with sc.dense(1.6):
        sc.ellipsoid(hp(0, 0.15, 0.55), (2.0, 2.2, 1.85), H, k=0.2, sharp=0.95,
                     clip=(unit(hp(0, 0, -1) - f.J["head"]), hp(0, 0.15, -0.35)), clipk=0.1)
        hn = unit(hp(0, 0, 1) - f.J["head"])
        sc.torus(hp(0, 0.15, -0.3), hn, 2.05, 0.2, Rv=2.25, colour=H, k=0.1)       # flared rim
        sc.torus(hp(0, 0.15, 0.45), hn, 2.0, 0.13, Rv=2.2, colour=M["BLACK"], k=0.04)  # band
        for i in range(26):  # camo cover blotches
            a = rng.uniform(0, 2 * np.pi); z = rng.uniform(0.0, 1.6)
            d = unit(hp(np.cos(a), np.sin(a), z * 0.8) - f.J["head"])
            q = sc.surface(f.J["head"] + d * 4, -d, reach=4)
            if q is not None:
                for x in np.arange(-0.3, 0.31, 0.12):
                    for y in np.arange(-0.2, 0.21, 0.12):
                        u_, v_ = perp_frame(d)
                        sc.point(q + u_ * x + v_ * y + d * 0.03, (M["BROWN"], M["BLACK"], M["TAN"])[i % 3], mat="matte")
        if band_item:  # a field dressing tucked in the band
            sc.box(hp(-1.3, -1.2, 0.55), (0.35, 0.18, 0.28), 0.08, M["TAN"], k=0.05)
        for s_ in (-1, 1):
            sc.capsule(hp(s_ * 1.85, 0.2, -0.3), hp(s_ * 0.9, -0.6, -1.95), 0.08, None, M["BLACK"], k=0.02)  # strap
        if monocle:
            p0 = hp(-1.9, -0.6, 0.2)
            lens = hp(-0.62, -2.0, 0.15)
            fwd = unit(hp(0, -1, 0) - f.J["head"])
            sc.box(p0, (0.2, 0.4, 0.35), 0.08, M["ARMOR"], k=0.05)
            sc.capsule(p0, lens + (hp(-0.4, 0, 0) - hp(0, 0, 0)), 0.1, None, M["ARMOR"], k=0.03)
            sc.cylinder(lens, fwd, 0.36, 0.14, 0.05, M["ARMOR"], k=0.03)
            sc.sphere(lens + fwd * 0.12, 0.24, M["LENS"], k=0.02, mat="glow")
        sc.box(hp(1.5, 0.6, 1.4), (0.3, 0.45, 0.25), 0.08, M["ARMOR"], k=0.05)  # helmet camera
        sc.sphere(hp(1.5, 0.15, 1.45), 0.13, M["GLOW"], k=0.02, mat="glow")


def face_paint(sc, f):
    for s_ in (-1, 1):
        for z in (-0.2, -0.55):
            for x in np.arange(0.5, 1.4, 0.12):
                q = sc.surface(f.hp(s_ * x, -4, z), unit(f.hp(0, 1, 0) - f.hp(0, 0, 0)), reach=5)
                if q is not None:
                    sc.point(q, M["BLACK"] if z > -0.3 else "#3e4a28", mat="matte")


def sleeves(sc, f, rolled=False):
    for sd in (R, L):
        f.sleeve(sd, M["OLIVE"], thick=0.2, to=0.5 if rolled else 0.88, cuff=M["OLIVE"] if rolled else None)


def head(sc, f, seed, cap=None, paint=False):
    if cap == "patrol":
        hp = f.hp
        f.head()
        f.brows(HAIRS[seed % len(HAIRS)], 1.0)
        with sc.dense(1.6):
            hn = unit(hp(0, 0, 1) - f.J["head"])
            sc.ellipsoid(hp(0, 0.1, 0.75), (2.12, 2.3, 1.75), M["OLIVE"], k=0.15, sharp=0.95,
                         clip=(-hn, hp(0, 0, 0.3)), clipk=0.1)                                    # crown over the scalp
            sc.cylinder(hp(0, 0.15, 1.75), hn, 1.95, 0.55, 0.25, M["OLIVE"], k=0.3, sharp=0.95)   # flat-topped patrol cap
            sc.ellipsoid(hp(0, -2.05, 0.45), (1.35, 0.85, 0.12), M["OLIVE"], k=0.1, sharp=0.95)  # bill
    else:
        helmet(sc, f, seed)
        f.brows(HAIRS[seed % len(HAIRS)], 1.0)
    if paint:
        face_paint(sc, f)


# ---------------------------------------------------------------- weapons (P0 = bore point above the grip)
def mr_rifle(sc, P0, d, u, long=False, gl=False):
    with sc.scaled(WS, pivot=P0):
        _mr_rifle(sc, P0, d, u, long=long, gl=gl)


def _mr_rifle(sc, P0, d, u, long=False, gl=False):
    """Caseless battle rifle: slab-sided receiver, carry handle, smart sight with a red eye, straight magazine."""
    d, u, v = frame(d, u)
    ax, G, GL, PO = (v, d), M["GUN"], M["GUN_LT"], M["POLY"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.24, 0.22, PO, k=0.05)                                  # pistol grip
    sc.box(P0 + d * 0.6 - u * 0.05, (0.36, 1.6, 0.5), 0.1, G, axes=ax, k=0.05, sharp=1.0)            # receiver
    sc.box(P0 - d * 2.0 - u * 0.25, (0.3, 1.2, 0.55), 0.15, PO, axes=ax, k=0.1)                       # stock
    sc.box(P0 - d * 3.15 - u * 0.25, (0.33, 0.1, 0.65), 0.05, GL, axes=ax, k=0.03)                   # butt pad
    sc.box(P0 + d * 0.9 - u * 0.85, (0.22, 0.35, 0.7), 0.06, G, axes=(v, unit(d - u * 0.15)), k=0.03)  # magazine
    sc.box(P0 + d * 2.9 - u * 0.1, (0.34, 1.0, 0.4), 0.12, PO, axes=ax, k=0.05)                      # handguard
    L_ = 6.2 if long else 5.0
    sc.capsule(P0 + d * 3.5, P0 + d * L_, 0.15, None, G, k=0.03, sharp=1.0)                          # barrel
    sc.cylinder(P0 + d * (L_ + 0.2), d, 0.24, 0.3, 0.05, GL, k=0.03)                                 # flash hider
    sc.capsule(P0 + d * 0.0 + u * 0.55, P0 + d * 1.4 + u * 0.55, 0.12, None, G, k=0.03)               # carry handle
    for t in (0.0, 1.4):
        sc.capsule(P0 + d * t + u * 0.25, P0 + d * t + u * 0.55, 0.1, None, G, k=0.03)
    sc.box(P0 + d * 0.7 + u * 0.95, (0.25, 0.55, 0.25), 0.06, M["ARMOR"], axes=ax, k=0.03)          # smart sight
    sc.sphere(P0 + d * 1.28 + u * 0.95, 0.14, M["LENS"], k=0.02, mat="glow")
    if long:
        sc.capsule(P0 - d * 0.4 + u * 1.05, P0 + d * 2.2 + u * 1.05, 0.26, None, M["ARMOR"], k=0.03)  # scope
        sc.sphere(P0 + d * 2.3 + u * 1.05, 0.2, M["LENS"], k=0.02, mat="glow")
    if gl:  # under-barrel grenade launcher
        sc.capsule(P0 + d * 2.2 - u * 0.65, P0 + d * 4.4 - u * 0.65, 0.3, None, G, k=0.03)
        sc.cylinder(P0 + d * 4.5 - u * 0.65, d, 0.22, 0.12, 0.02, None, op="s", k=0.02)


def mr_smg(sc, P0, d, u):
    with sc.scaled(WS, pivot=P0):
        _mr_smg(sc, P0, d, u)


def _mr_smg(sc, P0, d, u):
    d, u, v = frame(d, u)
    ax, G, PO = (v, d), M["GUN"], M["POLY"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.9, 0.22, 0.2, PO, k=0.05)
    sc.box(P0 + d * 0.8, (0.33, 1.4, 0.45), 0.12, G, axes=ax, k=0.05)
    sc.box(P0 + d * 1.4 - u * 0.8, (0.18, 0.3, 0.6), 0.05, G, axes=ax, k=0.03)
    sc.capsule(P0 + d * 2.2, P0 + d * 3.6, 0.3, 0.3, G, k=0.04)                                      # suppressor
    sc.capsule(P0 - d * 0.6 - u * 0.1, P0 - d * 2.4 - u * 0.2, 0.1, None, G, k=0.02)                # wire stock
    sc.box(P0 - d * 2.4 - u * 0.25, (0.28, 0.08, 0.45), 0.04, G, axes=ax, k=0.02)
    sc.sphere(P0 + d * 0.4 + u * 0.55, 0.13, M["LENS"], k=0.02, mat="glow")


def mr_pistol(sc, g, gax, d):
    """Pistol whose grip runs through the fist along gax and whose bore points along d."""
    with sc.scaled(WS, pivot=g):
        _mr_pistol(sc, g, gax, d)


def _mr_pistol(sc, g, gax, d):
    d, gax = unit(d), unit(gax)
    u = unit(gax - d * np.dot(gax, d))
    P0 = g + u * 0.75
    sc.capsule(g - u * 0.55, P0, 0.22, 0.2, M["POLY"], k=0.04)
    sc.box(P0 + d * 0.6, (0.22, 1.05, 0.32), 0.08, M["GUN"], axes=(np.cross(d, u), d), k=0.04)
    sc.sphere(P0 + d * 0.2 + u * 0.32, 0.1, M["LENS"], k=0.01, mat="glow")


def mr_lmg(sc, P0, d, u):
    with sc.scaled(WS, pivot=P0):
        _mr_lmg(sc, P0, d, u)


def _mr_lmg(sc, P0, d, u):
    d, u, v = frame(d, u)
    ax, G, GL, PO = (v, d), M["GUN"], M["GUN_LT"], M["POLY"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.25, 0.22, PO, k=0.05)
    sc.box(P0 + d * 0.9, (0.45, 1.9, 0.6), 0.12, G, axes=ax, k=0.05, sharp=1.0)
    sc.box(P0 - d * 2.0 - u * 0.2, (0.32, 1.2, 0.55), 0.15, PO, axes=ax, k=0.1)
    sc.capsule(P0 + d * 2.8, P0 + d * 7.2, 0.28, None, G, k=0.04, sharp=1.0)
    for t in np.linspace(3.2, 5.6, 5):
        sc.torus(P0 + d * t, d, 0.32, 0.07, colour=GL, k=0.02)
    sc.capsule(P0 + d * 1.6 + u * 0.6, P0 + d * 3.6 + u * 0.75, 0.12, None, G, k=0.03)                  # carry bar
    bx = P0 + d * 0.9 - v * 1.0 - u * 0.6                                                               # belt box
    sc.box(bx, (0.5, 0.8, 0.7), 0.1, M["OLIVE"], axes=ax, k=0.05)
    pts = [bx - v * 0.3 + u * 0.6, P0 + d * 0.6 - v * 0.6 + u * 0.2]
    sc.chain(pts, [0.18, 0.18], M["BRASS"], k=0.05)
    for s_ in (-1, 1):  # folded bipod
        sc.capsule(P0 + d * 6.4 - u * 0.3, P0 + d * 4.4 - u * 0.4 + v * s_ * 0.3, 0.09, None, G, k=0.02)


def mr_shotgun(sc, P0, d, u):
    with sc.scaled(WS, pivot=P0):
        _mr_shotgun(sc, P0, d, u)


def _mr_shotgun(sc, P0, d, u):
    """Pump combat shotgun with a fat tube magazine, ghost-ring sight and a shell carrier."""
    d, u, v = frame(d, u)
    ax, G, GL, PO = (v, d), M["GUN"], M["GUN_LT"], M["POLY"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.24, 0.22, PO, k=0.05)
    sc.box(P0 + d * 0.5, (0.36, 1.2, 0.52), 0.1, G, axes=ax, k=0.05)
    sc.box(P0 - d * 1.9 - u * 0.25, (0.3, 1.2, 0.55), 0.15, PO, axes=ax, k=0.1)
    sc.capsule(P0 + d * 1.6 + u * 0.12, P0 + d * 5.6 + u * 0.12, 0.26, None, G, k=0.03, sharp=1.0)       # barrel
    sc.capsule(P0 + d * 1.6 - u * 0.4, P0 + d * 5.0 - u * 0.4, 0.27, None, GL, k=0.03)                  # tube
    sc.box(P0 + d * 3.0 - u * 0.4, (0.4, 0.8, 0.38), 0.15, PO, axes=ax, k=0.05)                         # pump
    for t in (0.0, 0.3, 0.6, 0.9):  # shells on the side carrier
        sc.capsule(P0 + d * (0.0 + t) - v * 0.42 - u * 0.25, P0 + d * (0.0 + t) - v * 0.42 + u * 0.25, 0.13, None,
                   "#a8281e", k=0.02)
    sc.torus(P0 - d * 0.2 + u * 0.6, d, 0.2, 0.06, colour=G, k=0.02)                                   # ghost ring


def riot_shield(sc, c, n, up=(0, 0, 1), w=2.9, h=4.6):
    """Tall clear polycarbonate shield, slightly curved, black rim, with a 'MARINES'-free plain stencil bar."""
    n = unit(n)
    up = unit(np.asarray(up, float) - n * np.dot(up, n))
    x = np.cross(up, n)
    sc.box(c, (w, 0.14, h), 0.25, M["CLEAR"], axes=(x, n), k=0.05, mat="clear")
    for s_ in (-1, 1):
        sc.capsule(c + x * s_ * w + up * h * 0.95, c + x * s_ * w - up * h * 0.95, 0.16, None, M["BLACK"], k=0.04)
        sc.capsule(c + up * s_ * h + x * w * 0.95, c + up * s_ * h - x * w * 0.95, 0.16, None, M["BLACK"], k=0.04)
    sc.box(c + n * 0.12 + up * (h * 0.55), (w * 0.8, 0.06, 0.32), 0.03, M["ARMOR"], axes=(x, n), k=0.02)  # stencil bar
    sc.box(c + n * 0.12 + up * (h * 0.55), (w * 0.6, 0.07, 0.12), 0.02, M["TAN"], axes=(x, n), k=0.01)


def muzzle_flash(sc, tip, d, seed=0):
    star_burst(sc, tip + unit(d) * 0.6, M["GLOW"], count=10, r_in=0.2, r_out=1.6, rad=0.13, seed=seed, min_z=-1.0)
    sc.sphere(tip + unit(d) * 0.5, 0.45, "#fff1b8", k=0.05, mat="glow")


def shouldered(f, twist_aim=None, pitch=0.02, ws=1.0):
    """Rifle into the right shoulder pocket, barrel along the twisted facing."""
    d = aim_dir(f.twist if twist_aim is None else twist_aim, pitch)
    u = np.array([0, 0, 1.0])
    butt = f.J["shoulderR"] + rot(f, (0.45, -0.75, -0.45))
    P0 = butt + (d * 3.2 + u * 0.25) * ws
    return P0, d, u


def hip_ready(f, pitch=-0.05, yaw=0.0):
    d = aim_dir(f.twist + yaw, pitch)
    u = np.array([0, 0, 1.0])
    P0 = f.J["shoulderR"] + rot(f, (1.2, -3.2, -3.4))
    return P0, d, u


def finish(sc, f, seed, armour_kw=None, web_kw=None, cap=None, paint=False, rolled=False):
    sleeves(sc, f, rolled)
    camo(sc, f, seed)
    armour(sc, f, **(armour_kw or {}))
    webbing(sc, f, **(web_kw or {}))
    head(sc, f, seed, cap, paint)


# ---------------------------------------------------------------- the marines
def ma_rifleman(sc):
    """Advancing at a fast walk, rifle up at the low ready, scanning hard left."""
    f = marine(sc, 1, STRIDE, drop=1.3, lean=0.36, twist=0.45, head_turn=-0.55, head_tilt=0.12)
    P0, d, u = hip_ready(f, pitch=0.12)
    P0 = P0 + np.array([0, 0, 1.4])
    hold(f, P0, d, u, fore=2.6 * WS, poleR=(-1, 0.3, -0.8))
    mr_rifle(sc, P0, d, u)
    finish(sc, f, 1, web_kw=dict(grenades=2, pack=True))
    return f


def ma_aiming(sc):
    """Braced wide, twisted into the shot, cheek on the stock."""
    f = marine(sc, 2, BRACED, drop=0.8, lean=-0.02, twist=-0.85, head_tilt=0.15)
    P0, d, u = shouldered(f, ws=WS)
    hold(f, P0, d, u, fore=2.7 * WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    mr_rifle(sc, P0, d, u, gl=True)
    finish(sc, f, 2, web_kw=dict(grenades=3))
    return f


def ma_kneeling(sc):
    f = marine(sc, 3, KNEEL, drop=KNEEL_DROP, lean=0.26, twist=0.5, head_tilt=0.18, female=True, build="avg")
    P0, d, u = shouldered(f, ws=WS)
    hold(f, P0, d, u, fore=2.6 * WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    mr_rifle(sc, P0, d, u)
    finish(sc, f, 3, armour_kw=dict(knees=False), paint=True)
    return f


def ma_marksman(sc):
    """Low crouch, long rifle with a scope, leaning into the shot."""
    f = marine(sc, 4, CROUCH, drop=3.2, lean=0.32, twist=-0.65, head_tilt=0.2)
    P0, d, u = shouldered(f, pitch=-0.04, ws=WS)
    hold(f, P0, d, u, fore=3.0 * WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
    mr_rifle(sc, P0, d, u, long=True)
    finish(sc, f, 4, paint=True, cap="patrol", web_kw=dict(pouches=2))
    return f


def ma_gunner(sc):
    """Machine gun fired from the hip, leaning back against the recoil, belt swinging, muzzle flashing."""
    f = marine(sc, 5, BRACED, drop=0.9, lean=-0.22, twist=-0.3, head_tilt=-0.12, build="heavy")
    P0, d, u = hip_ready(f, pitch=0.05)
    P0 = P0 + rot(f, (0.4, 0.4, 0.3))
    hold(f, P0, d, u, fore=3.0 * WS, poleR=(-1, 0.6, -0.6), poleL=(0.6, 0.2, -1))
    mr_lmg(sc, P0, d, u)
    muzzle_flash(sc, P0 + d * 7.4 * WS, d, 5)
    finish(sc, f, 5, armour_kw=dict(elbows=True), rolled=True)
    for i in range(6):  # spent links tumbling out
        p = P0 + rot(f, (1.0 + 0.3 * i, 0.2 * i, -0.8 - 0.9 * i))
        sc.capsule(p, p + (0.3, 0.1, -0.2), 0.12, None, M["BRASS"], k=0.02)
    return f


def ma_grenadier(sc):
    """Mid-throw: torso wound back, grenade cocked behind the head, the other arm flung forward to aim."""
    f = marine(sc, 6, THROW, drop=1.0, lean=-0.12, twist=-0.8, head_turn=0.65, head_tilt=-0.05)
    sh = f.J["shoulderR"]
    place_hand(f, R, sh + np.array([0.4, 2.8, 2.9]), (0, -0.3, 1), (0, -1, 0), "fist", pole=(-0.6, 1, -0.6))
    place_hand(f, L, f.J["shoulderL"] + np.array([-0.6, -5.8, 1.6]), (-0.1, -1, 0.15), (0, 0, -1), "open",
               pole=(1, 0, -1))
    g = f.J["gripR"]
    sc.ellipsoid(g + (0, 0, 0.1), (0.5, 0.5, 0.6), "#3e4630", k=0.05)
    sc.box(g + (0, 0, 0.75), (0.15, 0.2, 0.18), 0.03, M["GUN_LT"], k=0.02)
    sc.capsule(g + (0.2, 0, 0.8), g + (0.6, 0.3, 1.3), 0.06, None, M["GUN_LT"], k=0.02)  # spoon
    finish(sc, f, 6, web_kw=dict(grenades=3))
    b = f.t(0, 2.4, 20.5)  # rifle slung across the back
    d = unit(rot(f, (1, 0.1, 0.9)))
    sc.capsule(b - d * 3.0, b + d * 3.0, 0.32, 0.28, M["GUN"], k=0.05)
    return f


def ma_officer(sc):
    """Lieutenant in a patrol cap, mid-shout, arm thrown forward to point the squad on, pistol raised."""
    f = marine(sc, 7, STRIDE, drop=0.8, lean=0.12, twist=-0.45, head_turn=-0.1, head_tilt=-0.12, build="avg")
    place_hand(f, L, f.J["shoulderL"] + np.array([-3.8, -5.0, 1.6]), (-0.6, -0.8, 0.15), (0, 0, -1), "open",
               pole=(1, 0.2, -0.5))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-1.0, -1.8, 4.0)), (0, -0.4, 1), (1, 0, 0), "grip", pole=(-1, 0.4, -0.5))
    mr_pistol(sc, f.J["gripR"], f.J["gripaxisR"], unit((0.1, -0.4, 1)))
    finish(sc, f, 7, cap="patrol", web_kw=dict(pouches=2))
    hp = f.hp
    sc.ellipsoid(hp(0, -1.55, -0.95), (0.42, 0.3, 0.35), "#3a1210", k=0.05)  # mouth open in a shout
    # dress up the officer's patrol cap: camo cover, a black band, a rolled bill edge, rank bars on the front
    hc_ = f.J["head"]
    hn_ = unit(hp(0, 0, 1) - hc_)
    hf_ = unit(hp(0, -1, 0) - hc_)
    hx_ = unit(hp(1, 0, 0) - hc_)
    sc.torus(hp(0, 0.15, 1.32), hn_, 1.98, 0.14, colour=M["BLACK"], k=0.04, sharp=1.0)          # band
    sc.torus(hp(0, 0.15, 2.28), hn_, 1.72, 0.12, colour=shade(M["OLIVE"], 0.8), k=0.06)          # top seam
    bill = [hp(1.25 * np.sin(a_), -2.05 - 0.8 * np.cos(a_), 0.45 + 0.02 * np.cos(a_)) for a_ in np.linspace(-1.3, 1.3, 9)]
    sc.chain(bill, [0.1] * len(bill), shade(M["OLIVE"], 0.7), k=0.04)                               # rolled bill edge
    rng = np.random.default_rng(71)
    with sc.detail(0.1):
        for i in range(20):  # camo blotches on the cover, kept off the front where the rank bars sit
            a_ = rng.uniform(0.35, 2 * np.pi - 0.35) - np.pi / 2
            zz = rng.uniform(1.0, 2.4)
            d_ = unit(hp(np.cos(a_), np.sin(a_), zz * 0.5) - hc_)
            q = sc.surface(hc_ + d_ * 5, -d_, reach=5)
            if q is not None:
                u_, v_ = perp_frame(d_)
                for x in np.arange(-0.3, 0.31, 0.1):
                    for y in np.arange(-0.22, 0.23, 0.1):
                        sc.point(q + u_ * x + v_ * y + d_ * 0.03, (M["BROWN"], M["BLACK"], M["TAN"])[i % 3], mat="matte")
    for zz in (1.95, 1.62):  # two silver lieutenant's bars, stacked on the front of the cap
        q = sc.surface(hp(0, -5, zz), hf_ * -1, reach=5)
        if q is not None:
            sc.box(q + hf_ * 0.05, (0.42, 0.08, 0.11), 0.04, "#c8ccd0", axes=(hx_, hf_), k=0.02, sharp=1.0,
                   mat="metal")
    q = f.t(0.9, -2.3, 21.0)  # binoculars on the chest
    for s_ in (-0.4, 0.4):
        sc.capsule(q + rot(f, (s_, 0, 0.5)), q + rot(f, (s_, -0.4, -0.5)), 0.32, 0.3, M["ARMOR"], k=0.05)
    sc.chain([q + rot(f, (0, 0.1, 0.5)), f.J["neck"] + rot(f, (0.6, -0.9, -0.4)), f.J["neck"] + rot(f, (0, 0.5, 0))],
             [0.08] * 3, M["BLACK"], k=0.05)  # neck strap
    return f


def ma_medic(sc):
    """Kneeling over a casualty's spot, autoinjector raised, med satchel open at the hip."""
    f = marine(sc, 8, KNEEL, drop=KNEEL_DROP, lean=0.3, twist=0.35, head_turn=-0.3, head_tilt=0.3, female=True,
               build="avg")
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.4, -3.0, 2.2)), (0, -0.2, 1), (1, 0, 0), "grip", pole=(-1, 0.4, -0.6))
    place_hand(f, L, f.J["kneeL"] + np.array([0.2, -1.6, -0.6]), (0, -0.4, -1), (0, 0, -1), "open", pole=(1, 0.2, -0.6))
    g, gx = f.J["gripR"], unit(f.J["gripaxisR"])
    sc.capsule(g - gx * 0.6, g + gx * 1.4, 0.3, 0.26, M["CLEAR"], k=0.05, mat="clear")  # injector
    sc.capsule(g + gx * 1.4, g + gx * 2.0, 0.08, None, M["GUN_LT"], k=0.02)
    sc.sphere(g + gx * 0.4, 0.2, "#7af0ff", k=0.02, mat="glow")
    finish(sc, f, 8, armour_kw=dict(knees=False), web_kw=dict(pouches=2, canteen=False))
    sat = f.J["hipL"] + rot(f, (1.75, 0.2, -0.7))
    sc.box(sat, (0.85, 1.6, 1.3), 0.3, M["OLIVE"], k=0.12)  # big med satchel
    sc.box(sat + rot(f, (0.05, 0, 1.25)), (0.95, 1.7, 0.18), 0.12, shade(M["OLIVE"], 0.85), k=0.06)  # flap
    cross_patch(sc, sat + rot(f, (0.9, 0, 0.1)), rot(f, (1, 0, 0)), size=0.85)
    for s_ in (-1, 1):  # crosses on both pauldrons
        n_ = unit(rot(f, (s_ * 1.0, -0.15, 0.55)))
        cross_patch(sc, f.J["shoulder" + (L if s_ > 0 else R)] + n_ * 0.6, n_, size=0.55)
    hc_ = f.J["head"]
    hn_ = unit(f.hp(0, -1, 0.75) - hc_)
    cross_patch(sc, hc_ + hn_ * 1.6, hn_, up=f.hp(0, 0, 1) - hc_, size=0.95)  # big white helmet front patch
    for s_ in (-1, 1):  # and one on each side of the helmet
        hs_ = unit(f.hp(s_ * 1, 0.1, 0.55) - hc_)
        cross_patch(sc, hc_ + hs_ * 1.6, hs_, up=f.hp(0, 0, 1) - hc_, size=0.75)
    for sd, s_ in ((R, -1), (L, 1)):  # armbands
        el, sh = f.J["elbow" + sd], f.J["shoulder" + sd]
        sc.torus(sh + (el - sh) * 0.55, unit(el - sh), 1.05, 0.2, colour="#e8e6de", k=0.05)
    return f


def ma_comms(sc):
    """Radioman on the move: big backpack set, whip antenna bowing, handset to the ear, SMG in the other hand."""
    f = marine(sc, 9, STRIDE, drop=1.0, lean=0.06, twist=0.25, head_turn=-0.2, head_tilt=-0.05)
    hc_, hx_ = f.J["head"], unit(f.hp(1, 0, 0) - f.J["head"])
    ear, mouth = f.hp(1.75, 0.05, -0.15), f.hp(1.05, -1.3, -1.35)   # handset from ear to mouth
    hs_ = unit(ear - mouth)
    hand_at = (ear + mouth) / 2 + hx_ * 0.45
    grip_on(f, L, hand_at, hs_, -hx_, pole=(1, -0.5, -1))
    P0, d, u = hip_ready(f, pitch=-0.2)
    place_hand(f, R, P0 - unit(u - d * 0.25) * 0.85, d, np.cross(unit(u - d * 0.25), d), pole=(-1, 0.4, -0.6))
    mr_smg(sc, P0, d, u)
    finish(sc, f, 9, web_kw=dict(pouches=2))
    g = f.J["gripL"]
    sc.capsule(mouth + hx_ * 0.35, ear + hx_ * 0.35, 0.28, 0.28, M["BLACK"], k=0.05)  # handset
    g = mouth + hx_ * 0.35 + np.array([0, 0, 0.7])
    b = f.t(0, 3.0, 21.0)
    sc.box(b, (1.8, 1.1, 2.2), 0.3, M["OLIVE"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.2)  # radio
    sc.box(b + rot(f, (0, 1.15, 0.6)), (1.2, 0.08, 0.9), 0.05, M["ARMOR"], k=0.03)
    for i in range(3):
        sc.cylinder(b + rot(f, (-1.0 + 0.5 * i, 0.3, 2.3)), (0, 0, 1), 0.2, 0.15, 0.05, M["GUN_LT"], k=0.02)
    base_ = b + rot(f, (-1.3, 0.3, 2.3))
    pts = [base_ + (0.0, 0.5 * t * t, 6.0 * t) for t in np.linspace(0, 1, 6)]  # antenna bowing back
    sc.chain(pts, [0.12, 0.1, 0.09, 0.08, 0.07, 0.06], M["GUN"], k=0.03)
    sc.chain([g - (0, 0, 0.7), g - (0.4, -0.6, 2.0), b + rot(f, (1.8, -0.4, -0.4))], [0.08] * 3, M["BLACK"], k=0.05)
    return f


def ma_breacher(sc):
    """Pushing forward low behind a clear riot shield, pistol punched out around its edge."""
    f = marine(sc, 10, LUNGE, drop=2.0, lean=0.28, twist=-0.35, head_tilt=0.25, build="heavy")
    sh = f.J["shoulderL"]
    el = sh + rot(f, (0.7, -1.6, -3.3))
    wr = el + rot(f, (-2.4, -2.3, 0.6))
    fa = unit(wr - el)
    f.arm(L, el, wr, "fist", palm=(0, 1, 0), fwd=fa)
    n = unit(rot(f, (0.15, -1, 0.05)))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-1.4, -6.0, -0.6)), rot(f, (0.05, -1, 0)), (0, 0, -1), "grip",
               pole=(-1, 0.3, -0.6))
    mr_pistol(sc, f.J["gripR"], unit(f.J["gripaxisR"]) * -1 if f.J["gripaxisR"][2] < 0 else f.J["gripaxisR"],
              rot(f, (0.05, -1, 0)))
    finish(sc, f, 10, armour_kw=dict(elbows=True), web_kw=dict(pouches=2))
    sc_c = el + (wr - el) * 0.5 + rot(f, (0.6, 0, -1.6))
    # the shield's back face sits clear in front of the fist (the forearm angles toward it), so nothing pokes through
    lead = max(np.dot(wr - sc_c, n), np.dot(el - sc_c, n))
    sc_c = sc_c + n * (lead + 1.0)
    riot_shield(sc, sc_c, n, w=4.0, h=6.6)   # full-length body shield
    for t in (0.2, 0.6):  # arm straps / grip brackets from the forearm to the shield's back
        p = el + (wr - el) * t
        sc.capsule(p, p + n * (np.dot(sc_c - p, n) - 0.05), 0.25, None, M["BLACK"], k=0.08)
    sc.capsule(wr, wr + n * (np.dot(sc_c - wr, n) - 0.05), 0.2, None, M["BLACK"], k=0.06)  # grip bar at the fist
    return f


def ma_scout(sc):
    """Sprinting, back foot kicked up off the ground, SMG held across the chest."""
    RUN = (((-2.0, 2.4, 10.4), (-2.2, 5.8, 7.6), (-0.2, -0.4, -1)), ((2.0, -3.2, 10.8), (2.2, -3.8, 4.1), (0.2, -1, 0)))
    f = marine(sc, 11, RUN, drop=0.7, lean=0.32, twist=-0.4, head_turn=0.3, head_tilt=0.1, lifted=R, build="avg")
    P0 = f.t(0.2, -2.8, 21.4)
    d, u = unit(rot(f, (0.6, -0.8, 0.25))), np.array([0, 0, 1.0])
    hold(f, P0, d, u, fore=2.2 * WS, poleR=(-1, 0.2, -1), poleL=(1, -0.2, -1))
    mr_smg(sc, P0, d, u)
    finish(sc, f, 11, cap="patrol", paint=True, rolled=True, web_kw=dict(pouches=2, canteen=True))
    return f


def mr_shotgun_marine(sc):
    """Close-quarters pointman lunging in, pump shotgun fired from the hip."""
    f = marine(sc, 12, LUNGE, drop=1.8, lean=0.2, twist=-0.6, head_tilt=0.15, build="muscular")
    P0, d, u = hip_ready(f, pitch=0.02)
    P0 = P0 + rot(f, (0.2, 0.0, 0.8))
    hold(f, P0, d, u, fore=3.0 * WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
    mr_shotgun(sc, P0, d, u)
    muzzle_flash(sc, P0 + (d * 5.8 + u * 0.12) * WS, d, 12)
    finish(sc, f, 12, armour_kw=dict(elbows=True), rolled=True, paint=True)
    for i in range(5):  # shell bandolier across the plate
        q = sc.surface(f.t(-1.2 + 0.6 * i, -5, 20.4 + 0.35 * i), rot(f, (0, -1, 0)))
        if q is not None:
            sc.capsule(q + (0, 0, -0.3), q + (0, 0, 0.3), 0.16, None, "#a8281e", k=0.02)
    return f


# ---------------------------------------------------------------- psycho, axe, sniper, ghillie
SCLERA, TEETH, BLOOD, BARK = "#efe8d8", "#e2d8bc", "#6a1810", "#4a3a28"
STRIPS = (M["OLIVE"], M["BROWN"], M["TAN"], "#4a5a2a", "#5f5a3a", "#6b6a3e")  # ghillie jute, marine palette
LEAF = ("#4f6a2e", "#5d7a33", "#46602a")
STEEL, STEEL_LT = "#7a7e80", "#b4b8b8"


def grip_on(f, side, grip, h, n_hint, pole=None, style="grip"):
    """Close a hand round a shaft running along h through `grip` (thumb side toward +h), palm toward n_hint."""
    h = unit(h)
    n = unit(np.asarray(n_hint, float) - h * np.dot(n_hint, h))
    fwd = np.cross(n, h) if side == R else np.cross(h, n)
    place_hand(f, side, grip, fwd, n, style, pole=pole)
    return h


def on_head(sc, f, pts, colour, radii, mat=None, sink=0.03, k=0.03):
    """Chain laid on the head's surface: each head-space point is probed in from outside."""
    c = f.J["head"]
    q = []
    for p in pts:
        d = unit(f.hp(*p) - c)
        hit = sc.surface(c + d * 4.5, -d, reach=4.5)
        if hit is not None:
            q.append(hit - d * sink)
    if len(q) >= 2:
        sc.chain(q, list(radii)[:len(q)], colour, k=k, mat=mat)
    return q


def mr_long_rifle(sc, P0, d, u, feet=None, wrap=None, seed=0):
    """Bolt-action heavy sniper rifle: skeleton stock with cheek riser, long fluted barrel, slotted muzzle brake,
    fat scope. feet: two ground points for the bipod (else folded). wrap: 'down' vector -> jute strips + tassels."""
    d, u, v = frame(d, u)
    ax, G, GL, PO = (v, d), M["GUN"], M["GUN_LT"], M["POLY"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.24, 0.22, PO, k=0.05)                                   # grip
    sc.box(P0 + d * 0.5, (0.34, 1.5, 0.46), 0.1, G, axes=ax, k=0.05, sharp=1.0)                       # receiver
    sc.box(P0 - d * 1.2 - u * 0.15, (0.28, 0.5, 0.38), 0.1, PO, axes=ax, k=0.08)                       # stock neck
    sc.box(P0 - d * 2.4 - u * 0.3, (0.3, 0.9, 0.55), 0.15, PO, axes=ax, k=0.1)                         # stock
    sc.box(P0 - d * 1.9 + u * 0.32, (0.26, 0.8, 0.16), 0.08, PO, axes=ax, k=0.05)                      # cheek riser
    sc.box(P0 - d * 3.35 - u * 0.3, (0.33, 0.1, 0.68), 0.05, GL, axes=ax, k=0.03)                      # butt pad
    sc.box(P0 + d * 0.8 - u * 0.75, (0.2, 0.32, 0.5), 0.05, G, axes=(v, unit(d - u * 0.1)), k=0.03)   # magazine
    sc.capsule(P0 - d * 0.1 + u * 0.1, P0 - d * 0.1 - v * 0.75 - u * 0.1, 0.09, None, GL, k=0.02)     # bolt handle
    sc.sphere(P0 - d * 0.1 - v * 0.8 - u * 0.12, 0.2, GL, k=0.02)
    sc.box(P0 + d * 2.9 - u * 0.12, (0.34, 1.6, 0.38), 0.12, PO, axes=ax, k=0.05)                     # forend
    sc.capsule(P0 + d * 1.5, P0 + d * 8.6, 0.21, 0.17, G, k=0.03, sharp=1.0)                           # barrel
    sc.cylinder(P0 + d * 8.95, d, 0.32, 0.42, 0.08, GL, k=0.03)                                        # muzzle brake
    for s_ in (-1, 1):
        sc.box(P0 + d * 8.95 + v * s_ * 0.32, (0.08, 0.12, 0.14), 0.02, None, axes=ax, op="s", k=0.02)
    S = P0 + u * 1.05                                                                                   # scope
    sc.capsule(S - d * 0.5, S + d * 2.2, 0.28, None, M["ARMOR"], k=0.03)
    sc.capsule(S + d * 2.2, S + d * 3.0, 0.3, 0.42, M["ARMOR"], k=0.04)
    sc.capsule(S - d * 0.5, S - d * 1.0, 0.28, 0.34, M["ARMOR"], k=0.04)
    sc.cylinder(S + d * 1.0 + u * 0.32, u, 0.16, 0.12, 0.03, M["ARMOR_LT"], k=0.02)                   # turrets
    sc.cylinder(S + d * 1.0 + v * 0.32, v, 0.16, 0.12, 0.03, M["ARMOR_LT"], k=0.02)
    sc.sphere(S + d * 3.0, 0.32, M["LENS"], k=0.02, mat="glow")
    for t in (0.0, 1.6):  # rings
        sc.box(P0 + d * t + u * 0.6, (0.2, 0.18, 0.5), 0.05, G, axes=ax, k=0.03)
    hinge = P0 + d * 4.2 - u * 0.4
    sc.box(hinge, (0.3, 0.25, 0.2), 0.05, G, axes=ax, k=0.03)
    for s_, ft in zip((-1, 1), feet if feet is not None else (None, None)):
        end = hinge + d * 2.2 - u * 0.15 + v * s_ * 0.25 if ft is None else np.asarray(ft, float)
        sc.capsule(hinge + v * s_ * 0.2, end, 0.12, 0.11, G, k=0.02)
        if ft is not None:
            sc.sphere(end, 0.2, M["BLACK"], k=0.03)
    if wrap is not None:  # jute strips wound round and hanging off the barrel, scope and stock
        rng = np.random.default_rng(seed + 77)
        down = unit(np.asarray(wrap, float))
        for i, t in enumerate(np.linspace(1.8, 7.6, 7)):
            sc.torus(P0 + d * t, d, 0.24, 0.13, colour=STRIPS[i % len(STRIPS)], k=0.04)
        for i in range(16):
            t = rng.uniform(-2.8, 7.4)
            base_ = P0 + d * t + (u * 1.3 if -0.4 < t < 2.2 and i % 2 else -down * 0.0)
            side = v * rng.uniform(-0.25, 0.25)
            ln = rng.uniform(0.7, 1.3)
            sc.chain([base_ + side, base_ + side + down * ln * 0.5 + d * rng.uniform(-0.2, 0.2),
                      base_ + side * 1.6 + down * ln + d * rng.uniform(-0.35, 0.35)],
                     [0.17, 0.15, 0.13], STRIPS[i % len(STRIPS)], k=0.04)


def ma_psycho(sc):
    """Psi-trooper whose dampener helmet is failing: staggering, doubled over and twisting, head wrenched over
    to one shoulder, heel of one hand ground into his temple and the other clawing at the cracked cap. Eyes wide,
    teeth bared, temple veins standing out, nosebleed; the cap is forced up off his skull and electric-blue wisps
    squeeze out from under its rim all round.
    His rifle lies dropped at his feet."""
    STAGGER = (((-3.4, -0.6, 9.6), (-4.6, 0.6, 4.2), (-0.6, -1, 0)), ((1.6, -2.6, 9.2), (2.6, -1.2, 4.1), (0.5, -1, 0)))
    seed = 13
    f = marine(sc, seed, STAGGER, drop=1.2, lean=0.3, twist=0.3, head_turn=-0.4, head_tilt=-0.18, build="avg")
    sc.material("glow", *WISPS)
    skin = f.skin
    hp, hc = f.hp, f.J["head"]
    fw_h = unit(hp(0, -1, 0) - hc)
    roll, piv = -0.5, hp(0, 0.2, -1.2)   # head wrenched over toward the left shoulder
    hr = lambda x, y, z: rot_point(hp(x, y, z), fw_h, roll, piv)  # noqa: E731
    hrd = lambda x, y, z: rot_point(hp(x, y, z), fw_h, roll, piv) - rot_point(hc, fw_h, roll, piv)  # noqa: E731
    with sc.rotated(fw_h, roll, pivot=piv):
        f.head()
        hn = unit(hp(0, 0, 1) - hc)
        hx = unit(hp(1, 0, 0) - hc)
        with sc.dense(2.0):
            for s_ in (-1, 1):  # brows knotted up in the middle, in agony
                sc.capsule(hp(s_ * 0.16, -1.6, 0.66), hp(s_ * 0.98, -1.38, 0.36), 0.14, 0.1, HAIRS[seed % 6],
                           sharp=0.97, k=0.08)
                sc.ellipsoid(hp(s_ * 0.52, -1.47, 0.02), (0.29, 0.13, 0.23), SCLERA, axes=(hx, fw_h), sharp=0.97,
                             k=0.03)  # eyes staring wide, whites all round
            sc.ellipsoid(hp(0, -1.74, -1.02), (0.56, 0.32, 0.26), None, axes=(hx, fw_h), op="s", k=0.05)  # grimace
            sc.ellipsoid(hp(0, -1.38, -1.02), (0.5, 0.25, 0.22), "#3a1210", axes=(hx, fw_h), k=0.04)
            sc.box(hp(0, -1.52, -1.02), (0.46, 0.1, 0.17), 0.06, TEETH, axes=(hx, fw_h), sharp=0.97, k=0.03)
            sc.box(hp(0, -1.62, -1.02), (0.6, 0.12, 0.022), 0.01, None, axes=(hx, fw_h), op="s", k=0.01)  # clench
            for s_ in (-1, 1):  # neck-cords strain at the corners of the mouth
                sc.capsule(hp(s_ * 0.55, -1.45, -1.05), hp(s_ * 0.85, -0.9, -1.55), 0.13, 0.1, skin, k=0.12)
        with sc.detail(0.06):
            for s_ in (-1, 1):  # pinprick pupils
                c = sc.surface(hp(s_ * 0.52, -3.5, 0.02), -fw_h)
                if c is not None:
                    sc.point(c, "#1a0a14", mat="gloss")
        vein = shade(skin, 0.68)
        for s_ in (-1, 1):  # temple veins standing out (they disappear under the cap)
            on_head(sc, f, [(s_ * 1.0, -1.25, 0.15), (s_ * 1.2, -0.95, 0.45), (s_ * 1.3, -0.6, 0.55),
                            (s_ * 1.32, -0.3, 0.85)], vein, (0.12, 0.12, 0.11, 0.1), sink=0.04)
            on_head(sc, f, [(s_ * 1.2, -0.95, 0.45), (s_ * 1.05, -1.05, 0.8)], vein, (0.11, 0.1), sink=0.04)
        on_head(sc, f, [(0.12, -1.85, -0.55), (0.2, -1.8, -0.75), (0.16, -1.7, -0.95)], BLOOD, (0.11, 0.1, 0.09))
        # the psi-dampener: armoured skullcap and emitter circlet, forced up off the skull by the power pushing
        # out from under its rim
        cn = unit(hp(0, -0.35, 1) - hc)
        lift = 0.32
        with sc.dense(1.6):
            sc.ellipsoid(hp(0, 0.2, 0.6 + lift), (1.75, 1.98, 1.62), M["ARMOR"], k=0.15, sharp=0.95,
                         clip=(-cn, hp(0, 0, 0.72 + lift)), clipk=0.08)
            sc.torus(hp(0, 0.2, 0.85 + lift), cn, 1.82, 0.2, Rv=2.04, colour=M["GUN_LT"], k=0.08)
            # light leaking through the gap between rim and skull
            for k_ in range(4):  # glow pressed onto the skull all round, just under the rim
                arc = [(1.75 * np.cos(a_), 0.15 + 1.95 * np.sin(a_), 0.85)
                       for a_ in np.linspace(k_ * np.pi / 2, (k_ + 1) * np.pi / 2, 6)]
                on_head(sc, f, arc, WISPS[3], (0.2,) * 6, mat="glow", sink=0.08)
            for i, a_ in enumerate(np.linspace(0, 2 * np.pi, 7, endpoint=False)):
                p = hp(1.86 * np.cos(a_), 0.2 + 2.06 * np.sin(a_), 0.85 + lift)
                nn = unit(p - hc)
                sc.cylinder(p + nn * 0.1, nn, 0.24, 0.16, 0.05, M["ARMOR_LT"], k=0.03)
                if i % 3:
                    sc.sphere(p + nn * 0.26, 0.15, WISPS[1] if i != 2 else M["BLACK"], k=0.02, mat="glow" if i != 2 else None)
            for i, path in enumerate((
                    [(1.1, -0.6, 1.6), (0.6, -0.3, 1.95), (0.3, 0.2, 2.05), (-0.2, 0.5, 1.95), (-0.6, 1.0, 1.7)],
                    [(1.3, -0.4, 1.4), (1.55, 0.3, 1.3), (1.4, 0.9, 1.25), (1.5, 1.5, 0.9)],
                    [(1.2, -0.7, 1.3), (0.9, -1.4, 1.05), (0.4, -1.55, 1.1)])):
                on_head(sc, f, path, WISPS[(i * 2) % len(WISPS)], (0.14, 0.13, 0.12, 0.12, 0.12), mat="glow",
                        sink=0.06)  # cracks
            rng = np.random.default_rng(seed)
            for i, a_ in enumerate(np.linspace(0, 2 * np.pi, 11, endpoint=False) + 0.3):
                # wisps squeezing out from under the rim all round, curling outward and up
                p = hp(1.72 * np.cos(a_), 0.2 + 1.92 * np.sin(a_), 0.8)
                o = unit(p - hp(0, 0.2, 0.8))
                dp = unit(p - hc)
                hit = sc.surface(hc + dp * 4.5, -dp, reach=4.5)  # root each wisp on the skull / rim itself
                if hit is None:
                    continue
                p = hit - dp * 0.08
                front = np.sin(a_) < -0.6   # keep the face readable: shorter wisps over the brow
                dd = unit(o * 1.2 + hn * rng.uniform(0.2, 0.9) + rng.normal(0, 0.2, 3))
                ln = rng.uniform(1.4, 2.0) if front else rng.uniform(2.2, 3.6)
                wisp(sc, p, p + dd * ln, WISPS[i % len(WISPS)], seed=130 + i, curl=0.5, r0=0.17, r1=0.11)
            on_head(sc, f, [(1.35, -0.75, 1.05), (1.45, -0.8, 0.55), (1.4, -0.75, 0.1), (1.35, -0.85, -0.3)], WISPS[2],
                    (0.13, 0.12, 0.12, 0.1), mat="glow")  # light running down the temple like fluid
    J_head = rot_point(hc, fw_h, roll, piv)
    # hands: right heel of the palm ground into the temple, left fingers clawing the split cap
    hs = 1.0
    n1 = -unit(hrd(1, 0, 0))
    T = hr(-1.5, -0.6, -0.75)
    fw1 = unit(hrd(0, -0.3, 1))
    place_hand(f, R, T - n1 * 0.22 + fw1 * 0.95 * hs, fw1, n1, "relaxed", pole=(-1, -0.6, 0))
    T2 = hr(1.75, -0.15, 0.25)
    n2 = -unit(hrd(1, 0, 0))
    fw2 = unit(hrd(0, -0.45, 1))
    place_hand(f, L, T2 - n2 * 0.3 + fw2 * 0.95 * hs, fw2, n2, "relaxed", pole=(1, -0.6, 0.3))
    sleeves(sc, f)
    camo(sc, f, seed)
    armour(sc, f)
    webbing(sc, f, pouches=2, grenades=1)
    b = f.t(0, 2.6, 21.8)  # dampener power pack on the back, its lamp flickering
    sc.box(b, (1.3, 0.8, 1.5), 0.25, M["ARMOR"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.2)
    sc.sphere(b + rot(f, (0.6, 0.75, 0.9)), 0.22, M["LENS"], k=0.02, mat="glow")  # red, like the squad's lenses
    for s_ in (-1, 1):
        cs = hr(s_ * 0.9, 1.6, 0.6)
        sc.chain([cs, cs + rot(f, (0, 0.9, -1.2)), b + rot(f, (s_ * 0.7, 0.3, 1.4))], [0.13, 0.13, 0.13], M["BLACK"],
                 k=0.05)
    with sc.part("base"):  # the rifle he dropped
        mr_rifle(sc, np.array([-2.4, -5.6, 3.45]), unit((0.94, 0.33, 0)), unit((-0.33, 0.94, 0)))
    for k_ in ("head",):
        f.J[k_] = J_head
    return f


def axe_head(sc, c, h, b, kind="tomahawk"):
    """Blade at c on a haft along h, cutting edge toward b."""
    h, b = unit(h), unit(b)
    b = unit(b - h * np.dot(b, h))
    if kind == "tomahawk":
        sc.cylinder(c, h, 0.32, 0.45, 0.08, M["GUN"], k=0.03)
        sc.box(c + b * 0.85, (0.75, 0.42, 0.09), 0.05, M["GUN"], axes=(b, h), k=0.04, sharp=1.0)
        sc.box(c + b * 1.55, (0.22, 0.75, 0.08), 0.04, STEEL_LT, axes=(b, h), k=0.04, sharp=1.0, mat="metal")
        sc.capsule(c - b * 0.2, c - b * 1.15 + h * 0.15, 0.2, 0.07, M["GUN"], k=0.03)   # back spike
    else:  # machete-axe: long cleaver whose tip swells into an axe belly
        sc.box(c + h * 0.15, (0.3, 0.15, 0.55), 0.05, M["GUN"], axes=(b, h), k=0.03)     # guard
        sc.box(c + h * 2.3 + b * 0.1, (0.42, 2.0, 0.07), 0.03, STEEL, axes=(b, h), k=0.03, sharp=1.0, mat="metal")
        sc.box(c + h * 3.65 + b * 0.55, (0.62, 0.85, 0.07), 0.05, STEEL, axes=(b, h), k=0.08, sharp=1.0,
               mat="metal", clip=(unit(h + b * 0.8), c + h * 4.25 + b * 0.6))
        sc.capsule(c + h * 0.5 + b * 0.5, c + h * 4.2 + b * 1.08, 0.07, None, STEEL_LT, k=0.03, mat="metal")  # edge


def ma_axe(sc):
    """Berserker who lost his helmet: war-painted and screaming mid-charge, a tomahawk cocked high behind his
    head, a heavy machete-axe flung out wide in the other fist, bloodied."""
    seed = 14
    f = marine(sc, seed, LUNGE, drop=1.9, lean=0.32, twist=-0.5, head_turn=0.3, head_tilt=-0.22, build="muscular")
    hcol = HAIRS[seed % 6]
    sh = f.J["shoulderR"]
    hT = grip_on(f, R, sh + rot(f, (-0.9, 1.1, 6.4)), rot(f, (0.25, 0.85, 0.45)), rot(f, (1, -0.4, 0)),
                 pole=rot(f, (-1, 0.3, -0.2)))
    gT = f.J["gripR"]
    sc.capsule(gT - hT * 0.7, gT + hT * 4.4, 0.21, 0.19, BARK, k=0.03, noise=(0.03, 8, 1))
    sc.torus(gT - hT * 0.55, hT, 0.22, 0.09, colour=M["BLACK"], k=0.02)
    bT = rot(f, (0, -0.3, 1))
    axe_head(sc, gT + hT * 3.9, hT, bT, "tomahawk")
    hM = grip_on(f, L, f.J["shoulderL"] + np.array([3.0, -2.6, -2.6]), (1, -0.3, -0.35), (0, 0.2, 1),
                 pole=(0.4, 1, -0.8))
    gM = f.J["gripL"]
    sc.capsule(gM - hM * 0.9, gM + hM * 0.2, 0.25, 0.25, M["BLACK"], k=0.03)
    axe_head(sc, gM + hM * 0.3, hM, (0, 0, -1), "machete")
    rng = np.random.default_rng(seed)
    for i in range(14):  # blood on the edges
        t = rng.uniform(0.8, 4.0)
        bb = unit(np.array([0, 0, -1.0]) - hM * np.dot((0, 0, -1.0), hM))
        q = sc.surface(gM + hM * t + bb * 2.0 + np.cross(hM, bb) * 0.5, -np.cross(hM, bb), reach=2)
        if q is not None:
            sc.point(q, BLOOD, mat="gloss")
    sleeves(sc, f, rolled=True)
    camo(sc, f, seed)
    armour(sc, f, collar=False)
    webbing(sc, f, pouches=2, canteen=False, grenades=2)
    f.head()
    f.hair("short", hcol)
    hp, hc = f.hp, f.J["head"]
    fw_h, hx = unit(hp(0, -1, 0) - hc), unit(hp(1, 0, 0) - hc)
    with sc.dense(2.0):
        for s_ in (-1, 1):  # brows crushed down in fury
            sc.capsule(hp(s_ * 0.15, -1.62, 0.38), hp(s_ * 0.95, -1.4, 0.6), 0.15, 0.1, hcol, sharp=0.97, k=0.08)
        sc.ellipsoid(hp(0, -1.7, -1.15), (0.5, 0.45, 0.5), None, axes=(hx, fw_h), op="s", k=0.05)   # scream
        sc.ellipsoid(hp(0, -1.2, -1.15), (0.46, 0.3, 0.45), "#2a0c0a", axes=(hx, fw_h), sharp=0.97, k=0.03)
        sc.box(hp(0, -1.38, -0.8), (0.34, 0.08, 0.05), 0.03, TEETH, axes=(hx, fw_h), sharp=0.97, k=0.02)
        sc.box(hp(0, -1.34, -1.52), (0.28, 0.08, 0.05), 0.03, TEETH, axes=(hx, fw_h), sharp=0.97, k=0.02)
        hn = unit(hp(0, 0, 1) - hc)  # sweat-rag tied round the brow, tails streaming
        sc.torus(hp(0, 0.05, 0.62), unit(hp(0, -0.2, 1) - hc), 1.48, 0.17, Rv=1.72, colour=M["ARMOR_LT"], k=0.1)
        kn = hp(0.25, 1.72, 0.62)
        sc.sphere(kn, 0.3, M["ARMOR_LT"], k=0.08)
        for s_ in (-1, 1):
            sc.chain([kn, kn + rot(f, (s_ * 0.4, 1.0, -0.2)), kn + rot(f, (s_ * 0.8, 2.0, 0.1))], [0.2, 0.16, 0.13],
                     M["ARMOR_LT"], k=0.05)
    face_paint(sc, f)
    for s_ in (-1, 1):  # vertical war stripes through the eyes
        for z in np.arange(-0.8, 0.75, 0.12):
            q = sc.surface(hp(s_ * 0.52, -4, z), fw_h, reach=5)
            if q is not None:
                sc.point(q, M["BLACK"], mat="matte")
    return f


def boonie(sc, f, seed):
    hp, hc = f.hp, f.J["head"]
    rng = np.random.default_rng(seed + 9)
    with sc.dense(1.5):
        hn = unit(hp(0, 0, 1) - hc)
        sc.ellipsoid(hp(0, 0.25, 0.85), (2.0, 2.35, 1.62), M["OLIVE"], k=0.2, sharp=0.95, clip=(-hn, hp(0, 0, 0.3)))
        sc.torus(hp(0, 0.25, 0.55), hn, 2.0, 0.16, Rv=2.35, colour=M["BROWN"], k=0.05)  # band
        sc.brim(hp(0, 0.2, 0.36), 3.2, 0.09, droop=0.05, wave=0.18, phase=0.7, colour=M["OLIVE"], k=0.15)
        nf = hp(0, 0.6, 0.36)
        sc.cone(nf[0], nf[1], nf[2] - 1.1, nf[2] + 0.05, 1.85, 1.75, M["OLIVE"], k=0.15, shell=0.12,
                clip=(unit(hp(0, -1, 0) - hc), hp(0, 0.6, 0)))  # cloth neck flap over the nape
        for i in range(22):
            a = rng.uniform(0, 2 * np.pi); z = rng.uniform(0.6, 1.8)
            d = unit(hp(np.cos(a), np.sin(a), z * 0.6) - hc)
            q = sc.surface(hc + d * 4, -d, reach=4)
            if q is not None and np.dot(q - hp(0, 0.2, 0.36), hn) > 0.15:  # only on the hat, never the skull below
                u_, v_ = perp_frame(d)
                for x in np.arange(-0.3, 0.31, 0.12):
                    for y in np.arange(-0.2, 0.21, 0.12):
                        sc.point(q + u_ * x + v_ * y + d * 0.03, (M["BROWN"], M["BLACK"], M["TAN"])[i % 3], mat="matte")
        for s_ in (-1, 1):
            sc.capsule(hp(s_ * 1.8, 0.1, 0.4), hp(s_ * 0.9, -0.6, -1.95), 0.08, None, M["BLACK"], k=0.02)  # chin strap


def ma_sniper(sc):
    """Sitting braced on a fallen log, knees up and elbows on them, a long heavy bolt-action rifle laid along the
    line of the yawed legs, cheek on the riser; boonie hat, face paint."""
    seed = 15
    SIT = (((-3.8, -4.6, 9.4), (-5.2, -6.2, 4.1), (-0.6, -0.8, 0)), ((-0.2, -5.0, 9.6), (-1.2, -6.9, 4.1), (-0.3, -1, 0)))
    f = marine(sc, seed, SIT, drop=10.3, lean=0.3, twist=-0.62, head_turn=0.05, head_tilt=0.22, build="avg",
               female=True)
    with sc.part("base"):  # mossy fallen log under the seat
        sc.capsule((-5.5, 1.8, 4.1), (5.6, 0.4, 4.3), 1.45, 1.3, BARK, k=0.2, noise=(0.06, 5, 1))
        sc.cylinder((5.6, 0.4, 4.3), (1, -0.13, 0), 1.0, 0.2, 0.1, "#7a6040", k=0.1)
        for p, r in (((-2.5, 1.5, 5.4), 0.6), ((3.2, 0.7, 5.5), 0.5), ((-4.6, 1.7, 5.2), 0.45)):
            sc.ellipsoid(p, (r * 1.6, r, 0.3), LEAF[0], k=0.2, noise=(0.05, 6, 0))
    P0, d, u = shouldered(f, pitch=0.0)
    hold(f, P0, d, u, fore=3.6, poleR=(-0.4, 0.2, -1), poleL=(0.5, -0.2, -1))
    mr_long_rifle(sc, P0, d, u)
    sleeves(sc, f, rolled=True)
    camo(sc, f, seed)
    armour(sc, f)
    webbing(sc, f, pouches=2, canteen=True)
    f.head()
    f.brows(HAIRS[seed % 6], 0.9)
    boonie(sc, f, seed)
    face_paint(sc, f)
    return f


def ma_ghillie(sc):
    """Ghillie sniper prone on an oversized base, propped on the elbows behind a strip-wrapped rifle on its bipod,
    one knee drawn up; the whole back is a shag of jute strips and jungle sprigs, the hood hanging round the face."""
    seed = 16
    materials(sc)
    marine_base(sc, seed, radius=12.5)
    skin = SKINS[seed % len(SKINS)]
    a, yaw = 1.3, -0.85
    c_, s_ = np.cos(a), np.sin(a)
    Rm = np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]])
    q_pel = np.array([0, 0.1, 16.9])
    P = np.array([0, 1.0, 4.6])  # where the pelvis lands (pre-yaw world)
    A = (np.eye(3) - Rm)[1:, 1:]
    pv = np.zeros(3)
    pv[1:] = np.linalg.solve(A, (P - Rm @ q_pel)[1:])
    W = lambda p: pv + Rm @ (np.asarray(p, float) - pv)  # noqa: E731
    B = lambda p: pv + Rm.T @ (np.asarray(p, float) - pv)  # noqa: E731
    Bd = lambda v: Rm.T @ np.asarray(v, float)  # noqa: E731
    with sc.rotated((0, 0, 1), yaw):
        with sc.rotated((1, 0, 0), a, pivot=pv):
            f = Figure(sc, skin, build="avg", drop=0.0, head_tilt=-1.05, head_turn=-0.12)
            f._seed = seed
            hR, hL = W(f.J["hipR"]), W(f.J["hipL"])
            knR = hR + np.array([-4.6, 4.2, 0]); knR[2] = 3.85
            anR = knR + np.array([2.4, 4.8, 0]); anR[2] = 4.0
            knL = hL + np.array([1.4, 5.9, 0]); knL[2] = 3.85
            anL = knL + np.array([1.3, 5.0, 0]); anL[2] = 4.1
            toes = {R: unit((-0.7, 0.7, -0.15)), L: unit((0.7, 0.7, -0.15))}  # feet splayed, lying on their sides
            for sd, kn, an in ((R, knR, anR), (L, knL, anL)):
                f.leg(sd, B(kn), B(an), foot=Bd(toes[sd]), grounded=False)
            f.trousers(M["OLIVE"], thick=0.26)
            for sd in (R, L):
                kn, an = f.J["knee" + sd], f.J["ankle" + sd]
                fd = Bd(toes[sd])
                up = unit(kn - an)
                sc.capsule(an - up * 0.3, an + (kn - an) * 0.45, 0.62, 0.72, M["BOOT"], sharp=0.9, k=0.3)
                sc.torus(an + (kn - an) * 0.45, up, 0.74, 0.2, colour=M["OLIVE"], k=0.1)
                sc.ellipsoid(an + fd * 0.6 - up * 0.2, (0.68, 1.2, 0.58), M["BOOT"],
                             axes=(unit(np.cross(fd, up)), fd), k=0.3, sharp=0.9)
            f.torso(chest=False)
            f.shirt(M["OLIVE"], thick=0.22)
            # rifle: butt in the shoulder pocket, scope in front of the right eye, bipod on the ground
            u_w = np.array([0, 0, 1.0])
            butt = W(f.J["shoulderR"] + np.array([0.9, -0.8, -0.1])) + u_w * 0.3
            eye = W(f.hp(-0.52, -1.62, 0.0)) + np.array([0, -0.9, 0]) - u_w * 1.05
            d_w = unit(eye - butt)
            P0_w = butt + d_w * 3.35
            v_w = unit(np.cross(d_w, u_w))
            hinge = P0_w + d_w * 4.2 - u_w * 0.4
            feet = [B(np.array([*(hinge + d_w * 0.6 + v_w * s * 1.0)[:2], 3.15])) for s in (-1, 1)]
            P0, d, u = B(P0_w), Bd(d_w), Bd(u_w)
            hold(f, P0, d, u, fore=3.2, poleR=Bd((-1, 0.2, -1.2)), poleL=Bd((1, 0.2, -1.2)))
            mr_long_rifle(sc, P0, d, u, feet=feet, wrap=Bd((0, 0, -1)), seed=seed)
            sleeves(sc, f)
            camo(sc, f, seed, n=40)
            webbing(sc, f, pouches=2, canteen=True)
            f.head()
            f.brows(HAIRS[seed % 6], 1.0)
            face_paint(sc, f)
            hp, hc = f.hp, f.J["head"]
            fw_h = unit(hp(0, -1, 0) - hc)
            for c, r in ((f.t(0, 0.9, 21.5), (2.7, 1.7, 3.6)), (f.t(0, 0.9, 17.2), (2.5, 1.6, 2.2))):  # shag mantle
                sc.ellipsoid(c, r, STRIPS[5], k=0.4, sharp=0.8, noise=(0.18, 3.5, 1))
            for sd in (R, L):
                hip_, kn_ = f.J["hip" + sd], f.J["knee" + sd]
                sc.capsule(hip_ + (0, 0.5, 0), kn_ + (kn_ - hip_) * -0.1 + Bd((0, 0, 0.5)), 1.45, 1.05, STRIPS[5],
                           k=0.4, sharp=0.8, noise=(0.15, 3.5, 1))
            with sc.dense(1.4):  # hood: a jute-covered cap open at the face
                sc.ellipsoid(hp(0, 0.35, 0.35), (1.85, 2.05, 2.0), STRIPS[4], k=0.2, sharp=0.9,
                             clip=(fw_h, hp(0, -1.05, 0)), noise=(0.05, 8, 1))
        J = {k_: W(v_) for k_, v_ in f.J.items() if np.ndim(v_) == 1 and len(v_) == 3}
        # the ghillie shag: strips laid over everything that faces the sky, trailing back toward the feet
        rng = np.random.default_rng(seed)
        segs = [("pelvis", "neck", 1.9, 70), ("neck", "head", 1.3, 26), ("hipR", "kneeR", 1.1, 26),
                ("kneeR", "ankleR", 0.9, 18), ("hipL", "kneeL", 1.1, 26), ("kneeL", "ankleL", 0.9, 18),
                ("shoulderR", "elbowR", 0.9, 14), ("shoulderL", "elbowL", 0.9, 14),
                ("elbowR", "wristR", 0.6, 6), ("elbowL", "wristL", 0.6, 6)]
        back = np.array([0, 1.0, 0])
        for a_, b_, w_, n_ in segs:
            for i in range(n_):
                t = rng.uniform(-0.05, 1.0)
                p = J[a_] + (J[b_] - J[a_]) * t + np.array([rng.uniform(-w_, w_), rng.uniform(-0.5, 0.5), 0])
                q = sc.surface(p + np.array([0, 0, 4.5]), (0, 0, -1), reach=6)
                if q is None or q[2] < 3.6:
                    continue
                if a_ == "neck" and np.dot(q - J["head"], W(fw_h + pv) - W(pv)) > 0.6:
                    continue  # keep the face clear
                bk = unit(back + np.array([rng.uniform(-0.6, 0.6), rng.uniform(-0.3, 0.3), 0]))
                ln = rng.uniform(1.4, 2.6)
                p1 = q + bk * ln * 0.5 + np.array([0, 0, 0.05])
                p2 = q + bk * ln + np.array([rng.uniform(-0.4, 0.4), 0, -rng.uniform(0.3, 1.0)])
                p2[2] = max(p2[2], 3.25)
                sc.chain([q - np.array([0, 0, 0.14]), p1, p2], [0.26, 0.21, 0.15], STRIPS[i % len(STRIPS)], k=0.06)
        for i in range(16):  # sprigs of jungle stuck into the netting
            a_, b_ = (("pelvis", "neck"), ("hipL", "kneeL"), ("hipR", "kneeR"), ("neck", "head"))[i % 4]
            p = J[a_] + (J[b_] - J[a_]) * rng.uniform(0.1, 0.9) + np.array([rng.uniform(-1, 1), 0, 0])
            q = sc.surface(p + np.array([0, 0, 4.5]), (0, 0, -1), reach=6)
            if q is None or q[2] < 3.6:
                continue
            ang = rng.uniform(0, 2 * np.pi)
            dd = unit((np.cos(ang) * 0.6, 0.5 + np.sin(ang) * 0.3, 0.8))
            stem = [q - dd * 0.15, q + dd * 0.9, q + dd * 1.8 + np.array([0, 0.3, -0.2])]
            sc.chain(stem, [0.13, 0.12, 0.12], shade(LEAF[0], 0.8), k=0.04)
            sd_ = unit(np.cross(dd, (0, 0, 1)))
            for j, t in enumerate((0.5, 1.0, 1.5)):
                c0 = q + dd * t
                for s in (-1, 1):
                    sc.ellipsoid(c0 + sd_ * s * 0.35, (0.38, 0.17, 0.06), LEAF[(i + j) % 3], axes=(sd_, dd), k=0.06)
        hcw = J["head"]
        for i in range(22):  # hood strips hanging round the head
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


CURSE, CURSE_DK, BONE, FLESH = "#5a0a12", "#2e0810", "#cbbb98", "#6a2a2a"


def on_limb(sc, a, b, path, colour, radii, mat=None, sink=0.04, up=(0, 0, 1)):
    """Chain laid on a limb's surface. path: (t along a->b, angle round the limb from its top side)."""
    ax = unit(b - a)
    top = unit(np.asarray(up, float) - ax * np.dot(up, ax))
    side = np.cross(ax, top)
    q = []
    for t, ang in path:
        d = top * np.cos(ang) + side * np.sin(ang)
        hit = sc.surface(a + (b - a) * t + d * 2.5, -d, reach=3.0)
        if hit is not None:
            q.append(hit - d * sink)
    if len(q) >= 2:
        sc.chain(q, list(radii)[:len(q)], colour, k=0.04, mat=mat)
    return q


def cursed_blade(sc, g, h, b, cam=(0, -1, 0), L=6.4):
    """Living sword through the fist at g: fleshy hilt and guard with bone hooks, a wavy blood-red blade with a
    vertebral spine of bone spurs, teeth along the edge, a glowing vein down the flat and an eye at its root.
    h: blade direction, b: cutting edge. Returns (guard centre, flat normal facing the camera)."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    s = np.cross(h, b)
    if np.dot(s, cam) < 0:
        s = -s
    sc.capsule(g - h * 0.95, g + h * 0.55, 0.25, 0.25, CURSE_DK, k=0.05, noise=(0.03, 9, 2))      # hilt
    sc.sphere(g - h * 1.15, 0.38, FLESH, k=0.08, noise=(0.04, 7, 0))                               # pommel knot
    gc = g + h * 0.7
    sc.capsule(gc - b * 1.0, gc + b * 1.0, 0.32, 0.32, FLESH, k=0.1, noise=(0.04, 7, 0))           # fleshy guard
    for e in (-1, 1):
        sc.capsule(gc + b * e * 0.95, gc + b * e * 1.25 + h * 0.75, 0.22, 0.07, BONE, k=0.05)      # bone hooks
    for i, t in enumerate(np.arange(0.9, L, 0.45)):
        w = 0.78 - 0.06 * t
        c = g + h * t + b * 0.14 * np.sin(t * 2.1)
        sc.box(c, (w, 0.3, 0.1), 0.05, CURSE, axes=(b, h), k=0.08, sharp=0.9, mat="gloss")
        if i % 2 == 0:  # vertebral spurs on the spine, teeth on the edge
            sc.capsule(c - b * (w - 0.05), c - b * (w + 0.4) - h * 0.2, 0.16, 0.07, BONE, k=0.05)
        sc.capsule(c + b * (w - 0.05), c + b * (w + 0.3) + h * 0.12, 0.13, 0.06, TEETH, k=0.03)
        if i % 2 == 1:  # rib ridges across both flats
            for f_ in (-1, 1):
                sc.capsule(c - b * (w - 0.1) + s * f_ * 0.08, c + b * (w - 0.2) + s * f_ * 0.08, 0.08, None,
                           CURSE_DK, k=0.04)
    tip = g + h * L
    sc.capsule(tip - h * 0.3, tip + h * 1.1 + b * 0.25, 0.32, 0.06, CURSE, k=0.08, mat="gloss")
    vein = [g + h * t + b * (0.14 * np.sin(t * 2.1) + 0.12 * np.sin(t * 5)) + s * 0.1 for t in np.arange(1.9, L, 0.5)]
    sc.chain(vein, [0.1] * len(vein), M["LENS"], k=0.03, mat="glow")
    e = g + h * 1.35 + s * 0.12  # the eye at the root of the blade, lidded in flesh
    sc.ellipsoid(e, (0.5, 0.36, 0.2), FLESH, axes=(h, b), k=0.08)
    sc.sphere(e + s * 0.12, 0.27, "#e6d890", k=0.03, mat="gloss")
    with sc.detail(0.05):
        q = sc.surface(e + s * 2, -s, reach=2.5)
        if q is not None:
            for dx in np.arange(-0.12, 0.13, 0.04):
                for dy in np.arange(-0.12, 0.13, 0.04):
                    if dx * dx + dy * dy < 0.0175:
                        sc.point(q + h * dx + b * dy, "#120406" if abs(dx) < 0.03 else M["LENS"], mat="glow")
    return gc, s


def ma_cursed_blade(sc):
    """Helpless in the sword's grip: the living blade has hauled her sword arm out and up in front of her and she
    stumbles after it, leaning back on her heels, her other hand clamped round her own wrist trying to drag it back,
    face turned away and teeth gritted. Swollen black veins burst the forearm guard open and run as blood tendrils
    into the fleshy hilt; the blade is wavy and blood-red, toothed and spined with bone, a glowing vein down the flat
    and an eye at its root, dripping onto the base."""
    seed = 17
    DRAG = (((-2.0, -3.2, 9.6), (-2.3, -5.4, 4.2), (-0.3, -1, 0.2)), ((2.4, 1.4, 9.4), (2.9, 3.6, 4.1), (0.4, -1, 0)))
    f = marine(sc, seed, DRAG, drop=1.1, lean=-0.34, twist=-0.6, head_turn=0.95, head_tilt=-0.3, build="avg",
               female=True)  # twisted after the blade, so her left shoulder comes round and the arm clears her chest
    h = unit((-0.3, -0.75, 0.6))  # the blade lunges up and out ahead of her, arm hauled straight after it
    grip_on(f, R, f.J["shoulderR"] + np.array([-1.3, -5.9, 0.6]), h, (0.9, 0.2, -0.3), pole=(-1, 0.3, -0.3))
    g = f.J["gripR"]
    gc, s_ = cursed_blade(sc, g, h, (0, -1, -0.3), L=7.6)
    el_, wr_ = f.J["elbowR"], f.J["wristR"]
    aR = unit(wr_ - el_)
    grip_on(f, L, wr_ - aR * 1.4, -aR, (-1, 0.2, 0.4), pole=(0.3, -1, -0.9))  # clutching her own sword wrist
    sleeves(sc, f, rolled=True)
    camo(sc, f, seed)
    armour(sc, f)
    webbing(sc, f, pouches=2, grenades=1)
    head(sc, f, seed, paint=True)
    hp = f.hp
    with sc.dense(2.0):  # teeth bared
        fw_h, hx = unit(hp(0, -1, 0) - f.J["head"]), unit(hp(1, 0, 0) - f.J["head"])
        sc.ellipsoid(hp(0, -1.72, -1.02), (0.45, 0.28, 0.2), None, axes=(hx, fw_h), op="s", k=0.05)
        sc.ellipsoid(hp(0, -1.4, -1.02), (0.42, 0.22, 0.18), "#3a1210", axes=(hx, fw_h), k=0.04)
        sc.box(hp(0, -1.53, -1.0), (0.38, 0.09, 0.13), 0.05, TEETH, axes=(hx, fw_h), sharp=0.97, k=0.03)
    # the corruption: black veins swelling up the forearm and creeping up the neck
    el, wr = f.J["elbowR"], f.J["wristR"]
    ends = []
    for k_, a0 in enumerate((-0.7, 0.0, 0.7)):
        path = [(t, a0 + 0.25 * np.sin(t * 9 + k_)) for t in np.linspace(-0.05, 0.75, 7)]
        q = on_limb(sc, el, wr, path, CURSE_DK, [0.16, 0.16, 0.15, 0.15, 0.15, 0.14, 0.14], sink=0.05)
        if q:
            ends.append(q[-1])
    on_head(sc, f, [(-0.95, -0.2, -1.6), (-1.15, -0.6, -1.1), (-1.25, -0.9, -0.6), (-1.2, -1.1, -0.2)], CURSE_DK,
            (0.12, 0.11, 0.1, 0.1), sink=0.04)
    # forearm guard burst open: intact cuffs at elbow and wrist, the middle split along the top with bent shards
    a = unit(wr - el)
    Lf = np.linalg.norm(wr - el)
    top = unit(np.array([0, 0, 1.0]) - a * a[2])
    sc.capsule(el + a * 0.15, el + a * Lf * 0.3, 0.8, 0.76, M["ARMOR"], shell=0.12, k=0.05, sharp=0.95)
    sc.capsule(el + a * Lf * 0.3, wr - a * Lf * 0.22, 0.76, 0.66, M["ARMOR"], shell=0.12, k=0.05, sharp=0.95,
               clip=(top, el + a * Lf * 0.5 - top * 0.1))
    sc.capsule(wr - a * Lf * 0.22, wr - a * 0.1, 0.66, 0.6, M["ARMOR"], shell=0.12, k=0.05, sharp=0.95)
    side = np.cross(a, top)
    for t, e in ((0.38, 1), (0.55, -1), (0.66, 1)):  # shards peeled outward from the split
        p = el + a * Lf * t + side * e * 0.68
        d = unit(side * e + top * 0.8)
        sc.box(p + d * 0.25, (0.08, 0.28, 0.2), 0.03, M["ARMOR_LT"], axes=(np.cross(a, d), d), k=0.03)
    # tendrils of blood from the opened forearm into the hilt and guard
    for i, q in enumerate(ends):
        tgt = (g - h * 0.6, gc - unit(np.cross(h, s_)) * 0.4, gc + s_ * 0.2)[i % 3]
        mid = (q + tgt) / 2 + top * 0.9 + side * (i - 1) * 0.3
        sc.chain([q, mid, tgt], [0.17, 0.16, 0.15], CURSE, k=0.05, mat="gloss")
    low = np.array([0, 0, -1.0])
    for t in (1.2, 2.6, 4.0):  # drips hanging from the blade's lower edge
        bb = unit(np.array([0, -1, -0.3]) - h * np.dot((0, -1, -0.3), h))
        e = bb if bb[2] < 0 else -bb
        p = g + h * t + e * (0.78 - 0.06 * t) + bb * 0.14 * np.sin(t * 2.1)
        sc.chain([p, p + low * 0.45, p + low * 0.85], [0.15, 0.12, 0.15], CURSE, k=0.05, mat="gloss")
    with sc.part("base"):  # blood spattered on the ground under the blade
        rng = np.random.default_rng(seed)
        c_ = (g + h * 3.0)[:2]
        c_ = c_ * min(1.0, 6.5 / max(np.linalg.norm(c_), 1e-6))
        for i in range(9):
            x, y = c_[0] + rng.uniform(-2.0, 2.0), c_[1] + rng.uniform(-2.0, 2.0)
            r = rng.uniform(0.3, 0.8)
            sc.ellipsoid((x, y, 3.15), (r, r * rng.uniform(0.5, 1.0), 0.1), CURSE, k=0.05, mat="gloss")
    return f


def sabre(sc, g, h, b, L=6.8):
    """Combat sabre through the fist at g: wrapped grip, knuckle bow, a gently curved blade with a false edge."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    sc.capsule(g - h * 0.75, g + h * 0.55, 0.23, 0.21, M["BLACK"], k=0.04, noise=(0.03, 10, 2))       # grip
    sc.sphere(g - h * 0.85, 0.27, M["GUN_LT"], k=0.04)                                                  # pommel
    sc.box(g + h * 0.7, (0.6, 0.14, 0.24), 0.06, M["GUN"], axes=(b, h), k=0.04)                         # guard
    sc.chain([g + h * 0.7 + b * 0.55, g + h * 0.1 + b * 0.8, g - h * 0.55 + b * 0.62, g - h * 0.8 + b * 0.2],
             [0.12, 0.12, 0.12, 0.12], M["GUN"], k=0.04)                                                # knuckle bow
    prev = None
    for t in np.arange(0.85, L, 0.4):
        c = g + h * t - b * 0.022 * t * t
        tan = unit(h - b * 0.044 * t)
        bt = unit(b - tan * np.dot(b, tan))
        w = 0.5 - 0.016 * t
        sc.box(c, (w, 0.25, 0.06), 0.04, STEEL, axes=(bt, tan), k=0.05, sharp=1.0, mat="metal")
        prev = (c, tan, bt)
    c, tan, bt = prev
    sc.box(c + tan * 0.55, (w, 0.6, 0.06), 0.03, STEEL, axes=(bt, tan), k=0.05, sharp=1.0, mat="metal",
           clip=(unit(tan + bt * 1.2), c + tan * 0.6 - bt * 0.2))                                       # clipped tip
    sc.chain([g + h * t - b * 0.022 * t * t + unit(b - h * 0.044 * t) * 0.4 for t in np.arange(0.9, L, 0.8)],
             [0.07] * len(np.arange(0.9, L, 0.8)), STEEL_LT, k=0.02, mat="metal")                      # bright edge


def ma_sword_pistol(sc):
    """Giving ground: weight thrown back onto a deeply bent rear leg, front leg straight out, leaning away with the
    sabre up in a high parry across the face while the off hand rips the pistol from its hip holster."""
    seed = 18
    BACKSTEP = (((-2.8, 0.8, 8.6), (-3.2, 4.8, 4.2), (-0.4, -1, 0)), ((2.0, -4.8, 9.6), (2.4, -6.6, 4.1), (0.2, -1, 0.2)))
    f = marine(sc, seed, BACKSTEP, drop=2.6, lean=-0.24, twist=-0.4, head_turn=0.35, head_tilt=-0.08, build="avg")
    h = unit((0.8, -0.2, 0.58))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.9, -5.6, 0.2)), h, (0, 1, -0.2), pole=(-1, 0.3, -0.6))
    sabre(sc, f.J["gripR"], h, (-0.3, -0.2, 1))
    # holster on the left hip (belt height: no twist) and the pistol butt the left hand is closing on
    hip = f.J["hipL"]
    hc = hip + np.array([1.05, -0.45, -0.9])
    hax = unit((0.15, 0.35, -1))
    sc.box(hc, (0.4, 0.65, 1.15), 0.15, M["BROWN"], axes=(np.array([1.0, 0, 0]), unit(np.cross(hax, (1, 0, 0)))),
           k=0.1)
    sc.capsule(hc - hax * 0.9, hip + np.array([0.6, 0.2, 0.9]), 0.12, None, M["BROWN"], k=0.05)       # belt loop strap
    top = hc - hax * 1.0
    sc.box(top + hax * 0.1, (0.3, 0.4, 0.22), 0.06, M["GUN"], axes=(np.array([1.0, 0, 0]), unit(np.cross(hax, (1, 0, 0)))),
           k=0.04)                                                                                     # slide stub
    bax = unit((0.1, 0.75, 0.65))
    butt = top + bax * 0.55
    sc.capsule(top, top + bax * 1.1, 0.22, 0.2, M["POLY"], k=0.04)
    grip_on(f, L, butt, -bax, (-1, 0, 0), pole=(1, 0.6, -0.3))
    sc.sphere(top + bax * 0.2 - np.array([0, 0.25, 0]), 0.1, M["LENS"], k=0.01, mat="glow")
    finish(sc, f, seed, armour_kw=dict(elbows=True), web_kw=dict(pouches=2, canteen=False, grenades=1), paint=True)
    return f


def holster(sc, f, sd, t=0.55):
    """Drop-leg holster strapped to the outside of a thigh, a pistol butt standing out of it (the stowed sidearm)."""
    s = sgn(sd)
    hip, kn = f.J["hip" + sd], f.J["knee" + sd]
    a = unit(kn - hip)
    n = unit(_perp(a, (s, -0.25, 0)))
    q = _on_limb(sc, hip + (kn - hip) * t, n)
    if q is None:
        return
    lat = unit(np.cross(a, n))
    c = q + n * 0.3
    sc.box(c, (0.55, 0.28, 1.15), 0.12, M["POLY"], axes=(lat, n), k=0.04, sharp=PAD)            # holster body
    sc.box(c - a * 1.05 + n * 0.05, (0.6, 0.32, 0.18), 0.06, M["ARMOR_LT"], axes=(lat, n), k=0.03, sharp=PAD)  # flap
    g0 = c - a * 1.2 + n * 0.05
    sc.capsule(g0, g0 - a * 0.9 + lat * 0.25, 0.24, 0.22, M["POLY"], k=0.04)                      # pistol grip
    sc.sphere(g0 - a * 0.35 + n * 0.28, 0.1, M["LENS"], k=0.01, sharp=1.0, mat="glow")             # its smart lens
    for z_ in (-0.4, 0.6):  # leg straps round the thigh
        ring = []
        for ang in np.linspace(-0.55, 0.55, 7) * np.pi:
            d_ = unit(n * np.cos(ang) + lat * np.sin(ang))
            hit = _on_limb(sc, hip + (kn - hip) * t + a * z_, d_)
            if hit is not None:
                ring.append(hit - d_ * 0.04)
        if len(ring) > 3:
            sc.chain(ring, [0.12] * len(ring), M["WEB"], k=0.05)


def breaching_pike(sc, B, d, L=50.0):
    """Composite-shafted breaching pike: a butt spike planted in the ground, taped grips, and up top a charge
    sleeve with a thin amber status ring under a long leaf blade with a hardened spike tip."""
    d = unit(d)
    side, up = perp_frame(d)
    T = B + d * L
    sc.capsule(B - d * 0.6, B + d * 0.6, 0.16, 0.3, M["GUN"], k=0.03, sharp=1.0)                  # butt spike
    sc.cylinder(B + d * 0.9, d, 0.4, 0.35, 0.1, M["GUN_LT"], k=0.03)                             # ferrule
    sc.capsule(B + d * 1.0, T, 0.46, 0.4, M["POLY"], k=0.03, sharp=PAD)                          # shaft
    for t in np.linspace(8, L - 8, 6):  # moulded rings along the shaft
        sc.torus(B + d * (t + 0.05), d, 0.44, 0.08, colour=M["ARMOR_LT"], k=0.02)
    sc.cylinder(T + d * 0.4, d, 0.6, 0.55, 0.12, M["GUN_LT"], k=0.03)                            # socket collar
    sc.cylinder(T + d * 1.95, d, 0.78, 1.05, 0.22, M["ARMOR"], k=0.03, sharp=PAD)                # charge sleeve
    with sc.detail(0.06):
        sc.torus(T + d * 1.95, d, 0.78, 0.12, colour=M["GLOW"], k=0.01, sharp=1.0, mat="glow")   # status ring
    for s_ in (-1, 1):  # side vanes on the sleeve
        sc.box(T + d * 1.95 + side * s_ * 0.95, (0.4, 0.1, 0.85), 0.04, M["ARMOR_LT"], axes=(side, up), k=0.02)
    sc.cylinder(T + d * 3.25, d, 0.44, 0.3, 0.1, M["GUN_LT"], k=0.03)                            # neck
    sc.ellipsoid(T + d * 6.3, (1.0, 0.26, 3.3), STEEL, axes=(side, up), k=0.05, sharp=1.0, mat="metal")  # leaf blade
    for s_ in (-1, 1):  # swept-back hooks at the blade's root, for tearing a door or a hatch open
        sc.capsule(T + d * 3.6 + side * s_ * 0.5, T + d * 3.1 + side * s_ * 1.4, 0.2, 0.09, STEEL, k=0.04,
                   sharp=1.0, mat="metal")
    sc.capsule(T + d * 3.5, T + d * 10.4, 0.26, 0.08, STEEL_LT, k=0.04, sharp=1.0, mat="metal")   # midrib and tip
    return T + d * 10.5


def ma_pike(sc):
    """Pikeman set against a charge: a breaching pike twice his height planted butt-down behind him and slanting
    forward past his face, both fists locked on it, his sidearm still holstered on his thigh."""
    seed = 23
    f = marine(sc, seed, BRACED, drop=0.9, lean=0.12, twist=-0.35, head_turn=0.25, head_tilt=0.08)
    B = np.array([-0.7, 2.6, 3.0])
    d = unit((0.08, -0.55, 1.0))
    gR = B + d * ((21.3 - B[2]) / d[2])
    gL = B + d * ((17.3 - B[2]) / d[2])
    grip_on(f, R, gR, d, (0.25, 1, 0.1), pole=(-1, 0.4, -0.6))
    grip_on(f, L, gL, d, (-0.3, 1, -0.1), pole=(1, 0.2, -0.8))
    finish(sc, f, seed, web_kw=dict(pouches=2, grenades=1, canteen=False))
    breaching_pike(sc, B, d, L=46.0)
    for g_ in (f.J["gripR"], f.J["gripL"]):  # black grip tape where the fists hold
        t_ = np.dot(g_ - B, d)
        sc.capsule(B + d * (t_ - 1.0), B + d * (t_ + 1.0), 0.5, None, M["BLACK"], k=0.02)
    holster(sc, f, R)
    return f


MARINES = {"ma_rifleman": ma_rifleman, "ma_aiming": ma_aiming, "ma_kneeling": ma_kneeling, "ma_marksman": ma_marksman,
           "ma_gunner": ma_gunner, "ma_grenadier": ma_grenadier, "ma_officer": ma_officer, "ma_medic": ma_medic,
           "ma_comms": ma_comms, "ma_breacher": ma_breacher, "ma_scout": ma_scout, "ma_shotgun": mr_shotgun_marine,
           "ma_psycho": ma_psycho, "ma_axe": ma_axe, "ma_sniper": ma_sniper, "ma_ghillie": ma_ghillie,
           "ma_cursed_blade": ma_cursed_blade,
           "ma_sword_pistol": ma_sword_pistol, "ma_pike": ma_pike}
