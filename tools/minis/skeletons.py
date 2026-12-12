"""SKELETONS: a rowdy undead warband. Bone bodies from characters2.skeleton_body, a skull with dark empty
sockets, rotted rags and rusty kit, each on its own patch of grave dirt.

skel_axe, skel_longbow, skel_crossbow, skel_chainsaw, skel_kicker, skel_grenadier, skel_rocket, skel_shotgun,
skel_pistol. Helpers: Head (head frame with a roll, for a quizzically cocked skull), skull, grave (bone
fragments, a broken headstone), rag_belt, cloak, kettle (rusty helmet), wraps."""
import numpy as np

from body import Figure, base, sgn, R, L
from monsters import Frame
from scene import unit, perp_frame
from characters2 import skeleton_body, std_material, BONE, IRON, STEEL, BRASS, WOOD, WOOD_DK, LEATHER, LEATHER_DK
from squad import place_hand, hold, WIDE as SQ_WIDE, KNEEL, KNEEL_DROP
from marines import aim_dir, rot, shouldered, BRACED, LUNGE, THROW
from raiders import crossbow, hold_shaft
from legion import trench_axe, trench_shotgun, muzzle_flash, revolver, C as LG, SHOTGUN_S, REVOLVER_S
from fae import longbow
from specialists import chainsaw, rocket_tube, TUBE_S, frame

GHOST = "#ffa63a"  # an old name: warm candle-flame (nothing in the host glows cold)
EYE = "#17130f"    # the default eye: a dark, empty socket (a small sphere tagged "eyes", so a scheme can light it)
OLD_BONE = "#c8bc9a"
RUST, RUST_DK, RUST_LT = "#7a4a2a", "#4e3020", "#9a5e34"
STONE, STONE_DK, MOSS = "#7a7670", "#55524d", "#4e5a30"
# rotted rag colours: oxblood, field-grey, grave-mud and the rest
RAGS = dict(red="#5c2b26", grey="#4b5247", brown="#4b3f30", green="#353a33", purple="#4a3a4e", ochre="#57513f",
            black="#262224", blue="#3f4a4a")
HEROIC = 1.5


# ---------------------------------------------------------------- an old revolver, in detail
GUN_BL, GUN_BL_DK, GUN_STEEL = "#3e3c3a", "#272524", "#6e6a64"  # blued steel gone dull, and worn bright edges
REV_MUZZLE = (0.80, 2.3)  # the muzzle from the grip point, along (g, d), before scaling


def fine_revolver(sc, grip, g, d, s=1.0, wood=WOOD, brass=BRASS):
    """An old frontier revolver in a hand, in the gnome gunslinger's detail (frame, fluted cylinder on its pin, a
    ribbed barrel with an ejector-rod housing, front sight and an open bore, a cocked hammer, a backstrap, trigger
    and guard, a wooden grip with a brass butt cap), on the legion revolver's interface: grip along g (the hand's
    grip axis, butt to top), barrel along d, drawn s times bigger about the grip. Returns the muzzle."""
    d = unit(d)
    u = unit(np.asarray(g, float) - d * np.dot(g, d))
    sx = np.cross(d, u)
    k = 0.45
    sc.material("metal", GUN_BL, GUN_BL_DK, GUN_STEEL)
    with sc.scaled(s, pivot=grip):
        gtop = grip + u * 0.5
        F = gtop + d * 0.35 * k + u * 0.35 * k
        sc.box(F, (0.34 * k, 0.6 * k, 0.95 * k), 0.12 * k, GUN_BL, axes=(sx, u), k=0.05 * k)  # frame
        cyl = F + d * 0.6 * k + u * 0.12 * k
        sc.cylinder(cyl, d, 0.66 * k, 0.58 * k, 0.12 * k, GUN_STEEL, k=0.05 * k)  # the cylinder
        for i in range(6):  # flutes
            a = i * np.pi / 3 + np.pi / 6
            o = (sx * np.cos(a) + u * np.sin(a)) * 0.68 * k
            sc.capsule(cyl + o - d * 0.42 * k, cyl + o + d * 0.42 * k, 0.11 * k, None, None, op="s", k=0.02 * k)
        sc.capsule(cyl - d * 0.7 * k, cyl + d * 0.7 * k, 0.12 * k, None, GUN_BL_DK, k=0.02 * k)  # pin
        b0 = F + d * 1.1 * k + u * 0.32 * k
        muzzle = grip + u * REV_MUZZLE[0] + d * REV_MUZZLE[1]
        sc.capsule(b0, muzzle, 0.3 * k, 0.28 * k, GUN_BL, k=0.05 * k)  # barrel
        ln = float(np.dot(muzzle - b0, d))
        sc.box(b0 + d * ln / 2 + u * 0.24 * k, (0.13 * k, 0.1 * k, ln / 2), 0.04 * k, GUN_BL, axes=(sx, u),
               k=0.03 * k)  # top rib
        sc.capsule(b0 + d * 0.2 * k - u * 0.28 * k, b0 + d * ln * 0.45 - u * 0.28 * k, 0.16 * k, 0.12 * k, GUN_BL_DK,
                   k=0.04 * k)  # ejector rod housing
        sc.capsule(muzzle - d * 0.3 * k + u * 0.3 * k, muzzle - d * 0.12 * k + u * 0.46 * k, 0.07 * k, None, GUN_BL,
                   k=0.02 * k)  # front sight
        sc.sphere(muzzle + d * 0.08 * k, 0.17 * k, None, op="s", k=0.02 * k)  # bore
        sc.capsule(F - d * 0.55 * k + u * 0.5 * k, F - d * 0.95 * k + u * 0.95 * k, 0.14 * k, 0.09 * k, GUN_BL_DK,
                   k=0.03 * k)  # hammer, cocked
        butt = gtop - u * 1.15 - d * 0.18
        sc.chain([gtop + u * 0.1, gtop - u * 0.55 - d * 0.04, butt], [0.21, 0.22, 0.24], wood, k=0.06,
                 noise=(0.02, 6, 1))  # grip, raked a little
        sc.box(gtop - u * 0.45 - d * 0.2, (0.12, 0.08, 0.55), 0.04, GUN_BL, axes=(sx, unit(-d * 0.95 + u * 0.1)),
               k=0.03)  # backstrap
        sc.cylinder(butt - u * 0.12, u, 0.23, 0.05, 0.03, brass, k=0.03)  # brass butt cap, a flat plate
        for sg in (-1, 1):  # chequered grip panels: a raised oval each side with a screw
            pc = gtop - u * 0.55 - d * 0.06 + sx * sg * 0.17
            sc.ellipsoid(pc, (0.06, 0.15, 0.4), wood, axes=(sx, d), k=0.03, noise=(0.03, 14, 1))
            sc.sphere(pc + sx * sg * 0.05, 0.045, GUN_STEEL, k=0.01)
        sc.torus(F + d * 0.2 * k - u * 0.9 * k, sx, 0.42 * k, 0.08 * k, colour=GUN_BL, k=0.02 * k)  # trigger guard
        sc.capsule(F + d * 0.1 * k - u * 0.6 * k, F + d * 0.22 * k - u * 0.92 * k, 0.07 * k, None, GUN_BL,
                   k=0.02 * k)  # trigger
    return grip + (muzzle - grip) * s


# ---------------------------------------------------------------- frames, skull and base
def _rod(v, k, a):
    """Rodrigues: rotate v about unit axis k by a."""
    v = np.asarray(v, float)
    return v * np.cos(a) + np.cross(k, v) * np.sin(a) + k * np.dot(k, v) * (1 - np.cos(a))


