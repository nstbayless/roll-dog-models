"""Gorgons: medusa_head, a severed gorgon's head flying on its own snakes.

- medusa_head: a woman's head, beautiful and terrible, snarling with fangs bared, almond serpent eyes with slit
  pupils, fine scales at the temples and cheekbones fading into the skin. A crown of writhing snakes for hair, a few
  big ones and many thin ones; the big ones sweep back like wings as it flies, more stream behind like a comet's
  tail, and two serpent tails dangle from the ragged neck stump. On a clear flight rod; a petrified victim's stone
  head lies on the ground below.
All face -Y; base top at z = 3. See GUIDE.md.
"""
import numpy as np

from body import Figure, base, flight_stand
from monsters import Frame
from scene import unit, perp_frame
from characters2 import std_material, _beast_fig
from oddities import catmull, tooth

SKIN, SCALE, SCALE_DK, LIPS, SHADOW = "#93a18a", "#84957d", "#4a5c48", "#9a8080", "#3c4838"
MOUTH_, FANG, PUPIL, TONGUE = "#24100f", "#ece6d2", "#0c0a08", "#7a3444"
IRIS, SCLERA = "#d4e08e", "#d6dccb"
SNAKE, SNAKE2, BAND, BELLY, SN_EYE, COILS = "#5a8c6c", "#857a46", "#2c3a28", "#c2bc8a", "#e2d270", "#3f6450"
STUMP, STUMP_DK = "#6a3036", "#3e1a1e"
STONE, STONE_DK = "#7a7975", "#585753"


def snake_head(sc, p, fwd, up, s, open_=0.0, body=SNAKE):
    """A viper's wedge head at p looking along fwd, size s (mm per head unit); open_ (0..1) gapes the jaws."""
    F = Frame(p, fwd, up, s)
    sc.ellipsoid(F(0, 0.1, 0.02), (0.66, 0.62, 0.36), body, axes=(F.r, F.f), k=0.2 * s)  # broad back of the skull
    for x in (-1, 1):
        sc.sphere(F(x * 0.42, -0.05, -0.05), 0.33 * s, body, k=0.2 * s)  # venom-gland cheeks: the wedge
    sc.ellipsoid(F(0, 0.8, 0.06), (0.34, 0.55, 0.24), body, axes=(F.r, F.f), k=0.2 * s)  # narrow snout
    sc.ellipsoid(F(0, 0.35, 0.36), (0.3, 0.55, 0.06), BAND, axes=(F.r, F.f), k=0.06 * s, sharp=0.95)  # crown mark
    for x in (-1, 1):
        sc.capsule(F(x * 0.42, 0.15, 0.3), F(x * 0.32, 0.72, 0.28), 0.12, 0.08, body, k=0.06 * s)  # brow plate
        ep = F(x * 0.42, 0.48, 0.18)
        out = F.d(x, 0.4, 0.3)
        sc.sphere(ep, 0.15 * s, SN_EYE, k=0.02, sharp=1.0, mat="gloss")
        sc.ellipsoid(ep + out * 0.145 * s, (0.03 * s, 0.11 * s, 0.03 * s), PUPIL, axes=(F.f, F.u), k=0.01,
                     sharp=1.0, mat="gloss")
    if open_ > 0:
        a = 1.0 * open_
        Lw = Frame(F(0, 0.0, -0.12), F.f * np.cos(a) - F.u * np.sin(a), F.f * np.sin(a) + F.u * np.cos(a), s)
        sc.ellipsoid(F(0, 0.7, -0.15), (0.32, 0.5, 0.06), MOUTH_, axes=(F.r, F.f), k=0.05 * s, sharp=0.95)  # palate
        for x in (-1, 1):
            sc.capsule(Lw(x * 0.4, 0.0, 0.0), Lw(x * 0.16, 1.05, 0.0), 0.15, 0.11, body, k=0.08 * s)  # jaw
            tooth(sc, F(x * 0.22, 0.95, -0.13), F.d(0, 0.4, -1), 0.45 * s, 0.075 * s, FANG)  # fangs
        sc.capsule(Lw(-0.16, 1.05, 0), Lw(0.16, 1.05, 0), 0.11, None, body, k=0.06 * s)  # chin
        sc.ellipsoid(Lw(0, 0.55, 0.05), (0.26, 0.5, 0.06), MOUTH_, axes=(Lw.r, Lw.f), k=0.05 * s, sharp=0.95)
        sc.capsule(F(0, -0.25, -0.1), Lw(0, 0.3, -0.05), 0.36, 0.24, body, k=0.15 * s)  # throat
        t0 = Lw(0, 0.6, 0.12)  # forked tongue
        t1 = t0 + Lw.d(0, 1, 0.25) * 1.0 * s
        sc.capsule(t0, t1, 0.06 * s, 0.05 * s, TONGUE, k=0.02, mat="gloss")
        for x in (-1, 1):
            sc.capsule(t1, t1 + Lw.d(x * 0.6, 1, 0.3) * 0.35 * s, 0.05 * s, 0.04 * s, TONGUE, k=0.02, mat="gloss")
    else:
        sc.ellipsoid(F(0, 0.45, -0.12), (0.5, 0.75, 0.24), body, axes=(F.r, F.f), k=0.2 * s)  # closed jaw
        sc.capsule(F(-0.3, 0.95, -0.06), F(0.3, 0.95, -0.06), 0.03, None, None, op="s", k=0.02)  # mouth line
    return F


