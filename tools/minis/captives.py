"""Hostages: one captive per faction, in that army's own look but disarmed and bound, for other factions' scenes.
  fae_hostage     a fern-soldier sat on the turf, wrists lashed in front with a hemp lead to a stake, rope round
                  her arms and body, ankles knotted, helm bowed (gloved, helmed: no skin shows)
  elf_hostage     an elf lord on one knee, wrists in silver manacles behind his back, blindfolded, chin up and
                  defiant; his helm dropped on the turf and his scabbard empty
  kobold_hostage  a kobold lashed to a pit-prop by the chest and waist, claws tied round the back of the post,
                  a rag gag tied over the huge grin, candle snuffed
Built from each army's own helpers (fae.py, elfarmy.py, kobolds.py). Shared piece: probe_ring (a rope or band laid
round whatever is inside it, every point probed onto the surface)."""
import numpy as np

from body import R, L, sgn
from scene import unit, perp_frame
from squad import place_hand, KNEEL, KNEEL_DROP
import fae
import elfarmy as ea
import kobolds as kb


# ---------------------------------------------------------------- shared
def probe_ring(sc, c, u, v, reach=7.0, n=24, lift=0.12, cap=None, z_of=None):
    """Points round the centre c in the plane of the unit vectors u, v, each probed inward onto the surface and
    lifted off it by `lift`. cap: drop hits farther than this from c (props sticking out). z_of: optional
    function a -> offset along u x v, to make a spiral or a slanted loop. Returns the list of points."""
    w = np.cross(u, v)
    pts = []
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        d = u * np.cos(a) + v * np.sin(a)
        o = c + (w * z_of(a) if z_of else 0.0)
        q = sc.surface(o + d * reach, -d, reach=reach)
        if q is None or (cap is not None and np.linalg.norm(q - o) > cap):
            continue
        pts.append(q + d * lift)
    return pts


# ---------------------------------------------------------------- the fae
HEMP, HEMP_DK = "#b09a68", "#8a7a50"
SEATED = (((-1.5, -5.0, 8.2), (-0.65, -8.6, 4.1), (-0.1, -1, 0)), ((1.5, -5.2, 8.0), (0.65, -8.8, 4.1), (0.1, -1, 0)))


def hemp(sc, pts, r=0.26, closed=False):
    """A length of twisted hemp rope along pts (a thin darker strand spiralling round it)."""
    pts = list(pts) + ([pts[0]] if closed else [])
    sc.chain(pts, [r] * len(pts), HEMP, k=0.08)
    fine = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        u, v = perp_frame(unit(b - a))
        for t in np.linspace(0, 1, 4, endpoint=False):
            th = (i * 4 + t * 4) * 1.6
            fine.append(a + (b - a) * t + (u * np.cos(th) + v * np.sin(th)) * r * 0.85)
    if len(fine) > 3:
        sc.chain(fine, [r * 0.35] * len(fine), HEMP_DK, k=0.03)


