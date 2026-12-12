"""Wasteland raiders: a feral post-apocalyptic gang on foot. Scrap-plate armour, tyre pauldrons, goggles,
war paint and improvised weapons. Original designs. Shared pieces: tyre_pauldron, scrap_plate, goggles,
mohawk, war_paint, bandolier, duster; weapons: sawn_off, crossbow, pipe_spear, wrench, molotov, scrap_smg,
fire_axe, scrap_hatchet, long_rifle. Rig extras: RFigure (head roll, "claw" hand), boots (raised/lifted feet),
arm_to (elbow placed by hand), Laid (lay an upright-built figure prone), faces: manic_eyes, bared_teeth, knit_brows,
veins, skull_crack (the psychos' splitting headache)."""
import numpy as np

from body import Figure, base, sgn, R, L, base_part
from scene import unit, perp_frame, shade, rot_point
from squad import hold, place_hand, low_ready, anchor, hand_size, STAND, AIM, WIDE, KNEEL_DROP
from characters2 import hood_up

K = dict(RUST="#8a5232", SCRAP="#7a7068", SCRAP_DK="#4d4844", RUBBER="#1d1c1c", LEATHER="#4a3022", LEATHER_DK="#2e1e16",
         CLOTH="#6b5a48", DUST="#a58a64", PAINT="#151515", GLASS="#3a4a3e", BRASS="#b08a3a", WOOD="#6a4a2e",
         FIRE="#ff7a1a", CHROME="#c9ccd1")


def materials(sc):
    sc.material("metal", K["SCRAP"], K["SCRAP_DK"], K["BRASS"], K["CHROME"])
    sc.material("leather", K["LEATHER"], K["LEATHER_DK"])
    sc.material("satin", K["RUST"], K["RUBBER"])
    sc.material("gloss", K["GLASS"])
    sc.material("glow", K["FIRE"])


@base_part
def waste_base(sc, seed, radius=10.5):
    rng = np.random.default_rng(200 + seed)
    base(sc, ground="#9a7f5a", rim="#2a2420", rock="#8a7a64", radius=radius,
         rocks=[(rng.uniform(-8, 8), rng.choice([-1, 1]) * rng.uniform(4, 8), 1.4, 1.1, 0.5)])
    a = rng.uniform(0, 2 * np.pi)
    rr = 6.6 * radius / 10.5
    p = np.array([rr * np.cos(a), abs(rr * np.sin(a)), 3.2])
    if seed % 3 == 0:  # half-buried tyre
        sc.torus(p, (np.cos(a), np.sin(a), 0.25), 1.5, 0.55, colour=K["RUBBER"], k=0.1, noise=(0.03, 8, 2))
    elif seed % 3 == 1:  # oil drum on its side
        sc.cylinder(p + (0, 0, 0.9), (np.cos(a + 1.57), np.sin(a + 1.57), 0), 1.0, 1.4, 0.2, K["RUST"], k=0.1,
                    noise=(0.04, 4, 0))
    else:  # scrap sheet
        sc.box(p, (1.6, 1.1, 0.08), 0.05, K["SCRAP"], axes=((np.cos(a), np.sin(a), 0.2), (-np.sin(a), np.cos(a), 0)),
               k=0.05)


class RFigure(Figure):
    """Figure with a head roll (ear toward the shoulder; + tips the crown toward its right, -X) and a "claw" hand."""
    POSES = dict(Figure.POSES, claw=((0.65, 1.05, 0.8), 0.22, "out"))
    roll = 0.0

    def hp(self, x, y, z):
        if self.roll:
            c, s_ = np.cos(self.roll), np.sin(self.roll)
            x, z = x * c - z * s_, x * s_ + z * c
        return Figure.hp(self, x, y, z)


def raider(sc, seed, skin, legs=STAND, build="avg", roll=0.0, lifted=None, base_r=10.5, **kw):
    """lifted: side whose foot is off the ground (draw it with boots(free=...))."""
    materials(sc)
    waste_base(sc, seed, base_r)
    f = RFigure(sc, skin, build=build, **kw)
    f.roll = roll
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft, grounded=(side != lifted))
    return f


def rot(f, v):
    """Turn a torso-frame offset by the figure's twist."""
    c, s_ = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])


def aim_dir(twist, pitch=0.0):
    return unit((np.sin(twist), -np.cos(twist), pitch))


def grip_axes(side, d, hint):
    """Finger direction and palm normal so a closed hand's grip axis runs along d (palm toward hint)."""
    d = unit(d)
    hint = np.asarray(hint, float)
    n = unit(hint - d * np.dot(hint, d))
    return (np.cross(n, d) if side == R else np.cross(d, n)), n


def hold_shaft(f, side, g, d, hint, pole=None, style="grip"):
    fwd, n = grip_axes(side, d, hint)
    place_hand(f, side, g, fwd, n, style, pole=pole)


def arm_to(f, side, elbow, grip, fwd, palm, style="grip"):
    """Like place_hand, but with the elbow put where you say (braced on a knee, on the ground)."""
    hs = hand_size(f)
    fwd = unit(fwd)
    n = unit(np.asarray(palm, float) - fwd * np.dot(palm, fwd))
    wr = np.asarray(grip, float) - fwd * 0.95 * hs - n * 0.42 * hs
    f.arm(side, np.asarray(elbow, float), wr, style, palm=n, fwd=fwd)


def boots(f, colour, height=0.45, cuff=None, free=None):
    """f.boots, except feet listed in free ({side: toe direction}) are drawn at the ankle's own height
    (kicked up running, raised onto a drum, lying prone) instead of being planted on the base."""
    sc, free = f.sc, free or {}
    for s_ in (R, L):
        kn, an = f.J["knee" + s_], f.J["ankle" + s_]
        up = unit(kn - an)
        top = an + (kn - an) * height
        sc.capsule(an - up * 0.3, top, 0.62, 0.72, colour, sharp=0.9, k=0.3)
        if cuff:
            sc.torus(top, kn - an, 0.74, 0.2, colour=cuff, sharp=1.0, k=0.1)
        if s_ in free:
            fd = unit(free[s_])
            ax = np.cross(fd, up)
            ax = unit(ax) if np.linalg.norm(ax) > 1e-3 else np.array([1.0, 0, 0])
            sc.ellipsoid(an + fd * 0.85 - up * 0.35, (0.7, 1.5, 0.62), colour, axes=(ax, fd), sharp=0.85, k=0.3)
            sc.sphere(an - fd * 0.25 - up * 0.4, 0.6, colour, sharp=0.85, k=0.3)
        else:
            f.foot(s_, colour, scale=1.12)


class Laid:
    """Lay a figure built upright (in its usual local frame) down on its front: tip it by `angle` about X (+ sends
    the head toward -Y) so local point a lands on laid point w, then yaw everything about the base centre.
        with lay.yaw(sc):
            with lay.pitch(sc):  ... rig in local coordinates ...
            ... laid-frame extras (probes see the laid body) ...
    B()/Bd() map local points/directions into the laid frame, local()/locald() back; world() applies the yaw."""

    def __init__(self, angle, a, w, yaw=0.0):
        c, s_ = np.cos(angle), np.sin(angle)
        self.angle, self.yaw_a = angle, yaw
        self.Rx = np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])
        a, w = np.asarray(a, float), np.asarray(w, float)
        M = (np.eye(3) - self.Rx)[1:, 1:]
        self.pv = np.array([0.0, *np.linalg.solve(M, (w - self.Rx @ a)[1:])])

    def B(self, p):
        return self.pv + self.Rx @ (np.asarray(p, float) - self.pv)

    def Bd(self, v):
        return self.Rx @ np.asarray(v, float)

    def local(self, q):
        return self.pv + self.Rx.T @ (np.asarray(q, float) - self.pv)

    def locald(self, v):
        return self.Rx.T @ np.asarray(v, float)

    def pitch(self, sc):
        return sc.rotated((1, 0, 0), self.angle, pivot=self.pv)

    def yaw(self, sc):
        return sc.rotated((0, 0, 1), self.yaw_a, pivot=(0, 0, 3))

    def world(self, q):
        return rot_point(q, (0, 0, 1), self.yaw_a, (0, 0, 3))


# ---------------------------------------------------------------- scrap kit
def rivets(sc, centre, axes, half, n=4):
    u, v = (np.asarray(a, float) for a in axes)
    for i in range(n):
        a = 2 * np.pi * i / n + 0.6
        sc.sphere(centre + u * np.cos(a) * half[0] * 0.8 + v * np.sin(a) * half[1] * 0.8, 0.1, K["CHROME"], k=0.02, sharp=1.0)


def tyre_pauldron(sc, f, side, spikes=True):
    sh = f.J["shoulder" + side]
    o = np.array([sgn(side), 0, 0])
    m = max(f.m, 1.0)  # muscular and heavy builds: lift it and grow it so the bigger deltoid stays under it
    c = sh + o * 0.5 * m + (0, 0, 0.6 + 0.9 * (m - 1.0))
    n = unit(o * 0.7 + (0, 0, 1))
    Rt = 1.35 * max(1.0, m * 0.88)
    sc.torus(c, n, Rt, 0.42, colour=K["RUBBER"], k=0.1, noise=(0.03, 10, 2))
    sc.cylinder(c + n * 0.25, n, Rt - 0.1, 0.08, 0.04, K["SCRAP"], k=0.05)
    if spikes:
        u, v = perp_frame(n)
        for i in range(5):
            a = 2 * np.pi * i / 5
            p = c + n * 0.3 + (u * np.cos(a) + v * np.sin(a)) * 0.8
            sc.capsule(p, p + n * 1.0 + (u * np.cos(a) + v * np.sin(a)) * 0.25, 0.14, 0.02, K["CHROME"], k=0.03, sharp=1.0)


def scrap_plate(sc, f, colour=None):
    """A breastplate hammered from a car panel: rusty, riveted, strapped on."""
    ch = f.J["chest"]
    n = np.array([0, -1.0, 0])
    sc.ellipsoid(ch + (0, -0.1, -0.2), (2.7, 2.0, 2.5), colour or K["RUST"], shell=0.15, k=0.1, sharp=0.95,
                 clip=(-n, ch + n * 0.45), clipk=0.05, noise=(0.05, 3, 0))
    q = sc.surface(f.t(0, -5, 21.6))
    if q is not None:
        rivets(sc, q + (0, -0.05, 0), ((1, 0, 0), (0, 0, 1)), (1.8, 1.6), 8)
        sc.box(q + (0.6, -0.08, 0.6), (0.5, 0.04, 0.35), 0.03, K["CHROME"], k=0.02)  # salvaged badge plate
    for sx in (-1, 1):
        sc.torus(f.t(0, 0.2, 21.2), unit((sx * 0.6, 0.02, 0.8)), 2.9, 0.11, Rv=1.95, colour=K["LEATHER_DK"], k=0.06)


def goggles(sc, f, on_eyes=True):
    hp = f.hp
    z = 0.0 if on_eyes else 1.05
    y = -1.55 if on_eyes else -1.25
    fwd = unit(hp(0, -1, 0) - f.J["head"])
    for s_ in (-1, 1):
        sc.cylinder(hp(s_ * 0.55, y - 0.15, z), fwd, 0.36, 0.18, 0.06, K["SCRAP_DK"], k=0.04)
        sc.cylinder(hp(s_ * 0.55, y - 0.32, z), fwd, 0.28, 0.03, 0.02, K["GLASS"], k=0.02)
    sc.torus(hp(0, 0.15, z), unit(hp(0, 0, 1) - f.J["head"]), 1.5, 0.1, Rv=1.72, colour=K["LEATHER_DK"], k=0.05)


def mohawk(sc, f, colour, tall=1.0):
    for i, t in enumerate(np.linspace(-0.9, 1.0, 7)):
        a = np.pi / 2 - t * 1.0
        p = f.hp(0, -1.5 * np.cos(a) + 0.15, 1.55 * np.sin(a) + 0.25)
        up = unit(p - f.J["head"])
        sc.ellipsoid(p + up * 0.4 * tall, (0.16, 0.35, 0.7 * tall), colour, axes=((1, 0, 0), unit(np.cross(up, (1, 0, 0)))),
                     k=0.15, sharp=0.95, noise=(0.04, 9, 1))


def war_paint(sc, f, colour=None):
    """Dark band across the eyes, probed onto the face. Colour-scheme layouts (paint only): "ash wolves" rake three
    claw marks down the left cheek, "sump rats" paint a stripe from brow to chin under a band across the cheeks."""
    fwd = unit(f.hp(0, -1, 0) - f.J["head"])
    colour = colour or K["PAINT"]
    if sc.scheme in ("ash wolves", "sump rats"):
        with sc.detail(0.08):
            if sc.scheme == "ash wolves":
                pts = [(x0 + 0.18 * t, z) for x0 in (0.35, 0.62, 0.89) for t, z in
                       zip(np.linspace(0, 1, 9), np.linspace(0.45, -0.85, 9))]
                pts += [(x + dx, z) for x, z in pts for dx in (0.07,)]
            else:
                pts = [(x, z) for x in (-0.09, 0.0, 0.09) for z in np.linspace(0.9, -1.0, 16)]
                pts += [(x, z) for x in np.linspace(-1.05, 1.05, 14) for z in (-0.32, -0.45) if abs(x) > 0.2]
            for x, z in pts:
                q = sc.surface(f.hp(x, -3.5, z), -fwd)
                if q is not None:
                    sc.point(q, colour)
        return
    with sc.detail(0.08):
        for x in np.linspace(-1.1, 1.1, 12):
            for z in (0.12, -0.12, -0.3):
                q = sc.surface(f.hp(x, -3.5, z), -fwd)
                if q is not None and abs(x) > 0.15:
                    sc.point(q, colour or K["PAINT"])


SCAR, STITCH = "#b07868", "#2a1a14"


def scar(sc, a, b, out, colour=SCAR, r=0.1, n=9, stitches=True, wobble=0.12, seed=0):
    """A raised, badly healed scar laid on the skin from a to b (world points near the body), probed in along
    -out; optional crude stitches across it. Returns the surface points."""
    rng = np.random.default_rng(seed)
    out = unit(out)
    a, b = np.asarray(a, float), np.asarray(b, float)
    side = unit(np.cross(out, b - a))
    pts = []
    for t in np.linspace(0, 1, n):
        p = a + (b - a) * t + side * rng.uniform(-wobble, wobble)
        q = sc.surface(p + out * 4.0, -out, reach=6)
        if q is not None:
            pts.append(q + out * 0.02)
    if len(pts) < 2:
        return pts
    rr = [r * (0.5 + np.sin(np.pi * i / (len(pts) - 1))) for i in range(len(pts))]
    sc.chain(pts, rr, colour, k=0.05)
    if stitches:
        for i in range(1, len(pts) - 1):
            sc.capsule(pts[i] - side * 0.28 + out * 0.04, pts[i] + side * 0.28 + out * 0.04, 0.045, None, STITCH,
                       k=0.01)
    return pts