class Head:
    """Head space like Figure.hp (x = figure's left, y = back, z = up) with an extra roll about the facing,
    pivoting on the top of the neck so the skull stays on its vertebrae."""

    def __init__(self, f, roll=0.0):
        c = f.J["head"]
        fw = unit(f.hp(0, -1, 0) - c)
        piv = f.hp(0, 0.4, -1.3)
        self.fw = fw
        self.up = unit(_rod(f.hp(0, 0, 1) - c, fw, roll))
        self.x = unit(_rod(f.hp(1, 0, 0) - c, fw, roll))
        self.c = piv + _rod(c - piv, fw, roll)
        self.F = Frame(self.p(0, 0.2, 0), fw, self.up, 1.55)

    def p(self, x, y, z):
        return self.c + self.x * x - self.fw * y + self.up * z

    def d(self, x, y, z):
        return unit(self.x * x - self.fw * y + self.up * z)


def bone_skull(sc, F, bone=BONE, dark="#0d0d0d", teeth=OLD_BONE, gape=0.08):
    """A human skull in frame F (x right, y forward, z up, F.s units): domed cranium, brow ridge over deep round
    sockets, cheekbone arches, a pear-shaped nasal cavity, a row of upper teeth and a separate mandible hanging a
    little open with its own teeth."""
    s = F.s
    ax = (F.r, F.f)
    sc.ellipsoid(F(0, -0.12, 0.16), (0.8 * s, 0.96 * s, 0.8 * s), bone, axes=ax, k=0.2 * s)            # cranium
    sc.ellipsoid(F(0, 0.5, -0.28), (0.5 * s, 0.42 * s, 0.36 * s), bone, axes=ax, k=0.2 * s)            # maxilla
    sc.capsule(F(0, -0.25, -0.3), F(0, -0.13, -0.92), 0.2 * s, 0.17 * s, bone, k=0.1 * s)  # skull base onto the neck
    sc.capsule(F(-0.52, 0.74, 0.27), F(0.52, 0.74, 0.27), 0.15 * s, None, bone, k=0.1 * s)             # brow ridge
    for x in (-1, 1):
        sc.capsule(F(x * 0.48, 0.6, -0.14), F(x * 0.8, 0.02, -0.12), 0.13 * s, 0.1 * s, bone, k=0.08 * s)  # cheek arch
        sc.sphere(F(x * 0.36, 0.84, 0.04), 0.29 * s, None, op="s", k=0.05 * s)                          # socket
        sc.sphere(F(x * 0.86, 0.22, 0.05), 0.2 * s, None, op="s", k=0.1 * s)                            # temple
    sc.ellipsoid(F(0, 0.93, -0.3), (0.11 * s, 0.2 * s, 0.17 * s), None, axes=ax, op="s", k=0.03 * s)  # nasal
    for x in np.linspace(-0.3, 0.3, 7):  # upper teeth along the arc
        sc.sphere(F(x, 0.8 - 0.9 * x * x, -0.6), 0.075 * s, teeth, k=0.03 * s, sharp=1.0)
    g = gape
    jaw = [F(-0.6, 0.0, -0.18), F(-0.56, 0.12, -0.78 - g), F(-0.33, 0.55, -0.88 - g), F(0, 0.74, -0.9 - g),
           F(0.33, 0.55, -0.88 - g), F(0.56, 0.12, -0.78 - g), F(0.6, 0.0, -0.18)]
    sc.chain(jaw, [0.14 * s, 0.16 * s, 0.15 * s, 0.17 * s, 0.15 * s, 0.16 * s, 0.14 * s], bone, k=0.06 * s)
    sc.ellipsoid(F(0, 0.72, -0.95 - g), (0.2 * s, 0.12 * s, 0.14 * s), bone, axes=ax, k=0.05 * s)       # chin
    for x in np.linspace(-0.27, 0.27, 6):  # lower teeth
        sc.sphere(F(x, 0.7 - 0.9 * x * x, -0.74 - g), 0.07 * s, teeth, k=0.03 * s, sharp=1.0)
    with sc.detail(0.06):
        for x in (-1, 1):
            q = sc.surface(F(x * 0.36, 3.0, 0.04), -F.f, reach=3.5)
            if q is not None:
                sc.point(q, dark, 1.0)
        q = sc.surface(F(0, 3.0, -0.32), -F.f, reach=3.5)
        if q is not None:
            sc.point(q, dark, 1.0)


def skull(sc, f, roll=0.0, eye_r=0.2, eye=None):
    """Skull and two dark socket-fillers deep in the sockets (eye: a glow colour instead, for the few that burn).
    Call before arms and props so nothing blocks the probes."""
    H = Head(f, roll)
    with sc.dense(2.0):
        bone_skull(sc, H.F, BONE)
    with sc.tag("eyes"):
        for s_ in (-1, 1):
            p_ = H.p(s_ * 0.56, -1.0, 0.06)
            q = sc.surface(p_ + H.fw * 3, -H.fw)
            if eye:
                sc.sphere((q if q is not None else p_) - H.fw * 0.12, eye_r, eye, k=0.02, sharp=1.0, mat="glow")
            else:
                sc.sphere((q if q is not None else p_) - H.fw * 0.22, eye_r, EYE, k=0.02, sharp=1.0, mat="matte")
    return H


def bones(sc, f, pose, kit=False, puttee=True):
    """skeleton_body, plus a manubrium tying the sternum to the collarbones and costal cartilage to the ribs
    (on twisted torsos the sternum otherwise floats free and is dropped). kit: the Hollow Regiment's verdigris
    gorget and wound puttees (skelarmy); only that dead-soldier band wears them, so it is off by default."""
    skeleton_body(sc, f, pose)
    sc.capsule(f.t(0, -0.95, 23.1), f.t(0, -0.85, 23.75), 0.22, 0.2, BONE, k=0.1)
    for z in np.linspace(19.6, 23.6, 6)[1:-1]:
        a = f.t(0, -0.95, z - 0.1)
        for s_ in (-1, 1):
            w = unit(f.t(s_ * 1.5, -0.45, z - 0.3) - a)
            q = sc.surface(a + w * 3.0, -w, reach=3.0)
            if q is not None and np.linalg.norm(q - a) < 2.2:
                sc.capsule(a, q - w * 0.1, 0.11, 0.1, BONE, k=0.05)
    if kit:
        import skelarmy as sa
        sa.materials(sc)
        sa.gorget(sc, f)
        if puttee:
            sa.puttees(sc, f)



def _gz(x, y):
    r = np.hypot(x, y)
    return max(3.0, 2.6 + 0.62 * np.sqrt(max(0.0, 1 - (r / 10.2) ** 2)))


