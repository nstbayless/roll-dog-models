"""Devotions of the Cult of the Ninth Eye, two companion pieces with no weapons, all the drama in the pose:
ct_prostrate, a cultist flat in full prostration inside a chalk circle; ct_preacher, a hooded preacher on a stone
step mid-sermon, palm flung up to the sky, the open book held out to the faithful.
Built on cultists.py's robes, hood, rope belt and colours."""
import numpy as np

from body import Figure, base, R, L, sgn, base_part
from scene import unit
from squad import place_hand
from marines import rot
from quarterstaffs import stance
import cultists as ct
from cultists import C, SKINS


def _candle(sc, p, h, r, lit, rng, col=None):
    """A melted candle standing in its own puddle of wax, drips down its side, lit or long guttered out."""
    col = col or C["WAX"]
    p = np.asarray(p, float)
    sc.ellipsoid(p + (0, 0, 0.05), (r + 0.55, r + 0.45, 0.16), col, k=0.15, noise=(0.04, 5, 0))
    ax = unit(np.array([rng.normal(0, 0.06), rng.normal(0, 0.06), 1.0]))
    sc.cylinder(p + ax * (h / 2), ax, r, h / 2, 0.08, col, k=0.12, noise=(0.03, 6, 1))
    top = p + ax * h
    for a in rng.uniform(0, 2 * np.pi, 3):  # runs of wax down the side
        o = np.array([np.cos(a), np.sin(a), 0.0]) * r
        sc.capsule(top + o * 0.95 - ax * 0.05, top + o * 1.05 - ax * rng.uniform(0.4, h * 0.85), 0.09, 0.13, col,
                   k=0.06)
    sc.capsule(top - ax * 0.05, top + ax * 0.2, 0.05, None, "#1a1210", k=0.01)  # wick
    if lit:
        ct.candle_flame(sc, top + ax * 0.18, 0.85)


def face_mask(sc, f, half=False):
    """The cult's bone-white mask with its slits and a painted (unlit) third eye. half: cut off above the mouth
    so a preacher's open mouth shows."""
    hp = f.hp
    fwd = unit(hp(0, -1, 0) - f.J["head"])
    up = unit(hp(0, 0, 1) - f.J["head"])
    right = np.cross(fwd, up)
    kw = dict(clip2=(-up, hp(0, 0, -0.62))) if half else {}
    with sc.dense(1.8):
        sc.ellipsoid(hp(0, -0.95, -0.1), (1.65, 1.0, 2.05), C["MASK"], axes=(right, fwd), shell=0.16, k=0.1,
                     sharp=0.97, clip=(-fwd, hp(0, -0.8, 0)), clipk=0.05, mat="gloss", **kw)
        for s in (-1, 1):
            sc.box(hp(s * 0.6, -1.95, 0.1), (0.38, 0.4, 0.05), 0.03, None, axes=(right, fwd), op="s", k=0.03)
        for t in np.linspace(-0.3, 0.3, 7):  # the third eye, painted, not lit
            q = sc.surface(hp(t, -4, 1.0 + 0.12 * np.cos(t * 5)), -fwd, reach=5)
            if q is not None:
                sc.point(q + fwd * 0.02, C["SIGIL"])
        for t in np.linspace(-0.25, 0.25, 5):  # weeping red line down from each slit
            for s in (-1, 1):
                q = sc.surface(hp(s * 0.6, -4, -0.3 - abs(t) * (1.0 if half else 2.4)), -fwd, reach=5)
                if q is not None:
                    sc.point(q + fwd * 0.02, "#7a1414")