def paint_stripes(sc, a, b, out, colour, width=0.35, n=3, gap=0.7, step=0.08):
    """Parallel painted stripes (flat paint, no relief) from a to b, offset sideways, probed onto the surface."""
    out = unit(out)
    a, b = np.asarray(a, float), np.asarray(b, float)
    side = unit(np.cross(out, b - a))
    L_ = np.linalg.norm(b - a)
    with sc.detail(0.08):
        for i in range(n):
            o = side * (i - (n - 1) / 2) * gap
            for t in np.arange(0, L_, step):
                for w in np.arange(-width / 2, width / 2 + 1e-6, step):
                    p = a + unit(b - a) * t + o + side * w
                    q = sc.surface(p + out * 4.0, -out, reach=6)
                    if q is not None:
                        sc.point(q, colour)


def chest_hair(sc, f, colour="#2a1a12", seed=0, density=1.0):
    """Hair on a bare chest: a stippled dark patch across the pecs and a trail down to the belt, with short raised
    curls through it. Probed onto whatever is in front (call after the chest and anything worn over it)."""
    rng = np.random.default_rng(300 + seed)
    w = f.w

    def spots(n, xr, zr, trail=False):
        for _ in range(int(n * density)):
            z = rng.uniform(*zr)
            x = rng.normal(0, 0.18 + 0.12 * (z - zr[0])) if trail else rng.uniform(*xr) * w
            if not trail and (x / (1.7 * w)) ** 2 + ((z - 21.9) / 1.4) ** 2 > 1.0:
                continue  # an oval across the pecs and sternum
            q = sc.surface(f.t(x, -3.0, z), rot(f, (0, 1, 0)))  # start inside anything held out front
            if q is not None:
                yield q

    with sc.detail(0.08):
        for q in spots(520, (-1.7, 1.7), (20.4, 23.4)):
            sc.point(q - rot(f, (0, 1, 0)) * 0.02, colour)
        for q in spots(160, (0, 0), (17.6, 20.6), trail=True):
            sc.point(q - rot(f, (0, 1, 0)) * 0.02, colour)
        for q in list(spots(70, (-1.5, 1.5), (20.6, 23.1))):  # raised curls
            d = unit(rot(f, (rng.normal(0, 0.6), -0.3, -1.0)))
            sc.capsule(q - rot(f, (0, 1, 0)) * 0.02, q + d * 0.28, 0.06, 0.035, colour, k=0.02)


def bandolier(sc, f, side=1, shells=K["BRASS"], w=1.0):
    """w: girth scale, for slim builds (f.w), so the strap lies on the body instead of hooping out past it."""
    n = unit((side * 0.6, 0.02, 0.8))
    sc.torus(f.t(0, 0.2, 21.0), n, 2.95 * w, 0.2, Rv=1.95, colour=K["LEATHER"], k=0.06)
    for t in np.linspace(0.3, 2.6, 7):
        p = f.t(0, 0.2, 21.0)
        u, v = perp_frame(n)
        q = p + (u * np.cos(t + 3.4) * 3.05 * w + v * np.sin(t + 3.4) * 2.05)
        if q[1] < p[1]:
            sc.capsule(q + n * -0.25, q + n * 0.25, 0.12, None, shells, k=0.02)


def duster(sc, f, colour, hem=6.0):
    sc.cone(0, 0.3, hem, 23.6, 4.0, 2.75, colour, folds=8, famp=0.45, shell=0.18, expo=1.3, k=0.3,
            clip=((0, -1, 0), (0, -0.9, 0)), clipk=0.25, noise=(0.05, 4, 0))
    for x in (-2.6, -0.9, 1.0, 2.7):
        sc.sphere((x, 1.8 + 0.3 * x, hem), 0.6, None, op="s", k=0.15)  # ragged hem