def grave(sc, seed, stone=None, bones=3, skull_frag=False):
    """Grave dirt: scattered bone fragments, an optional broken headstone (x, y, yaw, height) and a half-buried
    skull. Everything sits a little into the ground so nothing floats."""
    rng = np.random.default_rng(seed)
    with sc.part("base"):
        for i in range(bones):
            a, r = rng.uniform(0, 2 * np.pi), rng.uniform(6.6, 8.8)
            x, y = r * np.cos(a), r * np.sin(a)
            b = rng.uniform(0, np.pi)
            d = np.array([np.cos(b), np.sin(b), 0.0])
            ln = rng.uniform(0.7, 1.3)
            c = np.array([x, y, _gz(x, y) + 0.06])
            sc.capsule(c - d * ln, c + d * ln, 0.2, 0.17, OLD_BONE, k=0.05)
            for e in (-1, 1):
                sc.sphere(c + d * ln * e + np.cross(d, (0, 0, 1)) * 0.12 * e, 0.3, OLD_BONE, k=0.06)
        if skull_frag:
            a = rng.uniform(0, 2 * np.pi)
            x, y = 7.6 * np.cos(a), 7.6 * np.sin(a)
            c = np.array([x, y, _gz(x, y) + 0.2])
            sc.ellipsoid(c, (0.75, 0.9, 0.7), OLD_BONE, k=0.1)
            o = unit((-x, -y, 0))
            for s_ in (-1, 1):
                sc.sphere(c + o * 0.75 + np.cross(o, (0, 0, 1)) * 0.3 * s_ + (0, 0, 0.12), 0.2, None, op="s", k=0.03)
        if stone is not None:
            x, y, yaw, h = stone
            ax = np.array([np.cos(yaw), np.sin(yaw), 0.0])
            th = np.array([-np.sin(yaw), np.cos(yaw), 0.0])
            up = unit(np.array([0, 0, 1.0]) + th * 0.18)  # leaning back a little
            c = np.array([x, y, 3.0]) + up * (h / 2 - 0.6)
            cut = (unit(up + ax * 0.9), c + up * (h * 0.15))  # broken off at a slant
            front = np.cross(ax, up)
            with sc.part("figure"):  # the standing headstone shapes the profile: figure part (impostor)
                sc.box(c, (1.5, h / 2, 0.38), 0.18, STONE, axes=(ax, up), k=0.08, clip=cut, noise=(0.05, 4, 0))
                sc.cylinder(c + up * (h / 2), np.cross(ax, up), 1.5, 0.38, 0.15, STONE, k=0.08, clip=cut)
                sc.box(c + up * (h * -0.05) + front * 0.36, (0.12, 0.6, 0.06), 0.03, STONE_DK, axes=(ax, up),
                       k=0.02, op="s")
                sc.box(c + up * (h * 0.02) + front * 0.36, (0.45, 0.1, 0.06), 0.03, STONE_DK, axes=(ax, up),
                       k=0.02, op="s")
                for _ in range(5):  # moss
                    q = c + ax * rng.uniform(-1.3, 1.3) + up * rng.uniform(-h / 2 + 0.6, -h / 2 + 1.4)
                    sc.sphere(q - front * 0.3, rng.uniform(0.25, 0.4), MOSS, k=0.1)
            top = c + up * (h * 0.15) + ax * 2.4  # the broken-off top lying beside it
            tp = np.array([top[0], top[1], 0.0])
            tp[2] = _gz(tp[0], tp[1]) + 0.15
            sc.box(tp, (0.9, 0.7, 0.3), 0.15, STONE, axes=(unit(ax + th * 0.5), unit(th - ax * 0.5)), k=0.05,
                   noise=(0.05, 4, 0))


def start(sc, seed, pose, ground="#4a4038", rocks=(), stone=None, bones=3, skull_frag=False, **fk):
    std_material(sc)
    sc.material("satin", BONE, OLD_BONE, STONE)
    sc.material("matte", EYE)
    sc.material("metal", RUST, RUST_DK, RUST_LT, STEEL, IRON)
    base(sc, ground=ground, rim="#201d1a", rocks=rocks, rock="#5f5a52")
    grave(sc, seed, stone, bones, skull_frag)
    f = Figure(sc, BONE, build="slim", **fk)
    return f


# ---------------------------------------------------------------- rags and kit
def rag_belt(sc, f, colour, front=(0.3,), back=(-0.4, 0.5), seed=0, length=3.4, knot=True):
    """Rotted cloth wound round the hip bones, ragged strips hanging front and back (x offsets)."""
    rng = np.random.default_rng(seed)
    pv = f.J["pelvis"]
    c = pv + np.array([0, 0.3, 1.2])
    sc.torus(c, (0.0, 0.08, 1), 1.6, 0.32, Rv=1.2, u=(1, 0, 0), colour=colour, k=0.15, noise=(0.05, 5, 0))
    for side, xs in ((-1, front), (1, back)):
        for x in xs:
            a = c + np.array([x, side * 1.15 * np.sqrt(max(0.0, 1 - (x / 1.6) ** 2)), -0.15])
            ln = length * rng.uniform(0.75, 1.1)
            b = a + np.array([x * 0.15 + rng.uniform(-0.3, 0.3), side * 0.45, -ln])
            sc.box((a + b) / 2, (0.45, ln / 2, 0.07), 0.04, colour, axes=(np.array([1.0, 0, 0]), unit(b - a)),
                   k=0.12, noise=(0.05, 5, 1))
    if knot:
        kn = c + np.array([1.5, -0.45, -0.1])
        sc.ellipsoid(kn, (0.4, 0.34, 0.4), colour, k=0.1, noise=(0.04, 6, 0))
    return c


def cloak(sc, f, colour, z0=11.0, r0=3.8, seed=0, tatters=6, sweep=0.0):
    """Ragged cloak hung from both shoulders (its top circle runs through the shoulder joints), back half only.
    sweep: how far the hem streams out behind (mm)."""
    rng = np.random.default_rng(seed)
    sR, sL = f.J["shoulderR"], f.J["shoulderL"]
    top = (sR + sL) / 2
    r1 = np.linalg.norm((sR - top)[:2])
    back = rot(f, (0, 1, 0))
    bot = f.t(0, 0.25, z0 + f.drop) * np.array([1, 1, 0]) + np.array([0, 0, z0]) + back * sweep
    tilt = sweep / max(top[2] - z0, 1.0)
    sc.cone(bot[0], bot[1], z0, top[2] + 0.1, r0, r1 - 0.05, colour, expo=1.3, squash=1.0, folds=9, famp=0.5,
            lean=(top[0] - bot[0], top[1] - bot[1]), shell=0.15, k=0.2, noise=(0.06, 3, 0),
            clip=(unit(-back - np.array([0, 0, tilt])), top - back * 0.15), clipk=0.1)
    for i in range(tatters):  # torn strips hanging off the hem, probed onto the cloth so they stay attached
        a = np.radians(rng.uniform(30, 150))
        o = unit(rot(f, (np.cos(a), np.sin(a), 0)))
        p = sc.surface(bot + o * (r0 + 2.0) + np.array([0, 0, 0.5]), -o, reach=3.0)
        if p is None:
            continue
        p = p - o * 0.1
        ln = rng.uniform(1.0, 2.2)
        q = p + np.array([0, 0, -ln]) + o * 0.25
        q[2] = max(q[2], 3.4)
        sc.chain([p + (0, 0, 0.4), (p + q) / 2 + o * 0.05, q], [0.2, 0.17, 0.1], colour, k=0.08,
                 noise=(0.04, 5, 1))


def kettle(sc, H, colour="#585a52", brim=0.7, dent=True, rim="#3b3c36", spike=False):
    """Rusty helmet: a solid dome cupping the skull, a flat brim, a dent and rust blooms."""
    sc.ellipsoid(H.p(0, 0.1, 0.8), (1.5, 1.68, 1.15), colour, k=0.1, sharp=0.95, clip=(-H.up, H.p(0, 0, 0.5)),
                 noise=(0.03, 6, 0))
    if brim:
        sc.ellipsoid(H.p(0, 0.1, 0.55), (1.45 + brim, 1.65 + brim, 0.1), colour, axes=(H.x, H.fw), k=0.08,
                     sharp=0.95)
        sc.torus(H.p(0, 0.1, 0.55), H.up, 1.45 + brim, 0.1, Rv=1.65 + brim, u=H.x, colour=rim, k=0.04)
    if dent:
        sc.sphere(H.p(0.95, -0.4, 1.85), 0.5, None, op="s", k=0.1)
    if spike:
        sc.capsule(H.p(0, 0.1, 1.8), H.p(0, 0.2, 2.9), 0.28, 0.05, colour, k=0.1)
    with sc.detail(0.12):
        for (x, y, z) in ((-0.9, -0.6, 1.3), (0.4, 0.9, 1.6), (-0.3, 0.2, 1.95), (1.1, 0.5, 1.1)):
            q = H.p(x, y, z)
            for o in perp_frame(unit(q - H.p(0, 0.1, 0.8))):
                sc.point(q + o * 0.12, RUST_LT)
            sc.point(q, RUST_LT)


