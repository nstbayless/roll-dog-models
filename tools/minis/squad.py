"""A matching squad of twelve sci-fi soldiers in dark-blue armour (original design; same kit, different roles).

Shared pieces: kit() (armour over fatigues), helmet(), gun() (carbine / dmr / lmg / launcher / pistol)
and hold(), which poses both hands on a gun from where the gun sits, solving elbows with a two-bone IK.
Read NOTES.md first."""
import numpy as np

from body import Figure, base, sgn, R, L, base_part
from scene import unit, perp_frame

P = dict(UNDER="#1a1d24", ARMOR="#22315a", ARMOR_DK="#151d36", STRIPE="#a9bedf", GUN="#2a2d32",
         GUN_LT="#474c54", VISOR="#0f151d", LAMP="#7fdcff", LENS="#56d8ff", MED="#e9ecef", BERET="#16203d",
         WHITE="#eef0f2")

UPPER, FORE = 3.8, 3.5  # arm bone lengths (shoulder->elbow, elbow->wrist)


def materials(sc):
    sc.material("metal", P["GUN"], P["GUN_LT"])
    sc.material("gloss", P["VISOR"])
    sc.material("glow", P["LAMP"], P["LENS"])
    sc.material("satin", P["ARMOR"], P["ARMOR_DK"], P["STRIPE"], P["MED"], P["WHITE"])
    sc.material("matte", P["UNDER"], P["BERET"])


@base_part
def squad_base(sc, seed, radius=10.5, rocks=None):
    rng = np.random.default_rng(seed)
    rocks = [(rng.uniform(-8, 8), rng.uniform(3, 8) * rng.choice([-1, 1]), rng.uniform(1, 1.8), rng.uniform(0.8, 1.3),
              rng.uniform(0.4, 0.8)) for _ in range(2)] if rocks is None else rocks
    base(sc, ground="#4f4d48", rock="#6f6a62", rocks=rocks, radius=radius)
    a = rng.uniform(0, 2 * np.pi)
    c = np.array([6.2 * np.cos(a), 6.2 * np.sin(a), 3.4])
    if c[1] < 0:
        c[1] = -c[1]  # keep debris behind the figure
    sc.box(c, (1.2, 0.8, 0.5), 0.2, "#5a5650", axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)), k=0.1)


MED_CROSS = "#6e1048"  # dark magenta: deliberately not the protected red-cross emblem


def cross_patch(sc, p, n, up=(0, 0, 1), size=0.45, white="#eef0f2", cross=MED_CROSS, probe=True):
    """White square patch with a dark-magenta cross, sat on the surface near p facing n (probed)."""
    n = unit(n)
    up = unit(np.asarray(up, float) - n * np.dot(up, n))
    side = np.cross(up, n)
    q = sc.surface(np.asarray(p, float) + n * 3, -n) if probe else np.asarray(p, float)
    if q is None:
        return
    with sc.detail(min(0.08, size * 0.15)):
        sc.box(q + n * 0.04, (size, size, 0.05), 0.04, white, axes=(side, up), k=0.03, sharp=1.0)
        sc.box(q + n * 0.09, (size * 0.62, size * 0.18, 0.03), 0.01, cross, axes=(side, up), k=0.01, sharp=1.0)
        sc.box(q + n * 0.09, (size * 0.18, size * 0.62, 0.03), 0.01, cross, axes=(side, up), k=0.01, sharp=1.0)


# ---------------------------------------------------------------- white livery (painted, probed onto the surface)
def paint(sc, rays, colour=None, reach=3.5):
    """Paint samples where each (origin, direction) ray first meets the model: crisp markings that sit exactly on
    the armour (nothing to float or bury)."""
    colour = colour or P["WHITE"]
    for o, d in rays:
        d = unit(d)
        q = sc.surface(np.asarray(o, float), d, reach=reach, step=0.03)
        if q is not None:
            sc.point(q + d * 0.02, colour)


def stroke(a, b, toward, spacing=0.1, width=0.0, side=None):
    """Rays for a painted line from a to b (points just off the surface), shot along `toward`; width > 0 adds
    parallel rows along `side`."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(2, int(np.linalg.norm(b - a) / spacing) + 1)
    rows = [0.0] if width <= 0 else list(np.arange(-width / 2, width / 2 + 1e-6, spacing))
    side = np.zeros(3) if side is None else unit(side)
    return [(a + (b - a) * t + side * w, toward) for t in np.linspace(0, 1, n) for w in rows]


def limb_band(a, b, t, r_out, width=0.3, spacing=0.1):
    """Rays for a painted band round the limb a->b at fraction t, shot inward from radius r_out."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = unit(b - a)
    e1, e2 = perp_frame(ax)
    c = a + (b - a) * t
    n = int(2 * np.pi * r_out / spacing * 0.6)
    out = []
    for ang in np.linspace(0, 2 * np.pi, n, endpoint=False):
        rd = e1 * np.cos(ang) + e2 * np.sin(ang)
        for w in np.arange(-width / 2, width / 2 + 1e-6, spacing):
            out.append((c + ax * w + rd * r_out, -rd))
    return out


def livery(sc, f, marks=1, bare=()):
    """The squad's white markings, by rank: marks 0 = few (scouts), 1 = line trooper, 2 = officer.
    Chevrons on the right pauldron, a band round the right forearm and the left thigh, hash marks on the right
    chest plate and on the back pack.
    Colour-scheme layouts (paint only): "ember guard" parades every mark plus a baldric from the right shoulder to
    the left hip; "veldt rangers" wear subdued field marks (the forearm band only)."""
    if sc.scheme == "ember guard":
        marks = max(marks, 2)
    elif sc.scheme == "veldt rangers":
        marks = -1
    with sc.detail(0.05):
        sh = f.J["shoulderR"]
        rays = []
        for k in range(1 + marks):  # stacked chevrons on the outer face of the right pauldron
            z0 = 0.35 - 0.42 * k
            for s0, s1 in ((-1.0, 0.0), (0.0, 1.0)):
                a = sh + (-4.0, 0.62 * s0, z0 - 0.38 * abs(s0))
                b = sh + (-4.0, 0.62 * s1, z0 - 0.38 * abs(s1))
                rays += stroke(a, b, (1, 0, 0), width=0.16, side=(0, 0, 1))
        rays += limb_band(f.J["elbowR"], f.J["wristR"], 0.6, 1.35) if R not in bare else []
        if marks >= 1:
            rays += limb_band(f.J["hipL"], f.J["kneeL"], 0.55, 2.4, width=0.35)
            fw = trot(f, (0, 1, 0))
            for i in range(3 if marks == 1 else 4):  # hash marks on the right chest plate
                x0 = -2.05 + 0.32 * i
                rays += stroke(f.t(x0, -5, 20.6), f.t(x0 + 0.32, -5, 21.3), fw, width=0.12, side=trot(f, (1, 0, 0)))
            bk = trot(f, (0, -1, 0))
            for i in range(4):  # and across the top of the back pack
                x0 = -1.2 + 0.55 * i
                rays += stroke(f.t(x0, 7, 22.5), f.t(x0 + 0.4, 7, 23.2), bk, width=0.14, side=trot(f, (1, 0, 0)))
        if marks >= 2:
            rays += limb_band(f.J["elbowL"], f.J["wristL"], 0.6, 1.35) if L not in bare else []
            rays += limb_band(f.J["hipR"], f.J["kneeR"], 0.55, 2.4, width=0.35)
        if sc.scheme == "ember guard":  # a parade baldric, right shoulder to left hip
            rays += stroke(f.t(-2.7, -4.2, 23.6), f.t(2.5, -4.2, 16.0), trot(f, (0, 1, 0)), width=0.55,
                           side=trot(f, (0.83, 0, 0.56)))
        paint(sc, rays, reach=4.5)


def helmet_livery(sc, f):
    """White band round the back and sides of the helmet, above the ear cups."""
    J = f.J["head"]
    rays = []
    with sc.detail(0.05):
        for ang in np.linspace(np.radians(35), np.radians(325), 60):  # 0 = straight ahead: leaves the visor clear
            for z in (0.62, 0.74, 0.86):
                dv = f.hp(np.sin(ang) * 3.5, -np.cos(ang) * 3.5, z) - J
                rays.append((J + dv, -dv))
        paint(sc, rays, reach=3.0)


def hand_size(f):
    return 1.1 if f.m > 1.1 else (0.92 if f.female else 1.0)


def ik_elbow(sh, wr, pole):
    """Elbow for a two-bone arm from shoulder to wrist, bending toward `pole`."""
    sh, wr = np.asarray(sh, float), np.asarray(wr, float)
    v = wr - sh
    d = np.linalg.norm(v)
    d = min(d, UPPER + FORE - 1e-3)
    a = (UPPER ** 2 - FORE ** 2 + d ** 2) / (2 * d)
    h = np.sqrt(max(UPPER ** 2 - a ** 2, 0.0))
    v = unit(v)
    p = np.asarray(pole, float) - v * np.dot(pole, v)
    p = unit(p) if np.linalg.norm(p) > 1e-6 else perp_frame(v)[0]
    return sh + v * a + p * h


def place_hand(f, side, grip, fwd, palm, style="grip", pole=None):
    """Put the hand so its grip point lands on `grip`, fingers along fwd, palm facing palm; elbow by IK."""
    hs = hand_size(f)
    fwd = unit(fwd)
    n = unit(np.asarray(palm, float) - fwd * np.dot(palm, fwd))
    wr = np.asarray(grip, float) - fwd * 0.95 * hs - n * 0.42 * hs
    pole = pole if pole is not None else (sgn(side), 0.6, -1.0)
    f.arm(side, ik_elbow(f.J["shoulder" + side], wr, pole), wr, style, palm=n, fwd=fwd)


def hold(f, P0, d, u, fore=2.2, left=True, poleR=None, poleL=None, scale=1.0, girth=None):
    """Two-hand hold of a gun whose bore passes P0 along d, top facing u: pistol grip in the right hand
    (fingers along the bore, palm toward the grip), left palm up under the handguard.
    scale: the gun is drawn scaled by this about the pistol grip (heroic-scale weapons, see gun()); the left hand
    moves out to the scaled handguard and drops by `girth` (default grows with the scale) below the fatter bore."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    g = unit(u - d * 0.25)
    G = P0 - g * 0.85
    place_hand(f, R, G, d, np.cross(g, d), pole=poleR)
    if left:
        girth = 0.4 * (scale - 1) if girth is None else girth
        place_hand(f, L, G + (P0 + d * fore - G) * scale - u * girth, np.cross(d, u), u,
                   pole=poleL if poleL is not None else (1, 0.2, -1))
    return d, u


# heroic-scale weapons (NOTES: ~1.5x in length and girth): gun() draws each kind scaled about its pistol grip
GUN_SCALE = dict(carbine=1.45, dmr=1.4, smg=1.5, shotgun=1.45, lmg=1.35, launcher=1.3, pistol=1.8)


def gun(sc, P0, d, u, kind="carbine", scale=None):
    """Bullpup family. P0 = bore point above the pistol grip. Drawn scaled by `scale` (default GUN_SCALE[kind])
    about the pistol grip, so the gripping hand stays put; pass the same scale to hold()."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    grip = P0 - (u if kind == "pistol" else unit(u - d * 0.25)) * 0.85
    with sc.scaled(GUN_SCALE.get(kind, 1.45) if scale is None else scale, pivot=grip):
        _gun(sc, P0, d, u, kind)