def chain(sc, a, b, r=0.28, colour=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = int(np.linalg.norm(b - a) / (r * 1.5)) + 1
    d = unit(b - a)
    u, v = perp_frame(d)
    for i in range(n):
        sc.torus(a + (b - a) * i / max(n - 1, 1), u if i % 2 else v, r, r * 0.3, u=d, colour=colour or K["SCRAP"], k=0.03)


def wraps(sc, f, side, colour=K["CLOTH"]):
    f.wraps(side, colour, 0.6)


# ---------------------------------------------------------------- biker gang kit
CLUB, CLUB_LT = "#7a1e16", "#d8c890"  # the gang's colours: oxblood and bone


def bare_chest(sc, f):
    """Soft bare pecs and abs for f.torso(chest=False): low, wide pads blended deep into the ribcage, so there
    is no hard ledge under them."""
    w, sk = f.w, f.skin
    for s in (-1, 1):
        a_ = s * 0.3
        sc.ellipsoid(f.t(s * 0.9 * w, -0.85, 22.6), (1.05 * w, 0.4, 0.95), sk,
                     axes=((np.cos(a_), np.sin(a_), 0), (-np.sin(a_), np.cos(a_), 0)), sharp=0.8, k=1.1)
    for z in (20.6, 19.6):
        for s in (-1, 1):
            sc.ellipsoid(f.t(s * 0.45, -1.15, z), (0.4, 0.2, 0.38), sk, sharp=0.8, k=0.4)


def biker_cut(sc, f, colour, open_=1.0, studs=True, patch=True, lapel=None, hem=17.3):
    """Sleeveless leather club vest (a 'cut'): two front panels cut back from the centre line in a V (open_ widens
    it), a back panel with the gang patch (a horned skull in a ring between curved top and bottom rockers), chrome
    studs along the yoke and lapels. Put it on after the shirt (or over a bare torso) and before the arms."""
    fwd = unit(rot(f, (0, -1, -f.lean)))
    ex = rot(f, (1, 0, 0))
    bk = unit(rot(f, (0, 1, f.lean)))
    w = f.w
    for sx in (-1, 1):  # front panels
        n = unit(-sx * ex + fwd * 1.2 / open_)
        sc.ellipsoid(f.J["chest"], (2.4 * w + 0.45, 1.55 * min(f.m, 1.12) + 0.5, 2.5), colour, shell=0.15, k=0.3,
                     sharp=0.95, clip=(n, f.t(sx * 0.3 * open_, -1.0, 22.2)), clip2=((0, 0, -1), f.t(0, 0, 18.6)),
                     clipk=0.1)
        sc.ellipsoid(f.t(0, 0.05, 19.4), (1.75 * w + 0.5, 1.3 + 0.5, 2.3), colour, shell=0.15, k=0.3, sharp=0.95,
                     clip=(n, f.t(sx * 0.45 * open_, -0.8, 19.4)), clip2=((0, 0, -1), f.t(0, 0, hem)), clipk=0.1)
    with sc.detail(0.12):
        if studs:
            for zz, xs in ((23.5, (-2.0, -1.4, -0.8, 0.8, 1.4, 2.0)), (22.8, (-1.7, -1.1, 1.1, 1.7))):  # back yoke
                for xx in xs:
                    q = sc.surface(f.t(xx, 5.0, zz), -bk)
                    if q is not None:
                        sc.sphere(q, 0.15, K["CHROME"], k=0.03, sharp=1.0)
            for sx in (-1, 1):  # down each lapel edge
                for z in (23.0, 22.0, 21.0, 20.0):
                    x = sx * (0.3 * open_ + 0.35 + (23.4 - z) * -0.05 * open_)
                    q = sc.surface(f.t(x + sx * 0.35, -5.0, z), fwd)
                    if q is not None:
                        sc.sphere(q, 0.13, K["CHROME"], k=0.03, sharp=1.0)
        if lapel:  # a contrasting lapel trim
            for sx in (-1, 1):
                pts = []
                for z in np.linspace(23.6, 18.2, 7):
                    q = sc.surface(f.t(sx * (0.3 * open_ + 0.15), -5.0, z), fwd)
                    if q is not None:
                        pts.append(q)
                if len(pts) > 1:
                    sc.chain(pts, [0.16] * len(pts), lapel, k=0.04)
        if patch:
            back_patch(sc, f, 20.9)


def back_patch(sc, f, z=20.9, scale=1.0, colours=(CLUB, CLUB_LT)):
    """The club's colours on a back: a horned skull in a ring, a curved top rocker and bottom rocker."""
    bk = unit(rot(f, (0, 1, f.lean)))
    ex = rot(f, (1, 0, 0))
    s = scale
    with sc.detail(0.08):
        q = sc.surface(f.t(0, 5.0, z), -bk)
        if q is None:
            return
        up = unit(np.cross(bk, ex))
        sc.cylinder(q + bk * 0.0, bk, 1.05 * s, 0.07, 0.03, colours[0], k=0.02)
        sc.cylinder(q + bk * 0.06, bk, 0.8 * s, 0.05, 0.02, colours[1], k=0.02)
        sc.ellipsoid(q + bk * 0.1 + up * 0.08 * s, (0.4 * s, 0.07, 0.42 * s), K["PAINT"], axes=(ex, bk), k=0.02)
        for sx in (-1, 1):  # eye holes and horns
            sc.sphere(q + bk * 0.12 + ex * sx * 0.16 * s + up * 0.12 * s, 0.09 * s, colours[1], k=0.01)
            sc.chain([q + bk * 0.1 + ex * sx * 0.32 * s + up * 0.35 * s, q + bk * 0.1 + ex * sx * 0.62 * s + up * 0.55 * s,
                      q + bk * 0.1 + ex * sx * 0.55 * s + up * 0.85 * s], [0.09 * s, 0.07 * s, 0.03], K["PAINT"], k=0.02)
        for zz, bend in ((1.55, 1), (-1.5, -1)):  # rockers: a row of tabs following a curve
            for a in np.linspace(-0.95, 0.95, 7):
                p = f.t(np.sin(a) * 1.8 * s, 5.0, z + zz * s - bend * (1 - np.cos(a)) * 1.1 * s)
                h = sc.surface(p, -bk)
                if h is not None:
                    sc.box(h + bk * 0.02, (0.3 * s, 0.05, 0.26 * s), 0.06, colours[1], axes=(unit(ex * np.cos(a) - up * bend * np.sin(a) * 0.6), bk), k=0.02)
                    sc.box(h + bk * 0.06, (0.2 * s, 0.03, 0.04 * s), 0.01, colours[0], axes=(unit(ex * np.cos(a) - up * bend * np.sin(a) * 0.6), bk), k=0.01)


def spiked_collar(sc, f, colour=K["LEATHER_DK"], spikes=8, lift=0.35, R=0.95, band=0.2):
    nk = f.J["neck"] + (0, 0, lift)
    n = unit(f.hp(0, 0, 1) - f.J["head"]) * 0.4 + np.array([0, 0, 0.6])
    n = unit(n)
    sc.torus(nk, n, R, band, colour=colour, k=0.06)
    u, v = perp_frame(n)
    for a in np.linspace(0, 2 * np.pi, spikes, endpoint=False):
        o = u * np.cos(a) + v * np.sin(a)
        sc.capsule(nk + o * (R + 0.1), nk + o * (R + 0.6), 0.12, 0.03, K["CHROME"], k=0.02, sharp=1.0)


def spiked_band(sc, f, side, colour=K["LEATHER_DK"], at=0.3, n=6):
    """Studded leather wristband with chrome spikes, round the forearm near the wrist."""
    el, w = f.J["elbow" + side], f.J["wrist" + side]
    a = unit(el - w)
    c = w + (el - w) * at
    sc.capsule(c - a * 0.35, c + a * 0.35, 0.72, None, colour, k=0.05)
    uu, vv = perp_frame(a)
    for i in range(n):
        o = uu * np.cos(i * 2 * np.pi / n) + vv * np.sin(i * 2 * np.pi / n)
        sc.capsule(c + o * 0.6, c + o * 1.1, 0.13, 0.04, K["CHROME"], k=0.02, sharp=1.0)


def bandana(sc, f, colour, over_face=False):
    """Bandana: tied over the scalp (knot and tails at the back), or as a mask over nose, mouth and chin."""
    hp = f.hp
    with sc.dense(1.5), sc.detail(0.12):
        if over_face:
            sc.ellipsoid(hp(0, -0.78, -1.15), (1.42, 1.2, 1.1), colour, k=0.2, noise=(0.04, 5, 0),
                         clip=((0, 0, 1), hp(0, 0, -0.45)), clipk=0.1)
            sc.ellipsoid(hp(0, -1.15, -1.9), (0.9, 0.6, 0.7), colour, k=0.3, noise=(0.04, 5, 0))  # point under chin
            sc.capsule(hp(0, 1.55, -0.6), hp(0.25, 2.3, -1.4), 0.22, 0.1, colour, k=0.1)
        else:
            sc.ellipsoid(hp(0, 0.18, 0.45), (1.6, 1.82, 1.72), colour, k=0.15, sharp=0.95,
                         clip=((0, 0, -1), hp(0, 0, 0.35)), clipk=0.1, noise=(0.03, 6, 0))
            for o in (-0.3, 0.3):
                sc.capsule(hp(0, 1.65, 0.45), hp(o, 2.6, -0.7), 0.2, 0.1, colour, k=0.1)


def hubcap_pauldron(sc, f, side, spike=True):
    """A chromed hubcap hammered into a shoulder guard: dished, a ring of lug bolts, a spike through the centre,
    strapped under the arm."""
    sh = f.J["shoulder" + side]
    o = np.array([sgn(side), 0, 0])
    n = unit(o * 0.75 + (0, 0, 1))
    c = sh + o * 0.45 + (0, 0, 0.75)
    sc.ellipsoid(c, (1.75, 1.75, 0.55), K["CHROME"], axes=perp_frame(n)[:2], shell=0.12, k=0.08, sharp=1.0,
                 clip=(-n, c - n * 0.05), mat="metal")
    sc.torus(c - n * 0.02, n, 1.72, 0.12, colour=K["SCRAP_DK"], k=0.04)
    u, v = perp_frame(n)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        sc.cylinder(c + n * 0.38 + (u * np.cos(a) + v * np.sin(a)) * 0.75, n, 0.14, 0.08, 0.03, K["SCRAP_DK"], k=0.02)
    sc.cylinder(c + n * 0.45, n, 0.42, 0.12, 0.05, K["RUST"], k=0.03)
    if spike:
        sc.capsule(c + n * 0.5, c + n * 1.9 + o * 0.25, 0.26, 0.03, K["CHROME"], k=0.04, sharp=1.0)
    sc.torus(sh + o * 0.2 - (0, 0, 0.5), unit(o + (0, 0, 0.3)), 1.15, 0.14, colour=K["LEATHER_DK"], k=0.05)


def sign_pauldron(sc, f, side, colour="#c8a02a", stripe=K["PAINT"]):
    """Three overlapping lames cut from a yellow road sign, riveted to a leather strap over the shoulder."""
    sh = f.J["shoulder" + side]
    o = np.array([sgn(side), 0, 0])
    for i in range(3):
        c = sh + o * (0.35 + 0.4 * i) + (0, 0, 0.95 - 0.75 * i)
        n = unit(o * (0.55 + 0.35 * i) + (0, 0, 1))
        u, v = unit(np.cross(n, (0, 1, 0))), np.array([0, 1.0, 0])
        sc.ellipsoid(c, (1.5 - 0.1 * i, 1.6, 0.6), shade(colour, 0.82) if i == 1 else colour, axes=(u, v), shell=0.1,
                     k=0.06, sharp=1.0, clip=(-n, c - n * 0.02), noise=(0.03, 4, 0))
        for sv in (-1, 1):
            sc.sphere(c + n * 0.48 + v * sv * 1.1, 0.1, K["CHROME"], k=0.02)
    sc.torus(sh + o * 0.2 - (0, 0, 0.5), unit(o + (0, 0, 0.3)), 1.15, 0.14, colour=K["LEATHER_DK"], k=0.05)


def chain_drape(sc, f, side, n=3):
    """Lengths of bike chain hung in loops from the shoulder to the opposite hip, over whatever is worn."""
    ex = rot(f, (1, 0, 0))
    for i in range(n):
        a = f.J["shoulder" + side] + (0, 0, 0.3) - ex * sgn(side) * 0.6
        b = f.t(-sgn(side) * 2.2, -0.2, 17.6 - 0.25 * i)
        mid = (a + b) / 2 + rot(f, (0, -2.4 - 0.35 * i, -0.6 * i))
        q = sc.surface(mid, unit(rot(f, (0, 1, 0))))
        mid = mid if q is None else q + unit(rot(f, (0, -1, 0))) * 0.2
        for p0, p1 in ((a, mid), (mid, b)):
            chain(sc, p0, p1, 0.2, K["CHROME"] if i % 2 == 0 else K["SCRAP"])


# ---------------------------------------------------------------- faces (the psychos' splitting headache)
TEETH, GUM, VEIN = "#e2d8bc", "#4a1412", "#6a3a5a"


def _head_axes(f):
    h = f.J["head"]
    return unit(f.hp(1, 0, 0) - h), unit(f.hp(0, -1, 0) - h), unit(f.hp(0, 0, 1) - h)


def manic_eyes(sc, f, iris="#2a1c14", glow=False, size=1.0):
    """Wide, staring eyes: glossy eyeballs bulging out of the sockets, a small iris dead centre."""
    x, fw, up = _head_axes(f)
    with sc.dense(1.8), sc.detail(0.06):
        for s_ in (-1, 1):
            q = sc.surface(f.hp(s_ * 0.52, -3.5, 0.02), -fw)
            if q is None:
                continue
            sc.sphere(q + fw * 0.0, 0.27 * size, "#ece6d8", k=0.03, sharp=1.0, mat="gloss")
            sc.sphere(q + fw * 0.2 * size, 0.11 * size, iris, k=0.01, sharp=1.0, mat="glow" if glow else "gloss")
            for a in np.linspace(0.3, 2.84, 5):  # upper lid pulled right back: a thin crease above the ball
                sc.capsule(q + (x * np.cos(a) * 0.3 + up * np.sin(a) * 0.3) * size - fw * 0.05,
                           q + (x * np.cos(a + 0.5) * 0.3 + up * np.sin(a + 0.5) * 0.3) * size - fw * 0.05,
                           0.05, None, shade(f.skin, 0.8), k=0.02, sharp=0.95)


def knit_brows(sc, f, colour, bushy=1.0):
    """Brows crushed down and together at the nose, outer ends flung up: pain and fury."""
    with sc.dense(1.6):
        for s_ in (-1, 1):
            sc.capsule(f.hp(s_ * 0.16, -1.62, 0.3), f.hp(s_ * 0.98, -1.33, 0.78), 0.13 * bushy, 0.09 * bushy, colour,
                       sharp=0.97, k=0.06)
            sc.capsule(f.hp(s_ * 0.1, -1.66, 0.42), f.hp(s_ * 0.05, -1.52, 1.0), 0.07, 0.05, f.skin, k=0.05)  # furrow


def bared_teeth(sc, f, gape=0.0, width=0.55, probed=None):
    """Lips peeled back off the teeth: gape 0 is a clenched rictus, ~0.4 a screaming mouth. Returns the mouth point
    on the face (or None).
    probed (default: every face but the orcs', whose heads were tuned to the old fixed offsets): find the real face
    surface first and carve the mouth there, a dark throat behind it and two narrower rows of teeth set back inside
    the lips, so no tooth paint lands on the lips or chin (the whips.snarl approach)."""
    x, fw, up = _head_axes(f)
    if probed is None:
        import sys
        gs = sys.modules.get("greenskins")
        probed = not (gs is not None and getattr(f, "eye", None) == getattr(gs, "ORC_EYE", object()))
    if probed:
        m = sc.surface(f.hp(0, -4.0, -1.0 - gape * 0.3), -fw)
        if m is None:
            return None
        h = 0.16 + gape * 0.34  # half-height of the opening
        with sc.dense(1.8), sc.detail(0.05):
            sc.ellipsoid(m + fw * 0.1, (width + 0.1, 0.6, h + 0.08), None, axes=(x, fw), op="s", k=0.05)
            sc.ellipsoid(m - fw * 0.65, (width, 0.3, h + 0.02), GUM, axes=(x, fw), k=0.03, sharp=1.0)  # throat
            for sz in (1, -1):  # teeth well back in the cavity, narrower than the lips; clenched rows meet
                c = m - fw * 0.42 + up * sz * (max(h - 0.12, 0.07))
                sc.box(c, (width * 0.62, 0.09, 0.07), 0.03, TEETH, axes=(x, fw), k=0.02, sharp=1.0)
                for xx in np.linspace(-width * 0.45, width * 0.45, 4):  # gaps between the teeth
                    sc.box(c + fw * 0.06 + x * xx, (0.018, 0.06, 0.09), 0.01, None, axes=(x, fw), op="s", k=0.01)
        return m
    zc = -1.0 - gape * 0.35
    with sc.dense(1.8), sc.detail(0.06):
        sc.ellipsoid(f.hp(0, -1.78, zc), (width + 0.14, 0.48, 0.26 + gape * 0.55), None, axes=(x, fw), op="s", k=0.07)
        sc.ellipsoid(f.hp(0, -1.18, zc), (width + 0.04, 0.32, 0.22 + gape * 0.5), GUM, axes=(x, fw), k=0.04)
        for z in (-0.9, -1.1 - gape * 0.75):
            sc.box(f.hp(0, -1.4, z), (width * 0.92, 0.14, 0.11), 0.06, TEETH, axes=(x, fw), k=0.03, sharp=1.0)
            for xx in np.linspace(-width * 0.66, width * 0.66, 5):
                sc.box(f.hp(xx, -1.56, z), (0.022, 0.1, 0.15), 0.01, None, axes=(x, fw), op="s", k=0.01)


def _on_skull(sc, f, p):
    """Project a head-space point onto the head's surface along the ray from the head centre."""
    h = f.J["head"]
    d = unit(f.hp(*p) - h)
    q = sc.surface(h + d * 4.5, -d)
    return q, d


def veins(sc, f, paths, colour=VEIN, r=0.1):
    """Raised veins, each a list of head-space points probed onto the skin."""
    for path in paths:
        qs = [q for q, _ in (_on_skull(sc, f, p) for p in path) if q is not None]
        if len(qs) > 1:
            sc.chain(qs, [r] * len(qs), colour, k=0.05, sharp=0.9)


def skull_crack(sc, f, path, glow, drips=()):
    """A split in the skull: a groove carved along head-space points with light welling up out of it, and runs of
    light leaking down from the points listed in drips (indices into path). Returns the probed crack points."""
    pts = [(q, d) for q, d in (_on_skull(sc, f, p) for p in path) if q is not None]
    for (a, da), (b, db) in zip(pts[:-1], pts[1:]):
        sc.capsule(a + da * 0.05, b + db * 0.05, 0.22, None, None, op="s", k=0.05)
    qs = [q - d * 0.08 for q, d in pts]
    sc.chain(qs, [0.12] * len(qs), glow, k=0.04, sharp=1.0, mat="glow")
    h = f.J["head"]
    for i in drips:
        q, d = pts[i]
        run = [q - d * 0.05]
        p = q
        for _ in range(4):  # trickle downhill over the skin
            nxt = p + np.array([0, 0, -0.55]) + d * 0.3
            dd = unit(nxt - h)
            hit = sc.surface(h + dd * 4.5, -dd)
            if hit is None:
                break
            run.append(hit)
            p = hit
        if len(run) > 1:
            sc.chain(run, list(np.linspace(0.14, 0.09, len(run))), glow, k=0.05, sharp=1.0, mat="glow")
    return [q for q, _ in pts]


# ---------------------------------------------------------------- weapons
def sawn_off(sc, grip, g, d):
    v = np.cross(d, g)
    top = grip + g * 0.6
    sc.capsule(grip - g * 0.5, grip + g * 0.4, 0.22, 0.24, K["WOOD"], k=0.05)
    sc.box(top + d * 0.1, (0.3, 0.5, 0.3), 0.08, K["SCRAP_DK"], axes=(v, d), k=0.04)
    for s_ in (-1, 1):
        sc.capsule(top + d * 0.3 + v * s_ * 0.16 + g * 0.05, top + d * 3.0 + v * s_ * 0.16 + g * 0.05, 0.16, None,
                   K["SCRAP_DK"], k=0.02, sharp=1.0)
    sc.box(top + d * 1.3 - g * 0.15, (0.33, 0.9, 0.12), 0.06, K["WOOD"], axes=(v, d), k=0.04)
    sc.torus(top + d * 2.2, d, 0.36, 0.06, colour=K["LEATHER"], k=0.02)  # tape wrap


def crossbow(sc, P0, d, u):
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d)); v = np.cross(d, u)
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.85, 0.22, 0.2, K["WOOD"], k=0.05)
    sc.box(P0 + d * 0.6, (0.22, 2.4, 0.28), 0.1, K["WOOD"], axes=(v, d), k=0.08)
    sc.box(P0 - d * 2.2 - u * 0.3, (0.25, 0.9, 0.45), 0.12, K["WOOD"], axes=(v, unit(d + u * 0.2)), k=0.1)
    tip = P0 + d * 2.9
    for s_ in (-1, 1):  # bow arms from a leaf spring
        sc.chain([tip, tip + v * s_ * 1.6 - d * 0.2, tip + v * s_ * 2.6 - d * 0.9], [0.16, 0.12, 0.08], K["SCRAP"], k=0.05)
        sc.capsule(tip + v * s_ * 2.6 - d * 0.9, P0 + d * 0.1 + u * 0.15, 0.04, None, "#d8d0c0", k=0.01)  # string
    sc.capsule(P0 + d * 0.0 + u * 0.32, P0 + d * 3.4 + u * 0.32, 0.06, None, K["SCRAP_DK"], k=0.02)  # bolt
    sc.octa(P0 + d * 3.6 + u * 0.32, 0.12, 2.2, K["CHROME"], k=0.02)


def pipe_spear(sc, gr, gl, blade_w=1.0):
    d = unit(gl - gr)
    bw = blade_w
    A, B = gr - d * 3.0, gl + d * 6.5
    sc.capsule(A, B, 0.2, 0.2, K["SCRAP_DK"], k=0.04)
    for t in (0.15, 0.55):
        sc.torus(A + (B - A) * t, d, 0.24, 0.08, colour=K["CLOTH"], k=0.02, noise=(0.02, 10, 2))
    side = unit(np.cross(d, (0, 0, 1)))
    sc.box(B + d * 1.4, (0.55 * bw, 1.7, 0.07), 0.06, K["CHROME"], axes=(side, d), k=0.03, sharp=1.0)  # blade from a sign
    sc.ellipsoid(B + d * 3.0, (0.55 * bw, 0.8 * bw ** 0.5, 0.07), K["CHROME"], axes=(side, d), k=0.03, sharp=1.0,
                 clip=(-d, B + d * 3.0))
    if bw > 1.2:  # barbs cut into the wider blade's shoulders, pointing back
        for sd in (-1, 1):
            sc.capsule(B + d * 0.5 + side * sd * 0.5 * bw, B - d * 0.3 + side * sd * 0.75 * bw, 0.1, 0.03, K["CHROME"],
                       k=0.03, sharp=1.0)
    for t in (0.6, 1.8):
        sc.sphere(B + d * t + side * 0.3, 0.09, K["SCRAP_DK"], k=0.02)


def wrench(sc, grip, g, size=1.0):
    s = size
    sc.capsule(grip - g * 0.8, grip + g * 5.2 * s, 0.24 + 0.04 * s, 0.26 * s, K["SCRAP"], k=0.05)
    head = grip + g * 5.6 * s
    side = unit(np.cross(g, (0, 1, 0))) if abs(g[1]) < 0.9 else np.array([1.0, 0, 0])
    sc.box(head, (1.0 * s, 0.55 * s, 0.4 * s), 0.15, K["SCRAP"], axes=(side, g), k=0.06)
    sc.box(head + g * 0.4 * s, (0.35 * s, 0.5 * s, 0.5 * s), 0.05, None, axes=(side, g), op="s", k=0.03)
    sc.capsule(grip - g * 0.8, grip + g * 0.6, 0.3, None, K["LEATHER_DK"], k=0.04, noise=(0.03, 10, 2))
    if s > 1.2:  # big enough for barbed wire wound round the jaw end
        for t in np.linspace(3.2, 4.8, 5):
            sc.torus(grip + g * t * s, g, 0.38 * s, 0.05, colour=K["SCRAP_DK"], k=0.01)
            sc.capsule(grip + g * t * s + side * 0.38 * s, grip + g * t * s + side * 0.62 * s, 0.05, 0.01,
                       K["SCRAP_DK"], k=0.01)


def molotov(sc, grip, g):
    sc.capsule(grip - g * 0.4, grip + g * 0.6, 0.14, 0.16, "#3e5a3a", k=0.03, mat="gloss")
    sc.capsule(grip - g * 0.4, grip - g * 1.7, 0.42, 0.42, "#3e5a3a", k=0.06, mat="gloss")
    sc.capsule(grip + g * 0.6, grip + g * 1.2, 0.18, 0.1, K["CLOTH"], k=0.04)
    sc.capsule(grip + g * 1.2, grip + g * 2.2 + (0, 0, 0.4), 0.3, 0.03, K["FIRE"], k=0.08, sharp=0.6, mat="glow")