def wraps(sc, f, side, colour, t=(0.62, 0.78, 0.92), r=0.36):
    el, wr = f.J["elbow" + side], f.J["wrist" + side]
    for t_ in t:
        sc.torus(el + (wr - el) * t_, wr - el, r, 0.1, colour=colour, k=0.05, noise=(0.02, 9, 2))


def shin_wraps(sc, f, side, colour):
    kn, an = f.J["knee" + side], f.J["ankle" + side]
    for t_ in (0.55, 0.7, 0.85):
        sc.torus(kn + (an - kn) * t_, an - kn, 0.38, 0.1, colour=colour, k=0.05, noise=(0.02, 9, 2))


def bandolier(sc, f, colour, loops=None, z=21.0, flip=False):
    """Strap across the ribs from one shoulder to the opposite hip; `loops` colour adds a row of pouches/shells."""
    s_ = -1 if flip else 1
    n = unit(rot(f, (s_ * 0.6, 0.02, 0.8)))
    c = f.t(0, 0.2, z)
    sc.torus(c, n, 2.35, 0.15, Rv=1.45, u=rot(f, (1, 0, -s_ * 0.75)), colour=colour, k=0.06)
    if loops:
        for i in range(6):
            p = f.t(s_ * (-1.5 + 0.6 * i), -5, z - 1.3 * s_ + s_ * 0.52 * i)
            q = sc.surface(p, rot(f, (0, 1, 0)))
            if q is not None:
                sc.capsule(q + (0, 0, -0.25), q + (0, 0, 0.3), 0.17, None, loops, k=0.04)


# ---------------------------------------------------------------- 1. axe
def skel_axe(sc):
    """Charging with a great axe wound back over the head for the chop, free claw thrown forward; rusty dented
    kettle helmet, ragged red cloak, loincloth."""
    LUNGE_ = (((-2.3, 3.2, 8.8), (-2.6, 6.0, 4.3), (-0.3, -1, 0.3)), ((2.2, -4.0, 9.2), (2.4, -4.6, 4.1), (0.2, -1, 0)))
    f = start(sc, 1, LUNGE_, ground="#4a4038", stone=(-5.2, 5.6, 0.5, 4.6), bones=3,
              lean=0.22, drop=1.2, twist=-0.5, head_turn=0.3, head_tilt=-0.05)
    bones(sc, f, LUNGE_)
    H = skull(sc, f)
    kettle(sc, H, dent=True)
    # two-handed great axe hauled back over the right shoulder, head hanging behind, about to come over
    g = f.J["shoulderR"] + rot(f, (-0.7, -0.4, 2.8))
    d = unit(rot(f, (-0.35, 0.8, 0.45)))
    hold_shaft(f, R, g, d, rot(f, (0.6, 0.2, -1)), pole=(-1, 0.2, -0.6))
    hold_shaft(f, L, g - d * 1.25, d, rot(f, (-0.6, 0.2, -1)), pole=(1, -0.6, -0.8))
    gR = f.J["gripR"]
    w = unit(np.cross(d, rot(f, (1, 0, 0))))
    with sc.scaled(HEROIC, pivot=gR):
        trench_axe(sc, gR, d, w, length=5.0, head=1.3, rune=False)
    wraps(sc, f, R, RAGS["brown"])
    sL = f.J["shoulderL"]  # a rusty pauldron of two lames strapped over the left shoulder
    out = unit(rot(f, (1, 0, 0)))
    for i, (o, rr, z) in enumerate(((0.15, 1.0, 0.0), (0.5, 0.92, -0.6))):
        c_ = sL + out * o + np.array([0, 0, 0.2 + z])
        sc.ellipsoid(c_, (1.15 * rr, 1.25 * rr, 0.7 * rr), RUST if i == 0 else RUST_LT,
                     axes=(out, rot(f, (0, 1, 0))), k=0.06, sharp=0.97,
                     clip=((0, 0, -1), c_ - np.array([0, 0, 0.15])), noise=(0.02, 7, 0))
        sc.sphere(c_ + out * 0.9 * rr + np.array([0, 0, 0.1]), 0.1, BRASS, k=0.02)  # rivet
    sc.torus(f.t(0, 0.2, 21.4), unit(rot(f, (-0.6, 0.02, 0.8))), 2.35, 0.14, Rv=1.45, u=rot(f, (1, 0, 0.75)),
             colour=LEATHER_DK, k=0.06)  # its strap round the ribs
    for z in (13.5, 11.8):  # shredded red rag tied round the right thigh
        kn, hp_ = f.J["kneeR"], f.J["hipR"]
        c_ = hp_ + (kn - hp_) * ((16.3 - f.drop - z) / max(hp_[2] - kn[2], 1.0))
        sc.torus(c_, kn - hp_, 0.5, 0.16, colour=RAGS["red"], k=0.06, noise=(0.03, 7, 0))
    sc.chain([c_, c_ + (-0.4, 0.5, -1.0), c_ + (-0.5, 0.9, -2.0)], [0.2, 0.16, 0.1], RAGS["red"], k=0.06)
    rag_belt(sc, f, RAGS["brown"], seed=1)
    return f