def _body(sc, ctrl, rmax, rneck, centre, body=SNAKE, pat="diamond", seed=0):
    """Snake body along a spline through ctrl (tail tip first): thin at the tail, fattest mid-body, narrowing to
    the neck. Its pattern (painted on the back, so the shape stays smooth): diamond saddles, a dorsal stripe,
    speckles or faint bands; a pale belly."""
    ctrl = np.asarray(ctrl, float)
    ln = sum(np.linalg.norm(ctrl[i + 1] - ctrl[i]) for i in range(len(ctrl) - 1))
    n = max(8, int(ln / 0.4))
    P = catmull(ctrl, n)
    t = np.linspace(0, 1, n)
    rr = np.interp(t, [0, 0.55, 1], [max(0.36, rmax * 0.45), rmax, rneck])
    for i in range(n - 1):
        sc.capsule(P[i], P[i + 1], rr[i], rr[i + 1], body, k=0.12, sharp=0.9)
    rng = np.random.default_rng(seed)
    with sc.detail(0.07):
        for i in range(2, n - 1):
            tg = unit(P[i + 1] - P[i - 1])
            d = np.asarray(P[i] - centre, float)
            d = d - tg * tg.dot(d)
            if np.linalg.norm(d) < 1e-3:
                continue
            dors = unit(d)
            side = np.cross(tg, dors)
            r = rr[i]

            def paint(a, b, col):  # a round the body from the back (radians), b along it (mm)
                dirn = dors * np.cos(a) + side * np.sin(a)
                q = sc.surface(P[i] + tg * b + dirn * (r + 0.35), -dirn, reach=0.7)
                if q is not None:
                    sc.point(q, col, 1.0)
            if pat == "diamond" and i % 4 == 0:
                for a, b in ((0, 0), (0.35, 0.1), (-0.35, 0.1), (0.6, 0.2), (-0.6, 0.2), (0.35, -0.12),
                             (-0.35, -0.12), (0, 0.3), (0, -0.25)):
                    paint(a, b, BAND)
            elif pat == "stripe":
                for a in (-0.2, 0, 0.2):
                    paint(a, 0, BAND)
                if i % 3 == 0:
                    for a in (1.1, -1.1):
                        paint(a, 0, BAND)
            elif pat == "speckle":
                for _ in range(3):
                    paint(rng.uniform(-1.3, 1.3), rng.uniform(-0.2, 0.2), BAND)
            elif pat == "bands" and i % 5 == 0:
                for a in np.linspace(-1.8, 1.8, 9):
                    paint(a, 0, BAND)
            for a in (np.pi, np.pi - 0.45, np.pi + 0.45):  # pale belly
                paint(a, 0, BELLY)
    return P