# ---------------------------------------------------------------- ct_prostrate
@base_part
def prostrate_base(sc, seed):
    rng = np.random.default_rng(900 + seed)
    base(sc, ground="#3a3230", rock="#4e4642", grass="#4a4a34")
    down = (0, 0, -1)  # a thin chalk circle round him, sigil ticks across it
    ring = np.linspace(0, 2 * np.pi, 121)
    sc.daub([(9.5 * np.cos(a), 9.5 * np.sin(a), 4.0) for a in ring], down, C["CHALK"], width=0.14, spacing=0.06)
    for a in np.linspace(0, 2 * np.pi, 9, endpoint=False):
        sc.daub([(9.15 * np.cos(a), 9.15 * np.sin(a), 4.0), (9.85 * np.cos(a), 9.85 * np.sin(a), 4.0)],
                down, C["CHALK"], width=0.12, spacing=0.06)
    # two melted candles at the head of the circle, one still burning, one guttered out
    _candle(sc, (-4.9, -7.6, 3.05), 1.5, 0.42, True, rng)
    _candle(sc, (5.3, -6.9, 3.05), 0.7, 0.4, False, rng, col="#dccca6")


def ct_prostrate(sc):
    """Utter devotion: knees drawn under him, the hooded brow pressed to the floor, both arms stretched out flat
    past his head with the palms down, the robe tented over his folded legs and pooled on the floor."""
    ct.materials(sc)
    seed = 27
    prostrate_base(sc, seed)
    th = 2.04  # the torso steeply down from the raised hips to the brow on the floor
    c_, s_ = np.cos(th), np.sin(th)
    Rm = np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]])
    pel_b, pel_w = np.array([0, 0.1, 16.9]), np.array([0.0, 5.8, 9.0])
    A = np.eye(3) - Rm
    pv = np.zeros(3)
    pv[1:] = np.linalg.solve(A[1:, 1:], (pel_w - Rm @ pel_b)[1:])
    W = lambda p: pv + Rm @ (np.asarray(p, float) - pv)  # noqa: E731  body -> world
    B = lambda q: pv + Rm.T @ (np.asarray(q, float) - pv)  # noqa: E731
    Bv = lambda v: Rm.T @ np.asarray(v, float)  # noqa: E731
    THIGH, SHIN = 6.5, 5.2
    with sc.rotated((1, 0, 0), th, pivot=pv):
        f = Figure(sc, SKINS[0], build="avg", head_tilt=0.5, twist=0.05)
        f.POSES = dict(Figure.POSES, spread=((0.05, 0.1, 0.08), 0.32, "out"))  # fingers splayed flat
        f._seed = seed
        neck_w = W(f.J["neck"])
        head_w = neck_w + unit(np.array([0.1, -1, -0.25])) * 3.1
        head_w[2] = max(head_w[2], 4.75)
        f.J["head"] = B(head_w)
        legs = {}
        for sd in (R, L):  # knees on the floor ahead of the hips, shins flat behind, heels under the seat
            hip = W(f.J["hip" + sd])
            kz = 3.85
            kn = np.array([hip[0] * 1.7, hip[1] - np.sqrt(THIGH ** 2 - (hip[2] - kz) ** 2), kz])
            an = kn + np.array([-sgn(sd) * 0.25, np.sqrt(SHIN ** 2 - 1.15 ** 2), 1.15])  # heels up, toes tucked
            legs[sd] = (kn, an)
            f.leg(sd, B(kn), B(an), foot=Bv((0, 1, -0.3)), grounded=False)
        f.trousers(C["UNDER"], thick=0.26)
        sc.ellipsoid(f.J["pelvis"] + np.array([0, 0.25, -0.2]), (2.25 * f.w, 1.85, 2.1), C["ROBE"], k=0.5,
                     noise=(0.04, 5, 0))  # the over-robe drawn tight over the raised seat
        for sd in (R, L):  # and over the thighs
            sc.capsule(f.J["hip" + sd], f.J["knee" + sd], 1.6, 1.1, C["ROBE"], k=0.5, noise=(0.04, 5, 0))
        for sd in (R, L):  # boots: toes tucked under on the floor, the soles turned up to the back
            kn, an = f.J["knee" + sd], f.J["ankle" + sd]
            sc.capsule(an - unit(kn - an) * 0.3, an + (kn - an) * 0.4, 0.62, 0.72, C["BOOT"], sharp=0.9, k=0.3)
            fd_w = unit((sgn(sd) * 0.1, -0.3, -1))
            fd = Bv(fd_w)
            sc.ellipsoid(an + fd * 0.95, (0.66, 1.35, 0.56), C["BOOT"], axes=(Bv((1, 0, 0)), fd), k=0.3, sharp=0.9)
            sole = Bv(unit((0, 1, -0.3)))  # the sole faces back and a little down
            sc.box(an + fd * 0.95 + sole * 0.5, (0.55, 1.25, 0.1), 0.08, "#4a3a2e", axes=(Bv((1, 0, 0)), fd),
                   k=0.05, sharp=0.97)
            sc.box(an + fd * 0.05 + sole * 0.62, (0.5, 0.32, 0.16), 0.06, "#4a3a2e", axes=(Bv((1, 0, 0)), fd),
                   k=0.04, sharp=0.97)  # heel block
        f.torso(chest=False)
        f.shirt(C["ROBE"], thick=0.3, noise=(0.04, 5, 0))
        for sd, dy in ((R, 0.0), (L, -0.5)):  # arms flat out past the head, palms down, fingers spread on the floor
            g = np.array([sgn(sd) * 2.7, head_w[1] - 3.9 + dy, 2.72])
            place_hand(f, sd, B(g), Bv(unit((sgn(sd) * 0.15, -1, -0.04))), Bv((0, 0, -1)), "spread",
                       pole=Bv((sgn(sd) * 1.0, 0.4, -0.5)))
        for sd in (R, L):  # wide sleeves turned back at a dark cuff so the arms read apart from the body
            f.sleeve(sd, C["ROBE"], thick=0.24, flare=0.42, to=0.84, cuff=C["ROBE_DK"], noise=(0.04, 5, 0))
        ct.hood(sc, f)
        face_mask(sc, f)
        f.belt(17.2, C["ROPE"], None, thick=0.3, rw=2.45 * f.w + 0.05, ry=2.05)
        knot = W(f.t(2.45 * f.w + 0.2, 0.3, 17.2))
        arms = {sd: (W(f.J["elbow" + sd]), W(f.J["wrist" + sd])) for sd in (R, L)}
    # ---- world frame from here: the cloth falls to the floor
    kn_y = min(legs[R][0][1], legs[L][0][1])
    hip_y = pel_w[1] + 0.5
    cy = (hip_y + kn_y) / 2 - 0.3
    with sc.tag("robe_skirt"):  # the over-robe falls straight from the raised hips round the thighs to the floor
        sc.cone(0.0, cy, 3.05, pel_w[2] + 0.6, 3.1, 2.0, C["ROBE"], folds=9, famp=0.55, shell=0.22, expo=0.8,
                squash=1.1, k=0.5, noise=(0.05, 4, 0), lean=(0.0, pel_w[1] + 0.2 - cy))
    # the hood's rim slumps onto the floor round his face
    sc.ellipsoid(np.array([head_w[0], head_w[1] + 0.2, 3.35]), (1.8, 1.5, 0.5), C["ROBE"], k=0.5,
                 noise=(0.04, 5, 0))
    # wide sleeves sag from the forearms onto the floor
    for sd, (el, wr) in arms.items():
        for t in np.linspace(0.3, 0.8, 3):
            p = el + (wr - el) * t
            hgt = max(p[2] - 3.0, 0.4)
            sc.ellipsoid(np.array([p[0] + sgn(sd) * 0.2, p[1], 3.0 + hgt * 0.45]), (0.7, 0.6, hgt * 0.5 + 0.15),
                         C["ROBE"], k=0.35, noise=(0.04, 5, 0))
    # the knotted cord end from the rope belt, hanging down his flank to the floor
    pts = [knot, knot + np.array([0.45, -0.1, -(knot[2] - 3.3) * 0.55]), np.array([knot[0] + 0.7, knot[1] - 0.3, 3.4])]
    sc.chain(pts, [0.2, 0.19, 0.18], C["ROPE"], k=0.06)
    sc.sphere(knot, 0.34, C["ROPE"], k=0.05)
    sc.sphere(pts[-1] + (0, 0.1, 0.02), 0.28, C["ROPE"], k=0.05)
    # a purity seal pressed between the shoulder blades, its parchment strips lying down the back
    sh_y = (pel_w[1] + head_w[1]) / 2 - 1.0
    q = sc.surface(np.array([0.7, sh_y, 14.0]), (0, 0, -1), reach=10)
    if q is not None:
        sc.cylinder(q - np.array([0, 0, 0.05]), (0, 0, 1), 0.5, 0.14, 0.08, C["SEAL"], k=0.06, noise=(0.03, 6, 0))
        sc.torus(q + np.array([0, 0, 0.15]), (0, 0, 1), 0.26, 0.06, colour="#611212", k=0.02)
        for dx, ln in ((-0.22, 2.0), (0.24, 1.5)):
            prev = None
            for t in np.linspace(0.3, ln, 5):
                p = sc.surface(np.array([q[0] + dx + 0.15 * t, q[1] + t, 14.0]), (0, 0, -1), reach=10)
                if p is None:
                    continue
                if prev is not None:
                    d = unit(p - prev)
                    sc.box((p + prev) / 2 + np.array([0, 0, 0.04]), (0.16, np.linalg.norm(p - prev) / 2 + 0.04, 0.07),
                           0.03, C["PARCH"], axes=((1, 0, 0), d), k=0.03)
                prev = p
    f.J["head"] = head_w  # frame the preview close-up on the hood
    return f