# ---------------------------------------------------------------- 2. longbow
def skel_longbow(sc):
    """Drawing a great longbow to the cheekbone in a rotted hood, a quiver of crooked arrows on its back."""
    f = start(sc, 2, BRACED, ground="#3e3a34", rocks=[(6.5, 4.5, 1.3, 1.0, 0.5)], bones=4, skull_frag=True,
              lean=0.05, drop=0.8, twist=-1.1, head_turn=1.0, head_tilt=0.04)
    bones(sc, f, BRACED)
    H = skull(sc, f)
    HOOD = RAGS["green"]
    opening = unit(H.p(0, -1, -0.55) - H.c)
    sc.ellipsoid(H.p(0, 0.25, 0.4), (1.72, 2.05, 1.95), HOOD, shell=0.16, k=0.25, sharp=0.95,
                 clip=(opening, H.p(0, -0.75, 0.35)), clip2=((0, 0, -1), H.p(0, 0, -1.35)), clipk=0.15,
                 noise=(0.05, 4, 0))
    sc.ellipsoid(H.p(0, 0.75, 0.45), (1.55, 1.3, 1.6), HOOD, k=0.2)  # lining: ties the hood to the back of the skull
    sc.capsule(H.p(0, 1.7, 0.6), H.p(0.2, 2.7, -1.6), 0.55, 0.15, HOOD, k=0.4)
    sc.torus(f.J["neck"] + np.array([0, 0.3, -0.5]), (0, 0.3, 1), 1.5, 0.45, Rv=1.3, colour=HOOD, k=0.2,
             noise=(0.05, 5, 0))  # scarf
    aim = aim_dir(f.twist + 1.0, 0.08)
    side = unit(np.cross(aim, (0, 0, 1)))
    grip = f.J["shoulderL"] + aim * 5.6 + np.array([0, 0, -0.1])
    up = unit(np.array([0, 0, 1.0]) + side * 0.15)
    place_hand(f, L, grip, -side, -aim, "grip", pole=(0.4, 1, -1))
    gL = f.J["gripL"]
    with sc.scaled(HEROIC, pivot=gL):  # the fae longbow's shape, but old grave-dark yew and a rotted leather grip
        L_ = 10.5
        bp = [gL + up * (L_ / 2) * t - aim * (1.1 * t * t - 0.15 * t ** 4) for t in np.linspace(-1, 1, 11)]
        sc.chain(bp, [0.12, 0.17, 0.22, 0.26, 0.3, 0.32, 0.3, 0.26, 0.22, 0.17, 0.12], "#4e3e2e", k=0.1,
                 noise=(0.02, 8, 1))
        sc.capsule(gL - up * 0.6, gL + up * 0.6, 0.36, None, LEATHER_DK, k=0.08)
        for e in (-1, 1):  # horn nocks gone grey
            sc.sphere(bp[0 if e < 0 else -1], 0.15, "#6e6658", k=0.03)
        a0, a1 = bp[0], bp[-1]
    a0, a1 = gL + (a0 - gL) * HEROIC, gL + (a1 - gL) * HEROIC
    nock = f.J["shoulderR"] + rot(f, (0.3, -0.6, 0.0)) + aim * 0.6 + np.array([0, 0, 0.2])
    place_hand(f, R, nock, aim, -side, "grip", pole=(-0.4, 1, 0))
    nock = f.J["gripR"]
    for e in (a0, a1):
        sc.capsule(e, nock, 0.11, None, "#c8c0a8", k=0.02)
    tip = nock + aim * 9.4
    sc.capsule(nock, tip, 0.15, None, WOOD, k=0.02)
    sc.octa(tip + aim * 0.4, 0.3, 1.0, RUST, k=0.03)
    for s in (-1, 1):
        sc.ellipsoid(nock + aim * 1.1 + side * s * 0.3, (0.3, 0.9, 0.1), "#2a2a2e", axes=(side, aim), k=0.03)
    el, wr = f.J["elbowL"], f.J["wristL"]  # leather bracer
    sc.capsule(el + (wr - el) * 0.45, el + (wr - el) * 0.92, 0.42, 0.36, LEATHER, k=0.06)
    q = f.t(-1.6, 2.3, 19.5)  # quiver
    qa, qb = q + rot(f, (-0.7, 0.1, -3.0)), q + rot(f, (0.5, 0.1, 2.4))
    sc.capsule(qa, qb, 0.75, 0.9, LEATHER_DK, k=0.2)
    sc.capsule(f.J["shoulderL"] + (0, 0.3, 0), qa + rot(f, (0, -0.5, 0)), 0.13, None, LEATHER, k=0.05)
    sc.capsule(f.t(-2.0, 1.0, 23.0), f.t(-1.0, 1.4, 21.0), 0.13, None, LEATHER, k=0.05)
    for j in range(5):
        a = q + rot(f, (0.5 + 0.25 * (j - 2), 0.1 + 0.15 * (j % 2), 2.4))
        b = a + rot(f, (0.15 * (j - 2) + 0.1 * (j % 3), 0.1, 1.3))
        sc.capsule(a, b, 0.1, None, WOOD, k=0.03)
        sc.ellipsoid(b, (0.2, 0.06, 0.4), "#2a2a2e", k=0.03)
    rag_belt(sc, f, RAGS["brown"], seed=2, front=(-0.2,), back=(0.0,))
    # the hood runs on down his back into what is left of a cloak: a short shredded cape gone to hanging strips
    cloak(sc, f, HOOD, z0=17.6, r0=2.9, seed=2, tatters=0)
    nk = f.J["neck"]
    sc.ellipsoid(nk - np.array([0, 0, 0.5]) + unit(rot(f, (0, 1, 0))) * 0.4, (1.9, 1.7, 0.9), HOOD, k=0.35,
                 noise=(0.05, 4, 0))
    sc.capsule(H.p(0, 1.3, -0.9), f.t(0, 1.5, 22.6), 0.9, 0.75, HOOD, k=0.35, noise=(0.05, 4, 0))
    rng = np.random.default_rng(22)
    bk = rot(f, (0, 1, 0))
    hem = f.t(0, 0.25, 17.6 + f.drop) * np.array([1, 1, 0]) + np.array([0, 0, 17.6])
    for i in range(9):
        a = np.radians(15 + 150 * i / 8 + rng.uniform(-6, 6))
        o = unit(rot(f, (np.cos(a), np.sin(a), 0)))
        p = sc.surface(hem + o * 6.0 + np.array([0, 0, 0.6]), -o, reach=4.0)
        if p is None:
            continue
        ln = rng.uniform(2.5, 6.0) if i % 3 else rng.uniform(0.8, 1.8)
        w = rng.uniform(0.2, 0.4)
        hd = unit(np.array([0, 0, -1.0]) + o * 0.08 + bk * 0.05)
        sd = unit(np.cross(hd, o))
        top = p + np.array([0, 0, 0.5]) - o * 0.05
        sc.box(top + hd * ln / 2, (w, ln / 2 + 0.25, 0.08), 0.06, HOOD, axes=(sd, hd), k=0.08, noise=(0.04, 5, 1))
        sc.capsule(top + hd * ln, top + hd * (ln + 0.6) + sd * 0.15, 0.1, 0.04, HOOD, k=0.08)  # ragged end
    return f


# ---------------------------------------------------------------- 3. crossbow
def skel_crossbow(sc):
    """Down on one knee sighting a heavy crossbow, cheekbone on the stock; spiked helm, tattered tabard, a bolt
    case on the hip."""
    f = start(sc, 3, KNEEL, ground="#514636", rocks=[(-6.8, 4.6, 1.4, 1.1, 0.6)], bones=3,
              drop=KNEEL_DROP, lean=0.1, twist=0.15, head_turn=0.15, head_tilt=0.12)
    bones(sc, f, KNEEL)
    H = skull(sc, f, roll=0.3)  # cheekbone down toward the stock
    kettle(sc, H, colour="#6a5a4a", brim=0.45, dent=False, rim=RUST, spike=True)
    s = 1.7
    P0, d, u = shouldered(f, twist_aim=0.4, pitch=0.03, ws=s)  # aimed across the body: the prod faces the front
    hold(f, P0, d, u, fore=1.8, poleR=(-1, 0.3, -0.7), poleL=(1, 0.2, -1), scale=s)
    G = P0 - unit(u - d * 0.25) * 0.85
    with sc.scaled(s, pivot=G):
        crossbow(sc, P0, d, u)
        dd, uu, vv = frame(d, u)
        tip = P0 + dd * 2.9
        for s_ in (-1, 1):  # a heavier steel prod and a thick cord over the scrap one
            a_, b_ = tip + vv * s_ * 1.6 - dd * 0.2, tip + vv * s_ * 2.6 - dd * 0.9
            sc.chain([tip, a_, b_], [0.2, 0.15, 0.11], RUST, k=0.05)
            sc.sphere(b_, 0.13, IRON, k=0.03)
            sc.capsule(b_, P0 + dd * 0.1 + uu * 0.15, 0.07, None, "#c8c0a8", k=0.01)
        sc.box(tip, (0.3, 0.25, 0.3), 0.08, IRON, axes=(vv, dd), k=0.04)
    TAB = RAGS["blue"]  # tabard: a front panel hanging off a rope collar
    top, bot = f.t(0, -1.22, 23.2), f.t(0, -1.45, 14.2)
    sc.box((top + bot) / 2, (1.35, np.linalg.norm(top - bot) / 2, 0.13), 0.06, TAB,
           axes=(rot(f, (1, 0, 0)), unit(top - bot)), k=0.15, noise=(0.05, 4, 0))
    sc.torus(f.J["neck"] + np.array([0, 0.2, -0.55]), (0, 0.3, 1), 1.35, 0.2, Rv=1.2, colour=LEATHER_DK, k=0.1)
    belt = rag_belt(sc, f, LEATHER_DK, seed=3, front=(), back=(0.2,), knot=False)
    bc = belt + np.array([1.75, 0.3, -1.0])  # bolt case on the left hip
    sc.box(bc, (0.4, 0.55, 1.1), 0.2, LEATHER, k=0.1)
    for j in range(4):
        a = bc + np.array([-0.15 + 0.12 * j, -0.3 + 0.2 * j, 0.9])
        sc.capsule(a, a + np.array([0.05 * j, 0.05, 1.0]), 0.08, None, IRON, k=0.02)
    return f