def _gun(sc, P0, d, u, kind="carbine"):
    G, GL = P["GUN"], P["GUN_LT"]
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    v = np.cross(d, u)
    ax = (v, d)
    g = unit(u - d * 0.25)
    grip = P0 - g * 0.85
    if kind == "pistol":  # held by place_hand, not hold(): the grip runs straight along u through the fist
        g = u
        grip = P0 - u * 0.85
    if kind == "launcher":  # shoulder-fired tube with a front grip
        sc.capsule(P0 - d * 3.6 + u * 0.9, P0 + d * 4.4 + u * 0.9, 0.62, 0.62, P["ARMOR_DK"], k=0.08, sharp=1.0)
        for t in (-3.6, 4.4):
            sc.torus(P0 + d * t + u * 0.9, d, 0.62, 0.12, colour=GL, k=0.04, sharp=1.0)
        sc.cylinder(P0 + d * 4.45 + u * 0.9, d, 0.42, 0.1, 0.05, None, op="s", k=0.04)
        sc.capsule(P0 + u * 0.3, grip, 0.24, 0.22, G, k=0.06, sharp=1.0)
        sc.capsule(P0 + d * 2.2 + u * 0.3, P0 + d * 2.2 - u * 0.4, 0.22, 0.2, G, k=0.06, sharp=1.0)
        sc.box(P0 + d * 0.6 + u * 1.7, (0.3, 0.6, 0.3), 0.1, G, axes=ax, k=0.04, sharp=1.0)  # sight
        sc.point(P0 + d * 1.2 + u * 1.7, P["LENS"])
        return
    if kind == "pistol":
        sc.capsule(grip - g * 0.45, grip + g * 0.45, 0.22, 0.24, G, k=0.04, sharp=1.0)
        sc.box(grip + g * 0.75 + d * 0.55, (0.2, 1.05, 0.28), 0.08, GL, axes=ax, k=0.04, sharp=1.0)
        sc.point(grip + g * 0.75 + d * 1.55, P["LAMP"])
        return
    if kind == "smg":  # compact: short receiver, skeleton stock, straight mag ahead of the grip, suppressor
        sc.box(P0 - d * 0.1, (0.3, 1.5, 0.48), 0.15, G, axes=ax, k=0.05, sharp=1.0)
        sc.capsule(P0 - d * 1.5 + u * 0.1, P0 - d * 2.9 + u * 0.05, 0.08, None, GL, k=0.03, sharp=1.0)
        sc.capsule(P0 - d * 1.5 - u * 0.45, P0 - d * 2.9 - u * 0.3, 0.08, None, GL, k=0.03, sharp=1.0)
        sc.box(P0 - d * 2.95, (0.3, 0.1, 0.5), 0.05, GL, axes=ax, k=0.03, sharp=1.0)
        sc.capsule(P0 - u * 0.35, grip, 0.24, 0.22, G, k=0.06, sharp=1.0)
        sc.box(P0 + d * 0.75 - u * 1.05, (0.18, 0.25, 0.7), 0.06, GL, axes=ax, k=0.03, sharp=1.0)
        sc.capsule(P0 + d * 1.4, P0 + d * 3.3, 0.21, None, GL, k=0.04, sharp=1.0)
        sc.capsule(P0 + d * 1.9 - u * 0.3, P0 + d * 1.9 - u * 0.95, 0.17, 0.15, G, k=0.04, sharp=1.0)  # foregrip
        sc.box(P0 + u * 0.62, (0.16, 0.45, 0.16), 0.05, G, axes=ax, k=0.03, sharp=1.0)
        sc.point(P0 + u * 0.62 + d * 0.48, P["LAMP"])
        return
    if kind == "shotgun":  # pump gun: heavy bore, magazine tube under the barrel, ribbed fore-end
        sc.box(P0 - d * 0.3, (0.36, 1.4, 0.55), 0.16, G, axes=ax, k=0.06, sharp=1.0)
        sc.box(P0 - d * 2.4 - u * 0.25, (0.3, 1.0, 0.5), 0.2, GL, axes=(v, unit(d + u * 0.25)), k=0.06, sharp=1.0)
        sc.capsule(P0 - u * 0.35, grip, 0.24, 0.22, G, k=0.06, sharp=1.0)
        sc.torus(P0 + d * 0.5 - u * 0.62, v, 0.3, 0.06, colour=G, k=0.02, sharp=1.0)
        sc.capsule(P0 + d * 1.0 + u * 0.1, P0 + d * 5.0 + u * 0.1, 0.2, None, G, k=0.03, sharp=1.0)
        sc.capsule(P0 + d * 1.0 - u * 0.3, P0 + d * 4.4 - u * 0.3, 0.17, None, GL, k=0.03, sharp=1.0)
        sc.box(P0 + d * 2.3 - u * 0.25, (0.33, 0.8, 0.3), 0.12, P["ARMOR_DK"], axes=ax, k=0.05, sharp=1.0)
        for i in range(4):
            sc.box(P0 + d * (1.7 + 0.4 * i) - u * 0.55, (0.34, 0.06, 0.06), 0.02, G, axes=ax, k=0.02)
        sc.cylinder(P0 + d * 5.0 + u * 0.1, d, 0.12, 0.2, 0.03, None, op="s", k=0.02)
        sc.box(P0 - d * 0.6 + v * 0.42, (0.06, 0.6, 0.25), 0.03, P["STRIPE"], axes=ax, k=0.02)  # shell carrier
        return
    long_ = {"carbine": 0.0, "dmr": 1.6, "lmg": 1.0}[kind]
    th = {"carbine": 1.0, "dmr": 1.0, "lmg": 1.25}[kind]
    sc.box(P0 - d * 0.7, (0.34 * th, 2.6, 0.55 * th), 0.18, G, axes=ax, k=0.06, sharp=1.0)             # receiver
    sc.box(P0 - d * 3.35 - u * 0.05, (0.36, 0.14, 0.7 * th), 0.08, GL, axes=ax, k=0.04, sharp=1.0)     # butt pad
    sc.capsule(P0 - u * 0.35, grip, 0.24, 0.22, G, k=0.06, sharp=1.0)                                  # pistol grip
    sc.torus(P0 + d * 0.55 - u * 0.62, v, 0.3, 0.06, colour=G, k=0.02, sharp=1.0)                      # trigger guard
    sc.box(P0 + d * 2.55, (0.3 * th, 1.0, 0.42 * th), 0.14, GL, axes=ax, k=0.06, sharp=1.0)            # handguard
    sc.capsule(P0 + d * 3.4, P0 + d * (4.9 + long_), 0.13 * th, None, G, k=0.03, sharp=1.0)           # barrel
    sc.box(P0 + d * (5.0 + long_), (0.2 * th, 0.32, 0.2 * th), 0.06, GL, axes=ax, k=0.03, sharp=1.0)  # muzzle
    if kind == "lmg":
        sc.capsule(P0 + d * 3.4, P0 + d * 5.4, 0.3, 0.28, GL, k=0.05, sharp=1.0)                      # barrel shroud
        sc.box(P0 - d * 1.75 - u * 1.2 - v * 0.15, (0.55, 0.75, 0.75), 0.15, P["ARMOR_DK"], axes=ax, k=0.05)  # ammo box
        sc.capsule(P0 + d * 5.2 - u * 0.3, P0 + d * 4.6 - u * 2.0 + v * 0.6, 0.07, None, G, k=0.03, sharp=1.0)  # bipod
        sc.capsule(P0 + d * 5.2 - u * 0.3, P0 + d * 4.6 - u * 2.0 - v * 0.6, 0.07, None, G, k=0.03, sharp=1.0)
    else:
        sc.box(P0 - d * 1.75 - u * 0.95, (0.22, 0.38, 0.6), 0.08, GL, axes=(v, unit(d + u * 0.3)), k=0.04, sharp=1.0)  # mag
    scope = 1.0 if kind != "dmr" else 1.5
    sc.box(P0 + u * 0.82 + d * 0.3, (0.2 * scope, 0.75 * scope, 0.24 * scope), 0.08, G, axes=ax, k=0.04, sharp=1.0)
    sc.point(P0 + u * 0.82 + d * (0.3 + 0.78 * scope), P["LENS"])
    for i in range(5):
        sc.box(P0 + u * 0.56 + d * (-1.6 + 0.4 * i), (0.26, 0.08, 0.06), 0.02, G, axes=ax, k=0.02, sharp=1.0)  # rail


def kit(sc, f, pack="std", stripe=True, medic=False, feet=True, bare=(), marks=1):
    """Armour over fatigues: call after legs + arms are posed (plates follow J). feet=False: no ground-planted
    boot feet (prone figures add their own). bare: sides whose forearm has no vambrace (sleeve torn at the elbow)."""
    A, AD, U, S = P["ARMOR"], P["ARMOR_DK"], P["UNDER"], P["STRIPE"]

    def plate(c, r, n, cut, colour=A, th=0.16):
        n = unit(n)
        sc.ellipsoid(c, r, colour, shell=th, k=0.1, sharp=0.95, clip=(-n, np.asarray(c) + n * cut), clipk=0.05)

    def cplate(a_, b_, ra, rb, n, cut, colour=A, th=0.14):
        n = unit(n)
        m_ = (np.asarray(a_) + b_) / 2
        sc.capsule(a_, b_, ra, rb, colour, shell=th, k=0.1, sharp=0.95, clip=(-n, m_ + n * cut), clipk=0.05)

    ch = f.J["chest"]
    sx = 0.92 if f.female else 1.0
    plate(ch + (0, -0.1, 0.1), (2.75 * sx, 2.0, 2.35), (0, -1, 0), 0.2)
    plate(ch + (0, 0.25, 0.1), (2.7 * sx, 1.9, 2.35), (0, 1, 0), 0.4)
    sc.box(ch + (0, -2.15, 0.2), (0.18, 0.2, 1.4), 0.1, AD, k=0.15)  # sternum ridge
    for z in (19.9, 18.9):
        for x in (-1, 1):
            q = sc.surface(f.t(x * 0.65, -5, z))
            if q is not None:
                sc.box(q + (0, 0.05, 0), (0.6, 0.2, 0.42), 0.12, A, k=0.08, sharp=0.95)
    q = sc.surface(f.t(1.3, -5, 23.0))
    if q is not None:  # unit chevron on the chest plate
        for i in range(2):
            sc.box(q + (0, -0.03, -0.28 * i), (0.35, 0.05, 0.06), 0.02, S, k=0.02)
    c = f.belt(17.4, AD, P["GUN_LT"], thick=0.4)
    for p_ in ((-1.7, -1.2, -0.3), (1.7, -1.2, -0.3), (2.35, 0.5, -0.3), (-2.35, 0.5, -0.3)):
        sc.box(c + p_, (0.45, 0.35, 0.5), 0.12, AD, k=0.08)
    # back pack by role
    if pack == "radio":
        sc.box(f.t(0, 2.8, 21.4), (1.8, 0.95, 2.4), 0.4, AD, k=0.2)
        sc.capsule(f.t(1.2, 3.2, 23.4), f.t(1.6, 3.8, 32.5), 0.08, 0.04, P["GUN"], k=0.04, sharp=1.0)
        sc.capsule(f.t(-1.1, 3.2, 23.6), f.t(-1.3, 3.4, 26.0), 0.14, 0.12, P["GUN"], k=0.04, sharp=1.0)
        sc.point(f.t(-1.1, 3.75, 22.8), P["LAMP"])
    elif pack == "ammo":
        sc.box(f.t(0, 2.9, 21.2), (2.0, 1.05, 2.4), 0.35, AD, k=0.2)
        for i in range(7):  # feed belt over the right shoulder
            t = i / 6
            sc.box(f.t(-2.0 - 0.3 * np.sin(t * 3), 2.0 - 3.4 * t, 22.0 - 3.0 * t), (0.22, 0.12, 0.18), 0.04, "#8a7a4a",
                   k=0.05, mat="metal")
    else:
        sc.box(f.t(0, 2.6, 21.6), (1.7, 0.75, 2.0), 0.4, AD, k=0.2)
        if medic:
            for z in (22.2, 21.0):
                sc.box(f.t(0, 3.37, z), (1.3, 0.06, 0.18), 0.03, P["MED"], k=0.03)
    for i in range(3):
        sc.box(f.t(-0.7 + 0.7 * i, 3.4 if pack != "std" else 3.35, 21.4), (0.12, 0.08, 1.3), 0.05, P["GUN"], k=0.03)
    for sd in (R, L):
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        f.sleeve(sd, U, thick=0.12, to=0.1 if sd in bare else 0.85)
        o = np.array([sgn(sd), 0, 0])
        a = unit(el - sh)
        plate(sh + o * 0.45 + (0, 0, 0.3), (1.6, 1.5, 0.95), o * 0.6 + (0, 0, 1), -0.1)
        sc.sphere(sh + o * 0.55 + (0, 0, 0.35), 0.85, U, k=0.2)  # padding under the cap: keeps it on a raised arm
        plate(sh + o * 0.75 + (0, 0, -0.35), (1.4, 1.4, 0.8), o, 0.15, th=0.14,
              colour=(P["MED"] if medic else S) if sd == L and stripe else AD)
        cplate(sh + a * 1.6, el - a * 0.45, 1.0, 0.85, o + (0, -0.4, 0), -0.25, colour=AD)
        b = unit(wr - el)
        if sd not in bare:
            sc.capsule(el + b * 0.9, wr - b * 0.35, 0.78, 0.66, A, k=0.1, sharp=0.95)
        sc.sphere(el - a * 0.1, 0.62, AD, k=0.1, sharp=0.95)
    for sd in (R, L):
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        cplate(hip + (kn - hip) * 0.15, kn - (kn - hip) * 0.15, 1.62, 1.1, (sgn(sd) * 0.6, -1, 0), -0.2)
        sc.sphere(kn + unit(np.cross(unit(an - kn), (sgn(sd), 0, 0))) * -0.0 + (0, -0.55, 0), 0.72, AD, k=0.12,
                  sharp=0.95)
        cplate(kn + (an - kn) * 0.18, an + (kn - an) * 0.3, 0.95, 0.72, (0, -1, 0), -0.15)
        if feet:
            f.foot(sd, AD, 1.18)
        sc.capsule(an - (0, 0, 0.2), an + (kn - an) * 0.25, 0.78, 0.8, AD, k=0.2, sharp=0.95)
    if marks is not None:
        livery(sc, f, marks, bare)