# ---------------------------------------------------------------- ct_preacher
def open_book(sc, c, n, spine, w=2.0, h=2.7, t=0.5, ang=0.35):
    """A heavy open book, solid: two thick halves (page block on a leather board) hinged at the spine, opened
    into a shallow V. c: centre of the spine, n: the side the pages face, spine: the spine axis."""
    n, spine = unit(n), unit(spine)
    side = np.cross(spine, n)
    for s in (-1, 1):
        a = unit(side * s * np.cos(ang) + n * np.sin(ang))   # each half tilts up from the spine
        nn = unit(np.cross(a, spine) * -s) if np.dot(np.cross(a, spine) * -s, n) > 0 else unit(np.cross(a, spine) * s)
        sc.box(c + a * (w / 2) - nn * 0.12, (w / 2 + 0.08, h / 2 + 0.1, 0.1), 0.05, "#3a1810", axes=(a, spine),
               k=0.03)  # leather board
        sc.box(c + a * (w / 2 - 0.05) + nn * (t / 2 - 0.08), (w / 2 - 0.05, h / 2 - 0.04, t / 2), 0.08, C["PARCH"],
               axes=(a, spine), k=0.03)  # page block
        for j in range(5):  # lines of script on the open page
            for x in np.linspace(0.3, w - 0.3, 6):
                sc.point(c + a * x + nn * (t - 0.06) + spine * (0.7 - j * 0.32), "#3a2a20")
    sc.capsule(c - spine * (h / 2 + 0.1) - n * 0.15, c + spine * (h / 2 + 0.1) - n * 0.15, 0.22, None, "#3a1810",
               k=0.04)  # the rounded spine
    sc.box(c + n * 0.05 + spine * 0.2, (0.07, 0.5, 0.25), 0.03, C["SEAL"], axes=(n, spine), k=0.02)  # ribbon