# ---------------------------------------------------------------- 4. chainsaw
def skel_chainsaw(sc):
    """Revving a chainsaw high beside the skull, head thrown back cackling; a rotted butcher's apron."""
    pose = (((-2.8, 0.6, 9.8), (-3.5, 1.2, 4.1), (-0.5, -1, 0)), ((2.6, -1.6, 9.6), (3.2, -2.2, 4.1), (0.5, -1, 0)))
    f = start(sc, 4, pose, ground="#45403a", stone=(5.4, 5.4, -0.6, 4.0), bones=2,
              lean=-0.12, drop=0.8, twist=0.3, head_turn=-0.35, head_tilt=-0.35)
    bones(sc, f, pose)
    H = skull(sc, f)
    d = unit(rot(f, (-0.4, -0.3, 0.88)))
    u = unit(rot(f, (0.2, 1.0, 0.2)))
    P0 = f.J["shoulderR"] + rot(f, (-0.4, -2.8, 0.2))
    s = 1.25
    hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.8))
    dd, uu, vv = frame(d, u)
    G = P0 - unit(uu - dd * 0.25) * 0.85
    top = G + (P0 + dd * 1.7 + uu * 1.47 - G) * s
    hold_shaft(f, L, top, dd, -uu, pole=(1, -0.2, -0.8))
    with sc.scaled(s, pivot=G):
        chainsaw(sc, P0, d, u, body="#6a7a3a")
    APRON = "#5a3e2a"
    top_, bot_ = f.t(0, -1.45, 22.6), f.t(0, -1.6, 11.5)
    sc.box((top_ + bot_) / 2, (1.8, np.linalg.norm(top_ - bot_) / 2, 0.12), 0.1, APRON,
           axes=(rot(f, (1, 0, 0)), unit(top_ - bot_)), k=0.12, noise=(0.04, 4, 0))
    for s_ in (-1, 1):  # neck strap, holding the apron off the ribs
        sc.capsule(f.t(s_ * 1.3, -1.45, 22.4), f.J["neck"] + rot(f, (s_ * 0.3, 0.1, -0.2)), 0.14, None, LEATHER_DK,
                   k=0.05)
    sc.capsule(f.t(-1.7, -1.5, 17.6), f.t(-1.5, -0.2, 17.9), 0.12, None, LEATHER_DK, k=0.05)  # waist ties
    sc.capsule(f.t(1.7, -1.5, 17.6), f.t(1.5, -0.2, 17.9), 0.12, None, LEATHER_DK, k=0.05)
    from oddities import splat
    with sc.detail(0.08):
        for i, (x, z) in enumerate(((-0.6, 20.5), (0.8, 17.2), (-0.4, 13.6))):
            splat(sc, f.t(x, -6, z), rot(f, (0, -1, 0)), 0.7, "#4a1410", seed=40 + i, density=0.12)
    rag_belt(sc, f, LEATHER_DK, seed=4, front=(), back=(-0.5, 0.3), knot=True)
    wraps(sc, f, L, RAGS["grey"])
    return f


# ---------------------------------------------------------------- 5. kicker
def skel_kicker(sc):
    """Unarmed: a high front kick, fists up in a guard, leaning back from it; a rag headband with trailing tails, a
    knotted sash, wrapped fists and shins."""
    hipR = np.array([-1.06, 0.1 + 0.15 * 0.2, 16.3 - 0.6])
    knee = hipR + 5.9 * unit((-0.05, -0.93, 0.36))
    ankle = knee + 5.9 * unit((-0.02, -0.62, 0.78))
    pose = ((tuple(knee), tuple(ankle), (0, -0.35, 1)), ((1.7, 0.7, 10.0), (2.1, 1.6, 4.1), (0.45, -1, 0)))
    f = start(sc, 5, pose, ground="#4d4433", rocks=[(6.8, 5.0, 1.2, 1.0, 0.5)], bones=3,
              lean=-0.2, drop=0.6, twist=0.25, head_turn=-0.2, head_tilt=0.1)

    def foot(side, colour, scale=1.0):  # the kicking foot is in the air, sole first, toes up
        if side == L:
            return Figure.foot(f, side, colour, scale)
        an, fd = f.J["ankleR"], f.J["footR"]
        s_ = 1.12 * scale
        sx = unit(np.cross(fd, (0, -1, 0)))
        sc.ellipsoid(an + fd * 0.75 * s_ + (0, -0.2, 0), (0.62 * s_, 1.35 * s_, 0.45 * s_), colour, axes=(sx, fd),
                     sharp=0.85, k=0.3)
        sc.sphere(an - fd * 0.1 + (0, 0.2, 0), 0.5 * s_, colour, sharp=0.85, k=0.3)
        for i in range(4):  # toe bones
            b = an + fd * 1.55 * s_ + sx * (i - 1.5) * 0.28 + (0, -0.15, 0)
            sc.capsule(b, b + fd * 0.45 + (0, -0.15, 0), 0.12, 0.1, colour, k=0.05)
    f.foot = foot
    bones(sc, f, pose, puttee=False)
    H = skull(sc, f)
    BAND = RAGS["red"]
    sc.torus(H.p(0, 0.12, 0.8), H.up, 1.24, 0.2, Rv=1.52, u=H.x, colour=BAND, k=0.05, noise=(0.03, 6, 0))
    kn = H.p(0.3, 1.6, 0.8)
    sc.sphere(kn, 0.32, BAND, k=0.08)
    for o in (0.0, 0.6):
        sc.chain([kn, H.p(0.4 + o, 2.5, 0.5 - o), H.p(0.9 + o, 3.3, -0.3 - o), H.p(1.6 + o, 3.9, -0.8 - o * 1.3)],
                 [0.2, 0.17, 0.15, 0.12], BAND, k=0.08, noise=(0.03, 6, 1))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (1.1, -2.6, 2.6)), rot(f, (0.15, -0.35, 1)), rot(f, (1, 0, 0)),
               "fist", pole=(-1, 0.2, -1))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-1.7, -3.6, 1.9)), rot(f, (-0.2, -0.45, 1)), rot(f, (-1, 0, 0)),
               "fist", pole=(1, 0.0, -1))
    for sd in (R, L):
        wraps(sc, f, sd, "#b8ad90", t=(0.7, 0.85, 1.0), r=0.34)
        shin_wraps(sc, f, sd, "#b8ad90")
    c = rag_belt(sc, f, "#2a2624", front=(), back=(), seed=5, knot=False)
    kn2 = c + np.array([1.2, -0.95, -0.1])  # sash knot, long ends flying back with the kick
    sc.sphere(kn2, 0.42, "#2a2624", k=0.08)
    for o in (0.0, 0.5):
        sc.chain([kn2, kn2 + (0.4 + o * 0.3, 0.6, -1.2), kn2 + (0.7 + o * 0.5, 1.6, -2.6), kn2 + (0.9 + o, 2.6, -3.6)],
                 [0.26, 0.24, 0.22, 0.18], "#2a2624", k=0.08)
    return f


# ---------------------------------------------------------------- 6. grenadier
def stick_grenade(sc, g, a, s=1.0):
    """Stick grenade gripped at g, handle along a (towards the head), a pull cord hanging from the cap."""
    a = unit(a)
    sc.capsule(g - a * 0.8 * s, g + a * 1.7 * s, 0.22 * s, None, WOOD, k=0.04)
    sc.cylinder(g + a * 2.35 * s, a, 0.62 * s, 0.62 * s, 0.15, "#4a5038", k=0.06)
    sc.torus(g + a * 1.75 * s, a, 0.3 * s, 0.07, colour=IRON, k=0.02)
    sc.cylinder(g - a * 0.85 * s, a, 0.26 * s, 0.08, 0.04, IRON, k=0.02)
    return g + a * 2.35 * s