def scrap_smg(sc, P0, d, u):
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d)); v = np.cross(d, u)
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.35, P0 - g * 0.85, 0.24, 0.22, K["RUBBER"], k=0.06)
    sc.box(P0 + d * 0.2, (0.3, 1.4, 0.45), 0.12, K["SCRAP_DK"], axes=(v, d), k=0.05)
    sc.capsule(P0 + d * 1.5, P0 + d * 3.4, 0.16, None, K["SCRAP"], k=0.03)
    sc.capsule(P0 + d * 2.0 - u * 0.25, P0 + d * 3.2 - u * 0.25, 0.26, None, K["RUST"], k=0.04)
    sc.box(P0 + d * 0.7 - u * 1.1, (0.15, 0.22, 0.8), 0.05, K["SCRAP"], axes=(v, d), k=0.03)
    sc.capsule(P0 - d * 1.2 + u * 0.1, P0 - d * 2.6 - u * 0.2, 0.09, None, K["SCRAP"], k=0.03)  # wire stock
    sc.capsule(P0 - d * 1.2 - u * 0.5, P0 - d * 2.6 - u * 0.4, 0.09, None, K["SCRAP"], k=0.03)
    sc.box(P0 - d * 2.65 - u * 0.15, (0.25, 0.1, 0.45), 0.05, K["RUBBER"], axes=(v, d), k=0.03)
    sc.torus(P0 + d * 1.0, d, 0.36, 0.07, colour=K["CLOTH"], k=0.02, noise=(0.02, 10, 2))


AXE_RED = "#8e2a1c"
STRIPS = ("#a58a64", "#6b5a48", "#8a7a4a", "#6e6a3e", "#4a3022", "#9a8a5e")  # ghillie rags and dead grass


def fire_axe(sc, g, s, w, length=5.4, lo=1.4, head=1.0):
    """Fire axe: long haft along s from below the grip, the flared blade facing w, a pick on the back."""
    s = unit(s)
    w = unit(np.asarray(w, float) - s * np.dot(w, s))
    sc.capsule(g - s * lo, g + s * length, 0.21, 0.18, K["WOOD"], k=0.04, noise=(0.02, 8, 1))
    for t in (-lo + 0.3, -lo + 0.7):  # tape at the knob
        sc.torus(g + s * t, s, 0.23, 0.08, colour=K["RUBBER"], k=0.02)
    t = g + s * (length - 0.35)
    h = head
    sc.box(t, (0.42 * h, 0.48 * h, 0.3), 0.08, AXE_RED, axes=(w, s), k=0.04, sharp=1.0)       # eye of the head
    sc.box(t + w * 0.95 * h, (0.6 * h, 0.42 * h, 0.13), 0.05, AXE_RED, axes=(w, s), k=0.04, sharp=1.0)  # cheek
    sc.ellipsoid(t + w * 1.35 * h, (0.62 * h, 1.05 * h, 0.12), AXE_RED, axes=(w, s), k=0.04, sharp=1.0,
                 clip=(-w, t + w * 1.35 * h))
    sc.ellipsoid(t + w * 1.38 * h, (0.62 * h, 1.06 * h, 0.11), K["CHROME"], axes=(w, s), k=0.02, sharp=1.0,
                 clip=(-w, t + w * 1.78 * h), mat="metal")                                     # ground edge
    sc.capsule(t - w * 0.3, t - w * 1.75 * h - s * 0.35, 0.24, 0.06, AXE_RED, k=0.04, sharp=1.0)  # pick


def scrap_hatchet(sc, g, s, w, length=3.4):
    """Hatchet from a pipe and a sharpened square of road sign, bolted through, grip bound in rag."""
    s = unit(s)
    w = unit(np.asarray(w, float) - s * np.dot(w, s))
    sc.capsule(g - s * 0.9, g + s * length, 0.2, 0.2, K["SCRAP_DK"], k=0.04)
    sc.capsule(g - s * 0.8, g + s * 0.7, 0.27, None, K["CLOTH"], k=0.04, noise=(0.03, 10, 2))
    t = g + s * (length - 0.6)
    sc.box(t + w * 0.9 - s * 0.1, (0.9, 0.7, 0.07), 0.05, "#3a5a6a", axes=(w, unit(s + w * 0.25)), k=0.03, sharp=1.0)
    sc.box(t + w * 1.7, (0.14, 0.85, 0.06), 0.04, K["CHROME"], axes=(w, unit(s + w * 0.25)), k=0.02, sharp=1.0,
           mat="metal")
    sc.box(t + w * 0.9, (0.5, 0.25, 0.08), 0.03, "#d8d2c2", axes=(w, unit(s + w * 0.25)), k=0.02)  # sign stripe
    for o in (-0.35, 0.35):
        sc.sphere(t + w * 0.35 + s * o, 0.13, K["CHROME"], k=0.02)


def long_rifle(sc, P0, d, u, length=8.6, stock=3.3, scope=True, wrap=None, bipod_z=None, down=(0, 0, -1), seed=0):
    """Scrap-built long rifle: wooden stock with a leather cheek pad, bolt action, long barrel with a pipe muzzle
    brake, an old brass telescope for a scope on hose clamps. wrap: colours for rag strips bound round it and
    hanging off it (ghillie); bipod_z: splay bent-rod bipod legs from the forend down to that height."""
    d = unit(d)
    u = unit(np.asarray(u, float) - d * np.dot(u, d))
    v = np.cross(d, u)
    ax = (v, d)
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.24, 0.22, K["WOOD"], k=0.05)                        # wrist / grip
    sc.box(P0 + d * 0.7 - u * 0.05, (0.3, 1.3, 0.4), 0.1, K["SCRAP_DK"], axes=ax, k=0.05, sharp=1.0)  # receiver
    sc.box(P0 + d * 2.8 - u * 0.22, (0.33, 1.45, 0.38), 0.14, K["WOOD"], axes=ax, k=0.06)          # forend
    sc.box(P0 - d * (stock * 0.6) - u * 0.32, (0.3, stock * 0.45, 0.55), 0.2, K["WOOD"], axes=ax, k=0.12)
    sc.box(P0 - d * (stock + 0.02) - u * 0.32, (0.33, 0.12, 0.62), 0.06, K["RUBBER"], axes=ax, k=0.04)  # butt pad
    sc.box(P0 - d * 1.7 + u * 0.18, (0.33, 0.65, 0.16), 0.1, K["LEATHER"], axes=ax, k=0.05)        # cheek pad
    sc.capsule(P0 + d * 1.6, P0 + d * length, 0.15, None, K["SCRAP_DK"], k=0.03, sharp=1.0)       # barrel
    sc.cylinder(P0 + d * (length + 0.3), d, 0.27, 0.4, 0.06, K["SCRAP"], k=0.03)                   # pipe brake
    for t in (-0.2, 0.2):
        sc.box(P0 + d * (length + 0.3 + t), (0.3, 0.06, 0.12), 0.02, None, axes=ax, op="s", k=0.01)
    sc.capsule(P0 + d * 0.25 + u * 0.1, P0 + d * 0.05 + v * 0.75 - u * 0.15, 0.08, None, K["SCRAP"], k=0.02)  # bolt
    sc.sphere(P0 + d * 0.05 + v * 0.8 - u * 0.15, 0.17, K["SCRAP"], k=0.02)
    if scope:
        so = u * 0.95
        sc.capsule(P0 - d * 0.6 + so, P0 + d * 2.2 + so, 0.25, 0.25, K["BRASS"], k=0.03, mat="metal")
        sc.capsule(P0 + d * 2.0 + so, P0 + d * 2.9 + so, 0.27, 0.36, K["BRASS"], k=0.03, mat="metal")  # objective
        sc.cylinder(P0 + d * 2.95 + so, d, 0.3, 0.04, 0.02, K["GLASS"], k=0.02, mat="gloss")
        sc.cylinder(P0 - d * 0.7 + so, d, 0.3, 0.14, 0.05, K["RUBBER"], k=0.03)                   # eyecup
        for t in (0.0, 1.4):  # hose clamps
            sc.capsule(P0 + d * t + u * 0.3, P0 + d * t + so, 0.12, None, K["SCRAP"], k=0.03)
            sc.torus(P0 + d * t + so, d, 0.3, 0.07, colour=K["CHROME"], k=0.02)
    dn = unit(np.asarray(down, float))
    if bipod_z is not None:
        b = P0 + d * (length - 2.6) - u * 0.2
        for s_ in (-1, 1):
            ft = b + v * s_ * 1.1 + d * 0.5
            ft = ft + dn * ((ft[2] - bipod_z) / max(-dn[2], 0.2))
            sc.capsule(b, ft, 0.14, 0.12, K["SCRAP"], k=0.03)
            sc.sphere(ft, 0.2, K["RUBBER"], k=0.03)
        sc.torus(b, d, 0.24, 0.08, colour=K["SCRAP"], k=0.02)
    if wrap:
        rng = np.random.default_rng(seed)
        for i, t in enumerate(np.linspace(-stock + 0.6, length - 0.4, 9)):
            c = wrap[i % len(wrap)]
            p = P0 + d * t + (u * 0.1 if t > 1.4 else -u * 0.3)
            rr = 0.28 if t > 1.4 else 0.62
            sc.torus(p, d, rr, 0.12, colour=c, k=0.03, noise=(0.03, 10, 2))
            for j in range(2):  # strips hanging off each binding
                a = p + v * rng.uniform(-0.3, 0.3) + dn * rr * 0.8
                b = a + dn * rng.uniform(0.9, 1.7) + d * rng.uniform(-0.3, 0.3) + v * rng.uniform(-0.4, 0.4)
                sc.capsule(a, b, 0.15, 0.08, wrap[(i + j + 1) % len(wrap)], k=0.04, noise=(0.03, 9, 1))


# ---------------------------------------------------------------- the gang
def rd_warlord(sc):
    SKIN = "#c08a62"
    f = raider(sc, 1, SKIN, legs=WIDE, build="heavy", head_tilt=0.06, head_turn=0.1, lean=0.05, nose=1.2)
    f.trousers(K["LEATHER_DK"], thick=0.26)
    f.boots(K["LEATHER"], height=0.5, cuff=K["SCRAP"])
    f.torso(chest=False)
    sc.ellipsoid(f.t(0, -0.55, 19.0), (2.05 * f.w, 1.55, 2.0), SKIN, k=0.9, sharp=0.8)  # a fighter's gut
    sc.ellipsoid(f.t(0, 0.2, 17.9), (2.25 * f.w, 1.7, 1.3), SKIN, k=0.8, sharp=0.8)       # thick round waist
    scrap_plate(sc, f)
    # wide studded kidney belt round the round waist, a buckle belt over it
    sc.ellipsoid(f.t(0, 0.05, 17.6), (2.35 * f.w + 0.2, 1.95, 0.95), K["LEATHER_DK"], k=0.3, sharp=0.95,
                 clip=((0, 0, 1), f.t(0, 0, 18.35)), clip2=((0, 0, -1), f.t(0, 0, 16.8)), clipk=0.1)
    with sc.detail(0.1):
        for a in np.linspace(-np.pi, np.pi, 18, endpoint=False):
            q = sc.surface(f.t(6 * np.sin(a), -6 * np.cos(a), 17.6), unit(rot(f, (-np.sin(a), np.cos(a), 0))))
            if q is not None:
                sc.sphere(q, 0.13, K["CHROME"], k=0.03, sharp=1.0)
    c = f.belt(17.1, K["LEATHER"], K["CHROME"], thick=0.3)
    # coattails: heavy hide strips riveted to the kidney belt all round the sides and back, their tops tucked
    # up inside the belt so they grow out of it, hanging and flaring a little to the knees
    rng = np.random.default_rng(1)
    for i, a in enumerate(np.linspace(0.55 * np.pi, 1.45 * np.pi, 9)):
        d = rot(f, (np.sin(a), -np.cos(a), 0))
        tg = np.cross((0, 0, 1), d)
        top = f.t(0, 0.05, 17.5) + d * (2.25 * f.w * abs(np.sin(a)) + 1.6 * abs(np.cos(a)))
        ln = rng.uniform(3.6, 4.6)
        bot = top + d * 0.9 + np.array([0, 0, -ln])
        dn = unit(bot - top)
        mid = (top + bot) / 2 - dn * 0.3  # reach well up inside the kidney belt
        nrm = unit(d - dn * np.dot(d, dn))
        col = "#5a4632" if i % 2 else "#4a3828"
        sc.box(mid, (0.62, 0.12, ln / 2 + 0.3), 0.08, col, axes=(tg, nrm), k=0.15, sharp=0.95, noise=(0.05, 5, 1))
        sc.sphere(top + d * 0.2 + np.array([0, 0, -0.55]), 0.12, K["CHROME"], k=0.02, sharp=1.0)
    fwd = unit((0.15, -0.5, -1))
    s_ = unit(np.array([0, -1.0, 0.3]) - fwd * np.dot((0, -1.0, 0.3), fwd))
    place_hand(f, R, anchor(f, -0.4, -1.2, -6.6), fwd, np.cross(s_, fwd), pole=(-1, 0.5, -0.4))
    place_hand(f, L, f.J["shoulderL"] + (0.6, -2.2, -4.8), (-0.3, -0.6, -0.6), (-0.3, 0, -1), "fist", pole=(1, 0.3, -0.8))
    for sd in (R, L):
        tyre_pauldron(sc, f, sd)
        f.wraps(sd, K["LEATHER"], 0.6)
    sawn_off(sc, f.J["gripR"], unit(f.J["gripaxisR"]), fwd)
    chain(sc, f.J["shoulderL"] + (0.2, -1.5, 0.8), c + (-2.0, -0.8, 0.0), 0.26)  # chain across the chest
    sc.ellipsoid(f.J["neck"] + (0, 0.4, -0.3), (2.2, 1.7, 0.8), "#6e5c48", k=0.4, noise=(0.12, 4, 1))  # fur collar
    f.head()
    f.brows("#2a1a12", 1.4)
    with sc.dense(1.6):  # welded jaw mask with breathing slots
        fw = unit(f.hp(0, -1, 0) - f.J["head"])
        sc.ellipsoid(f.hp(0, -0.9, -0.95), (1.3, 1.0, 0.95), K["SCRAP"], k=0.15, sharp=0.97,
                     clip=(unit(f.hp(0, 0, 1) - f.J["head"]), f.hp(0, 0, -0.55)), clipk=0.05)
        for x in (-0.45, 0.0, 0.45):
            sc.box(f.hp(x, -1.95, -1.0), (0.08, 0.2, 0.32), 0.03, None, axes=((1, 0, 0), fw), op="s", k=0.02)
        rivets(sc, f.hp(0, -1.85, -0.95), ((1, 0, 0), (0, 0, 1)), (1.0, 0.5), 6)
    war_paint(sc, f)
    mohawk(sc, f, "#b0281e", 1.2)
    return f