def gear(sc, f, *items):
    """Kit on the armour: grenades, knife, holster, canteen, binocs, lamp, scanner."""
    G, GL, AD, S = P["GUN"], P["GUN_LT"], P["ARMOR_DK"], P["STRIPE"]
    for it in items:
        if it == "grenades":  # on the chest rig, right of the sternum
            for i, z in enumerate((20.6, 20.6, 21.6)):
                q = sc.surface(f.t(-0.7 - 0.55 * (i % 2) + 0.3 * (i // 2), -5, z))
                if q is not None:
                    sc.capsule(q + (0, -0.25, -0.25), q + (0, -0.25, 0.25), 0.27, None, "#3e4a3a", k=0.04, mat="satin")
                    sc.cylinder(q + (0, -0.25, 0.48), (0, 0, 1), 0.13, 0.08, 0.03, GL, k=0.02)
        elif it == "knife":  # sheathed upside down on the left chest strap
            q = sc.surface(f.t(1.55, -5, 21.4))
            if q is not None:
                sc.box(q + (0, -0.2, -0.3), (0.2, 0.12, 0.85), 0.08, AD, k=0.04)
                sc.capsule(q + (0, -0.2, 0.55), q + (0, -0.2, 1.25), 0.13, 0.12, G, k=0.03, noise=(0.02, 12, 2))
                sc.box(q + (0, -0.2, 0.55), (0.28, 0.1, 0.05), 0.02, GL, k=0.02)
        elif it == "holster":  # right thigh, pistol butt up
            hip, kn = f.J["hipR"], f.J["kneeR"]
            c = hip + (kn - hip) * 0.4 + np.array([-1.65, -0.1, 0])
            sc.box(c, (0.25, 0.55, 1.0), 0.15, AD, k=0.08)
            sc.capsule(c + (0, -0.1, 0.9), c + (0, 0.1, 1.5), 0.22, 0.2, G, k=0.04)
            sc.capsule(hip + (-1.3, 0, -0.6), c + (0, 0, 1.0), 0.1, None, AD, k=0.05)
            sc.capsule(c + (0.2, 0.6, -0.3), c + (1.4, 0.2, -0.3), 0.09, None, AD, k=0.05)
        elif it == "canteen":  # left back hip
            c = f.t(1.75 * f.w + 0.3, 1.3, 16.4)  # hung from the belt, whatever the build
            sc.ellipsoid(c, (0.55, 0.38, 0.75), "#3b4234", k=0.1, mat="satin")
            sc.cylinder(c + (0, 0, 0.85), (0, 0, 1), 0.18, 0.12, 0.04, G, k=0.02)
        elif it == "binocs":  # cased on the left chest
            q = sc.surface(f.t(1.25, -5, 20.4))
            if q is not None:
                sc.box(q + (0, -0.35, 0), (0.6, 0.35, 0.45), 0.15, AD, k=0.06)
                for x in (-0.28, 0.28):
                    sc.cylinder(q + (x, -0.35, -0.55), (0, 0, 1), 0.2, 0.1, 0.04, GL, k=0.02)
        elif it == "lamp":  # shoulder lamp on the left pauldron
            sh = f.J["shoulderL"]
            q = sc.surface(sh + (0.4, -4, 0.3))
            if q is not None:
                sc.cylinder(q + (0, -0.2, 0), (0, -1, 0), 0.3, 0.28, 0.08, G, k=0.04)
                sc.cylinder(q + (0, -0.5, 0), (0, -1, 0), 0.22, 0.03, 0.02, P["LAMP"], k=0.02, mat="glow")
        elif it == "scanner":  # wrist display on the left vambrace
            el, wr = f.J["elbowL"], f.J["wristL"]
            b = unit(wr - el)
            n = unit(np.cross(b, (0, 0, 1)) * -1 + np.array([0, 0, 0.6]))
            c = el + (wr - el) * 0.55
            q = sc.surface(c + n * 3, -n)
            if q is not None:
                sc.box(q + n * 0.12, (0.42, 0.7, 0.12), 0.06, G, axes=(np.cross(n, b), b), k=0.04)
                sc.box(q + n * 0.26, (0.32, 0.55, 0.03), 0.02, P["LENS"], axes=(np.cross(n, b), b), k=0.02,
                       mat="glow")


def helmet(sc, f, medic=False):
    A, AD = P["ARMOR"], P["ARMOR_DK"]
    if medic:  # the medic's helmet is white all over (shell, rim, ear cups, respirator), visor still dark
        A = AD = P["MED"]
    hp = f.hp
    hf = unit(hp(0, -1, 0) - f.J["head"])
    hu = unit(hp(0, 0, 1) - f.J["head"])  # clip along the head's own up: a level cut opened a tipped-back helmet
    with sc.dense(1.6):
        sc.ellipsoid(hp(0, 0.2, 0.35), (1.85, 2.05, 1.95), A, k=0.2, sharp=0.95, clip=(-hu, hp(0, 0, -0.9)),
                     clipk=0.15)
        sc.ellipsoid(hp(0, 0.95, -1.05), (1.65, 1.05, 0.85), A, k=0.3, sharp=0.95)
        with sc.detail(0.08):
            sc.ellipsoid(hp(0, 0.1, -0.05), (1.98, 2.22, 0.55), P["VISOR"], k=0.04, sharp=1.0,
                         clip=(-hf, hp(0, -0.55, 0)), clipk=0.05)
        sc.torus(f.J["neck"] + (0, 0.1, 0.2), (0, 0.15, 1), 1.05, 0.35, colour=P["ARMOR_DK"], k=0.2, sharp=0.95)
        sc.capsule(hp(-1.3, -1.6, 0.62), hp(1.3, -1.6, 0.62), 0.17, None, AD, k=0.12, sharp=0.95)
        for sx in (-1, 1):
            side_fwd = unit(hp(sx * 0.6, -1, 0) - f.J["head"])
            sc.box(hp(sx * 0.95, -1.15, -0.95), (0.5, 0.6, 0.45), 0.22, A,
                   axes=(np.cross(side_fwd, (0, 0, 1)), side_fwd), k=0.12, sharp=0.95)
            sc.cylinder(hp(sx * 1.9, 0.1, -0.05), (1, 0, 0), 0.5, 0.12, 0.1, AD, k=0.06)
        sc.box(hp(0, -1.5, -0.95), (0.42, 0.6, 0.45), 0.16, A if medic else P["GUN_LT"], axes=((1, 0, 0), hf), k=0.1,
               sharp=1.0)
        for z in (-0.8, -0.95, -1.1):
            sc.box(hp(0, -2.1, z), (0.3, 0.12, 0.03), 0.02, None, axes=((1, 0, 0), hf), op="s", k=0.02)
        # unit stripe over the crown (white band for the medic)
        sc.torus(hp(0, 0.2, 0.35), unit(np.cross(hf, hp(0, 0, 1) - f.J["head"])), 1.93, 0.12, Rv=2.13,
                 colour=P["MED"] if medic else P["STRIPE"], k=0.04, clip=((0, 0, -1), hp(0, 0, 0.6)), clipk=0.05)
        for x in (-1.25, -1.1, 1.1, 1.25):
            q = sc.surface(hp(x, -3.2, 0.05), -hf)
            if q is not None:
                sc.point(q, P["LAMP"])
    helmet_livery(sc, f)


def bare_head(sc, f, skin, hair, style, beret=False):
    from scene import shade
    f.skin, f.lips = skin, shade(skin, 0.78)  # gloves stay fatigue-coloured; only the head is skin
    sc.material("skin", skin)
    f.head()
    f.brows(hair, 0.85)
    f.hair(style, hair)
    sc.torus(f.J["neck"] + (0, 0.1, 0.2), (0, 0.15, 1), 1.0, 0.3, colour=P["ARMOR_DK"], k=0.2, sharp=0.95)  # collar seal
    sc.capsule(f.hp(1.45, -0.2, -0.1), f.hp(1.1, -1.4, -1.0), 0.06, 0.05, P["GUN"], k=0.03, sharp=1.0)  # boom mic
    sc.cylinder(f.hp(1.5, 0.0, -0.1), (1, 0, 0), 0.36, 0.1, 0.06, P["GUN"], k=0.03)
    if beret:
        hp = f.hp
        sc.ellipsoid(hp(-0.25, 0.15, 1.35), (1.75, 1.85, 0.55), P["BERET"], axes=((1, 0, -0.25), (0, 1, 0)), k=0.2,
                     sharp=0.95)
        sc.torus(hp(0, 0.1, 1.05), unit(hp(0, 0, 1) - f.J["head"]), 1.55, 0.12, Rv=1.7, colour=P["BERET"], k=0.08)
        q = sc.surface(hp(0.7, -3.0, 1.2), unit(f.J["head"] - hp(0, -1, 0)))
        if q is not None:
            sc.sphere(q, 0.2, P["STRIPE"], k=0.02, sharp=1.0, mat="metal")


# ---------------------------------------------------------------- legs
STAND = (((-2.0, -0.4, 9.9), (-2.5, 1.0, 4.1), (-0.35, -1, 0)), ((2.0, -2.0, 10.2), (2.4, -1.8, 4.1), (0.2, -1, 0)))
AIM = (((-2.3, 0.8, 9.9), (-2.7, 2.6, 4.2), (-0.6, -1, 0)), ((2.0, -2.4, 9.8), (2.3, -2.6, 4.1), (0.15, -1, 0)))
WIDE = (((-2.6, 0.2, 9.8), (-3.1, 0.8, 4.1), (-0.4, -1, 0)), ((2.6, -1.2, 9.8), (3.1, -1.6, 4.1), (0.4, -1, 0)))
ATTN = (((-1.4, -0.3, 10.4), (-1.5, 0.0, 4.1), (-0.3, -1, 0)), ((1.4, -0.3, 10.4), (1.5, 0.0, 4.1), (0.3, -1, 0)))
KNEEL = (((-1.7, -1.9, 3.9), (-1.7, 3.4, 4.2), (0, 1, -0.2)), ((1.9, -5.0, 9.4), (2.1, -5.2, 4.1), (0.15, -1, 0)))
KNEEL_DROP = 6.0


def soldier(sc, seed, legs=STAND, drop=0.5, female=False, build="muscular", grounded=(True, True), **kw):
    materials(sc)
    squad_base(sc, seed)
    f = Figure(sc, P["UNDER"], build=build, female=female, drop=drop, **kw)
    sc.material("matte", P["UNDER"])
    for side, (kn, an, ft), gr in zip((R, L), legs, grounded):
        f.leg(side, kn, an, foot=ft, grounded=gr)
    if legs is KNEEL:  # the grounded knee and shin rest on the base
        sc.ellipsoid(np.array(legs[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), P["UNDER"], k=0.4)
    f.torso(chest=False)
    return f


def anchor(f, dx, dy, dz):
    return f.J["shoulderR"] + np.array([dx, dy, dz])


LOW = dict(off=(2.06, -3.25, -3.8), d=(0.12, -1, -0.2), u=(0, 0, 1))


def low_ready(f, kind="carbine", turn=0.0):
    gr = anchor(f, *LOW["off"])
    d = unit(np.array(LOW["d"]) + (turn, 0, 0))
    u = np.array(LOW["u"], float)
    g = unit(u - d * np.dot(u, d) - d * 0.25)
    P0 = gr + g * 0.85
    return P0, d, u


def aimed(f, kind="carbine", scale=1.0):
    """Shouldered gun: returns (P0, d, u). scale: the gun is drawn that much bigger about its pistol grip, so P0
    is set back for the scaled butt to land in the shoulder pocket and the bore dropped to keep the sights low."""
    d = unit((0.06, -1, 0.02))
    u = np.array([0, 0, 1.0])
    butt = anchor(f, 1.25, -1.1, 1.5)  # stock high in the shoulder pocket, sights near the eye line
    g = unit(u - d * np.dot(u, d) - d * 0.25)
    return butt + d * 3.35 * scale - g * 0.85 * (scale - 1), d, u


# ---------------------------------------------------------------- the squad
def sq_rifleman(sc):
    f = soldier(sc, 1, head_turn=0.12, head_tilt=0.1)
    P0, d, u = low_ready(f); hold(f, P0, d, u, scale=GUN_SCALE["carbine"]); kit(sc, f); gun(sc, P0, d, u)
    helmet(sc, f)
    gear(sc, f, "grenades", "knife", "canteen")
    return f


def sq_aiming(sc):
    f = soldier(sc, 2, legs=AIM, head_tilt=0.3, head_turn=-0.05, lean=0.05)
    P0, d, u = aimed(f, scale=GUN_SCALE["carbine"])
    hold(f, P0, d, u, fore=2.5, poleR=(-1, 0.3, -0.25), poleL=(0.5, 0, -1), scale=GUN_SCALE["carbine"])
    kit(sc, f); gun(sc, P0, d, u); helmet(sc, f)
    gear(sc, f, "holster", "lamp")
    return f


def sq_kneeling(sc):
    f = soldier(sc, 3, legs=KNEEL, drop=KNEEL_DROP, head_turn=-0.35, head_tilt=0.05)
    P0, d, u = low_ready(f, turn=-0.2); hold(f, P0, d, u, fore=2.3, scale=GUN_SCALE["shotgun"])
    kit(sc, f); gun(sc, P0, d, u, "shotgun")
    helmet(sc, f); gear(sc, f, "grenades", "lamp")
    return f


def sq_marksman(sc):
    f = soldier(sc, 4, legs=KNEEL, drop=KNEEL_DROP, head_tilt=0.3, lean=0.04)
    P0, d, u = aimed(f, scale=GUN_SCALE["dmr"])
    hold(f, P0, d, u, fore=2.8, poleR=(-1, 0.3, -0.3), poleL=(0.3, 0, -1), scale=GUN_SCALE["dmr"])
    kit(sc, f, stripe=True); gun(sc, P0, d, u, "dmr"); helmet(sc, f); gear(sc, f, "binocs", "holster", "scanner")
    return f


def sq_gunner(sc):
    f = soldier(sc, 5, legs=WIDE, build="heavy", head_turn=0.1, head_tilt=0.05)
    gr = anchor(f, 1.0, -2.6, -5.2)
    d, u = unit((0.1, -1, 0.1)), np.array([0, 0, 1.0])
    g = unit(u - d * np.dot(u, d) - d * 0.25)
    P0 = gr + g * 0.85
    hold(f, P0, d, u, fore=2.6, scale=GUN_SCALE["lmg"])
    kit(sc, f, pack="ammo"); gun(sc, P0, d, u, "lmg"); helmet(sc, f); gear(sc, f, "knife", "holster")
    return f


def sq_grenadier(sc):
    f = soldier(sc, 6, legs=AIM, head_tilt=0.15, head_turn=-0.05)
    d, u = unit((0.05, -1, 0.06)), np.array([0, 0, 1.0])
    P0 = anchor(f, 0.0, -2.4, 0.55)  # tube rides on top of the pauldron, both grips ahead of the shoulder
    hold(f, P0, d, u, fore=2.2, poleR=(-1, 0.2, -0.8), poleL=(1, 0.2, -1), scale=GUN_SCALE["launcher"])
    kit(sc, f); gun(sc, P0, d, u, "launcher"); helmet(sc, f); gear(sc, f, "grenades", "canteen", "holster")
    return f


def sq_officer(sc):
    f = soldier(sc, 7, legs=STAND, build="avg", female=True, head_turn=0.3, head_tilt=-0.05,
                eye="#2a1a12")
    # pistol held low, pointing at the ground ahead; left arm pointing the way
    fwd = unit((0.15, -0.6, -1))
    s_ = unit(np.array([0, 0, 1.0]) - fwd * fwd[2])
    gp = anchor(f, -0.3, -1.6, -6.6)
    place_hand(f, R, gp, fwd, np.cross(s_, fwd), pole=(-1, 0.6, -0.4))
    place_hand(f, L, f.J["shoulderL"] + (2.0, -6.4, 0.4), unit((0.35, -1, 0.05)), (0, 0, -1), "open",
               pole=(1, 0, -0.6))
    kit(sc, f, stripe=True, marks=2)
    gun(sc, f.J["gripR"] + s_ * 0.85 + fwd * 0.05, fwd, s_, "pistol")
    bare_head(sc, f, "#5c3a28", "#16100c", "bun", beret=True)
    gear(sc, f, "binocs", "scanner")
    return f


def sq_medic(sc):
    f = soldier(sc, 8, legs=STAND, build="avg", female=True, head_turn=-0.2, head_tilt=0.12)
    fwd = unit((0.05, -0.3, -1))
    s_ = unit(np.array([0, -1.0, 0]) - fwd * np.dot((0, -1, 0), fwd))
    place_hand(f, R, anchor(f, -0.4, -0.6, -7.0), fwd, np.cross(s_, fwd), pole=(-1, 0.5, -0.4))
    place_hand(f, L, f.J["shoulderL"] + (0.6, -1.4, -6.8), (0, -0.2, -1), (-1, 0, 0), pole=(1, 0.5, -0.6))
    kit(sc, f, medic=True)
    gun(sc, f.J["gripR"] + s_ * 0.85, fwd, s_, "pistol")
    g = f.J["gripL"]  # med case hanging from the left hand
    sc.capsule(g + (-0.5, 0, 0), g + (0.5, 0, 0), 0.2, None, P["GUN"], k=0.03)  # handle fills the closed hand
    sc.box(g + (0, 0, -1.4), (1.2, 0.55, 0.95), 0.2, P["MED"], k=0.08)
    cross_patch(sc, g + (0, -0.55, -1.4), (0, -1, 0), size=0.5, probe=False)
    helmet(sc, f, medic=True)
    for sd in (R, L):  # patches on both pauldrons and the helmet front
        o = np.array([sgn(sd), -0.2, 0.25])
        cross_patch(sc, f.J["shoulder" + sd] + np.array([sgn(sd) * 0.9, 0, 0.3]), o, size=0.42)
    cross_patch(sc, f.hp(0, -1.2, 1.1), f.hp(0, -1, 0.5) - f.J["head"], up=f.hp(0, 0, 1) - f.J["head"], size=0.32)
    gear(sc, f, "scanner", "canteen", "lamp")
    return f


def sq_comms(sc):
    f = soldier(sc, 9, legs=STAND, head_turn=0.4, head_tilt=-0.05)
    P0, d, u = f.J["chest"] + np.array([0.2, -2.7, -1.6]), unit((0.75, -0.1, -0.65)), np.array([0, -1.0, 0])
    hold(f, P0, d, u, left=False, poleR=(-1, 0.5, -0.5))  # carbine slung across the chest
    ear = f.hp(1.95, -0.1, -0.1)
    place_hand(f, L, ear + (0.35, -0.2, -0.1), (0, -0.1, 1), (-1, 0, 0), "open", pole=(1, 0.4, -0.2))
    kit(sc, f, pack="radio"); gun(sc, P0, d, u, "smg"); helmet(sc, f); gear(sc, f, "holster", "grenades")
    G_ = f.J["gripR"]
    sc.capsule(G_ + (P0 - d * 3.0 - G_) * GUN_SCALE["smg"], f.J["shoulderL"] + (0.2, 0.6, 0.6), 0.12, None,
               P["ARMOR_DK"], k=0.05)  # sling
    return f


def sq_breacher(sc):
    f = soldier(sc, 10, legs=AIM, head_tilt=0.15, lean=0.08, build="heavy")
    fwd = unit((0.1, -1, 0.0))
    s_ = np.array([0, 0, 1.0])
    place_hand(f, R, anchor(f, 1.2, -6.0, -2.4), fwd, np.cross(s_, fwd), pole=(-1, 0.3, -0.6))
    # riot hold: elbow forward, forearm level across the front of the body, fist on an upright handle
    sh = f.J["shoulderL"]
    a = unit((-0.85, -0.5, 0))
    n = np.array([-a[1], a[0], 0.0]) * -1  # shield normal: level, square to the forearm, facing forward
    if n[1] > 0:
        n = -n
    up = np.array([0, 0, 1.0])
    elL = sh + unit((0.3, -2.2, -3.05)) * UPPER
    f.arm(L, elL, elL + a * FORE, "fist", palm=n, fwd=a)
    kit(sc, f, stripe=True)
    gun(sc, f.J["gripR"] + s_ * 0.85, fwd, s_, "pistol")
    # tower shield from the shoulder to the knee: the forearm lies across its back (parallel to the face), the
    # fist closes on an upright handle and a bracket ties the vambrace to it
    el, wr = f.J["elbowL"], f.J["wristL"]
    g = f.J["gripL"]
    off = max(1.0, np.dot(g - el, n) + 0.55)  # back face clear of the vambrace and of the knuckles
    HW, HH = 3.0, 6.8
    zc = (sh[2] + f.J["kneeL"][2]) / 2
    mid = el + (wr - el) * 0.5
    c = mid + n * (off + 0.2) + up * (zc - mid[2])
    sc.box(c, (HW, HH, 0.2), 0.25, P["ARMOR_DK"], axes=(a, up), k=0.08, sharp=0.97)  # ballistic shield
    gb = g + n * (np.dot(c - g, n) - 0.2)  # the handle's footprint on the back face
    sc.capsule(g - up * 0.8, g + up * 0.8, 0.17, None, P["GUN"], k=0.03)  # upright handle through the fist
    for e in (-1, 1):
        sc.capsule(g + up * e * 0.8, gb + up * e * 0.8 + n * 0.05, 0.14, None, P["GUN"], k=0.03)
    a_ = el + (wr - el) * 0.3  # arm bracket from the vambrace to the shield
    sc.box(a_ + n * (off + 0.78) / 2, (0.4, 0.6, (off - 0.78) / 2 + 0.2), 0.06, P["GUN"], axes=(a, up), k=0.04)
    for e in (-1, 1):  # rim plates down both edges
        sc.box(c + a * e * (HW - 0.15) - n * 0.25, (0.18, HH - 0.3, 0.12), 0.06, P["ARMOR"], axes=(a, up), k=0.04)
    vz = HH - 1.7
    sc.box(c + up * vz + n * 0.15, (1.5, 0.4, 0.08), 0.06, P["VISOR"], axes=(a, up), k=0.03, mat="gloss")
    sc.box(c + up * vz + n * 0.3, (1.7, 0.56, 0.12), 0.08, None, axes=(a, up), op="s", k=0.03)
    for zz in (-1.2, -1.7):
        sc.box(c + up * zz + n * 0.22, (2.2, 0.1, 0.04), 0.02, P["STRIPE"], axes=(a, up), k=0.02)
    for x in (-1.9, 1.9):  # bolt heads
        for zz in (-HH + 1.0, HH - 0.6):
            sc.sphere(c + a * x + up * zz + n * 0.2, 0.16, P["GUN_LT"], k=0.03, mat="metal")
    helmet(sc, f)
    gear(sc, f, "grenades", "lamp", "holster")
    return f


def sq_sentry(sc):
    f = soldier(sc, 11, legs=ATTN, drop=0.0, head_tilt=0.0)
    d = unit((0.55, -0.2, 0.82))  # port arms: muzzle up toward the left shoulder
    u = unit(np.array([0, 1.0, 0]) - d * np.dot((0, 1.0, 0), d))
    P0 = f.J["chest"] + np.array([-0.6, -2.9, -2.0])
    hold(f, P0, d, u, fore=2.4, poleR=(-1, 0.3, -1), poleL=(1, 0.3, -1), scale=GUN_SCALE["carbine"])
    kit(sc, f); gun(sc, P0, d, u); helmet(sc, f)
    gear(sc, f, "knife", "canteen")
    return f


def sq_scout(sc):
    f = soldier(sc, 12, legs=STAND, head_turn=-0.45, head_tilt=0.0, eye="#1c140e")
    P0, d, u = low_ready(f, turn=0.1); hold(f, P0, d, u, fore=1.9, scale=GUN_SCALE["smg"]); kit(sc, f, marks=0)
    gun(sc, P0, d, u, "smg")
    gear(sc, f, "knife", "binocs", "holster")
    bare_head(sc, f, "#d9b08c", "#121012", "short")
    return f


# ---------------------------------------------------------------- psycho, axe lunatic, snipers
def _rotm(axis, ang):
    k = unit(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def trot(f, v):
    """A torso-frame offset turned by the figure's twist."""
    c, s_ = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])


def shaft_hand(f, side, g, h, reach, pole=None):
    """Close the hand round a shaft through g along h (thumb toward +h); fingers roughly along `reach`."""
    h = unit(h)
    fwd = unit(np.asarray(reach, float) - h * np.dot(reach, h))
    n = np.cross(h, fwd) if side == R else np.cross(fwd, h)
    place_hand(f, side, g, fwd, n, "grip", pole=pole)


def head_axes(f):
    c = f.J["head"]
    return unit(f.hp(1, 0, 0) - c), unit(f.hp(0, -1, 0) - c), unit(f.hp(0, 0, 1) - c)


def skin_head(sc, f, skin, hair="#16100c", style="short"):
    """Bare head without brows or collar decisions: skin, head, hair."""
    from scene import shade
    f.skin, f.lips = skin, shade(skin, 0.72)
    sc.material("skin", skin)
    f.head()
    if style:
        f.hair(style, hair)


def mad_brows(sc, f, colour, left_up=0.25, right_up=-0.1):
    """Brows knotted low at the root; each outer end raised by *_up (asymmetric = unhinged)."""
    with sc.dense(2.0):
        for s_, up in ((-1, right_up), (1, left_up)):
            sc.capsule(f.hp(s_ * 0.18, -1.62, 0.32), f.hp(s_ * 0.98, -1.38, 0.56 + up), 0.12, 0.09, colour,
                       sharp=0.97, k=0.06)


def wide_eyes(sc, f, look=(0.0, 0.0), iris="#3a5a2a", r=(0.27, 0.25), direct=False):
    """Bulging, staring eyes: glossy whites standing out of the sockets, pinprick pupils.
    direct: place iris and pupil on the eyeball's front without probing (inside sc.rotated the probes, which see the
    already-rotated world, miss and land the pupils beside the eyes)."""
    J = f.J["head"]
    rt, fw, up = head_axes(f)
    with sc.dense(2.0), sc.detail(0.03):
        for s_ in (-1, 1):
            c = f.hp(s_ * 0.52, -1.47, 0.03)
            sc.ellipsoid(c, (r[0], r[1], 0.15), "#f2eee6", axes=(rt, up), k=0.04, sharp=1.0, mat="gloss")
            if direct:
                p = c + rt * look[0] + up * look[1] + fw * 0.12
                sc.ellipsoid(p, (0.13, 0.13, 0.05), iris, axes=(rt, up), k=0.01, sharp=1.0, mat="gloss")
                sc.ellipsoid(p + fw * 0.04, (0.075, 0.075, 0.04), "#050505", axes=(rt, up), k=0.01, sharp=1.0,
                             mat="gloss")
                continue
            for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):  # whites all round: overpaint lid points
                q = sc.surface(c + rt * r[0] * 0.75 * np.cos(a) + up * r[1] * 0.75 * np.sin(a) - fw * 3, fw)
                if q is not None:
                    sc.point(q, "#f2eee6")
            p = c + rt * look[0] + up * look[1]
            q = sc.surface(p - fw * 3, fw)
            if q is None:
                continue
            sc.cylinder(q - fw * 0.01, -fw, 0.12, 0.035, 0.01, iris, k=0.01, sharp=1.0, mat="gloss")
            sc.cylinder(q - fw * 0.04, -fw, 0.065, 0.03, 0.01, "#050505", k=0.01, sharp=1.0, mat="gloss")


def bared_teeth(sc, f, open_=0.0, width=0.44):
    """Grimace (open_=0: clenched teeth, lips peeled back) or scream (open_=1: jaw dropped, both rows showing)."""
    rt, fw, up = head_axes(f)
    hp = f.hp
    h = 0.16 + 0.26 * open_
    zc = -1.02 - 0.2 * open_
    with sc.dense(2.0), sc.detail(0.03):
        if open_ > 0:  # jaw drops: more chin below the mouth
            sc.ellipsoid(hp(0, -1.0, -1.65), (0.62, 0.55, 0.45), f.skin, axes=(rt, up), k=0.3, sharp=0.8)
        sc.box(hp(0, -1.72, zc), (width, h, 0.56), 0.09, None, axes=(rt, up), op="s", k=0.05)
        sc.box(hp(0, -1.1, zc), (width, h, 0.12), 0.05, "#2a0c10", axes=(rt, up), k=0.02, sharp=1.0)
        for z_ in (zc + h + 0.02, zc - h - 0.02):  # lips peeled back round the hole
            sc.capsule(hp(-width, -1.5, z_), hp(width, -1.5, z_), 0.1, None, f.lips, k=0.06, sharp=0.97)
        ty = -1.36
        if open_ > 0:
            for z_, hh in ((zc + h - 0.07, 0.07), (zc - h + 0.07, 0.07)):  # upper and lower rows, dark between
                sc.box(hp(0, ty, z_), (width - 0.05, hh, 0.12), 0.03, "#ece6d4", axes=(rt, up), k=0.02, sharp=1.0,
                       mat="gloss")
            for x in np.linspace(-width + 0.12, width - 0.12, 6):
                for z_ in np.linspace(zc - h + 0.18, zc + h - 0.18, 3):
                    q = sc.surface(hp(x, -3.5, z_), fw)
                    if q is not None:
                        sc.point(q, "#2a0c10")
        else:
            sc.box(hp(0, ty, zc), (width - 0.04, h - 0.02, 0.12), 0.03, "#ece6d4", axes=(rt, up), k=0.02, sharp=1.0,
                   mat="gloss")
        for x in np.linspace(-width + 0.1, width - 0.1, 7):  # gaps between the teeth
            for z_ in ((zc,) if open_ == 0 else (zc + h - 0.07, zc - h + 0.07)):
                q = sc.surface(hp(x, -3.5, z_), fw)
                if q is not None:
                    sc.point(q, "#8a7a66")
        if open_ == 0:
            for x in np.linspace(-width + 0.05, width - 0.05, 9):  # the clench line
                q = sc.surface(hp(x, -3.5, zc), fw)
                if q is not None:
                    sc.point(q, "#3a1a16")
        for s_ in (-1, 1):  # corners pulled out and up into deep creases
            sc.capsule(hp(s_ * (width + 0.05), -1.45, zc + 0.05), hp(s_ * (width + 0.25), -1.25, zc + 0.45), 0.09,
                       0.06, None, op="s", k=0.03)


def veins(sc, f, paths, colour="#a0685e"):
    """Raised veins: each path is a list of head-space points, pressed onto the skin by probing."""
    J = f.J["head"]
    with sc.detail(0.05):
        for path in paths:
            pts = []
            for p in path:
                p = f.hp(*p)
                n = unit(p - J)
                q = sc.surface(p + n * 2.5, -n)
                if q is not None:
                    pts.append(q - n * 0.04)
            if len(pts) > 1:
                sc.chain(pts, [0.11] * len(pts), colour, k=0.05, sharp=1.0)


def neural_implant(sc, f, d, seed=0, arcs=6):
    """A bolted skull port on the head in direction d (head space), split open: a seam glowing in the psychic
    palette and curling electric-blue to white wisps (specialists.WISPS, as on every psycho) rising out of it."""
    from specialists import wisp, WISPS
    sc.material("glow", *WISPS)
    rng = np.random.default_rng(seed)
    J = f.J["head"]
    n = unit(f.hp(*d) - J)
    q = sc.surface(J + n * 4, -n)
    u, v = perp_frame(n)
    with sc.dense(1.6):
        sc.cylinder(q, n, 0.72, 0.16, 0.06, P["GUN_LT"], k=0.08, sharp=1.0, mat="metal")
        sc.cylinder(q + n * 0.16, n, 0.4, 0.12, 0.05, P["GUN"], k=0.04, sharp=1.0)
        for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
            sc.sphere(q + (u * np.cos(a) + v * np.sin(a)) * 0.58 + n * 0.14, 0.12, P["GUN"], k=0.02)
        # the split: a jagged glowing seam across the port and out over the scalp
        seam = [q - u * 1.3 + v * 0.2, q - u * 0.5 - v * 0.15, q + u * 0.1 + v * 0.1, q + u * 0.7 - v * 0.2,
                q + u * 1.4 + v * 0.25]
        pts = []
        for p in seam:
            m = unit(p - J)
            s = sc.surface(p + m * 2.0, -m)
            pts.append((s if s is not None else p) + m * 0.04)
        for i in range(len(pts) - 1):  # the seam glows in every colour of the palette along its length
            sc.chain(pts[i:i + 2], [0.12, 0.12], WISPS[i % 5], k=0.04, mat="glow")
        sc.sphere(q + n * 0.3, 0.26, WISPS[0], k=0.05, mat="glow")
        up = np.array([0, 0, 1.0])
        for i in range(arcs):  # wisps curling up out of the port and the seam, drifting up and outward
            a = 2 * np.pi * i / arcs + rng.uniform(-0.3, 0.3)
            side_ = u * np.cos(a) + v * np.sin(a)
            root = q + n * 0.25 if i % 2 == 0 else pts[1 + (i // 2) % (len(pts) - 2)]
            dirn = unit(n * 0.8 + side_ * 0.6 + up * 0.7)
            wisp(sc, root, root + dirn * rng.uniform(2.2, 3.4), WISPS[i % 5], seed=seed * 10 + i, curl=0.5,
                 r0=0.16, r1=0.1)
        return q, n


def psi_dribble(sc, f, start, down=3, colour=None):
    """Glowing fluid running down the skin from `start` (probed each step)."""
    J = f.J["head"]
    pts, p = [], np.asarray(start, float)
    for i in range(down + 1):
        m = unit(p - J)
        s = sc.surface(p + m * 2.0, -m)
        if s is not None:
            pts.append(s + m * 0.02)
        p = p + np.array([0, 0, -0.55]) + m * -0.05
    if len(pts) > 1:
        sc.chain(pts, list(np.linspace(0.14, 0.12, len(pts))), colour or P["LAMP"], k=0.05, mat="glow")
        sc.sphere(pts[-1] + np.array([0, 0, -0.1]), 0.16, colour or P["LAMP"], k=0.05, mat="glow")


def dropped_helmet(sc, c, yaw=0.6, roll=0.5):
    """The trooper's own helmet lying on its side on the ground (figure part: it stands up into the profile)."""
    c = np.asarray(c, float)
    Rm = _rotm((np.cos(yaw), np.sin(yaw), 0), roll)
    up, fw = Rm @ (0, 0, 1.0), Rm @ (-np.sin(yaw), np.cos(yaw), 0)
    rt = np.cross(fw, up)
    sc.ellipsoid(c, (1.85, 2.05, 1.95), P["ARMOR"], axes=(rt, fw), shell=0.2, k=0.1, sharp=0.95,
                 clip=(-up, c - up * 0.6), clipk=0.1)
    sc.ellipsoid(c - up * 0.2, (1.9, 2.15, 0.5), P["VISOR"], axes=(rt, fw), k=0.04, sharp=1.0,
                 clip=(-fw, c + fw * 0.6), mat="gloss")
    sc.torus(c, np.cross(fw, up), 1.93, 0.12, Rv=2.13, u=fw, colour=P["STRIPE"], k=0.04, clip=(-up, c + up * 0.4))


def breach_axe(sc, g, h, e, length=5.0, glow=True):
    """Breaching axe: haft through the fist at g along h, head at the top, edge toward e."""
    G, GL, AD = P["GUN"], P["GUN_LT"], P["ARMOR_DK"]
    h = unit(h)
    e = unit(np.asarray(e, float) - h * np.dot(e, h))
    sc.capsule(g - h * 1.4, g + h * (length + 0.3), 0.21, 0.19, G, k=0.04, sharp=1.0)
    sc.capsule(g - h * 0.8, g + h * 0.9, 0.26, None, AD, k=0.03, noise=(0.03, 10, 2))  # grip wrap
    sc.sphere(g - h * 1.45, 0.3, GL, k=0.04, sharp=1.0)
    c = g + h * (length - 0.5)
    ax = (e, h)
    sc.box(c + e * 0.15, (0.55, 0.6, 0.3), 0.12, GL, axes=ax, k=0.04, sharp=1.0)           # socket on the haft
    sc.box(c + e * 1.1, (0.7, 0.5, 0.13), 0.06, G, axes=ax, k=0.06, sharp=1.0)            # cheek
    sc.box(c + e * 1.9, (0.36, 1.25, 0.12), 0.1, G, axes=ax, k=0.12, sharp=1.0)           # flared bit
    sc.capsule(c + e * 2.25 - h * 1.35, c + e * 2.25 + h * 1.35, 0.15, 0.15, P["STRIPE"], k=0.05, sharp=1.0)
    if glow:
        sc.capsule(c + e * 2.36 - h * 1.1, c + e * 2.36 + h * 1.1, 0.13, 0.13, P["LAMP"], k=0.03, mat="glow")
    sc.capsule(c - e * 0.2, c - e * 1.35, 0.26, 0.08, GL, k=0.04, sharp=1.0)               # back spike
    sc.capsule(c + h * 0.35, c + h * 1.3, 0.2, 0.07, GL, k=0.04, sharp=1.0)                # top spike
    sc.point(c + e * 0.15 + np.cross(e, h) * 0.3, P["LAMP"])


def sq_psycho(sc):
    """Psychic whose implant has cracked: hands clamped to his skull, head wrenched over, teeth bared."""
    f = soldier(sc, 16, legs=(((-2.7, -2.3, 9.4), (-3.3, -1.3, 4.1), (-0.5, -1, 0)),
                              ((2.3, 2.4, 9.9), (2.8, 5.0, 4.3), (0.3, -1, 0))),
                drop=1.2, lean=-0.1, twist=0.35, head_turn=-0.75, head_tilt=-0.2, build="avg")
    rt, fw, up = head_axes(f)
    pv = f.J["neck"] + up * 0.9
    Rr = _rotm(fw, 0.42)  # head wrenched over toward the right shoulder
    rr = lambda p: pv + Rr @ (np.asarray(p, float) - pv)  # noqa: E731
    rd = lambda v: Rr @ np.asarray(v, float)  # noqa: E731
    # right palm pressed flat on the temple, fingers up into the hair; left hand clawing the back of the skull
    place_hand(f, R, rr(f.hp(-1.3, -0.35, 0.45)), rd(unit(f.hp(0.15, 0.25, 1) - f.J["head"])), rd(rt), "open",
               pole=(-1, 0.6, -0.15))
    nL = rd(unit(f.J["head"] - f.hp(1.1, 1.0, 0.5)))
    place_hand(f, L, rr(f.hp(0.75, 0.75, 0.5)), rd(unit(f.hp(-0.3, -0.2, 1.0) - f.J["head"])), nL, "relaxed",
               pole=(1, 0.8, 0.2))
    kit(sc, f)
    gear(sc, f, "holster", "knife")
    sc.torus(f.J["neck"] + (0, 0.1, 0.2), (0, 0.15, 1), 1.0, 0.3, colour=P["ARMOR_DK"], k=0.2, sharp=0.95)
    with sc.rotated(fw, 0.42, pivot=pv):
        skin_head(sc, f, "#c8977a", "#2a1e18", "short")
        mad_brows(sc, f, "#2a1e18", left_up=0.2, right_up=-0.1)
        wide_eyes(sc, f, look=(0.05, 0.04))
        bared_teeth(sc, f, 0.0)
        veins(sc, f, [[(-1.2, -0.7, 0.9), (-1.0, -1.0, 0.6), (-0.9, -1.2, 0.85), (-0.7, -1.35, 0.95)],
                      [(0.3, -1.45, 1.1), (0.2, -1.5, 0.85), (0.35, -1.55, 0.7)],
                      [(-1.45, -0.3, 0.0), (-1.35, -0.7, 0.25), (-1.4, -0.4, 0.55)]])
        q, n = neural_implant(sc, f, (0.55, 0.35, 1.0), seed=16)
        psi_dribble(sc, f, f.hp(1.25, -0.2, 0.35), down=3, colour="#8fd0ff")
        q2 = sc.surface(f.hp(0.18, -3.5, -0.62), fw)  # nosebleed
        if q2 is not None:
            sc.chain([q2, q2 + up * -0.45 - fw * 0.05, q2 + up * -0.8 + fw * 0.02], [0.12, 0.11, 0.1], "#6a1810",
                     k=0.04)
        sc.chain([q - n * 0.2 + (0, 0.3, 0), f.hp(0.9, 1.6, -0.5), f.hp(0.6, 1.4, -2.0)], [0.13] * 3, P["GUN"], k=0.05)
    psi_bursts(sc, f, [(f.J["shoulderR"], (-1, -0.2, 0.6)), (f.J["shoulderL"], (1, -0.3, 0.5)),
                       (f.J["hipR"] + (f.J["kneeR"] - f.J["hipR"]) * 0.45, (-1, -0.6, 0.1)),
                       (f.J["kneeL"] + (f.J["ankleL"] - f.J["kneeL"]) * 0.3, (0.8, -0.6, 0.2))], seed=16)
    dropped_helmet(sc, (4.6, -4.4, 4.0), yaw=0.9, roll=1.1)
    f.J["head"] = rr(f.J["head"])
    return f


def psi_bursts(sc, f, spots, seed=0):
    """Psychic energy breaking out of the armour elsewhere on the body: at each (joint, outward dir) a glowing split
    in the plate with wisps curling up and out of it (same palette as the head's)."""
    from specialists import wisp, WISPS
    sc.material("glow", *WISPS)
    rng = np.random.default_rng(seed)
    for i, (c, o) in enumerate(spots):
        o = unit(o)
        q = sc.surface(c + o * 5.0, -o, reach=7)
        if q is None:
            continue
        u, v = perp_frame(o)
        seam = [q + u * -0.9 + v * 0.15, q + u * -0.3 - v * 0.15, q + u * 0.3 + v * 0.12, q + u * 0.9 - v * 0.1]
        sc.chain([p + o * 0.04 for p in seam], [0.14, 0.15, 0.14, 0.11], WISPS[(i + 1) % 5], k=0.04, mat="glow")
        sc.sphere(q + o * 0.1, 0.3, WISPS[3], k=0.06, mat="glow")
        for j in range(3):
            a = 2 * np.pi * j / 3 + rng.uniform(-0.4, 0.4)
            root = seam[1 + j % 2] + o * 0.05
            dirn = unit(o * 0.9 + (u * np.cos(a) + v * np.sin(a)) * 0.5 + np.array([0, 0, 0.8]))
            wisp(sc, root, root + dirn * rng.uniform(2.0, 3.0), WISPS[(i + j) % 5], seed=seed * 7 + i * 3 + j,
                 curl=0.45, r0=0.15, r1=0.1)


def sq_axe(sc):
    """Berserker: mid-charge, one breaching axe wound up high, the other slashing out low, mouth wide open. The
    whole charge is turned toward the front-left so the stride and both axes read from the front."""
    yaw = -0.75
    with sc.rotated((0, 0, 1), yaw, pivot=(0, 0, 3)):
        f = _axe_body(sc)
    Rz = _rotm((0, 0, 1), yaw)
    f.J = {k: (Rz @ v if ("axis" in k or k.startswith("foot")) else np.array([0, 0, 3.0]) + Rz @ (v - (0, 0, 3)))
           for k, v in f.J.items()}
    return f


def _axe_body(sc):
    f = soldier(sc, 17, legs=(((-2.4, 3.0, 8.4), (-2.7, 6.0, 4.3), (-0.3, -1, 0.3)),
                              ((2.2, -4.2, 8.8), (2.4, -4.8, 4.1), (0.2, -1, 0))),
                drop=2.0, lean=0.25, twist=-0.3, head_turn=0.3, head_tilt=-0.2, build="muscular")
    # right axe wound up high and back, edge outward; left axe swung out wide and low
    gR = f.J["shoulderR"] + trot(f, (-1.4, 1.2, 5.4))
    hR = trot(f, (-0.55, 0.65, 0.55))
    shaft_hand(f, R, gR, hR, trot(f, (-0.2, 0.1, 1.0)), pole=trot(f, (-1, 0.6, -0.4)))
    gL = f.J["shoulderL"] + trot(f, (3.4, -4.2, -2.6))
    hL = trot(f, (0.85, -0.25, 0.45))
    shaft_hand(f, L, gL, hL, trot(f, (0.4, -1.0, -0.2)), pole=(1, 0.6, -0.6))
    kit(sc, f)
    gear(sc, f, "grenades", "canteen")
    breach_axe(sc, f.J["gripR"], hR, trot(f, (-0.6, -0.8, 0.4)))
    breach_axe(sc, f.J["gripL"], hL, (0.2, -0.3, -1.0), length=4.4)
    sc.torus(f.J["neck"] + (0, 0.1, 0.2), (0, 0.15, 1), 1.0, 0.3, colour=P["ARMOR_DK"], k=0.2, sharp=0.95)
    skin_head(sc, f, "#7a4e34", "#141010", None)
    hp = f.hp
    with sc.detail(0.12):  # shaved sides, tall crest
        sc.ellipsoid(hp(0, 0.28, 0.4), (1.5, 1.76, 1.76), "#2a1c16", k=0.15, sharp=0.97, noise=(0.04, 9, 1),
                     clip=(unit(hp(0, -0.75, -0.66) - f.J["head"]), hp(0, -0.6, 0.55)),
                     clip2=((0, 0, -1), hp(0, 0, -0.9)))
        sc.chain([hp(0, -1.1, 1.3), hp(0, -0.3, 2.15), hp(0, 0.7, 2.25), hp(0, 1.6, 1.6), hp(0, 1.95, 0.4)],
                 [0.3, 0.42, 0.45, 0.4, 0.3], "#0e0c0c", k=0.2, sharp=0.97, noise=(0.05, 9, 1))
    mad_brows(sc, f, "#141010", left_up=-0.15, right_up=-0.15)
    wide_eyes(sc, f, look=(0.0, 0.05), iris="#5a3a1e", r=(0.25, 0.22), direct=True)
    bared_teeth(sc, f, 1.0, width=0.42)
    rt, fw, up = head_axes(f)
    for s_ in (-1, 1):  # pale war stripes from brow to jaw
        for t in np.linspace(0, 1, 7):
            q = sc.surface(hp(s_ * (0.95 + 0.15 * t), -3.5, 0.7 - 1.5 * t), fw)
            if q is not None:
                for dx in (-0.06, 0.06):
                    sc.point(q + rt * dx, P["STRIPE"])
    return f


@base_part
def prone_base(sc, seed):
    squad_base(sc, seed, radius=12.5, rocks=[(-9.0, 6.5, 1.3, 1.0, 0.5), (8.5, -6.5, 1.2, 0.9, 0.45)])


def long_rifle(sc, P0, d, u, bipod=None, wrap=None, seed=0):
    """Long bullpup sniper rifle: fluted barrel, muzzle brake, big scope, cheek rest; optional bipod feet
    (two points) and rag wraps (list of colours)."""
    G, GL, AD = P["GUN"], P["GUN_LT"], P["ARMOR_DK"]
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    v = np.cross(d, u)
    ax = (v, d)
    g = unit(u - d * 0.25)
    grip = P0 - g * 0.85
    sc.box(P0 - d * 0.9, (0.36, 2.8, 0.58), 0.18, G, axes=ax, k=0.06, sharp=1.0)                  # receiver
    sc.box(P0 - d * 3.75 - u * 0.1, (0.38, 0.16, 0.8), 0.08, GL, axes=ax, k=0.04, sharp=1.0)      # butt pad
    sc.box(P0 - d * 2.5 + u * 0.66, (0.3, 0.95, 0.14), 0.08, AD, axes=ax, k=0.04, sharp=1.0)      # cheek rest
    sc.capsule(P0 - u * 0.35, grip, 0.24, 0.22, G, k=0.06, sharp=1.0)                             # pistol grip
    sc.torus(P0 + d * 0.55 - u * 0.62, v, 0.3, 0.06, colour=G, k=0.02, sharp=1.0)                 # trigger guard
    sc.box(P0 - d * 1.9 - u * 1.0, (0.24, 0.42, 0.62), 0.08, GL, axes=(v, unit(d + u * 0.3)), k=0.04, sharp=1.0)
    sc.box(P0 + d * 2.6, (0.34, 1.05, 0.45), 0.14, GL, axes=ax, k=0.06, sharp=1.0)               # handguard
    sc.capsule(P0 + d * 3.4, P0 + d * 8.0, 0.19, 0.16, G, k=0.03, sharp=1.0)                      # barrel
    for t in (4.2, 5.2, 6.2):
        sc.torus(P0 + d * t, d, 0.19, 0.05, colour=GL, k=0.02, sharp=1.0)
    sc.box(P0 + d * 8.35, (0.3, 0.45, 0.3), 0.07, GL, axes=ax, k=0.03, sharp=1.0)                 # muzzle brake
    for t in (8.2, 8.5):
        sc.box(P0 + d * t, (0.4, 0.07, 0.14), 0.02, None, axes=ax, op="s", k=0.02)
    sc.cylinder(P0 + d * 8.8, d, 0.12, 0.2, 0.03, None, op="s", k=0.02)
    so = P0 + u * 1.1  # scope
    for t in (-0.3, 1.3):
        sc.box(P0 + d * t + u * 0.72, (0.16, 0.18, 0.3), 0.05, G, axes=ax, k=0.03, sharp=1.0)
    sc.capsule(so - d * 1.0, so + d * 1.8, 0.3, 0.3, G, k=0.04, sharp=1.0)
    sc.capsule(so + d * 1.6, so + d * 2.5, 0.31, 0.45, G, k=0.05, sharp=1.0)
    sc.capsule(so - d * 1.6, so - d * 0.9, 0.38, 0.32, G, k=0.05, sharp=1.0)
    sc.cylinder(so + d * 0.4 + u * 0.35, u, 0.17, 0.12, 0.04, GL, k=0.03)
    sc.cylinder(so + d * 0.4 + v * 0.35, v, 0.15, 0.1, 0.04, GL, k=0.03)
    sc.cylinder(so + d * 2.55, d, 0.38, 0.04, 0.02, P["LENS"], k=0.02, mat="glow")
    sc.box(P0 - d * 0.5 + v * 0.4, (0.04, 1.4, 0.1), 0.02, P["STRIPE"], axes=ax, k=0.02)
    if bipod is not None:
        hinge = P0 + d * 3.5 - u * 0.4
        sc.box(hinge, (0.32, 0.25, 0.2), 0.08, GL, axes=ax, k=0.04)
        for foot in bipod:
            sc.capsule(hinge, foot, 0.14, 0.13, G, k=0.04, sharp=1.0)
            sc.sphere(foot, 0.2, GL, k=0.04)
    if wrap:
        rng = np.random.default_rng(seed)
        for t in (2.0, 3.0, 4.6, 5.8, 7.0):  # rag bands round handguard and barrel, strips hanging off
            col = wrap[rng.integers(len(wrap))]
            r_ = 0.5 if t < 3.5 else 0.3
            sc.capsule(P0 + d * (t - 0.3), P0 + d * (t + 0.3), r_, None, col, k=0.08, noise=(0.05, 9, 2))
        for t in np.linspace(1.6, 7.2, 9):
            col = wrap[rng.integers(len(wrap))]
            a = P0 + d * t + v * rng.uniform(-0.2, 0.2)
            L_ = rng.uniform(0.9, 1.7)
            sw = v * rng.uniform(-0.4, 0.4) - d * 0.3
            sc.chain([a, a + (0, 0, -L_ * 0.5) + sw * 0.5, a + (0, 0, -L_) + sw], [0.2, 0.18, 0.14], col, k=0.06,
                     noise=(0.04, 9, 1))
        for t in np.linspace(-0.8, 1.8, 4):  # strips draped over the scope
            col = wrap[rng.integers(len(wrap))]
            a = so + d * t + u * 0.2
            sd = v * rng.choice([-1, 1])
            sc.chain([a, a + sd * 0.45 - u * 0.2, a + sd * 0.6 + (0, 0, -1.0)], [0.18, 0.17, 0.13], col, k=0.06,
                     noise=(0.04, 9, 1))


def sq_sniper(sc):
    """Prone sniper on a wide base: chest up on the elbows, cheek on the stock, long rifle on its bipod. Built
    standing, then laid down (pitch) and turned across the base (yaw) so the rifle reads in profile."""
    return _prone(sc, 18, shin=1.3)


def _prone(sc, seed, ghillie=False, YAW=-1.05, shin=1.0):
    """shin: lengthens the lower legs (knee to ankle, along the ground) by this factor; they may overhang the base."""
    materials(sc)
    prone_base(sc, seed)
    PHI, DROP = 1.22, 11.8
    H = np.array([0, 0.1, 16.3 - DROP])
    Ri = _rotm((1, 0, 0), PHI).T
    pre = lambda w: H + Ri @ (np.asarray(w, float) - H)  # noqa: E731  laid-down world -> standing frame
    dpre = lambda v: Ri @ np.asarray(v, float)  # noqa: E731
    # yaw pivot that also slides the laid-down figure (centred near y=-3.2) onto the middle of the base
    Rz = _rotm((0, 0, 1), YAW)[:2, :2]
    C0 = np.array([0.0, -3.2])
    pv = -np.linalg.solve(np.eye(2) - Rz, Rz @ C0)
    pv = np.array([pv[0], pv[1], 3.0])
    with sc.rotated((0, 0, 1), YAW, pivot=pv):
        with sc.rotated((1, 0, 0), PHI, pivot=H):
            f = Figure(sc, P["UNDER"], build="muscular", drop=DROP, head_tilt=-PHI + 0.12, head_turn=0.12)
            sc.material("matte", P["UNDER"])
            legs = {R: ((-2.1, 6.0, 3.6), (-2.5, 11.4, 4.3), (0, -0.25, -1)),   # straight back
                    L: ((5.2, 4.2, 3.6), (4.6, 9.6, 4.3), (0.2, -0.25, -1))}    # drawn up and out to the side
            for sd in (R, L):
                kn, an, ft = legs[sd]
                an = (kn[0] + (an[0] - kn[0]) * shin, kn[1] + (an[1] - kn[1]) * shin, an[2])
                f.leg(sd, pre(kn), pre(an), foot=dpre(ft), grounded=False)
            f.torso(chest=False)
            d_w = unit((0.2, -1, 0.02))
            butt = np.array([-1.9, -7.4, 6.55])
            P0w = butt + d_w * 3.75 + np.array([0, 0, 0.1])
            uw = np.array([0, 0, 1.0])
            P0, d, u = pre(P0w), dpre(d_w), dpre(uw)
            hold(f, P0, d, u, fore=2.3, poleR=dpre((-0.5, 0.2, -1)), poleL=dpre((0.6, 0.2, -1)))
            if ghillie:
                kit(sc, f, feet=False, stripe=False, marks=None)  # under the rags: no livery
            else:
                kit(sc, f, feet=False)
            for sd in (R, L):  # boots: toes dug into the ground, heels up
                an, ft = f.J["ankle" + sd], dpre(legs[sd][2])
                fd = unit(ft)
                side = unit(np.cross(fd, dpre((0, 1, 0))))
                sc.ellipsoid(an + fd * 0.85, (0.72, 1.45, 0.62), P["ARMOR_DK"], axes=(side, fd), k=0.3, sharp=0.9)
                sc.sphere(an - fd * 0.1, 0.66, P["ARMOR_DK"], k=0.3, sharp=0.9)
            feet = [P0w + d_w * 3.9 + np.array([s_ * 0.9, 0, 0]) for s_ in (-1, 1)]
            feet = [np.array([p[0], p[1], 3.0]) for p in feet]
            long_rifle(sc, P0, d, u, bipod=[pre(p) for p in feet], wrap=GHILLIE if ghillie else None, seed=seed)
            f.head()  # a balaclava'd head and neck under the helmet: laid flat, the helmet's underside shows
            sc.capsule(f.J["neck"], f.J["head"], 0.95, None, P["UNDER"], k=0.3)
            helmet(sc, f)
            if ghillie:
                # the suit is laid on in the standing frame, so its rags trail back along the body toward the
                # feet once he is laid flat, as a shag draped over a man crawling would
                ghillie_suit(sc, f, np.random.default_rng(seed), n_body=170, n_leg=30)
            else:
                gear(sc, f, "knife", "binocs", "canteen")
                sc.box(f.t(0, 2.9, 21.2), (1.6, 0.6, 1.2), 0.3, P["ARMOR"], k=0.15)  # rolled mat on the pack
    full = lambda p: pv + _rotm((0, 0, 1), YAW) @ (H + _rotm((1, 0, 0), PHI) @ (np.asarray(p, float) - H) - pv)  # noqa: E731
    f.J = {k: full(v) for k, v in f.J.items() if "axis" not in k and not k.startswith("foot")}
    return f


GHILLIE = ("#22315a", "#151d36", "#3a4658", "#4f4d48", "#2b3340", "#5d5a52", "#1a1d24", "#6f6a62")


def shag(sc, rng, anchors, length=(1.4, 3.0), r=0.24):
    """Ghillie strips: each anchor (surface point, outward normal) sprouts a rag hanging under gravity."""
    for q, n in anchors:
        L_ = rng.uniform(*length)
        sw = rng.normal(size=3) * 0.3
        sw[2] = 0
        a = q - n * 0.2
        b = q + n * 0.25 + np.array([0, 0, -L_ * 0.45]) + sw * 0.5
        c = q + n * 0.35 + np.array([0, 0, -L_]) + sw
        sc.chain([a, b, c], [r, r * 0.85, r * 0.6], GHILLIE[rng.integers(len(GHILLIE))], k=0.08,
                 noise=(0.04, 9, 1), sharp=0.97)


def tufts(sc, rng, anchors, colours=("#6f6a62", "#5d5a52", "#3a4658")):
    """Stiff burlap tufts sticking out of the suit (short tapered spikes, up and out)."""
    for q, n in anchors:
        col = colours[rng.integers(len(colours))]
        for _ in range(3):
            d = unit(n + np.array([0, 0, 0.6]) + rng.normal(size=3) * 0.45)
            sc.capsule(q - n * 0.15, q + d * rng.uniform(0.8, 1.4), 0.2, 0.1, col, k=0.05, sharp=0.97)


def ghillie_suit(sc, f, rng, n_body=150, n_arm=18, n_head=45, n_leg=18):
    """Lumpy mantle over the head, shoulders and back, then a dense shag of hanging rags and burlap tufts."""
    rt, fw, up = head_axes(f)
    hp = f.hp
    lump = (0.14, 4.0, 0)
    sc.ellipsoid(hp(0, 0.45, 0.5), (2.4, 2.5, 2.35), "#2b3340", k=0.3, sharp=0.97, noise=lump,
                 clip=(fw, hp(0, -0.9, 0)), clipk=0.2)  # hood: face left open
    sc.ellipsoid(f.t(0, 1.4, 22.6), (3.7 * f.w, 2.3, 3.0), "#22315a", k=0.5, sharp=0.97, noise=lump,
                 clip=(trot(f, (0, -1, 0)), f.t(0, -0.6, 22.6)), clipk=0.3)  # back mantle
    for sd in (R, L):  # over the shoulders and upper arms
        sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
        sc.capsule(sh + (0, 0, 0.6), sh + (el - sh) * 0.45 + (0, 0, 0.5), 1.5, 1.2, "#3a4658", k=0.4, sharp=0.97,
                   noise=lump)
    anchors = []

    def probe(c, dirn):
        dirn = unit(dirn)
        q = sc.surface(c + dirn * 5.0, -dirn)
        if q is not None:
            anchors.append((q, dirn))
    for _ in range(n_body):  # back and shoulders mostly, a fringe over the chest
        z = rng.uniform(17.0, 25.5)
        a = rng.uniform(-0.8 * np.pi, 0.8 * np.pi) + np.pi / 2  # around the back (+Y)
        if rng.random() < 0.15:
            a = rng.uniform(-np.pi, 0)
        dirn = np.array([np.cos(a), np.sin(a), rng.uniform(0.2, 1.2)])
        probe(f.t(0, 0.4, z), trot(f, dirn))
    for sd in (R, L):
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        for _ in range(n_arm):
            t = rng.uniform(0.0, 0.9)
            c = sh + (el - sh) * t * 2 if t < 0.5 else el + (wr - el) * (t - 0.5) * 1.6
            ax_ = unit(el - sh) if t < 0.5 else unit(wr - el)
            dirn = np.array([sgn(sd) * rng.uniform(-0.3, 1), rng.uniform(-0.5, 1), 1.0])
            probe(c, unit(dirn - ax_ * np.dot(dirn, ax_)))
        hip, kn = f.J["hip" + sd], f.J["knee" + sd]
        for _ in range(n_leg):
            c = hip + (kn - hip) * rng.uniform(0.0, 0.8)
            probe(c, (sgn(sd) * rng.uniform(0, 1), rng.uniform(0.3, 1.0), rng.uniform(0.2, 0.8)))
    head = []
    for _ in range(n_head):
        a = rng.uniform(0, 2 * np.pi)
        e = rng.uniform(0.1, 1.3)
        dv = np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)])
        if dv[1] < -0.3 and e < 0.7:  # keep the face clear
            continue
        dirn = f.hp(*dv) - f.J["head"]
        probe(f.J["head"], dirn)
    shag(sc, rng, anchors)
    tufts(sc, rng, [anchors[i] for i in rng.choice(len(anchors), size=min(40, len(anchors)), replace=False)])
    return anchors


def sq_ghillie(sc):
    """Ghillie sniper lying prone on a wide base, chest up on the elbows behind a rag-wrapped rifle on its bipod,
    buried under a shag of navy and slate strips trailing back along the body. Turned the other way across the base
    from the plain sniper."""
    return _prone(sc, 19, ghillie=True, YAW=1.05)


# ---------------------------------------------------------------- radio, cursed blade, shotgunner, sword & pistol
def own_foot(f, side, draw):
    """Replace the planted boot of one side (kit calls f.foot) with draw(colour, scale)."""
    plant = f.foot

    def foot(sd, colour, scale=1.0):
        if sd == side:
            draw(colour, scale)
        else:
            plant(sd, colour, scale)
    f.foot = foot


def toe_foot(sc, f, side):
    """Trailing foot up on its toes: the boot points down and forward from the ankle into the ground."""
    def draw(colour, scale):
        s = scale * 1.12
        an = f.J["ankle" + side]
        fd = unit((0, -0.5, -1))
        sc.ellipsoid(an + fd * 1.05 * s, (0.62 * s, 1.35 * s, 0.52 * s), colour, axes=((1, 0, 0), fd), k=0.3,
                     sharp=0.85)
        sc.sphere(an + (0, 0.15, -0.1), 0.55 * s, colour, k=0.3, sharp=0.85)
    own_foot(f, side, draw)


def sq_radio(sc):
    """Radio operator calling in a strike: dropped into a deep squat, back knee nearly on the ground, leaning back
    to look up at the sky with the handset jammed against his helmet and his free arm stabbing up at the target."""
    f = soldier(sc, 20, legs=(((-2.9, -5.2, 9.9), (-3.0, -4.0, 4.2), (-0.3, -1, 0)),
                              ((2.2, -0.6, 5.4), (2.4, 4.8, 4.6), (0, -1, 0))),
                drop=5.0, lean=-0.22, twist=0.25, head_turn=-0.35, head_tilt=-0.55, grounded=(True, False))
    toe_foot(sc, f, L)
    hp, hc = f.hp, f.J["head"]
    hx = unit(hp(1, 0, 0) - hc)
    hf = unit(hp(0, -1, 0) - hc)
    ear = hp(2.05, -0.35, -0.45)
    place_hand(f, L, ear + hx * 0.4 + hf * 0.2, unit(hp(0, -0.15, 1) - hc), -hx, pole=(1, -0.2, -0.7))
    pt = unit((-0.45, -0.55, 1))  # pointing up at the sky, ahead and to his right
    place_hand(f, R, f.J["shoulderR"] + pt * 6.7, pt, (0.6, -0.2, 0.3), "open", pole=(-1, 0.3, -0.3))
    kit(sc, f, pack="radio")
    gl = f.J["gripL"]
    hs_d = unit(hp(0, -0.7, -1) - hc)
    G = P["GUN"]
    sc.capsule(gl - hs_d * 0.8, gl + hs_d * 1.0, 0.24, 0.26, G, k=0.05)  # handset
    sc.sphere(gl - hs_d * 0.9, 0.34, G, k=0.05)
    sc.sphere(gl + hs_d * 1.1, 0.32, G, k=0.05)
    sc.point(gl + hs_d * 0.2 + hx * 0.3, P["LAMP"])
    end = f.t(1.85, 2.6, 20.2)  # coiled cord down to the set
    cord = [gl + hs_d * 1.1]
    for t in np.linspace(0.1, 1, 9):
        cord.append(cord[0] + (end - cord[0]) * t + np.array([0, 0, -1.4 * np.sin(np.pi * t)]) +
                    np.array([0.15, -0.15, 0]) * (1 if (t * 9) % 2 < 1 else -1))
    sc.chain(cord, [0.1] * len(cord), G, k=0.05)
    mast = f.t(-1.4, 3.1, 23.6)  # second, taller whip with a blinking tip, bent back by the wind
    sc.cylinder(mast, (0, 0, 1), 0.22, 0.25, 0.06, P["GUN_LT"], k=0.04)
    whip = [mast, mast + (-0.2, 0.5, 3.5), mast + (-0.5, 1.4, 7.0), mast + (-0.9, 2.8, 9.6)]
    sc.chain(whip, [0.11, 0.09, 0.08, 0.07], G, k=0.03)
    sc.sphere(whip[-1], 0.2, P["LAMP"], k=0.03, mat="glow")
    helmet(sc, f)
    gear(sc, f, "binocs", "grenades", "canteen")
    return f


def sq_cursed_blade(sc):
    """A trooper whose sword has grown into his bloodstream, stepping in with it wound up over his right shoulder
    in both hands for an overhead chop. His right forearm is bare, the vambrace gone and the sleeve torn: black
    veins swell up it and run as blood tendrils into the fleshy hilt. The blade is wavy and blood-red, toothed and
    spined with bone, a glowing vein down the flat and an eye at its root, dripping onto the base."""
    from marines import cursed_blade, on_limb, CURSE, CURSE_DK, FLESH
    seed = 21
    f = soldier(sc, seed, legs=(((-2.2, -4.2, 10.0), (-2.4, -4.8, 4.1), (-0.2, -1, 0)),
                                ((1.9, 2.6, 8.9), (2.2, 6.4, 4.6), (0.1, -1, 0))),
                drop=2.2, lean=0.25, twist=-0.35, head_turn=0.3, head_tilt=0.05, grounded=(True, False))
    toe_foot(sc, f, L)
    sc.material("gloss", CURSE, FLESH)
    h = unit((-0.8, 0.3, 0.65))  # blade up and out over the right shoulder, clear of the helmet
    g = f.J["shoulderR"] + np.array([-0.4, -1.8, 2.2])
    from marines import grip_on
    grip_on(f, R, g, h, (0.3, -1, 0), pole=(-1, 0.2, -0.6))
    grip_on(f, L, g - h * 1.35, h, (-0.3, 1, 0), pole=(1, -0.2, -1))
    kit(sc, f, bare=(R,))
    g = f.J["gripR"]
    el, wr = f.J["elbowR"], f.J["wristR"]
    SKIN = "#c8977a"
    sc.material("skin", SKIN)
    fa = unit(wr - el)
    sc.capsule(el + fa * 0.35, wr - fa * 0.05, 0.8, 0.56, SKIN, k=0.15, sharp=0.9)  # bared forearm
    sc.torus(el + fa * 0.2, fa, 0.8, 0.2, colour=P["UNDER"], k=0.05, noise=(0.05, 8, 0))  # torn sleeve cuff
    sc.capsule(g - h * 2.0, g - h * 0.8, 0.25, 0.25, CURSE_DK, k=0.05, noise=(0.03, 9, 2))  # long two-hand hilt
    sc.sphere(g - h * 2.2, 0.4, FLESH, k=0.08, noise=(0.04, 7, 0))
    gc, s_ = cursed_blade(sc, g, h, (-0.7, -0.6, -0.2), L=6.4)
    ends = []
    for k_, a0 in enumerate((-0.8, 0.0, 0.8, 2.2)):
        path = [(t, a0 + 0.3 * np.sin(t * 9 + k_)) for t in np.linspace(0.05, 0.95, 7)]
        q = on_limb(sc, el, wr, path, CURSE_DK, [0.15, 0.15, 0.14, 0.14, 0.14, 0.13, 0.13], sink=0.05)
        if q:
            ends.append(q[-1])
    top = unit(np.array([0, 0, 1.0]) - h * h[2])
    for i, q in enumerate(ends):  # tendrils from the veins into the hilt and the guard
        tgt = (g - h * 0.6, gc + s_ * 0.2, g - h * 0.3 + top * 0.2, gc - s_ * 0.2)[i % 4]
        mid = (q + tgt) / 2 + top * 0.6 + s_ * (i - 1.5) * 0.25
        sc.chain([q, mid, tgt], [0.16, 0.15, 0.14], CURSE, k=0.05, mat="gloss")
    helmet(sc, f)
    gear(sc, f, "grenades", "knife", "holster")
    low = np.array([0, 0, -1.0])
    for t in (1.6, 3.2):  # drips running off the lower edge of the blade
        p = g + h * t + s_ * 0.05 - top * 0.6
        sc.chain([p, p + low * 0.4, p + low * 0.8], [0.14, 0.11, 0.14], CURSE, k=0.05, mat="gloss")
    with sc.part("base"):  # blood spattered on the ground
        rng = np.random.default_rng(seed)
        for i in range(8):
            x, y = rng.uniform(-6.5, -2.5), rng.uniform(-1.0, 4.5)
            r = rng.uniform(0.3, 0.7)
            sc.ellipsoid((x, y, 3.15), (r, r * rng.uniform(0.5, 1.0), 0.1), CURSE, k=0.05, mat="gloss")
    return f


def sq_shotgunner(sc):
    """Breacher kicking a door in: right boot driven forward at waist height, sole first, leaning back over the
    planted leg with the pump gun held ready at the hip to go through straight after."""
    f = soldier(sc, 22, legs=(((-1.7, -5.4, 13.8), (-1.9, -8.0, 9.2), (0, -1, 0)),
                              ((1.6, 0.6, 9.9), (1.8, 1.0, 4.1), (0.3, -1, 0))),
                drop=0.8, lean=-0.18, twist=0.2, head_turn=-0.15, head_tilt=0.1, grounded=(False, True))

    def kick(colour, scale):  # sole to the front, toes up
        s = scale * 1.12
        an = f.J["ankleR"]
        fd = unit((0, -0.35, 1))
        ns = np.cross((1, 0, 0), fd)  # sole normal: forward
        c = an + fd * 0.75 * s + ns * 0.25
        sc.ellipsoid(c, (0.62 * s, 1.35 * s, 0.52 * s), colour, axes=((1, 0, 0), fd), k=0.3, sharp=0.85)
        sc.sphere(an + ns * 0.2 - fd * 0.25, 0.55 * s, colour, k=0.3, sharp=0.85)
        sc.box(c + ns * 0.5, (0.6 * s, 1.35 * s, 0.12), 0.08, P["GUN"], axes=((1, 0, 0), fd), k=0.05)  # tread
        for t in (-0.8, -0.3, 0.2, 0.7):
            sc.box(c + ns * 0.64 + fd * t * s, (0.55 * s, 0.07, 0.06), 0.02, P["GUN"], axes=((1, 0, 0), fd),
                   k=0.02)
    own_foot(f, R, kick)
    d, u = unit((0.12, -1, 0.04)), np.array([0, 0, 1.0])
    P0 = anchor(f, 1.6, -2.9, -3.1)  # at the hip, muzzle forward over the kicking leg
    hold(f, P0, d, u, fore=2.3, poleR=(-1, 0.4, -0.5), poleL=(1, 0.1, -1), scale=GUN_SCALE["shotgun"])
    kit(sc, f)
    gun(sc, P0, d, u, "shotgun")
    for i in range(6):  # shell loops on a bandolier across the chest
        q = sc.surface(f.t(-1.8 + 0.7 * i, -5, 19.0 + 0.5 * i), (0, 1, 0))
        if q is not None:
            sc.capsule(q + (0, -0.15, -0.35), q + (0, -0.15, 0.35), 0.17, None, "#7a2a20", k=0.03)
            sc.cylinder(q + (0, -0.15, 0.42), (0, 0, 1), 0.18, 0.1, 0.04, "#c49a3a", k=0.02, mat="metal")
    helmet(sc, f)
    gear(sc, f, "lamp", "knife")
    return f


def sq_sword_pistol(sc):
    """Duellist braced wide and low, parrying an overhead blow: power sabre held flat above the helmet, edge up, the
    left palm pressed under the back of the blade near the tip; the pistol stays holstered on the belt."""
    BLADE = "#9aa3ad"
    f = soldier(sc, 23, legs=(((-3.4, -1.6, 9.0), (-4.6, -1.6, 4.1), (-0.6, -1, 0)),
                              ((3.2, 0.4, 9.2), (4.4, 1.2, 4.1), (0.5, -1, 0.1))),
                drop=2.0, lean=0.05, twist=0.2, head_turn=-0.2, head_tilt=-0.3)
    sc.material("metal", BLADE)
    h = unit((1, -0.18, 0.1))  # blade across, above the head
    up = np.array([0, 0, 1.0])
    g = f.J["shoulderR"] + np.array([-0.3, -1.3, 6.2])  # sabre held flat above the helmet crest
    shaft_hand(f, R, g, h, (0, -0.3, 1), pole=(-1, 0.2, -0.6))
    g = f.J["gripR"]
    s = unit(np.cross(h, up))  # flat normal, toward the camera
    if s[1] > 0:
        s = -s
    e = unit(np.cross(s, h))  # edge direction: up
    if e[2] < 0:
        e = -e
    W = 0.62  # a broad, long power sabre
    tip_t = 9.0
    pL = g + h * 4.3 - e * (W + 0.02)  # under the back of the blade, near enough for a bent, braced arm
    place_hand(f, L, pL - e * 0.12, unit(h * 0.3 - s), e, "open", pole=(1, 0.2, -0.8))
    kit(sc, f)
    G, GL = P["GUN"], P["GUN_LT"]
    sc.capsule(g - h * 0.75, g + h * 0.55, 0.22, 0.24, P["ARMOR_DK"], k=0.04)  # grip
    sc.sphere(g - h * 0.9, 0.3, GL, k=0.04, mat="metal")
    sc.box(g + h * 0.75, (0.12, 0.9, 0.3), 0.08, G, axes=(h, e), k=0.04, mat="metal")  # guard
    sc.box(g + h * 0.9 + e * 0.2, (0.3, 0.35, 0.36), 0.1, GL, axes=(h, e), k=0.04, mat="metal")  # power cell
    sc.point(g + h * 0.9 + e * 0.2 - s * 0.36, P["LAMP"])
    bc = g + h * (1.0 + (tip_t - 1.0) / 2)
    sc.box(bc, ((tip_t - 1.0) / 2, W, 0.07), 0.04, BLADE, axes=(h, e), k=0.03, sharp=1.0)  # blade
    sc.box(bc + e * (W - 0.02), ((tip_t - 1.0) / 2 - 0.1, 0.09, 0.11), 0.03, P["LAMP"], axes=(h, e), k=0.02,
           mat="glow")  # charged edge
    sc.capsule(g + h * (tip_t - 0.1) - e * 0.3, g + h * (tip_t + 1.1) + e * 0.45, 0.42, 0.04, BLADE, k=0.04)  # tip
    sc.box(bc - e * 0.15, ((tip_t - 1.0) / 2 - 0.3, 0.05, 0.09), 0.02, G, axes=(h, e), k=0.02)  # fuller
    # pistol buttoned into a belt holster on the left hip, butt forward for a cross draw
    hc_ = f.t(2.35 * f.w, -0.9, 16.2)
    ax_ = (unit(f.t(0, -1, 16.2) - f.t(0, 0, 16.2)), np.array([0, 0, 1.0]))
    sc.box(hc_, (0.6, 0.95, 0.3), 0.15, P["ARMOR_DK"], axes=ax_, k=0.08)
    sc.capsule(hc_ + (0, 0, 0.85), hc_ + ax_[0] * 0.45 + (0, 0, 1.5), 0.24, 0.22, G, k=0.04)
    sc.box(hc_ + (0, 0, 0.6), (0.65, 0.25, 0.32), 0.08, P["ARMOR_DK"], axes=ax_, k=0.05)  # retaining flap
    sc.capsule(hc_ + (0, 0, -0.9), f.J["hipL"] + (f.J["kneeL"] - f.J["hipL"]) * 0.35 + (0.9, -0.6, 0), 0.1, None,
               P["ARMOR_DK"], k=0.05)  # leg tie
    helmet(sc, f)
    gear(sc, f, "grenades", "canteen", "lamp")
    return f


SQUAD = {"sq_rifleman": sq_rifleman, "sq_aiming": sq_aiming, "sq_kneeling": sq_kneeling, "sq_marksman": sq_marksman,
         "sq_gunner": sq_gunner, "sq_grenadier": sq_grenadier, "sq_officer": sq_officer, "sq_medic": sq_medic,
         "sq_comms": sq_comms, "sq_breacher": sq_breacher, "sq_sentry": sq_sentry, "sq_scout": sq_scout,
         "sq_psycho": sq_psycho, "sq_axe": sq_axe, "sq_sniper": sq_sniper, "sq_ghillie": sq_ghillie,
         "sq_radio": sq_radio, "sq_cursed_blade": sq_cursed_blade, "sq_shotgunner": sq_shotgunner,
         "sq_sword_pistol": sq_sword_pistol}