def skel_grenadier(sc):
    """Wound back for the throw, a stick grenade cocked behind the skull, the other arm flung out to aim; a rusty
    helmet, a bandolier, more grenades in the belt."""
    f = start(sc, 6, THROW, ground="#3f3b36", rocks=[(-6.5, -5.0, 1.2, 1.0, 0.5)], bones=3, skull_frag=True,
              lean=-0.12, drop=1.0, twist=-0.8, head_turn=0.65, head_tilt=-0.08)
    bones(sc, f, THROW)
    H = skull(sc, f)
    kettle(sc, H, colour="#5a5a48", brim=0.35, dent=True, rim="#3e3e30")
    sh = f.J["shoulderR"]
    a = unit((-0.6, 0.65, 0.5))  # handle trailing out behind, away from the skull
    hold_shaft(f, R, sh + np.array([0.1, 2.9, 3.0]), a, (0.3, -1, 0.2), pole=(-0.6, 1, -0.6))
    place_hand(f, L, f.J["shoulderL"] + np.array([-0.8, -5.8, 1.6]), (-0.1, -1, 0.15), (0, 0, -1), "open",
               pole=(1, 0, -1))
    g = f.J["gripR"]
    head = stick_grenade(sc, g, a, s=1.25)
    cap = g - a * 1.05
    sc.chain([cap, cap + (0.15, -0.2, -0.6), cap + (0.05, 0.1, -1.1)], [0.06, 0.06, 0.05], "#c8b88a", k=0.02)
    sc.material("glow", "#ff9a3a")
    sc.sphere(cap + (0.05, 0.1, -1.15), 0.17, "#ff9a3a", k=0.02, mat="glow")  # the fuse fizzing
    c = rag_belt(sc, f, LEATHER_DK, seed=6, front=(), back=(0.1,), knot=False)
    for j, x in enumerate((-1.1, 0.0, 1.0)):  # spare grenades tucked into the belt
        p = c + np.array([x, -1.1 * np.sqrt(1 - (x / 1.6) ** 2) - 0.15, 0.0])
        stick_grenade(sc, p + (0, 0, -1.0), unit((0.15 * x, -0.1, 1)), s=0.95)
    bandolier(sc, f, LEATHER, loops="#4a5038", z=20.8, flip=True)
    sc.capsule(f.J["pelvis"] + (0, 0.3, 1.0), f.J["pelvis"] + (0.3, -1.2, -1.6), 0.4, 0.3, RAGS["grey"], k=0.15,
               noise=(0.04, 5, 0))  # rag hanging off the belt
    return f


# ---------------------------------------------------------------- 7. rocket
def skel_rocket(sc):
    """A rocket tube on the right shoulder, just fired: the backblast billowing out behind, the skull bent to the
    sight; goggles on the helmet, spare rockets on its back, a long scarf."""
    f = start(sc, 7, BRACED, ground="#4c4238", rocks=[(6.4, -4.8, 1.3, 1.0, 0.5)], bones=3,
              lean=0.14, drop=0.9, twist=-0.25, head_turn=0.12, head_tilt=0.12)
    bones(sc, f, BRACED)
    H = skull(sc, f, roll=0.15)
    kettle(sc, H, colour="#5a5040", brim=0.0, dent=False)
    sc.torus(H.p(0, 0.1, 1.0), H.up, 1.5, 0.12, Rv=1.66, u=H.x, colour=LEATHER_DK, k=0.05)  # goggle strap
    for s_ in (-1, 1):  # goggles pushed up on the helmet front
        o = H.d(s_ * 0.3, -1, 0.35)
        q = sc.surface(H.p(s_ * 0.55, -1.0, 1.2) + o * 3, -o, reach=3.5)
        q = q if q is not None else H.p(s_ * 0.55, -1.6, 1.2)
        sc.cylinder(q + o * 0.05, o, 0.42, 0.2, 0.08, BRASS, k=0.04)
        sc.sphere(q + o * 0.2, 0.3, "#24303a", k=0.02, mat="gloss")
    sc.material("gloss", "#24303a")
    d = aim_dir(f.twist + 0.05, 0.06)
    u = np.array([0, 0, 1.0])
    P0 = f.J["shoulderR"] + rot(f, (0.15, -2.4, 0.7))
    hold(f, P0, d, u, fore=2.2, poleR=(-1, 0.2, -0.8), poleL=(1, 0.2, -1), scale=TUBE_S)
    rocket_tube(sc, f, P0, d, u)
    G = P0 - unit(u - d * 0.25) * 0.85
    T = G + (P0 + u * 0.9 - G) * TUBE_S
    rear = T - d * 5.4 * TUBE_S
    rng = np.random.default_rng(7)
    pts, rad = [rear + d * 0.4], [0.55]
    for i in range(5):  # backblast: puffs swelling and rising behind the tube
        pts.append(pts[-1] - d * (0.9 + 0.25 * i) + rng.normal(size=3) * 0.25 + np.array([0, 0, 0.12 * i]))
        rad.append(0.7 + 0.2 * i)
    sc.chain(pts, rad, "#8a8580", k=0.4, noise=(0.12, 3, 0))
    for p, r in zip(pts[2:], rad[2:]):
        for _ in range(2):
            sc.sphere(p + rng.normal(size=3) * r * 0.5, r * 0.65, "#a09a92", k=0.3, noise=(0.1, 3, 0))
    sc.material("glow", "#ff9a3a")
    sc.sphere(rear - d * 0.2, 0.55, "#ff9a3a", k=0.2, mat="glow")
    back = f.t(0, 2.1, 20.6)  # spare rockets in a frame on the back
    for x in (-0.65, 0.65):
        b = back + rot(f, (x, 0.2, -2.0))
        t = back + rot(f, (x * 1.2, 0.5, 2.6))
        sc.capsule(b, t, 0.42, None, "#4f5440", k=0.06)
        sc.capsule(t, t + unit(t - b) * 0.9, 0.42, 0.12, RUST, k=0.06)
    sc.box(back + rot(f, (0, -0.6, 0)), (1.1, 0.35, 1.6), 0.15, LEATHER_DK, axes=(rot(f, (1, 0, 0)), (0, 0, 1)), k=0.15)
    for s_ in (R, L):
        sc.capsule(f.J["shoulder" + s_] + (0, 0.1, 0.2), back + rot(f, (sgn(s_) * 0.8, -0.6, 1.4)), 0.13, None,
                   LEATHER_DK, k=0.05)
    SC = RAGS["ochre"]
    nk = f.J["neck"] + np.array([0, 0.1, -0.4])
    sc.torus(nk, (0, 0.25, 1), 1.2, 0.45, Rv=1.05, colour=SC, k=0.15, noise=(0.04, 5, 0))
    kn = nk + rot(f, (0.9, -0.6, -0.2))  # knotted at the side, one short end hanging down the chest
    sc.sphere(kn, 0.42, SC, k=0.1, noise=(0.04, 6, 0))
    sc.chain([kn, kn + rot(f, (0.25, -0.35, -1.1)), kn + rot(f, (0.1, -0.45, -2.2))], [0.34, 0.3, 0.22], SC, k=0.1,
             noise=(0.04, 5, 1))
    rag_belt(sc, f, RAGS["grey"], seed=7)
    return f