def rd_harpooner(sc):
    SKIN = "#7a4e32"
    f = raider(sc, 2, SKIN, legs=AIM, build="muscular", head_turn=-0.15, lean=0.12, drop=0.4)
    f.trousers(K["CLOTH"], thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.4)
    f.torso(chest=False)
    bare_chest(sc, f)
    for sx in (-1, 1):
        sc.torus(f.t(0, 0.2, 21.0), unit((sx * 0.6, 0.02, 0.8)), 2.95, 0.12, Rv=1.95, colour=K["LEATHER_DK"], k=0.06)
    f.belt(17.4, K["LEATHER_DK"], K["SCRAP"])
    d0 = unit((0.25, -0.85, 0.35))
    fr, fl = unit((0.3, -0.85, 0.2)), unit((-0.2, -0.9, 0.3))
    f.arm(R, (-4.2, 0.6, 19.6), (-2.6, -1.6, 18.2), "grip", palm=np.cross(d0, fr), fwd=fr)
    f.arm(L, (3.6, -2.4, 20.0), (1.4, -4.4, 20.8), "grip", palm=np.cross(fl, d0), fwd=fl)
    tyre_pauldron(sc, f, L, spikes=False)
    wraps(sc, f, R); wraps(sc, f, L)
    pipe_spear(sc, f.J["gripR"], f.J["gripL"], blade_w=1.8)
    f.head()
    f.brows("#1a1210", 1.1)
    goggles(sc, f, on_eyes=True)
    mohawk(sc, f, "#e8e2d0", 1.0)
    return f


def rd_crossbow(sc):
    """Road-gang crossbow scout: a long black leather riding duster with the club patch on the back and a studded
    yoke, a shirt of patched rags, a bolt bandolier and a strap of pouches, tyre-rubber knee pads, buckled riding
    boots, studded wristbands; bandana over the scalp, a red rag over the face, goggles down."""
    SKIN, COAT, SHIRT = "#e0b896", "#2e2420", "#4e4c3a"
    f = raider(sc, 3, SKIN, legs=AIM, build="slim", head_tilt=0.15, head_turn=0.0)
    f.trousers(K["CLOTH"], thick=0.22)
    f.boots(K["LEATHER"], height=0.62, cuff=K["LEATHER_DK"])
    for sd in (R, L):  # boot buckles, knee pads cut from a tyre
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        for t in (0.25, 0.45):
            p = an + (kn - an) * t
            sc.torus(p, kn - an, 0.76, 0.09, colour=K["LEATHER_DK"], k=0.03)
            sc.box(p + np.array([sgn(sd) * 0.75, -0.1, 0]), (0.08, 0.18, 0.16), 0.03, K["CHROME"], k=0.02)
        sc.ellipsoid(kn + (0, -0.55, 0.05), (0.85, 0.45, 0.95), K["RUBBER"], k=0.15, sharp=0.95, noise=(0.03, 10, 2))
        sc.torus(kn + (0, 0.05, 0.05), (0, 0, 1), 0.9, 0.1, colour=K["LEATHER_DK"], k=0.03)
    f.torso(colour=SHIRT)
    f.shirt(SHIRT, thick=0.18, noise=(0.05, 4, 0))
    duster(sc, f, COAT)
    biker_cut(sc, f, COAT, open_=1.3, patch=True)  # the duster's upper body: open V front, studded yoke, colours
    bandolier(sc, f, side=1, shells=K["SCRAP_DK"])
    c = f.belt(17.5, K["LEATHER"], K["CHROME"])
    for x in (-1.6, -0.6, 1.4):  # pouches on the belt
        q = sc.surface(f.t(x, -5, 16.9))
        if q is not None:
            sc.box(q + (0, 0.1, 0), (0.42, 0.3, 0.5), 0.12, K["LEATHER_DK"], k=0.08)
            sc.box(q + (0, -0.15, 0.4), (0.44, 0.12, 0.18), 0.05, K["LEATHER"], k=0.04)
    with sc.detail(0.1):  # patched rags on the shirt
        for x, z, col in ((-0.35, 21.3, "#8a7a52"), (0.3, 19.6, "#5a4a3a")):
            q = sc.surface(f.t(x, -5, z))
            if q is not None:
                sc.box(q, (0.35, 0.05, 0.3), 0.05, col, axes=((1, 0, 0.15), (0, 1, 0)), k=0.03)
                for t in np.linspace(-0.3, 0.3, 4):
                    sc.sphere(q + (t, -0.06, 0.3), 0.04, K["PAINT"], k=0.01)
    P0, d, u = low_ready(f); P0 = P0 + (0.3, -0.4, 0.8)
    hold(f, P0, d, u, fore=2.0)
    for sd in (R, L):
        f.sleeve(sd, COAT, thick=0.2, to=0.75, noise=(0.05, 4, 0))
        spiked_band(sc, f, sd, K["LEATHER"], at=0.35, n=5)
    for t in np.linspace(0.15, 0.7, 4):  # studs down the outside of the sleeves
        for sd in (R, L):
            sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
            p = sh + (el - sh) * t
            o = np.array([sgn(sd), 0, 0])
            q = sc.surface(p + o * 2.5, -o, reach=2.5)
            if q is not None:
                sc.sphere(q, 0.12, K["CHROME"], k=0.02, sharp=1.0)
    crossbow(sc, P0, d, u)
    f.head()
    f.brows("#3a2a1a", 0.7)
    bandana(sc, f, "#8a3a2a", over_face=True)
    bandana(sc, f, K["PAINT"])
    goggles(sc, f, on_eyes=True)
    # hip quiver hung off the belt on her left, bolts up, so the colours on her back stay clear
    qa, qb = f.t(3.0, 0.5, 17.4), f.t(3.4, 1.4, 13.2)
    sc.capsule(qa, qb, 0.5, 0.42, K["LEATHER"], k=0.1)
    sc.capsule(c + rot(f, (2.0, 0.6, 0.0)), qa + (0, 0, -0.3), 0.14, None, K["LEATHER_DK"], k=0.04)
    ax_ = unit(qa - qb)
    for i in range(5):
        p = qa + rot(f, ((i - 2) * 0.17, 0.12 * (i % 2), 0))
        sc.capsule(p - ax_ * 0.5, p + ax_ * 1.5, 0.07, None, K["SCRAP_DK"], k=0.02)
        sc.octa(p + ax_ * 1.6, 0.1, 2.0, "#a8321e", k=0.02)  # red fletching
    return f


def rd_firebug(sc):
    """Firebug: a molotov wound back to throw, a lit zippo held out in the other hand; cropped leather top under a
    studded club cut, a road-sign pauldron striped like a hazard board, a hubcap guard on the throwing arm, a
    spiked collar, a jerrycan of petrol on her back with a hose to the bottle rack on her hip; flame-dyed mohawk."""
    SKIN = "#b88a6a"
    f = raider(sc, 4, SKIN, legs=AIM, build="slim", female=True, head_turn=-0.1, head_tilt=-0.1, lean=-0.05)
    f.trousers(K["LEATHER_DK"], thick=0.22)
    f.boots(K["LEATHER"], height=0.6, cuff=K["SCRAP"])
    f.torso(colour=K["LEATHER"])
    f.shirt(K["LEATHER"], thick=0.2, to_hips=False)  # cropped leather top over a bare midriff
    biker_cut(sc, f, K["LEATHER_DK"], open_=1.6, hem=19.0, lapel=CLUB)
    bandolier(sc, f, side=1, shells="#3e5a3a", w=f.w * 1.08)
    c = f.belt(17.6, K["LEATHER_DK"], K["CHROME"])
    for x in (1.5, 2.2):  # spare bottles in a rack on her hip, rags stuffed in
        p = f.t(x, -1.2 + 0.5 * (x - 1.5), 16.0)
        sc.capsule(p, p + (0, 0, 1.4), 0.38, 0.36, "#3e5a3a", k=0.06, mat="gloss")
        sc.capsule(p + (0, 0, 1.4), p + (0, 0, 2.2), 0.15, 0.12, "#3e5a3a", k=0.03, mat="gloss")
        sc.capsule(p + (0, 0, 2.1), p + (0.1, 0, 2.7), 0.16, 0.08, K["CLOTH"], k=0.04)
        sc.torus(p + (0, 0, 0.7), (0, 0, 1), 0.42, 0.08, colour=K["LEATHER_DK"], k=0.02)
    place_hand(f, R, anchor(f, -0.6, 1.8, 3.4), (0, 0.3, 1), (1, 0, 0), pole=(-1, 0.6, -0.5))
    place_hand(f, L, f.J["shoulderL"] + (0.8, -5.8, 1.4), (0.2, -1, 0.3), (0, 0, -1), "open", pole=(1, 0, -0.6))
    sign_pauldron(sc, f, L)
    hubcap_pauldron(sc, f, R, spike=False)
    wraps(sc, f, R)
    spiked_band(sc, f, L, K["LEATHER_DK"], at=0.3, n=5)
    molotov(sc, f.J["gripR"], unit(f.J["gripaxisR"]))
    # a lit zippo on the open left palm
    wl = f.J["wristL"]
    pl = wl + np.array([0.1, -0.75, 0.35])
    sc.box(pl, (0.22, 0.14, 0.3), 0.04, K["CHROME"], k=0.03, mat="metal")
    sc.capsule(pl + (0, 0, 0.3), pl + (0.05, -0.05, 1.15), 0.2, 0.03, K["FIRE"], k=0.08, sharp=0.6, mat="glow")
    # jerrycan on her back, a hose looping round to the bottle rack
    bk = f.t(0.3, 2.4, 20.2)
    ex, ey = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    ez = np.cross(ex, ey)
    sc.box(bk, (1.4, 0.65, 1.8), 0.2, "#7a1e16", axes=(ex, ey), k=0.15)
    sc.box(bk + ey * 0.66, (1.0, 0.04, 1.3), 0.15, shade("#7a1e16", 0.8), axes=(ex, ey), k=0.06)  # pressed X panel
    sc.capsule(bk + ez * 1.8 + ex * 0.8, bk + ez * 2.3 + ex * 0.9, 0.22, None, K["SCRAP_DK"], k=0.04)
    sc.chain([bk + ez * 2.3 + ex * 0.9, f.t(2.8, 1.4, 21.0), f.t(3.0, 0.0, 18.4), f.t(2.2, -0.6, 17.6)],
             [0.13] * 4, K["RUBBER"], k=0.05)
    spiked_collar(sc, f, spikes=7)
    f.head()
    f.brows("#1a1210", 0.8)
    with sc.dense(1.4):  # shaved sides, stubble
        sc.ellipsoid(f.hp(0, 0.15, 0.3), (1.48, 1.72, 1.78), "#2a1a14", k=0.1, sharp=0.95,
                     clip=((0, 0, -1), f.hp(0, 0, 0.25)), clip2=(unit(f.hp(0, -1, 0.4) - f.J["head"]), f.hp(0, -1.2, 0)))
    mohawk(sc, f, "#d8501a", 1.35)
    war_paint(sc, f, "#7a1a14")
    goggles(sc, f, on_eyes=False)
    return f


def rd_brute(sc):
    SKIN, OVERALL = "#5a3a2a", "#4a5a6a"
    f = raider(sc, 5, SKIN, legs=WIDE, build="heavy", head_turn=0.2, head_tilt=0.05)
    f.trousers(OVERALL, thick=0.26)
    f.boots(K["LEATHER_DK"], height=0.45, cuff=K["CHROME"])
    f.torso(chest=False)
    bare_chest(sc, f)
    sc.ellipsoid(f.t(0, -0.6, 19.0), (1.95 * f.w, 1.45, 1.9), SKIN, k=0.9, sharp=0.8)  # belly
    biker_cut(sc, f, K["LEATHER_DK"], open_=2.2, lapel=CLUB)  # wide open over the bare chest
    c = f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.45)
    chain(sc, f.t(-1.4, -1.9, 17.2), f.t(-2.6, 0.2, 15.9), 0.2, K["CHROME"])  # wallet chain
    f.arm(R, (-4.9, 0.8, 21.8), (-4.2, -0.4, 25.0), "grip", palm=(0.6, 0.6, 0), fwd=(0.4, -0.5, 0.75))  # wrench on shoulder
    f.arm(L, (4.8, 0.0, 19.4), (5.0, -1.6, 16.2), "fist", palm=(-1, 0, 0))
    g, s_ = f.J["gripR"], unit(f.J["gripaxisR"])
    wrench(sc, g, -s_ if s_[1] < 0 else s_, size=1.45)
    spiked_band(sc, f, R)
    spiked_collar(sc, f)
    el, wr = f.J["elbowL"], f.J["wristL"]
    for t in np.linspace(0.15, 0.85, 4):  # chain wrapped around the left forearm, end hanging
        sc.torus(el + (wr - el) * t, wr - el, 0.85, 0.16, colour=K["SCRAP"], k=0.03)
    chain(sc, wr + (0.4, 0, -0.2), wr + (0.6, -0.3, -4.0), 0.25)
    tyre_pauldron(sc, f, R, spikes=False)
    f.head()
    f.brows("#1a1210", 1.3)
    f.beard("full", "#1a1210", length=0.8)
    hp = f.hp  # welding mask pushed up on the forehead
    sc.box(hp(0, -1.1, 1.6), (1.2, 0.2, 0.9), 0.25, K["SCRAP_DK"], axes=((1, 0, 0), unit(hp(0, -0.3, 1) - f.J["head"])),
           k=0.1)
    sc.box(hp(0, -1.4, 1.65), (0.6, 0.05, 0.25), 0.05, K["GLASS"], axes=((1, 0, 0), unit(hp(0, -0.3, 1) - f.J["head"])),
           k=0.03)
    return f