def fae_hostage(sc):
    """A fern-soldier taken by another army: sat on the turf, knees drawn up, helm bowed; wrists lashed together
    in front with hemp rope and a lead run to a stake in the ground, loops of rope round her arms and body, ankles
    knotted together. Gloved, helmed, no skin and no weapon."""
    seed = 31
    f = fae.fern_soldier(sc, seed, SEATED, drop=12.2, lean=0.25, twist=0.15, head_turn=0.3, head_tilt=0.35)
    for sd in (R, L):  # wrists together, resting on the knees
        x = sgn(sd)
        place_hand(f, sd, np.array([x * 0.45, -6.6, 9.7]), (0, -1, -0.35), (-x, 0, 0), "fist", pole=(x, 0.5, -0.4))
    fae.finish(sc, f, seed, fruit=False, wind=False)
    z = np.array([0, 0, 1.0])
    X, Y = mr_axes(f)
    rng = np.random.default_rng(seed)
    # wrists: turns of rope round both, a knot on top
    wc = (f.J["wristR"] + f.J["wristL"]) / 2
    fa = unit((f.J["wristR"] - f.J["elbowR"]) + (f.J["wristL"] - f.J["elbowL"]))
    for i in range(3):
        c = wc - fa * (i - 1) * 0.42
        u_ = unit(np.cross(fa, z))
        pts = [c + u_ * 1.35 * np.cos(a) + unit(np.cross(u_, fa)) * 0.85 * np.sin(a)
               for a in np.linspace(0, 2 * np.pi, 14, endpoint=False)]
        hemp(sc, pts, r=0.24, closed=True)
    knot = wc + z * 0.9
    sc.sphere(knot, 0.45, HEMP, k=0.06)
    # the lead: from the wrists down to a stake driven into the turf
    st = np.array([4.6, -8.2, 3.0])
    sc.capsule(st - z * 0.4, st + z * 3.6, 0.42, 0.36, fae.BARK_LT, k=0.05, noise=(0.03, 6, 1))
    sc.cone(st[0], st[1], st[2] + 3.5, st[2] + 4.0, 0.42, 0.2, fae.BARK_LT, folds=0, famp=0, k=0.05)
    ring = st + z * 2.6
    hemp(sc, [ring + np.array([0.62 * np.cos(a), 0.62 * np.sin(a), 0.15 * np.sin(2 * a)])
              for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)], r=0.22, closed=True)
    a0 = wc - z * 0.6 + X * 0.6
    a1 = ring + np.array([-0.6, 0, 0])
    lead = [a0 + (a1 - a0) * t - z * 2.2 * np.sin(np.pi * t) for t in np.linspace(0, 1, 9)]
    for p in lead[1:-1]:
        p[2] = max(p[2], 3.35)  # lying on the turf where it sags that low
    hemp(sc, lead, r=0.22)
    # loops round arms and body: probed rings at the chest and just above the elbows
    for zz in (22.6, 21.2):
        c = f.t(0, 0.3, zz)
        pts = probe_ring(sc, c, X, Y, reach=8.0, n=30, lift=0.18, cap=4.3, z_of=lambda a: 0.25 * np.cos(a))
        if len(pts) > 6:
            hemp(sc, pts, r=0.26, closed=True)
            back = max(pts, key=lambda p: np.dot(p, Y))
            sc.sphere(back + Y * 0.12, 0.42, HEMP, k=0.06)
            hemp(sc, [back + Y * 0.2, back + Y * 0.5 - z * 0.9, back + Y * 0.45 - z * 1.8])
    # ankles knotted together
    ac = (f.J["ankleR"] + f.J["ankleL"]) / 2
    for i in range(2):
        c = np.array([ac[0], ac[1], 4.6 + 0.5 * i])
        pts = probe_ring(sc, c, np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), reach=5.0, n=22, lift=0.16, cap=3.0)
        if len(pts) > 6:
            hemp(sc, pts, r=0.24, closed=True)
    q = sc.surface(np.array([ac[0], ac[1] - 5, 5.0]), (0, 1, 0), reach=6)
    if q is not None:
        sc.sphere(q, 0.42, HEMP, k=0.06)
        hemp(sc, [q, q - np.array([0.3, 0.6, 0.8]), q - np.array([0.2, 1.4, 1.5])], r=0.2)
    return f


def mr_axes(f):
    """The figure's horizontal right and back axes (torso twist included)."""
    X = unit(f.t(1, 0, 20) - f.t(0, 0, 20))
    Y = unit(f.t(0, 1, 20) - f.t(0, 0, 20))
    return X, Y