# ---------------------------------------------------------------- 8. shotgun
def skel_shotgun(sc):
    """Striding through the graveyard firing a pump gun from the hip, rocked back by the recoil; a moth-eaten
    wide hat, a shell bandolier, a long rotted duster."""
    pose = (((-2.2, 2.2, 9.8), (-2.5, 4.8, 4.4), (-0.3, -1, 0.0)), ((2.0, -3.6, 10.2), (2.3, -4.4, 4.1), (0.25, -1, 0)))
    f = start(sc, 8, pose, ground="#433c30", stone=(-5.8, -4.4, 2.6, 4.2), bones=3,
              lean=-0.15, drop=0.9, twist=-0.65, head_turn=0.25, head_tilt=0.08)
    bones(sc, f, pose)
    H = skull(sc, f)
    HAT = "#2e2620"
    sc.ellipsoid(H.p(0, 0.1, 1.1), (1.45, 1.6, 1.0), HAT, k=0.15, clip=(-H.up, H.p(0, 0, 0.6)))
    sc.ellipsoid(H.p(0, 0.15, 1.45), (1.35, 1.5, 0.75), HAT, k=0.15)
    sc.sphere(H.p(0, 0.15, 2.25), 0.45, None, op="s", k=0.15)  # pinched crown
    sc.ellipsoid(H.p(0, 0.1, 0.72), (2.9, 3.0, 0.11), HAT, axes=(H.x, H.fw), k=0.1, noise=(0.04, 4, 0))
    sc.torus(H.p(0, 0.12, 0.95), H.up, 1.45, 0.14, Rv=1.6, u=H.x, colour="#5a2a26", k=0.04)  # band
    sc.sphere(H.p(-2.0, -0.9, 0.72), 0.35, None, op="s", k=0.05)  # moth holes
    sc.sphere(H.p(1.6, 1.8, 0.72), 0.28, None, op="s", k=0.05)
    d = unit((np.sin(f.twist), -np.cos(f.twist), 0.12))
    u = np.array([0, 0, 1.0])
    P0 = f.J["shoulderR"] + rot(f, (1.5, -4.0, -3.1))
    pump, s2 = 0.6, 1.15  # drawn a further 1.15x up about the grip: a proper hand cannon
    hold(f, P0, d, u, fore=2.4 - pump, poleR=(-1, 0.6, -0.4), poleL=(0.6, -0.3, -1), scale=SHOTGUN_S * s2)
    G0 = P0 - unit(u - d * 0.25) * 0.85
    with sc.scaled(s2, pivot=G0):
        trench_shotgun(sc, P0, d, u, pump=pump)
    sc.material("glow", LG["FLAME"])
    muzzle_flash(sc, G0 + (P0 + d * 5.7 - G0) * SHOTGUN_S * s2, d, np.random.default_rng(8))
    cloak(sc, f, "#3a3230", z0=9.5, r0=3.6, seed=8, tatters=6, sweep=2.6)
    bandolier(sc, f, LEATHER, loops="#8a2a22", z=21.0)
    rag_belt(sc, f, LEATHER_DK, seed=8, front=(), back=(), knot=False)
    return f


# ---------------------------------------------------------------- 9. pistol
def skel_pistol(sc):
    """Has found a revolver and has no idea how it works: holding it upside down, muzzle an inch from its own eye
    socket, peering into the barrel with its skull cocked quizzically, the other hand scratching its cranium.
    A moth-eaten collar and necktie, an empty holster."""
    pose = (((-1.7, -0.6, 10.3), (-2.4, -0.5, 4.1), (0.35, -1, 0)), ((2.0, 0.9, 10.2), (2.9, 1.6, 4.1), (0.7, -1, 0)))
    f = start(sc, 9, pose, ground="#4a4440", rocks=[(-6.6, -4.6, 1.3, 1.1, 0.5)], bones=4,
              lean=0.08, drop=0.3, twist=0.25, head_turn=0.45, head_tilt=0.3)
    bones(sc, f, pose)
    H = skull(sc, f, roll=-0.38)  # cocked over toward the gun
    F = H.F
    # collar and a limp necktie laid on the breastbone (before the arms, so the probes see only bone)
    TIE = "#6a1e2a"
    nk = f.J["neck"] + np.array([0, 0.1, -0.5])
    sc.torus(nk, (0, 0.25, 1), 1.0, 0.22, Rv=0.9, colour="#d8d0bc", k=0.08)
    pts = []
    for x, z in ((0, 23.6), (0.05, 22.6), (-0.08, 21.5), (0.1, 20.4), (0.04, 19.5)):
        a_ = f.t(x, -5, z)
        q = sc.surface(a_, f.t(x, 0, z) - a_, reach=6.0)  # probe straight in along the twisted chest
        if q is not None:
            q = q + unit(a_ - f.t(x, 0, z)) * 0.05
            if pts and np.dot(q - pts[-1], unit(a_ - f.t(x, 0, z))) < 0:  # hang straight past the hollows
                q = q - unit(a_ - f.t(x, 0, z)) * np.dot(q - pts[-1], unit(a_ - f.t(x, 0, z)))
            pts.append(q)
    across = rot(f, (1, 0, 0))
    for a_, b_ in zip(pts, pts[1:]):
        sc.box((a_ + b_) / 2, (0.28 if a_ is pts[0] else 0.34, np.linalg.norm(b_ - a_) / 2 + 0.06, 0.1), 0.04, TIE,
               axes=(across, unit(b_ - a_)), k=0.06)
    if pts:
        sc.ellipsoid(pts[0] + (0, 0, 0.1), (0.32, 0.24, 0.26), TIE, k=0.05)  # knot under the collar
    # the gun: muzzle just off the left eye socket, bore pointing straight in; held upside down
    T = F(-0.35, 0.95, 0.05)
    o = unit(F.f - F.r * 0.1 - F.u * 0.12)
    M = T + o * 0.65
    d = -o
    up_ = unit(np.array([0, 0, 1.0]) - d * d[2])
    gg = -up_  # the gun's own "up" (grip -> barrel) points down: upside down
    s = 2.0
    G = M - (gg * REV_MUZZLE[0] + d * REV_MUZZLE[1]) * s
    fw = -d
    sax = -gg  # the hand's thumb side toward the butt, which is up
    n = np.cross(fw, sax)
    place_hand(f, L, G, fw, n, "grip", pole=(1, -0.3, -1))
    fine_revolver(sc, f.J["gripL"], gg, d, s=s)
    # the other hand scratching the top of the skull
    dirn = F.d(0.75, -0.15, 0.7)
    q = sc.surface(F(0, 0, 0.2) + dirn * 4, -dirn)
    q = q if q is not None else F(0.6, 0, 0.9)
    fing = unit(F.u - dirn * np.dot(F.u, dirn) + F.f * -0.2)
    place_hand(f, R, q + dirn * 0.15 + fing * 0.25, fing, -dirn, "relaxed", pole=(-1, 0.4, 0.3))
    c = rag_belt(sc, f, LEATHER_DK, seed=9, front=(), back=(), knot=False)
    hc = c + np.array([-1.75, -0.1, -1.1])  # empty holster on the right hip
    sc.box(hc, (0.3, 0.55, 0.95), 0.18, LEATHER, axes=((1, 0, 0), (0, 1, 0)), k=0.1)
    sc.box(hc + (0, 0, 0.7), (0.2, 0.4, 0.4), 0.1, None, op="s", k=0.05)
    return f


SKELETONS = {"skel_axe": skel_axe, "skel_longbow": skel_longbow, "skel_crossbow": skel_crossbow,
             "skel_chainsaw": skel_chainsaw, "skel_kicker": skel_kicker, "skel_grenadier": skel_grenadier,
             "skel_rocket": skel_rocket, "skel_shotgun": skel_shotgun, "skel_pistol": skel_pistol}