def rd_scav(sc):
    SKIN, PACK = "#9a6a4a", "#5a5040"
    f = raider(sc, 6, SKIN, legs=STAND, build="avg", head_turn=0.4, head_tilt=0.0)
    f.trousers(K["CLOTH"], thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.45)
    f.torso(colour=K["CLOTH"])
    f.shirt(K["CLOTH"], thick=0.18, noise=(0.07, 4, 0))
    bandolier(sc, f, side=-1)
    f.belt(17.5, K["LEATHER_DK"], K["SCRAP"])
    P0, d, u = low_ready(f, turn=0.15)
    hold(f, P0, d, u, fore=2.0)
    for sd in (R, L):
        f.sleeve(sd, K["CLOTH"], thick=0.18, to=0.55, noise=(0.07, 4, 0))
    scrap_smg(sc, P0, d, u)
    sc.box(f.t(0, 2.7, 21.0), (1.6, 0.8, 2.0), 0.35, PACK, k=0.2, noise=(0.05, 4, 0))  # pack with a jerrycan
    sc.box(f.t(0, 3.7, 20.4), (1.2, 0.35, 1.5), 0.2, "#6a2a22", k=0.1)
    sc.capsule(f.t(-0.5, 3.7, 22.0), f.t(0.5, 3.7, 22.0), 0.12, None, K["SCRAP_DK"], k=0.05)
    f.head()
    f.brows("#1a1210", 0.9)
    with sc.detail(0.15):  # dreadlocks
        for a in np.linspace(-2.2, 2.2, 9):
            top = f.hp(1.3 * np.sin(a), 1.3 * np.cos(a) * 0.9 + 0.2, 0.6)
            sc.chain([top, top + (0, 0.3, -1.5), top + (0, 0.5, -3.0)], [0.24, 0.2, 0.16], "#2a1a12", k=0.1,
                     noise=(0.04, 8, 2))
        sc.ellipsoid(f.hp(0, 0.2, 0.55), (1.55, 1.75, 1.35), "#2a1a12", k=0.2, clip=((0, 0, -1), f.hp(0, 0, 0.0)),
                     noise=(0.04, 8, 2))
    goggles(sc, f, on_eyes=False)
    return f


def rd_radio(sc):
    """Radio operator mid-stride, bellowing coordinates into a handset jammed to his ear and flinging his other arm
    out to point the gang at the target; a huge chrome ghetto-blaster strapped across his back (twin speakers, tape
    deck, carry handle, a car battery slung under it) with a bent car aerial trailing a red rag. Dressed for the
    road: a studded leather cut over a torn black tee, patched black biker leathers with scrap knee plates and laced
    seams, a wallet chain, spiked wristband; the club's skull stencilled on the boombox's flank."""
    SKIN, VEST, TEE, JEANS, CASE = "#6a4430", K["LEATHER_DK"], "#2a2624", "#3a2a22", "#4e5a44"
    STRIDE = (((-2.2, -3.6, 10.0), (-2.5, -4.6, 4.1), (-0.3, -1, 0)), ((2.0, 2.2, 9.8), (2.4, 4.8, 4.4), (0.3, -1, 0.25)))
    f = raider(sc, 10, SKIN, legs=STRIDE, build="avg", lean=0.2, twist=-0.45, drop=0.9, head_turn=-0.2,
               head_tilt=-0.12, roll=0.12)
    f.trousers(JEANS, thick=0.24)
    boots(f, K["LEATHER_DK"], height=0.5, cuff=K["CHROME"])
    for sd in (R, L):  # biker leathers: scrap knee plates, laced outer seams, a patch on the thigh
        kn, hip = f.J["knee" + sd], f.J["hip" + sd]
        ax = unit(hip - kn)
        n = unit(rot(f, (0, -1, 0)) - ax * np.dot(rot(f, (0, -1, 0)), ax))
        side_ = unit(np.cross(n, ax))
        sc.box(kn + n * 0.75, (0.62, 0.12, 0.75), 0.08, K["RUST"], axes=(side_, n), k=0.06, noise=(0.04, 5, 0))
        rivets(sc, kn + n * 0.85, (side_, ax), (0.45, 0.55), 4)
        out = side_ if np.dot(side_, rot(f, (sgn(sd), 0, 0))) > 0 else -side_
        for t in np.linspace(0.15, 0.85, 6):  # lacing up the outer seam
            q = sc.surface(kn + (hip - kn) * t + out * 3.0, -out, reach=4)
            if q is not None:
                sc.box(q, (0.05, 0.22, 0.06), 0.02, K["LEATHER"], axes=(out, unit(np.cross(ax, out))), k=0.01)
        q = sc.surface(kn + (hip - kn) * 0.55 + n * 3.0, -n, reach=4)
        if q is not None:
            sc.box(q, (0.5, 0.05, 0.4), 0.04, "#5a4a38" if sd == R else CLUB, axes=(side_, n), k=0.03)
    f.torso(colour=TEE)
    f.shirt(TEE, thick=0.2, noise=(0.05, 4, 0))
    biker_cut(sc, f, VEST, open_=1.4, patch=False, lapel=CLUB)
    bc = f.belt(17.5, K["LEATHER_DK"], K["CHROME"])
    chain(sc, f.t(-1.3, -1.8, 17.2), f.t(-2.5, 0.3, 15.9), 0.2, K["CHROME"])  # wallet chain
    # right arm flung out at the target; left hand holding the handset to the ear
    place_hand(f, R, f.J["shoulderR"] + np.array([-5.6, -3.0, 1.9]), (-0.85, -0.45, 0.22), (0, 0.15, -1), "open",
               pole=(-0.3, 1, -0.6))
    x, fw, up = _head_axes(f)
    ear = f.hp(1.85, -0.05, -0.05)
    mouth = f.hp(1.2, -1.6, -1.35)
    hs = unit(mouth - ear)
    hold_shaft(f, L, (ear + mouth) / 2 + x * 0.35, hs, -x, pole=(1, 0.2, -1))
    f.wraps(R, K["LEATHER"], 0.7)
    f.wraps(L, K["LEATHER"], 0.7)
    f.sleeve(R, TEE, thick=0.2, to=0.25, noise=(0.05, 4, 0))
    f.sleeve(L, TEE, thick=0.2, to=0.25, noise=(0.05, 4, 0))
    spiked_band(sc, f, R, K["LEATHER_DK"], at=0.4, n=5)
    sc.capsule(ear, mouth, 0.24, 0.24, K["RUBBER"], k=0.05)  # handset
    sc.cylinder(ear + hs * 0.05, x, 0.4, 0.14, 0.06, K["RUBBER"], k=0.04)
    sc.cylinder(mouth, unit(-x + fw), 0.36, 0.13, 0.06, K["RUBBER"], k=0.04)
    sc.box(f.t(0, -1.95, 20.6), (0.7, 0.3, 0.5), 0.15, K["LEATHER"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))),
           k=0.15)  # chest pouch
    # the set: frame axes follow the twisted, leaning back
    ex, ey = rot(f, (1, 0, 0)), rot(f, unit((0, 1, f.lean)))
    ez = np.cross(ex, ey)
    c = f.t(0, 2.75, 21.0)
    # a huge chrome ghetto-blaster strapped across the back, its speakers facing out behind him
    W, D, H = 2.9, 1.0, 1.75
    sc.box(c, (W, D, H), 0.3, K["CHROME"], axes=(ex, ey), k=0.15, sharp=1.0)
    sc.box(c + ey * (D - 0.05), (W - 0.15, 0.08, H - 0.15), 0.08, K["SCRAP_DK"], axes=(ex, ey), k=0.04)  # face
    for s_ in (-1, 1):  # twin speakers: chrome rim, grille, dust cap, a tweeter above
        sp = c + ey * (D + 0.05) + ex * s_ * 1.6 - ez * 0.2
        sc.torus(sp, ey, 1.0, 0.16, colour=K["CHROME"], k=0.03)
        sc.cylinder(sp - ey * 0.05, ey, 1.0, 0.07, 0.03, "#1e1c1c", k=0.02)
        sc.sphere(sp + ey * 0.05, 0.35, K["SCRAP"], k=0.05)
        for r_ in (0.55, 0.8):
            sc.torus(sp + ey * 0.04, ey, r_, 0.04, colour=K["SCRAP"], k=0.01)
        tw = c + ey * (D + 0.05) + ex * s_ * 1.6 + ez * 1.15
        sc.torus(tw, ey, 0.3, 0.08, colour=K["CHROME"], k=0.02)
        sc.cylinder(tw, ey, 0.3, 0.05, 0.02, "#1e1c1c", k=0.01)
    deck = c + ey * (D + 0.05) - ez * 0.3  # the tape deck between them, a cassette window
    sc.box(deck, (0.55, 0.08, 0.6), 0.05, K["CHROME"], axes=(ex, ey), k=0.02)
    sc.box(deck + ey * 0.06, (0.4, 0.04, 0.32), 0.03, K["GLASS"], axes=(ex, ey), k=0.01)
    for xx in (-0.15, 0.15):
        sc.cylinder(deck + ey * 0.1 + ex * xx, ey, 0.09, 0.03, 0.01, K["SCRAP_DK"], k=0.01)
    sc.box(c + ey * (D + 0.05) + ez * 1.15, (0.6, 0.06, 0.2), 0.03, K["PAINT"], axes=(ex, ey), k=0.01)  # tuner strip
    sc.box(c + ey * (D + 0.12) + ez * 1.15, (0.04, 0.04, 0.22), 0.01, "#a8321e", axes=(ex, ey), k=0.01)
    for k_, xx in enumerate((-0.9, -0.5, -0.1, 0.3, 0.7)):  # piano-key buttons along the top
        sc.box(c + ez * (H + 0.08) + ex * xx + ey * 0.35, (0.16, 0.25, 0.1), 0.03,
               K["SCRAP_DK"] if k_ != 1 else "#a8321e", axes=(ex, ey), k=0.02)
    for s_ in (-1, 1):  # carry handle
        sc.capsule(c + ez * H + ex * s_ * 1.9, c + ez * (H + 0.9) + ex * s_ * 1.6, 0.16, None, K["CHROME"], k=0.03)
    sc.capsule(c + ez * (H + 0.9) - ex * 1.6, c + ez * (H + 0.9) + ex * 1.6, 0.18, None, K["RUBBER"], k=0.03)
    for xx in (-1.2, 1.2):  # dents along the bottom edge
        sc.sphere(c + ey * (D + 0.35) + ex * xx - ez * 1.45, 0.3, None, op="s", k=0.1)
    sc.box(c - ex * (W + 0.02) + ez * 0.6, (0.05, 0.8, 0.25), 0.02, "#5a5a52", axes=(ex, ey), k=0.01)  # gaffer tape
    sc.box(c - ez * 2.55 + ey * 0.1, (1.5, 0.9, 0.78), 0.12, K["RUBBER"], axes=(ex, ey), k=0.08)  # car battery
    for xx, col in ((-0.9, "#a8321e"), (0.9, K["PAINT"])):
        sc.cylinder(c - ez * 2.95 + ey * 1.0 + ex * xx, ey, 0.18, 0.15, 0.04, col, k=0.02)
    sc.chain([c - ez * 2.95 + ey * 1.1 + ex * -0.9, c - ez * 1.8 + ey * 1.6 - ex * 1.3, c + ey * 1.2 - ex * 1.45],
             [0.12] * 3, "#a8321e", k=0.04)  # jump lead up to the set
    # bent car aerial with a rag tied on, a hubcap dish bolted to the side
    a0 = c + ez * (H - 0.1) + ex * 2.5 + ey * 0.3
    kink = a0 + ez * 4.4 + ey * 0.5
    tip = kink + unit(ez * 0.55 + ey * 0.6 - ex * 0.55) * 3.6
    sc.cylinder(a0, ez, 0.3, 0.2, 0.06, K["SCRAP_DK"], k=0.03)
    sc.chain([a0, a0 + ez * 2.2 + ey * 0.15, kink, tip], [0.17, 0.14, 0.12, 0.1], K["CHROME"], k=0.03, sharp=1.0)
    sc.sphere(tip, 0.2, K["CHROME"], k=0.02)
    sc.torus(kink - ez * 0.3, ez, 0.2, 0.1, colour="#8a2a1e", k=0.03)
    rag = [kink - ez * 0.3 + ey * 0.15, kink - ez * 0.1 + ey * 1.2 + ex * 0.2, kink - ez * 0.6 + ey * 2.3 - ex * 0.1,
           kink - ez * 0.4 + ey * 3.2 + ex * 0.15]
    sc.chain(rag, [0.24, 0.26, 0.22, 0.14], "#8a2a1e", k=0.08, noise=(0.03, 8, 1))
    # shoulder straps, laid over the top of the shoulders and down the chest: each point probed onto the body from
    # outside so the strap rides on the vest rather than cutting through the shoulder
    def on_body(p, d, off=0.2):
        d = unit(d)
        q = sc.surface(p - d * 4.0, d, reach=6.0)
        return p if q is None else q - d * off
    down, back = -ez, ey
    for s_ in (-1, 1):
        pts = [c + ex * s_ * 1.2 + ez * 1.8 - ey * 0.6,
               on_body(f.t(s_ * 1.35, 0.9, 24.8), down),
               on_body(f.t(s_ * 1.45, -0.6, 24.3), unit(down + back * 0.8)),
               on_body(f.t(s_ * 1.55, -1.5, 22.6), back),
               on_body(f.t(s_ * 1.65, -1.4, 20.4), back),
               on_body(f.t(s_ * 2.0, -0.7, 17.9), unit(back - ex * s_ * 0.5))]
        sc.chain(pts, [0.2] * len(pts), K["LEATHER"], k=0.08)
        sc.box(pts[3] - back * 0.08, (0.3, 0.08, 0.25), 0.04, K["CHROME"], axes=(ex, ey), k=0.02)  # buckle
    sc.chain([mouth - hs * 0.1, mouth + (0.6, 0.2, -1.6), f.t(2.6, 1.0, 19.0), c + ex * (W + 0.1) - ez * 0.8],
             [0.13] * 4, K["RUBBER"], k=0.06)
    with sc.detail(0.08):  # the club skull spray-stencilled on the set's left flank
        fl = sc.surface(c + ex * 4.0 + ez * 0.3, -ex, reach=4.0)
        fl = c + ex * (W + 0.05) + ez * 0.3 if fl is None else fl
        sc.ellipsoid(fl, (0.06, 0.62, 0.68), CLUB_LT, axes=(ex, ey), k=0.02)
        sc.ellipsoid(fl + ex * 0.04 + ez * 0.05, (0.05, 0.4, 0.45), K["PAINT"], axes=(ex, ey), k=0.02)
        for sy in (-1, 1):
            sc.sphere(fl + ex * 0.08 + ey * sy * 0.16 + ez * 0.12, 0.09, CLUB_LT, k=0.01)
    nk = f.J["neck"] + (0, 0, 0.25)  # red bandana knotted at the throat, the knot's ends hanging over the cut
    sc.torus(nk, unit(f.hp(0, 0, 1) - f.J["head"]) * 0.4 + (0, 0, 0.6), 0.92, 0.26, colour="#8a2a1e", k=0.1,
             noise=(0.04, 6, 0))
    kn_ = on_body(f.t(0.2, -1.4, 23.6), back, 0.1)
    sc.sphere(kn_, 0.3, "#8a2a1e", k=0.1)
    for sx in (-1, 1):  # two short ends flicking out sideways from the knot
        sc.chain([kn_, kn_ + rot(f, (sx * 0.45, -0.25, -0.3)), kn_ + rot(f, (sx * 0.8, -0.3, -0.6))], [0.22, 0.17, 0.1],
                 "#8a2a1e", k=0.08, noise=(0.03, 8, 1))
    f.head()
    f.brows("#1a1210", 1.1)
    f.beard("short", "#1a1210")
    sc.ellipsoid(f.hp(0, -1.58, -1.0), (0.42, 0.3, 0.38), "#3a1210", k=0.05)  # bellowing
    f.hair("short", "#1a1210")
    goggles(sc, f, on_eyes=False)
    return f