# ---------------------------------------------------------------- the elf
def elf_hostage(sc):
    """An elf lord forced to one knee, back straight and chin raised in defiance under a dark green blindfold,
    wrists locked behind him in silver manacles on a short chain; his crested helm lies upturned on the turf and his
    scabbard hangs empty."""
    seed = 26
    f = ea.elf(sc, seed, KNEEL, drop=KNEEL_DROP, lean=-0.1, twist=0.18, head_turn=0.3, head_tilt=-0.18, build="slim")
    for sd in (R, L):  # hands behind the back, one clasped over the other
        x = sgn(sd)
        place_hand(f, sd, f.t(x * 0.55, 3.4, 15.9 + 0.3 * x), ea.rot(f, (-x * 0.3, 0.2, -1)), ea.rot(f, (-x, 0, 0)),
                   "fist", pole=(x, 1.0, 0.1))
    ea.finish(sc, f, seed, head="bare", cloak_=False)
    # manacles: a silver cuff at each wrist and a short chain between them
    cuffs = []
    for sd in (R, L):
        w, e = f.J["wrist" + sd], f.J["elbow" + sd]
        ax = unit(w - e)
        rr = (0.62 * f.m ** 0.8 + 0.2) * 0.86
        c = w - ax * 0.15
        sc.torus(c, ax, rr, 0.24, colour=ea.E["SILVER"], k=0.05, mat="metal")
        sc.torus(c - ax * 0.32, ax, rr * 0.98, 0.12, colour=ea.E["SILVER_DK"], k=0.03)
        cuffs.append((c, ax, rr))
    (c0, a0, r0), (c1, a1, r1) = cuffs
    dn = np.array([0, 0, -1.0])
    p0 = c0 + unit(dn - a0 * np.dot(dn, a0)) * (r0 + 0.1)
    p1 = c1 + unit(dn - a1 * np.dot(dn, a1)) * (r1 + 0.1)
    n_l = 5
    for i in range(n_l):
        t = (i + 0.5) / n_l
        p = p0 + (p1 - p0) * t + dn * 0.35 * np.sin(np.pi * t)
        dl = unit(p1 - p0)
        nrm = np.cross(dl, dn) if i % 2 else dn
        sc.torus(p, nrm, 0.3, 0.1, u=dl, Rv=0.22, colour=ea.E["SILVER"], k=0.02, mat="metal")
    sc.capsule(p0, p0 + (p1 - p0) * 0.08, 0.12, None, ea.E["SILVER"], k=0.02)
    sc.capsule(p1, p1 + (p0 - p1) * 0.08, 0.12, None, ea.E["SILVER"], k=0.02)
    # blindfold: a band round the eyes, knotted at the back, two tails falling
    fw, hx, hn = ea.head_axes(f)
    c = f.hp(0, 0.05, 0.05)
    pts = probe_ring(sc, c, hx, fw, reach=4.0, n=26, lift=0.1, cap=2.6)
    if len(pts) > 4:
        sc.chain(pts + [pts[0]], [0.26] * (len(pts) + 1), ea.E["NIGHT_DK"], k=0.12)
    kq = sc.surface(c - fw * 4.0, fw, reach=4.0)
    if kq is not None:
        knot = kq - fw * 0.15
        sc.sphere(knot, 0.36, ea.E["NIGHT_DK"], k=0.08)
        for s_ in (-1, 1):
            sc.chain([knot, knot - fw * 0.5 + hx * s_ * 0.35 - hn * 0.6, knot - fw * 0.7 + hx * s_ * 0.5 - hn * 1.8],
                     [0.24, 0.2, 0.15], ea.E["NIGHT_DK"], k=0.06)
    ea.mouth_open(sc, f, w=0.32, h=0.14)  # a set, speaking mouth: still defiant
    # empty scabbard at the left hip, helm dropped on the turf
    top = f.t(2.3, 0.6, 17.0)
    ea.scabbard(sc, top, ea.rot(f, (0.25, 0.75, -0.6)), L=6.0)
    ea.dropped_helm(sc, (5.2, -4.6, 4.4), yaw=2.3)
    return f