def snake(sc, ctrl, rmax, rneck, hs, centre, open_=0.0, up=(0, 0, 1), body=SNAKE, pat="diamond", seed=0):
    """A snake from its tail (ctrl[0], buried in the scalp) to its head at the end, head size hs."""
    P = _body(sc, ctrl, rmax, rneck, centre, body, pat, seed)
    fwd = unit(P[-1] - P[-3])
    upv = np.asarray(up, float)
    upv = upv - fwd * fwd.dot(upv)
    if np.linalg.norm(upv) < 0.3:
        upv = perp_frame(fwd)[0]
    return snake_head(sc, P[-1] - fwd * hs * 0.2, fwd, upv, hs, open_, body)


def medusa_head(sc):
    """A severed gorgon's head flying on its snakes: snarling, fanged, serpent-eyed, finely scaled at the temples,
    on a clear flight rod over a victim's fallen stone head."""
    std_material(sc)
    sc.material("gloss", MOUTH_, FANG, STUMP, STUMP_DK, TONGUE, IRIS, SCLERA)
    sc.material("satin", SNAKE, SNAKE2, BAND, BELLY, COILS)
    base(sc, ground="#4e4c46", rim="#2a2724", radius=13.0, rock=STONE_DK,
         rocks=[(-9.0, 5.5, 1.4, 1.1, 0.5), (8.0, 7.0, 1.1, 0.9, 0.45), (6.5, -6.5, 0.9, 0.7, 0.4)])
    S = 3.4  # the head is well over three times a man's
    H = np.array([0.0, 0.4, 24.6])
    f = Figure(sc, SKIN, female=True, head_turn=0.2, head_tilt=0.35,eye=SHADOW, lips=SKIN, nose=0.75)
    J0 = f.J["head"].copy()
    pv = (H - S * J0) / (1 - S)
    P = lambda q: pv + S * (np.asarray(q, float) - pv)  # noqa: E731

    def hw(x, y, z):  # head space (man's head units) to world
        return P(f.hp(x, y, z))

    def hd(x, y, z):  # head-space direction in world
        return unit(f.hp(x, y, z) - J0)

    with sc.dense(1.6), sc.scaled(S, pivot=pv):
        point = sc.point  # the rig's painted human eyes would smear round the real ones: paint them as skin
        sc.point = lambda p, c, *a, **kw: point(p, SKIN, *a, **kw)  # (and its mouth line: the snarl replaces it)
        try:
            f.head(ears=False)
        finally:
            del sc.point
        hc = f.J["head"]
        fw, hx = unit(f.hp(0, -1, 0) - hc), unit(f.hp(1, 0, 0) - hc)
        # beautiful-terrible: a slimmer jaw and chin, higher cheekbones
        for s_ in (-1, 1):
            sc.sphere(f.hp(s_ * 1.32, -0.75, -1.1), 0.36, None, op="s", k=0.3)  # pare the jaw angle
            sc.sphere(f.hp(s_ * 0.86, -1.08, -0.02), 0.3, SKIN, k=0.3)  # high cheekbones
        sc.sphere(f.hp(0, -1.45, -1.78), 0.2, None, op="s", k=0.25)  # a finer chin
        # a hiss: an oval mouth open wide at the corners, a dark throat, a forked tongue
        sc.ellipsoid(f.hp(0, -1.66, -1.08), (0.55, 0.55, 0.23), None, axes=(hx, fw), op="s", k=0.08)
        sc.ellipsoid(f.hp(0, -1.12, -1.08), (0.36, 0.28, 0.22), MOUTH_, axes=(hx, fw), k=0.03, sharp=1.0)  # throat
        t0, t1 = f.hp(0, -1.0, -1.22), f.hp(0.03, -1.45, -1.2)
        sc.capsule(t0, t1, 0.08, 0.06, TONGUE, k=0.03, mat="gloss")  # forked tongue, flicking in the mouth
        for s_ in (-1, 1):
            sc.capsule(t1, f.hp(0.03 + s_ * 0.17, -1.58, -1.14), 0.055, 0.04, TONGUE, k=0.02, mat="gloss")
        for s_ in (-1, 1):
            sc.chain([f.hp(s_ * 0.3, -1.42, -0.82), f.hp(s_ * 0.3, -1.55, -0.98), f.hp(s_ * 0.27, -1.53, -1.15),
                      f.hp(s_ * 0.24, -1.45, -1.27)], [0.07, 0.06, 0.045, 0.03], FANG, k=0.02, sharp=1.0,
                     mat="gloss")  # curved viper fangs, hooked back
            sc.capsule(f.hp(s_ * 0.22, -1.42, -1.32), f.hp(s_ * 0.2, -1.47, -1.18), 0.045, 0.03, FANG, k=0.02,
                       sharp=1.0, mat="gloss")  # small lower fangs
            sc.sphere(f.hp(s_ * 0.52, -1.62, 0.0), 0.25, None, op="s", k=0.1)  # sockets for real eyes
        sc.capsule(f.hp(0, 0.2, -0.9), f.hp(0, 0.5, -2.9), 0.7, 0.76, SKIN, k=0.3,
                   clip=(unit(f.hp(0, 0.16, -1) - hc), f.hp(0, 0.45, -2.5)))  # neck, cut at the stump
    up_h, fw_h, rx_h, bk = hd(0, 0, 1), hd(0, -1, 0), hd(1, 0, 0), hd(0, 1, 0)
    # full, darker lips round the hiss, probed onto the face at the opening's rim; the upper lip curls up on the
    # left in a sneer over the fang
    with sc.dense(2.0):
        pts, rads = [], []
        for a in np.linspace(0, 2 * np.pi, 33):
            ca, sa = np.cos(a), np.sin(a)
            z = -1.08 + (0.21 if sa > 0 else 0.25) * sa + (0.06 * max(0.0, sa) * np.exp(-((ca - 0.55) / 0.25) ** 2))
            q = sc.surface(hw(0.6 * ca, -3.2, z), -fw_h, reach=8)
            if q is None:
                continue
            pts.append(q + fw_h * 0.02)
            rads.append((0.12 if sa > 0 else 0.15 + 0.07 * abs(sa)) - 0.05 * ca ** 4)  # fuller lower lip
        with sc.detail(0.05):
            sc.chain(pts, rads, LIPS, k=0.06, sharp=1.0)
    # almond serpent eyes: pale yellow-green irises, vertical slits, heavy lids
    for s_ in (-1, 1):
        ec = hw(s_ * 0.52, -1.42, 0.0)
        r = 0.17 * S
        out = unit(fw_h + rx_h * s_ * 0.12)
        with sc.dense(2.5):
            sc.sphere(ec, r, SCLERA, k=0.01, sharp=1.0, mat="gloss")
            sc.ellipsoid(ec + out * r * 0.84, (r * 0.8, r * 0.8, r * 0.24), IRIS, axes=(rx_h, up_h), k=0.01,
                         sharp=1.0, mat="gloss")
        with sc.dense(3.5):
            sc.ellipsoid(ec + out * r * 1.0, (0.12, r * 0.66, 0.13), PUPIL, axes=(rx_h, up_h), k=0.0,
                         sharp=1.0, mat="gloss")
        with sc.dense(2.5):
            q = sc.surface(ec + out * 4, -out)
            if q is not None:
                with sc.detail(0.04):
                    sc.point(q + (rx_h * 0.3 + up_h * 0.18) * r, "#f6f2ea", mat="gloss")  # catchlight
            # the upper lid drops over the top of the iris: a narrowed predator's stare
            lid = ec + up_h * r * 0.42
            sc.sphere(ec, r * 1.2, SKIN, k=0.04, clip=(-up_h, lid))
            sc.chain([lid + out * r * 0.65 - rx_h * s_ * r * 0.95 - up_h * r * 0.12, lid + out * r * 1.02,
                      lid + out * r * 0.6 + rx_h * s_ * r * 0.95],
                     [0.1, 0.13, 0.1], SKIN, k=0.08)  # its rolled rim
            sc.chain([hw(s_ * 0.28, -1.58, -0.11), hw(s_ * 0.52, -1.62, -0.17), hw(s_ * 0.8, -1.5, -0.08)],
                     [0.025 * S, 0.035 * S, 0.025 * S], SKIN, k=0.15)  # lower lid

    # fine scales at the temples, cheekbones and neck sides: a thin overlay of finely pebbled, greener skin whose
    # colour fades out into the smooth skin round it
    def scale_patch(c_hp, n_hp, rad, squash=0.75, sp=0.42):
        """Rows of small raised plates, overlapping downward, shrinking and paling into the skin at the edge."""
        nrm = hd(*n_hp)
        v = unit(up_h - nrm * nrm.dot(up_h))  # rows run across, each plate's free edge hangs down
        u = np.cross(v, nrm)
        c = hw(*c_hp)
        R = rad * S
        with sc.dense(2.0):
            for i, b in enumerate(np.arange(-R * squash, R * squash + 1e-6, sp * 0.8)):
                for a in np.arange(-R, R + 1e-6, sp):
                    a2 = a + (sp / 2 if i % 2 else 0)
                    d = np.hypot(a2 / R, b / (R * squash))
                    if d > 1.0:
                        continue
                    q = sc.surface(c + u * a2 + v * b + nrm * 3, -nrm, reach=5)
                    if q is None or np.linalg.norm(q - (c + u * a2 + v * b)) > 1.5:
                        continue
                    sz = sp * (0.62 - 0.2 * d)
                    sc.ellipsoid(q - v * sz * 0.3, (sz, sz * 0.85, 0.08), SCALE if d < 0.6 else SKIN,
                                 axes=(u, v), k=0.03, sharp=0.97)
    for s_ in (-1, 1):
        scale_patch((s_ * 1.3, -0.75, 0.4), (s_, -0.45, 0.1), 0.42)  # temple
        scale_patch((s_ * 1.02, -1.05, -0.22), (s_ * 0.8, -1, -0.1), 0.34, squash=0.45)  # along the cheekbone
        scale_patch((s_ * 0.6, 0.1, -1.9), (s_, -0.2, 0), 0.4)  # neck side

    # the ragged stump: torn flesh under a frayed rim of skin
    sb = hw(0, 0.45, -2.5)
    nd = hd(0, 0.16, -1)
    u_, v_ = perp_frame(nd)
    sc.ellipsoid(sb, (0.7 * S * 0.9, 0.7 * S * 0.9, 0.4), STUMP, axes=(u_, v_), k=0.4, sharp=0.9,
                 noise=(0.12, 3.0, 0))
    for j, a in enumerate(np.linspace(0, 2 * np.pi, 9, endpoint=False)):  # flaps of torn skin round the rim
        d = np.cos(a) * u_ + np.sin(a) * v_
        p0 = sb + d * 0.7 * S * 0.98
        ln = 0.3 + 0.45 * ((j * 37) % 5) / 4
        sc.ellipsoid(p0 + nd * ln * 0.3, (0.8, ln * 0.6 + 0.3, 0.16), SCALE if j % 3 == 0 else SKIN,
                     axes=(unit(np.cross(nd, d)), nd), k=0.3, noise=(0.05, 4, 0))
    sc.sphere(sb + nd * 0.2 + u_ * 0.3, 0.45, STUMP_DK, k=0.2, sharp=0.9)  # the gullet

    # ---- the snakes: tails buried in the scalp, so every one joins the head
    C = hw(0, 0.15, 0.25)

    def sp_(az, el, depth=0.9):  # a point on the cranium: az round from the front to the left (+x), el up
        d = np.array([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)])
        return hw(*(np.array([0, 0.15, 0.25]) + d * np.array([1.42, 1.68, 1.75]) * depth)), unit(hd(*d))

    def run(a0, steps):  # a path from a0: each step a (direction, length) in head axes (x right, y back, z up)
        pts, p = [a0], np.asarray(a0, float)
        for (x, y, z), ln in steps:
            p = p + unit(rx_h * x + bk * y + up_h * z) * ln
            pts.append(p)
        return pts
    # a mass of coiling bodies over the scalp: a cap of snake under the loose ones, behind a hairline
    hl, cut = np.array([0, -1.3, 0.95]), unit(np.array([0, -1.95, -2.3]))
    sc.ellipsoid(hw(0, 0.18, 0.3), (1.48 * S, 1.74 * S, 1.78 * S), COILS, axes=(rx_h, bk), k=0.3,
                 clip=(hd(*cut), hw(*hl)), clipk=0.3, noise=(0.12, 1.6, 0))
    coils = [(-0.9, 0.7, [((0.6, 1, 0.5), 3.0), ((1, 0.6, 0.1), 2.6), ((0.3, 1, -0.4), 2.4)]),
             (0.5, 0.75, [((-0.5, 1, 0.5), 3.2), ((-1, 0.5, 0), 2.4), ((-0.8, 0.6, -0.6), 2.2)]),
             (0.0, 0.95, [((0.2, 1, 0.4), 2.5), ((0.9, 0.8, -0.2), 2.6), ((0.6, 0.2, -1), 2.2)]),
             (1.3, 0.55, [((0.1, 1, 0.6), 2.8), ((-0.7, 0.8, 0.4), 2.8)]),
             (-1.35, 0.6, [((-0.1, 1, 0.5), 2.6), ((0.6, 0.9, 0.5), 2.6)])]
    crng = np.random.default_rng(5)
    for j in range(18):  # and more, all over the back, top and sides, so no bare cap shows between them
        az = (-1 if j % 2 else 1) * crng.uniform(0.9, np.pi)
        el = crng.uniform(-0.35, 1.3) if abs(az) > 1.6 else crng.uniform(0.6, 1.3)
        a0, d0 = sp_(az, el, 1.0)
        tng = unit(np.cross(d0, crng.normal(size=3)))
        steps, p = [], np.zeros(3)
        for k_ in range(3):
            ang = crng.uniform(-0.9, 0.9)
            bi = np.cross(d0, tng)
            tng = unit(tng * np.cos(ang) + bi * np.sin(ang))
            steps.append(((tng.dot(rx_h), tng.dot(bk), tng.dot(up_h)), crng.uniform(1.8, 2.6)))
        coils.append((az, el, steps))
        a0, d0 = sp_(az, el, 1.0)
        pts = run(a0, steps)
        hug = []
        for p in pts:  # hug the skull (or the coils already lying on it)
            dd = unit(p - C)
            q = sc.surface(C + dd * 14, -dd, reach=14)
            hug.append((q if q is not None else p) + dd * 0.3)
        pts = hug
        _body(sc, [pts[0] - d0 * 1.0] + pts + [pts[-1] - unit(pts[-1] - C) * 1.0], 0.75, 0.55, C,
              SNAKE2 if j % 3 == 1 else SNAKE, ("speckle", "stripe", "bands", "diamond")[j % 4], seed=j)
    pats = ("diamond", "stripe", "speckle", "bands")
    # crown: thin snakes rising off the scalp at different lengths and writhes, a few coiling back to the face
    crown = [  # az, el, steps, open, body
        (-0.55, 0.9, [((0, -0.2, 1), 1.6), ((-0.6, 0.3, 0.8), 1.8), ((-0.3, -1, 0.3), 1.8)], 1),
        (0.3, 1.05, [((0, 0.2, 1), 2.0), ((0.5, 0.6, 0.6), 1.8), ((0.3, -0.3, 1), 1.5), ((0.1, -1, 0.1), 1.6)], 0),
        (0.85, 0.7, [((0.7, 0, 0.8), 1.6), ((1, -0.6, 0.2), 1.8), ((0.3, -1, -0.5), 1.4)], 1),
        (-0.15, 1.25, [((0, 0.5, 1), 2.5), ((-0.4, 0.2, 1), 2.2), ((0.3, -0.5, 0.8), 2.0), ((0, -1, -0.2), 1.6)], 1),
        (-1.1, 0.55, [((-1, 0, 0.6), 1.4), ((-0.6, -0.8, 0.3), 1.3)], 0),
        (1.45, 0.95, [((0.6, 0.5, 1), 2.2), ((0.9, 0.2, 0.2), 1.8), ((0.5, -0.8, 0.6), 2.0)], 1),
        (2.3, 1.05, [((0.3, 0.8, 1), 2.6), ((-0.2, 0.3, 1), 2.0), ((0.2, -0.8, 0.5), 2.4)], 0),
        (-2.2, 1.0, [((-0.4, 0.8, 0.9), 2.0), ((-0.8, 0, 0.6), 1.8), ((-0.4, -1, 0.3), 1.8)], 1),
    ]
    for j, (az, el, steps, op) in enumerate(crown):
        a0, d0 = sp_(az, el)
        pts = run(a0 + d0 * 0.6, steps)
        snake(sc, [a0 - d0 * 0.6] + pts, 0.55 + 0.06 * (j % 3), 0.36, 1.15 + 0.1 * (j % 2), C, open_=0.9 * op,
              up=up_h, body=SNAKE2 if j % 3 == 1 else SNAKE, pat=pats[j % 4], seed=10 + j)
    # one temple snake curls down past the left cheek to hiss beside the jaw (only one: asymmetry)
    a0, d0 = sp_(1.3, 0.3)
    snake(sc, [a0 - d0 * 0.6] + run(a0 + d0 * 0.6, [((1, 0.2, 0.2), 1.5), ((0.4, 0, -1), 2.6), ((0.1, -0.6, -1), 2.4),
                                                    ((-0.3, -1, 0.2), 1.6)]),
          0.62, 0.4, 1.3, C, open_=1.0, up=up_h, body=SNAKE, pat="diamond", seed=31)
    # the wings: big thick snakes swept back from the sides as it flies forward and a little to its left (+x):
    # the right side's are long and flung out, the left side's folded tighter against the speed
    wings = [  # az, el, steps, rmax, hs, open, body, pattern
        (-1.95, 0.3, [((-1, 0.5, 0.0), 3.0), ((-0.8, 1, -0.15), 3.5), ((-0.6, 1, 0.05), 3.5), ((-0.4, 1, 0.2), 2.5),
                      ((-0.3, 0.3, 0.4), 1.6), ((0, -1, 0.15), 1.6)], 1.25, 2.1, 1.0, SNAKE, "diamond"),
        (-2.15, -0.2, [((-1, 0.6, -0.3), 2.6), ((-0.6, 1, 0), 3.0), ((-0.3, 1, -0.4), 3.0), ((-0.5, 0.5, 0.3), 1.8),
                       ((-0.2, -1, 0.4), 1.8)], 0.95, 1.7, 0.7, SNAKE2, "bands"),
        (2.0, 0.15, [((1, 0.8, 0.0), 2.4), ((0.6, 1, -0.1), 3.0), ((0.4, 1, 0.1), 2.6), ((0.3, 0.3, 0.4), 1.4),
                     ((0.1, -1, 0.1), 1.4)], 1.1, 1.9, 1.0, SNAKE, "stripe"),
    ]
    for j, (az, el, steps, rm, hs, op, body, pat) in enumerate(wings):
        a0, d0 = sp_(az, el)
        snake(sc, [a0 - d0 * 0.6] + run(a0 + d0 * 0.6, [(d, l * 1.35) for d, l in steps]), rm, rm * 0.5, hs, C, open_=op, up=up_h, body=body,
              pat=pat, seed=40 + j)
    # comet tail: snakes streaming out behind at different lengths, writhing, heads hooking back
    tails = [
        (2.75, 0.4, [((0.1, 1, 0.1), 3.0), ((-0.3, 1, -0.4), 3.2), ((0.2, 1, 0.3), 3.2), ((0.4, 0.8, -0.2), 2.8),
                     ((0.3, 0.3, 1), 2.0), ((0, -0.8, 0.6), 1.6)], 0.9, 1.6, 1.0, SNAKE2, "diamond"),
        (-2.9, 0.05, [((-0.2, 1, 0), 3.0), ((0.2, 1, -0.3), 3.0), ((-0.3, 1, 0.1), 2.8), ((-0.5, 0.4, 0.8), 1.8)],
         0.75, 1.4, 0.0, SNAKE, "speckle"),
        (3.1, -0.45, [((0, 1, -0.3), 2.6), ((0.3, 1, 0.2), 2.4), ((0.6, 0.2, 0.6), 1.6), ((0.2, -0.9, 0.4), 1.4)],
         0.7, 1.35, 1.0, SNAKE, "stripe"),
    ]
    for j, (az, el, steps, rm, hs, op, body, pat) in enumerate(tails):
        a0, d0 = sp_(az, el)
        snake(sc, [a0 - d0 * 0.6] + run(a0 + d0 * 0.6, [(d, l * 1.45) for d, l in steps]), rm, rm * 0.55, hs, C, open_=op, up=up_h, body=body,
              pat=pat, seed=50 + j)
    # two serpent tails dangle from the stump, beside the rod
    for s_, sw in ((-1, 0.8), (1, -0.6)):
        st = sb + u_ * s_ * 1.0
        pts = [st - nd * 1.2, st + nd * 0.5, st + nd * 2.0 + u_ * s_ * 0.6 + v_ * sw,
               st + nd * 3.4 + u_ * s_ * 0.2 - v_ * sw * 0.6, st + nd * 4.4 + u_ * s_ * 0.9 + bk * 0.6]
        _body(sc, pts[::-1], 0.75, 0.6, sb - nd * 6, SNAKE, "bands", seed=60 + s_)

    # ---- the clear flight rod, up into the neck
    flight_stand(sc, sb - nd * 1.8, foot=(sb[0], sb[1]), r=0.55)
    # a victim's stone head, fallen face-up on the ground and sunk in grit, blank-eyed and screaming
    g = Figure(sc, STONE, head_tilt=-1.35, head_turn=0.5, lips=STONE, eye=STONE_DK)
    sc.material("matte", STONE, STONE_DK)  # Figure() made the stone "skin"
    T, s2 = np.array([-5.6, -4.4, 4.0]), 1.15
    with sc.scaled(s2, pivot=(T - s2 * g.J["head"]) / (1 - s2)):
        g.head()
        gx, gf = unit(g.hp(1, 0, 0) - g.J["head"]), unit(g.hp(0, -1, 0) - g.J["head"])
        for x in (-1, 1):
            sc.sphere(g.hp(x * 0.52, -1.5, 0.0), 0.22, STONE, k=0.08)  # blank statue eyes
        sc.ellipsoid(g.hp(0, -1.6, -1.1), (0.3, 0.5, 0.32), None, axes=(gx, gf), op="s", k=0.05)
        sc.ellipsoid(g.hp(0, -1.2, -1.1), (0.28, 0.25, 0.3), STONE_DK, k=0.05)
        sc.capsule(g.hp(0, 0.2, -1.0), g.hp(0, 0.3, -1.8), 0.7, 0.75, STONE, k=0.3,
                   clip=(unit(g.hp(0, 0.3, -1) - g.J["head"]), g.hp(0, 0.25, -1.5)))  # broken neck
    with sc.part("base"):
        sc.ellipsoid(T + (0, 0, -1.1), (2.6, 2.4, 0.6), STONE_DK, k=0.6, noise=(0.1, 2, 0))  # grit
        for (p, r) in (((-2.4, -6.2, 3.2), 0.6), ((-7.8, -1.5, 3.2), 0.5), ((2.0, 3.6, 3.2), 0.7)):
            sc.ellipsoid(p, (r * 1.2, r, r * 0.6), STONE, k=0.15, noise=(0.08, 3, 0))  # chips of stone
    return _beast_fig({"head": H})


GORGONS = {"medusa_head": medusa_head}