def rd_axe(sc):
    """Axe-mad lunatic in a flying charge: back foot kicked off the ground, a fire axe wound up over his head,
    a road-sign hatchet thrust out in the other fist, screaming through bared teeth with his eyes popping."""
    from machines import blood
    SKIN = "#d0a080"
    RUN = (((-2.0, 2.6, 10.6), (-2.3, 6.0, 7.8), (-0.2, -0.4, -1)), ((2.2, -3.6, 10.2), (2.5, -4.4, 4.1), (0.3, -1, 0)))
    f = raider(sc, 11, SKIN, legs=RUN, build="muscular", lean=0.32, twist=-0.45, drop=0.8, head_turn=-0.05,
               head_tilt=-0.08, roll=-0.15, lifted=R)
    f.trousers(K["CLOTH"], thick=0.24)
    kn, an = f.J["kneeR"], f.J["ankleR"]
    boots(f, K["LEATHER_DK"], height=0.5, free={R: -np.cross(unit(kn - an), (1, 0, 0))})
    f.torso(chest=False)
    for sx in (-1, 1):  # crossed harness straps over the bare chest
        sc.torus(f.t(0, 0.2, 21.0), unit((sx * 0.6, 0.02, 0.8)), 2.95 * f.w, 0.14, Rv=1.95, colour=K["LEATHER_DK"],
                 k=0.06)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.4)
    chain(sc, f.t(-2.2, -1.0, 17.0), f.t(1.6, -1.6, 16.2), 0.22)
    # fire axe wound up overhead; hatchet thrust forward
    gR = f.J["shoulderR"] + rot(f, (-0.9, 0.9, 5.2))
    sR = unit(rot(f, (-0.3, 0.55, 0.8)))
    hold_shaft(f, R, gR, sR, rot(f, (0.2, -1, 0)), pole=(-1, 0.5, 0.2))
    gL = f.J["shoulderL"] + rot(f, (1.3, -4.5, -1.2))
    sL = unit(rot(f, (0.15, -0.35, 1.0)))
    hold_shaft(f, L, gL, sL, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.8))
    f.wraps(R, K["LEATHER_DK"], 0.55)
    f.wraps(L, K["LEATHER_DK"], 0.55)
    tyre_pauldron(sc, f, L, spikes=True)
    wA = unit(rot(f, (-1, -0.35, 0.3)))  # blade swung out to his right: its face reads from the front
    SA, SH = 1.35, 1.45  # oversized: a headsman's fire axe and a cleaver-sized hatchet
    with sc.scaled(SA, pivot=f.J["gripR"]):
        fire_axe(sc, f.J["gripR"], sR, wA, head=1.45)
    blade = f.J["gripR"] + (sR * 5.05 + wA * 1.9) * SA
    blood(sc, blade, np.cross(sR, wA), n=3, size=0.5, seed=11, spread=0.6)
    with sc.scaled(SH, pivot=f.J["gripL"]):
        scrap_hatchet(sc, f.J["gripL"], sL, rot(f, (1, -0.5, 0)), length=3.9)
    f.head()
    hp = f.hp
    knit_brows(sc, f, "#3a2418", 1.1)
    war_paint(sc, f, "#7a1a14")
    manic_eyes(sc, f, "#2a4a3a")
    bared_teeth(sc, f, gape=0.45)
    mohawk(sc, f, "#d8d0b8", 1.3)
    sc.capsule(hp(-1.4, -0.5, 1.4), hp(-0.3, -1.5, 0.9), 0.08, None, "#a85a4a", k=0.03)  # old scar
    return f