# ---------------------------------------------------------------- the kobold
def kobold_hostage(sc):
    """A kobold lashed to a timber pit-prop of a tunnel frame: ropes round chest and waist and the post, claws tied
    together behind the post, a filthy rag gag knotted over the huge grin, cap candle snuffed, tail lashing."""
    seed = 28
    kb.kb_base(sc, seed, timber=False)
    with sc.scaled(kb.KS):
        legs_ = (((-2.0, -1.0, 10.0), (-2.4, -0.6, 4.1), (-0.35, -1, 0)), ((2.0, -1.6, 10.0), (2.3, -1.2, 4.1),
                                                                         (0.35, -1, 0)))
        f = kb.kobold(sc, seed, legs_, drop=0.6, lean=-0.05, twist=0.1, turn=-0.3, tilt=0.12,
                      kit=dict(pouches=2, rope=False, coil=False), tail_dir=(0.85, 0.3, -0.5))
        z = np.array([0, 0, 1.0])
        X, Y = mr_axes(f)
        # the pit-prop behind the back, and a cap beam to a second prop: a tunnel frame
        pc = f.t(0, 3.5, 16.5) * np.array([1, 1, 0])
        top_z = 34.0
        sc.capsule(np.array([pc[0], pc[1], 2.6]), np.array([pc[0], pc[1], top_z]), 1.35, 1.25, kb.K["WOOD"], k=0.1,
                   noise=(0.05, 6, 1))
        p2 = pc + X * 13.5
        sc.capsule(np.array([p2[0], p2[1], 2.6]), np.array([p2[0], p2[1], top_z]), 1.35, 1.25, kb.K["WOOD"], k=0.1,
                   noise=(0.05, 6, 1))
        sc.box((pc + p2) / 2 + z * (top_z + 0.9), (8.2, 1.4, 1.1), 0.3, kb.K["WOOD_DK"], axes=(X, Y), k=0.1,
               noise=(0.04, 6, 1))
        for p_ in (pc, p2):  # iron dogs pinning the beam
            sc.box(np.array([p_[0], p_[1], top_z + 0.2]) - Y * 1.35, (0.8, 0.12, 0.5), 0.05, kb.K["IRON_DK"],
                   axes=(X, Y), k=0.03)
        # claws drawn round behind the post and tied
        for sd in (R, L):
            x = sgn(sd)
            place_hand(f, sd, np.array([pc[0], pc[1], 0]) + Y * 1.75 + X * x * 0.55 + z * 15.4, -z * 0.8 + X * x * 0.3,
                       X * -x, "fist", pole=(x, 0.3, 0.1))
        kb.uniform(sc, f)
        wc = (f.J["wristR"] + f.J["wristL"]) / 2
        for i in range(3):  # rope turns round both wrists
            sc.torus(wc + z * (i - 1) * 0.35, z, 1.25, 0.2, Rv=0.75, u=X, colour=kb.K["ROPE"], k=0.05)
        # rope loops round body and post together, at the chest and the waist, knotted at the front
        rng = np.random.default_rng(seed)
        for zz, tilt in ((21.0, 0.06), (17.6, -0.05)):
            mid = (f.t(0, 0.2, zz) + np.array([pc[0], pc[1], zz])) / 2
            pts = probe_ring(sc, mid, X, Y, reach=9.0, n=36, lift=0.2, cap=7.5,
                             z_of=lambda a: tilt * 6 * np.cos(a))
            if len(pts) > 6:
                sc.chain(pts + [pts[0]], [0.26] * (len(pts) + 1), kb.K["ROPE"], k=0.08)
                fq = min(pts, key=lambda p: np.dot(p, Y))
                sc.sphere(fq - Y * 0.1, 0.42, kb.K["ROPE"], k=0.06)
                tl = fq - Y * 0.2
                sc.chain([tl, tl - z * 0.9 + X * rng.uniform(-0.3, 0.3), tl - z * 1.8 - Y * 0.1], [0.22, 0.2, 0.15],
                         kb.K["ROPE"], k=0.05)
        F = kb.cap(sc, f, "candle", seed=seed, lit=False, mouth="closed")
        with sc.scaled(kb.KH, pivot=f.J["neck"]):  # the gag: a rag band round the head over the grin
            gc = F(0, 0.75, -0.55)
            pts = []
            for a in np.linspace(0, 2 * np.pi, 30, endpoint=False):
                d = F.r * np.cos(a) + F.f * np.sin(a) * 1.0
                q = kb.hprobe(sc, f, gc + d * 5.0, -d, 5.0)
                if q is not None and np.linalg.norm(q - gc) < 3.6:
                    pts.append(q + d * 0.3)
            if len(pts) > 6:
                sc.chain(pts + [pts[0]], [0.42] * (len(pts) + 1), kb.K["RAG"], k=0.12, noise=(0.03, 7, 2))
            front = max(pts, key=lambda p: np.dot(p - gc, F.f)) if pts else F(0, 2.6, -0.55)
            sc.ellipsoid(front - F.f * 0.1, (1.05, 0.6, 0.62), kb.K["RAG"], axes=(F.r, F.f), k=0.15,
                         noise=(0.04, 6, 2))                                       # wad tied over the front teeth
            for x in (-1, 1):  # the rag bunched over the teeth to each side
                q = kb.hprobe(sc, f, gc + F.d(x * 0.7, 1, 0) * 5.0, -F.d(x * 0.7, 1, 0), 5.0)
                if q is not None:
                    sc.ellipsoid(q + F.d(x * 0.7, 1, 0) * 0.15, (0.7, 0.45, 0.5), kb.K["RAG"],
                                 axes=(unit(np.cross(F.u, F.d(x * 0.7, 1, 0))), unit(F.d(x * 0.7, 1, 0))), k=0.15,
                                 noise=(0.04, 6, 2))
            back = min(pts, key=lambda p: np.dot(p - gc, F.f)) if pts else F(0, -1.6, -0.55)
            sc.sphere(back, 0.4, kb.K["RAG"], k=0.08)
            for s_ in (-1, 1):
                sc.chain([back, back - F.f * 0.5 + F.r * s_ * 0.3 - F.u * 0.5, back - F.f * 0.6 + F.r * s_ * 0.45 - F.u * 1.3],
                         [0.26, 0.2, 0.14], kb.K["RAG"], k=0.06)
    return kb.finish(sc, f)


CAPTIVES = {"fae_hostage": fae_hostage, "elf_hostage": elf_hostage, "kobold_hostage": kobold_hostage}