def ct_preacher(sc):
    """Preacher of the Ninth Eye mid-sermon on a worn stone step above the faithful: chest out and head thrown
    back, mouth open on the word, the right palm flung up to the sky, the open book held out in the left."""
    seed = 28
    STEP = 4.6
    legs = stance(-0.9, 1.0, (((-2.0, 2.4, STEP + 1.15), (-0.3, -1, 0.2), (-0.35, -1, 0)),
                              ((1.8, -2.6, STEP + 1.2), (0.1, -1, 0.1), (0.15, -1, 0))))
    f = ct.cultist(sc, seed, legs, drop=-0.9, feet={R: STEP, L: STEP}, lean=-0.14, twist=0.22, head_tilt=-0.42,
                   head_turn=-0.12, skirt=False, build="heavy")
    with sc.part("figure"):  # the step: a worn block of dressed stone, chipped at the corners
        sc.box((0.2, 0.0, (3.0 + STEP) / 2), (5.6, 4.6, (STEP - 3.0) / 2 + 0.2), 0.45, "#4e4642", k=0.2,
               noise=(0.08, 1.6, 0))
        for p in ((5.4, -4.4, STEP), (-5.2, 4.3, STEP), (5.6, 3.9, 3.8)):
            sc.sphere(p, 0.8, None, op="s", k=0.3)
        sc.capsule((-5.6, -1.0, STEP + 0.05), (-2.5, -4.7, STEP + 0.05), 0.06, None, None, op="s", k=0.02)  # crack
    ct.robe_skirt(sc, f, C["ROBE"], hem=7.5 + 1.6)
    # right palm flung up to the sky, open toward the faithful
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-1.3, -1.2, 6.4)), rot(f, (-0.1, -0.2, 1)), rot(f, (0.15, -1, 0.1)),
               "open", pole=(-1, 0.3, -0.4))
    # left hand palm up under the open book, held out to the congregation
    bk = f.J["shoulderL"] + rot(f, (0.9, -4.6, -2.0))
    place_hand(f, L, bk, rot(f, (-0.35, -0.9, 0.05)), (0, 0, -1), "open", pole=(1, 0.4, -0.7))
    ct.sleeves(sc, f, flare=0.5)
    ct.hood(sc, f, C["ROBE"])
    face_mask(sc, f, half=True)
    hp = f.hp
    sc.ellipsoid(hp(0, -1.55, -1.05), (0.42, 0.5, 0.34), None, op="s", k=0.08)  # the mouth open on the word
    fwd = unit(hp(0, -1, 0) - f.J["head"])
    for dx in (-0.15, 0.0, 0.15):
        for dz in (-0.95, -1.08):
            q = sc.surface(hp(dx, -3.5, dz), -fwd, reach=4)
            if q is not None:
                sc.point(q - fwd * 0.03, "#1a0a0a")
    # the book: thick boards on the upturned palm, tipped toward the crowd
    g = f.J["gripL"]
    n = unit(rot(f, (0, -0.55, 1)))
    open_book(sc, g + n * 0.15 + (0, 0, 0.35), n, unit(rot(f, (-0.9, -0.15, 0.0)) - n * 0.0))
    # a stole of rank: deep oxblood bands with brass edging over the shoulders, hanging down the front
    for s in (-1, 1):
        top = f.t(s * 1.5, -0.6, 24.3)
        pts = [top + rot(f, (0, 0.6, 0.3)), top, f.t(s * 1.15, -1.75, 21.0), f.t(s * 1.0, -1.95, 17.6),
               f.t(s * 0.95, -2.3, 14.6)]
        for a_, b_ in zip(pts, pts[1:]):
            d = unit(b_ - a_)
            ln = np.linalg.norm(b_ - a_)
            ax = unit(np.cross(d, rot(f, (0, -1, 0))))
            sc.box((a_ + b_) / 2, (0.55, ln / 2 + 0.15, 0.14), 0.07, "#2a0c10", axes=(ax, d), k=0.15)
            for e in (-1, 1):
                sc.capsule(a_ + ax * e * 0.55, b_ + ax * e * 0.55, 0.1, None, C["BRASS_DK"], k=0.04)
        end = pts[-1]
        sc.box(end + rot(f, (0, -0.05, -0.3)), (0.62, 0.12, 0.25), 0.06, C["BRASS"], axes=(ax, d), k=0.05)
        for x in np.linspace(-0.45, 0.45, 4):  # fringe
            sc.capsule(end + rot(f, (x, -0.05, -0.5)), end + rot(f, (x, -0.1, -1.1)), 0.1, 0.08, C["BRASS_DK"],
                       k=0.03)
    ct.belt_candles(sc, f, 2, seed)
    return f


DEVOUT = {"ct_prostrate": ct_prostrate, "ct_preacher": ct_preacher}