def rd_sniper(sc):
    """Long-gun scav down on one knee, the front boot up on a rusted oil drum and her elbow braced on that knee,
    cheek on the stock of a scrap-built rifle with an old brass telescope for a scope; head-wrap, scarf over the
    mouth, a bedroll and a water bottle on her back. Built facing -Y, then turned so the rifle shows in profile."""
    SKIN, COAT, SCARF, WRAP, PANTS = "#a87a56", "#8a7656", "#7a3a2a", "#4e5a48", "#3e3a30"
    YAW = -1.15
    LEGS = (((-1.7, -1.9, 3.9), (-1.7, 3.4, 4.2), (0, 1, -0.2)), ((1.9, -4.6, 14.2), (2.3, -5.3, 9.1), (0.25, -1, 0)))
    materials(sc)
    waste_base(sc, 12)
    with sc.rotated((0, 0, 1), YAW, pivot=(0, 0, 3)):
        dc = np.array([2.6, -6.0])  # oil drum under the front boot
        sc.cylinder((dc[0], dc[1], 5.55), (0, 0, 1), 1.6, 2.55, 0.25, K["RUST"], k=0.1, noise=(0.05, 4, 0))
        for z in (3.6, 5.55, 7.5):
            sc.torus((dc[0], dc[1], z), (0, 0, 1), 1.62, 0.12, colour=K["SCRAP_DK"], k=0.05)
        sc.cylinder((dc[0] - 0.7, dc[1] - 0.4, 8.12), (0, 0, 1), 0.28, 0.1, 0.03, K["SCRAP_DK"], k=0.03)  # bung
        f = RFigure(sc, SKIN, build="slim", female=True, lean=0.38, twist=0.2, drop=KNEEL_DROP, head_turn=0.45,
                    head_tilt=0.18)
        f.roll = 0.18
        for side, (kn, an, ft) in zip((R, L), LEGS):
            f.leg(side, kn, an, foot=ft, grounded=(side == R))
        sc.ellipsoid(np.array(LEGS[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), PANTS, k=0.4)  # shin on the dirt
        f.trousers(PANTS, thick=0.24)
        boots(f, K["LEATHER"], height=0.5, cuff=K["LEATHER_DK"], free={L: (0.25, -1, 0)})
        f.torso(colour=COAT)
        f.shirt(COAT, thick=0.2, noise=(0.05, 4, 0))
        f.belt(17.4, K["LEATHER_DK"], K["SCRAP"])
        # the rifle: scope eyecup just in front of the right eye, the butt into the shoulder
        d = aim_dir(0.7, -0.04)
        u = np.array([0, 0, 1.0])
        eye = f.hp(-0.52, -1.62, 0.0)
        P0 = eye + d * 1.75 - u * 0.95
        g = unit(u - d * np.dot(u, d) - d * 0.25)
        place_hand(f, R, P0 - g * 0.85, d, np.cross(g, d), pole=(-1, 0.3, -0.5))
        elbow = f.J["kneeL"] + np.array([0.0, 0.1, 1.45])
        side_ = np.cross(d, unit(u - d * np.dot(u, d)))
        best = min(np.linspace(1.4, 4.0, 27), key=lambda t: abs(np.linalg.norm(
            P0 + d * t - side_ * 0.95 - u * 0.42 - elbow) - 3.4))
        arm_to(f, L, elbow, P0 + d * best - u * 0.2, side_, u)
        for sd in (R, L):
            f.sleeve(sd, COAT, thick=0.2, to=0.85, noise=(0.05, 4, 0))
        long_rifle(sc, P0, d, u, stock=3.4)
        sc.chain([P0 - d * 2.8 - u * 0.6, P0 - d * 1.0 - u * 1.6, P0 + d * 2.0 - u * 0.9], [0.1, 0.1, 0.1],
                 K["LEATHER_DK"], k=0.04)  # slack sling
        bk = f.t(0, 1.9, 22.2)  # bedroll and bottle on the back
        sc.capsule(bk + rot(f, (-1.8, 0.5, 0.8)), bk + rot(f, (1.8, 0.5, 0.8)), 0.75, None, K["DUST"], k=0.2,
                   noise=(0.04, 6, 2))
        sc.capsule(f.t(1.6, 1.6, 19.6), f.t(1.6, 1.6, 17.6), 0.5, None, "#3e5a3a", k=0.1, mat="gloss")
        f.head()
        f.brows("#2a1a12", 0.8)
        with sc.detail(0.12):  # scarf over mouth, nose and the whole chin, wound round the neck
            sc.ellipsoid(f.hp(0, -0.78, -1.15), (1.42, 1.2, 1.1), SCARF, k=0.2, noise=(0.05, 5, 0))
            sc.capsule(f.hp(0, -0.2, -1.6), f.J["neck"] + (0, -0.2, 0.1), 1.25, 1.05, SCARF, k=0.3,
                       noise=(0.05, 5, 0))
            sc.capsule(f.hp(0.8, 1.0, -1.4), f.t(1.4, 2.2, 21.0), 0.35, 0.2, SCARF, k=0.2, noise=(0.05, 5, 0))
        hp = f.hp  # snug head-wrap, its tail hanging down the back
        opening = unit(hp(0, -1, -0.45) - f.J["head"])
        sc.ellipsoid(hp(0, 0.12, 0.35), (1.6, 1.86, 1.85), WRAP, k=0.25, sharp=0.95, noise=(0.05, 6, 1),
                     clip=(opening, hp(0, -1.2, 0.4)), clip2=((0, 0, -1), hp(0, 0, -1.1)), clipk=0.12)
        sc.torus(hp(0, 0.1, 0.55), unit(hp(0, 0, 1) - f.J["head"]), 1.62, 0.16, Rv=1.86, colour=WRAP, k=0.08,
                 noise=(0.03, 10, 2))
        sc.chain([hp(0.3, 1.6, 0.3), hp(0.5, 2.3, -0.9), f.t(0.6, 2.4, 22.6)], [0.4, 0.32, 0.22], WRAP, k=0.2,
                 noise=(0.04, 6, 1))
        goggles(sc, f, on_eyes=False)
    return f


def rd_ghillie(sc):
    """Ghillie sniper flat on the ground: a shaggy mound of rag strips and dead grass in dust, olive and rust over
    body, legs and hood, one leg drawn up, peering down the scope of a long rifle that is itself wrapped in strips and
    propped on a bent-rod bipod. Lies across the base so the rifle reads in profile. Still a club man under the
    rags: black leather jacket, chrome-cuffed riding boots, the strips torn from old leathers and club-red rags, a
    length of bike chain and chrome spikes on the hood, and his colours stitched onto the back of the suit."""
    SKIN = "#7a5238"
    STR = STRIPS + ("#1d1c1c", "#2e1e16", CLUB, "#1d1c1c")  # dead grass, dust rags, black leather, club red
    rng = np.random.default_rng(13)
    materials(sc)
    waste_base(sc, 13, radius=13.5)
    f = RFigure(sc, SKIN, build="avg", head_tilt=-0.95, head_turn=0.0)
    lay = Laid(1.36, f.J["pelvis"], (0, 3.0, 4.6), yaw=-0.75)
    with lay.yaw(sc):
        legsB = {R: ((-4.8, 7.2, 4.0), (-4.2, 12.2, 3.8), (0.2, 1, -0.3)),
                 L: ((1.7, 9.0, 3.95), (2.1, 14.3, 3.8), (0.35, 0.35, -1))}
        with lay.pitch(sc):
            for sd in (R, L):
                kn, an, fd = legsB[sd]
                f.leg(sd, lay.local(kn), lay.local(an), foot=lay.locald(fd), grounded=False)
            f.trousers(K["CLOTH"], thick=0.24)
            boots(f, K["LEATHER_DK"], height=0.5, cuff=K["CHROME"], free={sd: lay.locald(legsB[sd][2]) for sd in (R, L)})
            f.torso(colour=K["LEATHER_DK"])
            f.shirt(K["LEATHER_DK"], thick=0.2)
            # rifle in the laid frame: along -Y, eyecup just in front of the right eye
            eyeB = lay.B(f.hp(-0.52, -1.62, 0.0))
            dB, uB = unit((0.0, -1, -0.04)), np.array([0, 0, 1.0])
            P0B = eyeB + dB * 1.75 - uB * 0.95
            P0, d, u = lay.local(P0B), lay.locald(dB), lay.locald(uB)
            hold(f, P0, d, u, fore=3.0, poleR=lay.locald((-1, 0.2, -1)), poleL=lay.locald((1, 0.2, -1)))
            for sd in (R, L):
                f.sleeve(sd, K["LEATHER_DK"], thick=0.22, to=0.9)
                spiked_band(sc, f, sd, K["LEATHER_DK"], at=0.3, n=5)
            f.head()
            f.brows("#1a1210", 1.0)
            war_paint(sc, f, "#3a3a26")
        long_rifle(sc, P0B, dB, uB, length=9.0, wrap=STRIPS, bipod_z=3.0, seed=13)
        # the suit: a matted mound over back and legs, then strips everywhere
        for c, r in (((0, 0.8, 4.6), (3.4, 6.0, 2.1)), ((0, 8.8, 3.8), (3.6, 4.6, 1.3)), ((-3.4, 8.4, 3.9), (1.8, 3.2, 1.0))):
            sc.ellipsoid(c, r, STRIPS[0], k=0.6, clip=((0, 0, -1), (0, 0, 3.05)), noise=(0.12, 3, 0))
        PC = np.array([0.0, 0.6])  # where the club patch goes on his back: kept clear of strips
        hits = []  # probe the whole body first, so no strip roots on another strip's thin tip
        for y in np.arange(-4.5, 14.0, 0.8):
            for x in np.arange(-5.6, 5.7, 0.8):
                q = sc.surface((x, y, 11.0), (0, 0, -1), reach=7.6)
                if q is not None and q[2] > 3.6 and rng.random() > 0.2 and np.hypot(x - PC[0], y - PC[1]) > 2.3:
                    hits.append((x, q))
        for x, q in hits:  # shaggy strips: drooping off the sides, lying back along the top
            if abs(x) > 1.6 or rng.random() < 0.3:
                out = unit((np.sign(x + 1e-3) * rng.uniform(0.5, 1.0), rng.uniform(-0.1, 0.7), -rng.uniform(0.5, 0.9)))
            else:
                out = unit((rng.uniform(-0.4, 0.4), 1.0, -rng.uniform(0.15, 0.35)))
            b = q + out * rng.uniform(1.6, 2.8)
            b[2] = max(b[2], 3.2)
            mid = (q + b) / 2 + (0, 0, 0.25)
            sc.chain([q - (0, 0, 0.15), mid, b], [rng.uniform(0.18, 0.25), 0.16, 0.11], STR[rng.integers(len(STR))],
                     k=0.06, noise=(0.03, 9, 1))
        # his colours stitched onto the back of the suit: skull in a ring, rockers above and below
        top = sc.surface((PC[0], PC[1], 11.0), (0, 0, -1), reach=7.6)
        if top is not None:
            with sc.detail(0.08):
                upn = np.array([0, 0, 1.0])
                ex_, ey_ = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
                sc.cylinder(top, upn, 1.25, 0.1, 0.04, CLUB, k=0.05)
                sc.cylinder(top + upn * 0.08, upn, 0.95, 0.06, 0.03, CLUB_LT, k=0.03)
                sc.ellipsoid(top + upn * 0.13 + ey_ * 0.05, (0.45, 0.5, 0.06), K["PAINT"], k=0.02)
                for sx in (-1, 1):
                    sc.sphere(top + upn * 0.17 + ex_ * sx * 0.18 - ey_ * 0.1, 0.1, CLUB_LT, k=0.01)
                    sc.chain([top + upn * 0.12 + ex_ * sx * 0.36 - ey_ * 0.38, top + upn * 0.12 + ex_ * sx * 0.68 - ey_ * 0.6,
                              top + upn * 0.12 + ex_ * sx * 0.6 - ey_ * 0.95], [0.1, 0.08, 0.04], K["PAINT"], k=0.02)
                for dy, bend in ((-1.75, 1), (1.7, -1)):  # rockers (the head end is -Y)
                    for a in np.linspace(-0.95, 0.95, 7):
                        p = np.array([PC[0] + np.sin(a) * 2.0, PC[1] + dy + bend * (1 - np.cos(a)) * 1.1, 11.0])
                        h = sc.surface(p, (0, 0, -1), reach=7.6)
                        if h is not None:
                            ax1 = unit(np.array([np.cos(a), bend * np.sin(a) * 0.6, 0]))
                            sc.box(h, (0.32, 0.28, 0.08), 0.06, CLUB_LT, axes=(ax1, np.cross(upn, ax1)), k=0.04)
        # a length of bike chain slung across the suit at the hips
        a_, b_ = sc.surface((-3.0, 3.6, 11), (0, 0, -1), reach=7.6), sc.surface((3.0, 4.6, 11), (0, 0, -1), reach=7.6)
        if a_ is not None and b_ is not None:
            m_ = sc.surface((a_ + b_) / 2 + (0, 0.9, 6), (0, 0, -1), reach=9.0)
            m_ = (a_ + b_) / 2 if m_ is None else m_
            chain(sc, a_ + (0, 0, 0.05), m_ + (0, 0, 0.1), 0.22, K["CHROME"])
            chain(sc, m_ + (0, 0, 0.1), b_ + (0, 0, 0.05), 0.22, K["CHROME"])
        # hood over the head and the strips hanging round the face
        H = lay.B(f.J["head"])
        fwB = unit(lay.Bd(f.hp(0, -1, 0) - f.J["head"]))
        sc.ellipsoid(H - fwB * 0.45 + (0, 0, 0.25), (2.05, 2.3, 2.0), STRIPS[1], k=0.4, noise=(0.1, 4, 0),
                     clip=(fwB, H + fwB * 0.55))
        sc.capsule(H - fwB * 0.9 + (0, 0, 0.6), (0, -0.7, 5.6), 1.4, 1.6, STRIPS[1], k=0.6, noise=(0.1, 4, 0))
        for a in np.linspace(-0.9, 0.9, 5):  # chrome spikes along the crown of the hood
            p = H - fwB * (0.5 + 0.7 * abs(a)) + unit(np.cross(fwB, (0, 0, 1))) * a * 1.1
            q = sc.surface(p + (0, 0, 5), (0, 0, -1), reach=6.0)
            if q is not None:
                sc.capsule(q - (0, 0, 0.15), q + (0, 0, 0.75), 0.17, 0.03, K["CHROME"], k=0.03, sharp=1.0)
        for a in np.linspace(-2.4, 2.4, 11):
            p = H + fwB * 0.6 + np.array([np.sin(a) * 1.9, 0, np.cos(a) * 1.9]) * np.array([1, 0, 1])
            q = p - fwB * 0.4
            dn = unit(np.array([np.sin(a) * 0.6, -0.4, -1.0]))
            sc.capsule(q, q + dn * rng.uniform(1.0, 1.8), 0.18, 0.1, STR[rng.integers(len(STR))], k=0.06,
                       noise=(0.03, 9, 1))
        # strips over the arms
        for sd in (R, L):
            sh, el, wr = (lay.B(f.J[k + sd]) for k in ("shoulder", "elbow", "wrist"))
            for t in np.linspace(0.1, 0.9, 5):
                for a, b_ in ((sh, el), (el, wr)):
                    p = a + (b_ - a) * t + (0, 0, 0.55)
                    o = unit((sgn(sd) * rng.uniform(0.3, 1.0), rng.uniform(-0.5, 0.5), -0.6))
                    sc.capsule(p, p + o * rng.uniform(0.9, 1.5), 0.17, 0.1, STR[rng.integers(len(STR))], k=0.05,
                               noise=(0.03, 9, 1))
    f.J["head"] = lay.world(lay.B(f.J["head"]))
    return f


FLESH, FLESH_DK, BONE, BLOOD, ICHOR = "#6a121a", "#3a0810", "#d8ccb0", "#8a0e12", "#2a0618"


def cursed_blade(sc, g, s, w, length=7.6, seed=0):
    """A living sword: hilt bound in sinew, a guard of curled claws round a lidded yellow eye, a ribbed blood-red
    blade with a vertebral spine along its back and a row of teeth down its edge, dripping at the point.
    s runs from the grip to the tip, w points at the toothed edge."""
    rng = np.random.default_rng(seed)
    s = unit(s)
    w = unit(np.asarray(w, float) - s * np.dot(w, s))
    n = np.cross(s, w)
    sc.capsule(g - s * 1.0, g + s * 0.9, 0.25, 0.25, FLESH_DK, k=0.04, noise=(0.04, 10, 2))  # sinew-wrapped grip
    sc.sphere(g - s * 1.2, 0.36, BONE, k=0.06)                                                  # pommel knuckle
    for a in (-1, 1):
        sc.capsule(g - s * 1.2 + w * a * 0.2, g - s * 1.6 + w * a * 0.45, 0.14, 0.04, BONE, k=0.03)
    gd = g + s * 1.25
    sc.ellipsoid(gd, (0.75, 0.45, 0.55), FLESH, axes=(w, s), k=0.15, noise=(0.04, 7, 0))         # fleshy guard
    for a in (-1, 1):  # claws curling forward out of the guard
        sc.chain([gd + w * a * 0.6, gd + w * a * 1.2 + s * 0.2, gd + w * a * 1.35 + s * 0.8], [0.2, 0.15, 0.05], BONE,
                 k=0.04, sharp=1.0)
    for sd in (1, -1):  # the eye, on both faces of the guard
        e = gd + n * sd * 0.42
        sc.sphere(e, 0.34, "#e8cf40", k=0.04, sharp=1.0, mat="gloss")
        sc.box(e + n * sd * 0.3, (0.05, 0.22, 0.06), 0.02, "#120808", axes=(w, s), k=0.01)        # slit pupil
        sc.torus(e + n * sd * 0.06, n, 0.36, 0.1, colour=FLESH_DK, k=0.04)                         # lids
    # the blade: ribbed segments tapering to the point
    segs = np.linspace(1.7, length, 11)
    for i, t in enumerate(segs):
        k_ = 1 - (t - 1.7) / (length - 1.2)
        sc.ellipsoid(g + s * t, (0.62 * k_ + 0.14, 0.45, 0.15), FLESH, axes=(w, s), k=0.18, sharp=0.95,
                     mat="gloss")
        sc.capsule(g + s * t - w * (0.45 * k_ + 0.12), g + s * t + w * (0.45 * k_ + 0.1), 0.06, None, FLESH_DK, k=0.05)
    sc.capsule(g + s * 1.6, g + s * (length + 0.6), 0.16, 0.06, FLESH, k=0.12, mat="gloss")          # point
    spine = [g + s * t - w * (0.55 * (1 - (t - 1.7) / (length - 1.2)) + 0.08) for t in segs]
    sc.chain(spine, list(np.linspace(0.2, 0.1, len(spine))), BONE, k=0.06)
    for p in spine[::2]:
        sc.sphere(p - w * 0.08, 0.17, BONE, k=0.04)                                                # vertebral knobs
    for t in np.linspace(2.0, length - 0.4, 12):  # teeth down the edge, raked toward the point
        k_ = 1 - (t - 1.7) / (length - 1.2)
        e = g + s * t + w * (0.5 * k_ + 0.1)
        sc.capsule(e - w * 0.1, e + w * (0.32 + 0.1 * rng.random()) + s * 0.18, 0.12, 0.035, BONE, k=0.02, sharp=1.0)
    tip = g + s * (length + 0.6)
    for j in range(2):  # blood dripping from the point
        p = tip - s * (0.6 + 0.9 * j)
        sc.chain([p, p + (0, 0, -0.5), p + (0, 0, -0.9 - 0.4 * j)], [0.12, 0.1, 0.14], BLOOD, k=0.05, mat="gloss")


def rd_cursed_blade(sc):
    """A raider bonded to a cursed sword: down in a deep, wound-up lunge, the living blade trailing low behind her
    sword hand, the other hand clawing forward. Swollen black veins and tendrils of blood run from her bare forearm
    into the hilt and creep up her arm to her neck and cheek; the blade is ribbed red flesh with a bone spine, a row
    of teeth and a lidded yellow eye in its guard."""
    SKIN, COAT, HAIR = "#5e3c2c", "#3e4434", "#141010"
    LUNGE = (((-2.4, 3.6, 7.6), (-2.8, 7.6, 4.3), (-0.3, -1, 0.4)), ((2.4, -4.4, 8.8), (2.6, -5.4, 4.1), (0.25, -1, 0)))
    f = raider(sc, 14, SKIN, legs=LUNGE, build="avg", female=True, lean=0.42, twist=0.45, drop=3.4, head_turn=-0.5,
               head_tilt=0.0, roll=-0.1)
    sc.material("gloss", FLESH, BLOOD, ICHOR)
    f.trousers(K["LEATHER_DK"], thick=0.24)
    boots(f, K["RUBBER"], height=0.5, cuff=K["SCRAP_DK"])
    f.torso(colour=COAT)
    f.shirt(COAT, thick=0.22, noise=(0.05, 4, 0))
    biker_cut(sc, f, K["LEATHER_DK"], open_=1.3, lapel=CLUB)  # club cut, colours on the back
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.34)
    chain(sc, f.t(-2.0, -1.2, 17.0), f.t(1.4, -1.7, 16.0), 0.2, K["CHROME"])  # wallet chain
    # sword hand swept back and low, blade trailing out to her right; left hand clawing forward
    gR = f.J["shoulderR"] + rot(f, (-3.0, 2.8, -4.4))
    sB = unit(rot(f, (-0.75, 0.55, -0.3)))
    hold_shaft(f, R, gR, sB, rot(f, (0.3, -1, 0)), pole=(-1, 0.6, -0.3))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.6, -5.8, 0.5)), rot(f, (0.2, -1, 0.15)), (0, 0, -1), "claw",
               pole=(1, 0.2, -0.8))
    f.sleeve(R, COAT, thick=0.22, to=0.12, noise=(0.05, 4, 0), folds=False)  # sword arm bare from the elbow
    f.sleeve(L, COAT, thick=0.22, to=0.85, noise=(0.05, 4, 0))
    tyre_pauldron(sc, f, L, spikes=True)
    spiked_band(sc, f, L, at=0.25, n=5)
    g = f.J["gripR"]
    wB = unit(np.cross(sB, (0, 1, 0)))
    if wB[2] > 0:
        wB = -wB  # teeth along the lower edge
    cursed_blade(sc, g, sB, wB, seed=14)
    # the bond: black veins swelling along the forearm, blood tendrils winding from wrist and elbow into the guard
    el, wr = f.J["elbowR"], f.J["wristR"]
    sh = f.J["shoulderR"]
    ax = unit(wr - el)
    uu, vv = perp_frame(ax)
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 5, endpoint=False)):
        o = uu * np.cos(a) + vv * np.sin(a)
        pts = []
        for t in np.linspace(0.12, 1.0, 6):
            c = el + (wr - el) * t
            o2 = unit(o + ax * 0.0 + (uu * np.sin(a + 2.5 * t) - vv * np.cos(a + 2.5 * t)) * 0.35)
            q = sc.surface(c + o2 * 2.5, -o2)
            if q is not None:
                pts.append(q)
        if len(pts) > 1:
            sc.chain(pts, list(np.linspace(0.16, 0.24, len(pts))), ICHOR, k=0.05, sharp=0.95)
    gd = g + sB * 1.25
    for j, (a0, col) in enumerate(((0.0, BLOOD), (2.1, ICHOR), (4.2, BLOOD))):
        p0 = wr + (el - wr) * 0.35 + (uu * np.cos(a0) + vv * np.sin(a0)) * 0.55
        mid = (p0 + gd) / 2 + (uu * np.cos(a0 + 1.4) + vv * np.sin(a0 + 1.4)) * 0.9
        sc.chain([p0, mid, gd + (uu * np.cos(a0) + vv * np.sin(a0)) * 0.3], [0.22, 0.2, 0.22], col, k=0.06,
                 mat="gloss")
    spiked_collar(sc, f, spikes=7)
    f.head()
    f.brows("#141010", 1.0)
    veins(sc, f, [[(-1.2, -0.2, -1.3), (-1.25, -0.6, -0.8), (-1.1, -0.95, -0.4), (-0.95, -1.15, 0.0)],
                  [(-1.25, -0.6, -0.8), (-1.3, -0.3, -0.2), (-1.2, -0.7, 0.4)]], colour=ICHOR, r=0.1)
    q = sc.surface(f.hp(-0.52, -3.5, 0.02), -_head_axes(f)[1])
    if q is not None:  # the eye on the cursed side bloodshot red
        sc.sphere(q, 0.24, BLOOD, k=0.02, sharp=1.0, mat="gloss")
    bared_teeth(sc, f, gape=0.15, width=0.5)
    f.hair("braid", HAIR)
    bandana(sc, f, CLUB)
    goggles(sc, f, on_eyes=False)
    return f


RAIDERS = {"rd_warlord": rd_warlord, "rd_harpooner": rd_harpooner, "rd_crossbow": rd_crossbow,
           "rd_firebug": rd_firebug, "rd_brute": rd_brute, "rd_scav": rd_scav,
           "rd_radio": rd_radio, "rd_axe": rd_axe, "rd_sniper": rd_sniper, "rd_ghillie": rd_ghillie,
           "rd_cursed_blade": rd_cursed_blade}
