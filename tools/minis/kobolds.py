"""The Kobold warren-host: small, scaly, draconic tunnel-fighters in rust-orange and ochre scales, dull iron and
leather. Every kobold wears the iron miner's cap with a candle or a lamp on its brow, a leather jerkin, canvas
breeches, puttee-wrapped shins, a rope coil and a belt crowded with pouches; the emblem is the dragon-eye (an amber
almond with a slit pupil) on the left shoulder pad, and claw-marks scratched on gear. Weapons are scrap-forged and
heroically oversized, the guns' muzzles cast as crude dragon snouts.

Built on the horde.py kobold (kobold_head, KOBOLD_HEAD) at KS scale. Shared pieces: kobold() (body on a stance),
kb_base (tunnel-floor base: ore, rocks, timber), uniform() (jerkin, breeches, puttees, belt, pouches, rope, shoulder
pad), cap() (candle/lamp miner's cap), dragon_eye(), claw_marks(); weapons musket, blunderbuss, pistol, volley_gun,
pick, shovel, cleaver, bomb, flamer. Vehicles (kb_tank, kb_jeep, kb_apc, kb_car, kb_tanker) are at the end.
"""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L, base_part, flight_stand
from monsters import Frame, tail
from scene import unit, shade, perp_frame, rot_point
from characters2 import std_material, BONE
from squad import place_hand, hold, KNEEL, KNEEL_DROP
from specialists import frame, fire_gout, thrust_rays, wisp, WISPS, star_burst
from horde import kobold_head, hold_shaft, kobold_grin, kobold_bloody
from beasts import claw, toes, bez, limb, jaws_head, hit
import marines as mr
import support as sp
import vehicles as veh
from vehicles import lamp
from characters2 import _beast_fig

KS = 0.6      # kobold body scale (a human rig scaled down)
KH = 1.45     # head scale about the neck: the big kobold head
WS = 1.6      # heroic weapon scale about the grip

K = dict(LEATHER="#5a3a24", LEATHER_DK="#3a271a", CANVAS="#6e6048", RAG="#7a6a4c", ROPE="#a8915e",
         IRON="#58544e", IRON_LT="#7a746a", IRON_DK="#3a3834", BRASS="#a07a3a", WOOD="#6a4a2e", WOOD_DK="#4a3320",
         WAX="#e4dcc0", FLAME="#ffc860", FLAME_DK="#ff9a30", EYE="#d8a030", PUPIL="#1a1008", HORN="#d8ccb0",
         CLAW="#2a221c", ORE="#c8902a", BLOOD="#6a1810", SOOT="#2a2622")
SKINS = ("#a85a32", "#9c6a36", "#a24e2e", "#a8703e", "#8e6634", "#a65c38", "#9a7438")
GROUND, ROCK = "#56493a", "#6e6458"

# stances (knee, ankle, foot) for R then L: rig coordinates, before KS
IDLE = (((-1.9, -0.3, 10.2), (-2.2, 0.3, 4.1), (-0.3, -1, 0)), ((1.9, -0.9, 10.2), (2.2, -0.6, 4.1), (0.3, -1, 0)))
STRIDE = (((-2.2, 2.0, 9.8), (-2.5, 4.6, 4.4), (-0.3, -1, 0.25)), ((2.0, -3.6, 10.0), (2.3, -4.4, 4.1), (0.25, -1, 0)))
BRACED = (((-2.8, 1.4, 9.8), (-3.4, 3.4, 4.2), (-0.6, -1, 0)), ((2.6, -3.0, 9.8), (3.0, -3.6, 4.1), (0.3, -1, 0)))
LUNGE = (((-2.4, 3.0, 8.4), (-2.7, 6.0, 4.3), (-0.3, -1, 0.3)), ((2.2, -4.2, 8.8), (2.4, -4.8, 4.1), (0.2, -1, 0)))
CROUCH = (((-2.5, -2.2, 9.2), (-2.7, 1.0, 4.1), (-0.3, -1, 0)), ((2.5, -3.0, 9.6), (2.7, -0.6, 4.1), (0.3, -1, 0)))
SKULK = (((-2.4, -2.8, 8.6), (-2.6, 0.2, 4.1), (-0.35, -1, 0)), ((2.3, -1.0, 9.0), (2.6, 2.4, 4.2), (0.3, -1, 0.1)))


def rot(f, v):
    """Turn a torso-frame offset by the figure's twist."""
    c, s_ = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])


def materials(sc):
    std_material(sc)
    sc.material("metal", K["IRON"], K["IRON_LT"], K["IRON_DK"], K["BRASS"])
    sc.material("leather", K["LEATHER"], K["LEATHER_DK"])
    sc.material("matte", K["CANVAS"], K["RAG"], K["ROPE"], K["SOOT"])
    sc.material("satin", K["WOOD"], K["WOOD_DK"], K["HORN"], K["WAX"])
    sc.material("gloss", K["EYE"], K["BLOOD"])
    sc.material("glow", K["FLAME"], K["FLAME_DK"])


# ---------------------------------------------------------------- base
@base_part
def kb_base(sc, seed, radius=10.5, timber=None, ore=True):
    """Tunnel floor: packed earth, a couple of rocks, ochre ore nuggets, and by seed a fallen pit-prop."""
    rng = np.random.default_rng(700 + seed)
    rocks = [(rng.uniform(-8, 8), rng.choice([-1, 1]) * rng.uniform(5, 8), rng.uniform(1.2, 1.8), rng.uniform(0.9, 1.3),
              rng.uniform(0.5, 0.9)), (rng.uniform(-8, 8), rng.uniform(-8, 8), 0.8, 0.6, 0.35)]
    base(sc, ground=GROUND, rock=ROCK, rocks=rocks, radius=radius, tufts=[])
    timber = (seed % 3 == 1) if timber is None else timber
    if timber:  # a broken pit-prop lying on the floor
        a = rng.uniform(0, np.pi)
        c = np.array([rng.uniform(-4, 4), rng.choice([-1, 1]) * rng.uniform(5.5, 7.0), 3.4])
        d = np.array([np.cos(a), np.sin(a) * 0.4, 0])
        d = d / np.linalg.norm(d)
        sc.capsule(c - d * 3.2, c + d * 3.2, 0.55, 0.5, K["WOOD"], k=0.1, noise=(0.05, 6, 1))
    if ore:
        for i in range(rng.integers(3, 6)):
            r_, a_ = rng.uniform(5.5, radius - 1.2), rng.uniform(0, 2 * np.pi)
            p = np.array([r_ * np.cos(a_), r_ * np.sin(a_), 3.1])
            sc.ellipsoid(p, (0.35, 0.3, 0.22), K["ORE"], k=0.05, noise=(0.04, 8, 0), mat="metal")
    for i in range(6):  # pebbles
        r_, a_ = rng.uniform(3.5, radius - 0.8), rng.uniform(0, 2 * np.pi)
        sc.ellipsoid((r_ * np.cos(a_), r_ * np.sin(a_), 3.02), (0.3, 0.25, 0.18), ROCK, k=0.08)


def rock_block(sc, c, half, seed=0, yaw=0.0, colour=None, chips=4, flat=False):
    """An angular rock rather than an ovoid: a main chamfered block (its top flat at c.z + half.z, its corners
    sliced off as facets) grown together with several smaller blocks tumbled at random angles, each with its own
    sliced facets (clip planes, so nothing else is cut) and a lumpy, weathered surface. half: the main block's
    half-sizes along its yawed x/y and z; the rock sits on c.z - half.z. flat: keep the main block level with its
    top uncut (something rests on it); otherwise it is tumbled too and cut deeper."""
    rng = np.random.default_rng(900 + seed)
    colour = colour or ROCK
    c, half = np.asarray(c, float), np.asarray(half, float)
    m = float(min(half))
    n = 2 + max(1, chips // 2) + (1 if max(half) > 2 * m else 0)
    for i in range(n):
        if i:
            a = rng.uniform(0, np.pi)
            t0, t1 = rng.uniform(-0.6, 0.6, 2)
        elif flat:
            a, t0, t1 = yaw, 0.0, 0.0
        else:
            a, (t0, t1) = yaw, rng.uniform(-0.6, 0.6, 2)
        u, v = unit(np.array([np.cos(a), np.sin(a), t0])), unit(np.array([-np.sin(a), np.cos(a), t1]))
        v = unit(v - u * (u @ v))
        w = np.cross(u, v)
        h = half * (rng.uniform(0.45, 0.75, 3) if i else 1.0)
        cc = c + (np.array([rng.uniform(-0.6, 0.6) * half[0], rng.uniform(-0.6, 0.6) * half[1],
                            rng.uniform(-0.5, 0.1) * half[2]]) if i else 0.0)
        cc[2] = min(cc[2], c[2] + half[2] - h[2] * 0.6) if i else cc[2]
        planes = []
        for j in range(2):  # facets sliced across two corners (on the main block, kept off its flat top)
            dn = unit(np.array([rng.uniform(-1, 1), rng.uniform(-1, 1),
                                rng.uniform(0.15, 0.7) if (i == 0 and flat) else rng.uniform(-0.3, 1.0)]))
            sup = abs(dn @ u) * h[0] + abs(dn @ v) * h[1] + abs(dn @ w) * h[2]
            deep = (0.4, 0.58) if not (i == 0 and flat) else (0.62, 0.8)
            planes.append((dn, cc + dn * sup * rng.uniform(*deep)))
        sc.box(cc, h, m * 0.12, colour, axes=(u, v), k=m * 0.12, noise=(m * 0.06, 0.9 / m, 0),
               clip=planes[0], clip2=planes[1], clipk=m * 0.04)


# ---------------------------------------------------------------- the body
def kobold(sc, seed, legs, drop=0.8, lean=0.15, twist=0.0, turn=0.0, tilt=0.05, build="avg", lifted=None,
           skin=None, female=False, kneel=False, kit=None, grounded=True, tail_dir=None):
    """Scaly kobold body on its stance (call inside sc.scaled(KS)). lifted: side whose foot is in the air."""
    materials(sc)
    skin = skin or SKINS[seed % len(SKINS)]
    sc.material("satin", skin, shade(skin, 1.25))
    sc.texture((0.035, 9.0, 0), skin)
    f = Figure(sc, skin, build=build, female=female, nose=0.7, lean=lean, drop=drop, head_turn=turn, head_tilt=tilt,
               twist=twist, eye="#120c0a")
    f._seed, f._skin = seed, skin
    for sd, (kn, an, ft) in zip((R, L), legs):
        f.leg(sd, kn, an, foot=ft, grounded=(sd != lifted) and grounded)
        if grounded and sd != lifted and not (kneel and sd == R):
            a = f.J["ankle" + sd]
            fh = unit(np.array([ft[0], ft[1], 0.0]))
            sd_ = np.cross(fh, (0, 0, 1))
            for dx in (-0.38, 0, 0.38):  # claws on the toes
                p = a + fh * 2.05 + sd_ * dx
                p[2] = 3.4
                claw(sc, p, fh, 0.55, 0.17, K["CLAW"])
    if lifted:
        free_foot(sc, f, lifted)
    if kneel:
        sc.ellipsoid(np.array(legs[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), skin, k=0.4)
    f.torso(chest=False)
    rng = np.random.default_rng(seed)
    td = (rng.uniform(-0.3, 0.3), 1, -0.45)
    tail(sc, f.J["pelvis"] + (0, 1.3, -0.5), td if tail_dir is None else tail_dir, 8.5, 1.05, skin, droop=0.06,
         curl=rng.choice([-1, 1]) * rng.uniform(0.5, 1.0))
    if kit is not False:
        dress(sc, f, **(kit or {}))
    return f


def free_foot(sc, f, side, fd=None):
    """A clawed foot at the ankle for a leg that isn't planted (running, prone)."""
    an, kn = f.J["ankle" + side], f.J["knee" + side]
    fd = unit(fd if fd is not None else f.J["foot" + side])
    up = unit(kn - an)
    c = an + fd * 0.9 - up * 0.25
    sc.ellipsoid(c, (0.62, 1.45, 0.5), f._skin, axes=(unit(np.cross(fd, up)), fd), k=0.3)
    sd_ = unit(np.cross(fd, up))
    for dx in (-0.38, 0, 0.38):
        claw(sc, c + fd * 1.2 + sd_ * dx, fd, 0.55, 0.17, K["CLAW"])


def dragon_eye(sc, c, n, up=(0, 0, 1), s=1.0, iris=None):
    """The warren's emblem: an amber almond eye with a black slit pupil, laid flat on a surface (normal n)."""
    n = unit(n)
    up = unit(np.asarray(up, float) - n * np.dot(up, n))
    r = np.cross(up, n)
    with sc.detail(0.05):
        sc.ellipsoid(c + n * 0.02, (0.55 * s, 0.07, 0.27 * s), iris or K["EYE"], axes=(r, n), k=0.03, sharp=1.0,
                     mat="gloss")
        sc.ellipsoid(c + n * 0.07, (0.075 * s, 0.06, 0.24 * s), K["PUPIL"], axes=(r, n), k=0.02, sharp=1.0,
                     mat="gloss")


def claw_marks(sc, c, n, up=(0, 0, 1), s=1.0, colour=None):
    """Three parallel claw scratches, raked down-and-across: the warren's tally mark."""
    n = unit(n)
    up = unit(np.asarray(up, float) - n * np.dot(up, n))
    r = np.cross(up, n)
    d = unit(up + r * 0.45)
    with sc.detail(0.05):
        for i in (-1, 0, 1):
            p = c + r * i * 0.32 * s - d * 0.1 * abs(i) * s
            sc.box(p + n * 0.01, (0.06 * s, 0.05, 0.62 * s * (1 - 0.15 * abs(i))), 0.03, colour or K["EYE"],
                   axes=(unit(np.cross(d, n)), n), k=0.02, sharp=1.0)


def on_body(sc, f, p, d):
    """Probe from outside at p along d (rig coords); returns the hit or None."""
    return sc.surface(np.asarray(p, float) - unit(d) * 3.0, d, reach=6.0)


def body_loop(sc, f, colour, r=0.24, zc=20.8, amp=2.7, side=-1, n=18, out=0.0):
    """A strap or rope round the torso on a slant (high on `side`'s shoulder, low on the other hip), every point
    probed onto the body. Call before the arms and weapons exist."""
    pts = []
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        dx, dy = np.cos(a), np.sin(a)
        z = zc - side * amp * dx
        c = f.t(0, 0.15, z)
        dr = rot(f, (dx, dy, 0))
        q = sc.surface(c + dr * 6.0, -dr, reach=6.0)
        if q is not None:
            pts.append(q + dr * (r * 0.45 + out))
    if len(pts) > 3:
        sc.chain(pts + [pts[0]], [r] * (len(pts) + 1), colour, k=0.08)


def rope_coil(sc, c, axis, R_=1.0, r=0.22, turns=3):
    axis = unit(axis)
    u, v = perp_frame(axis)
    for i in range(turns):
        sc.torus(c + axis * (i - (turns - 1) / 2) * r * 1.4 + v * 0.06 * i, axis, R_ - 0.04 * i, r, colour=K["ROPE"],
                 k=0.06)


def dress(sc, f, jerkin=None, pouches=4, rope=True, coil=True, puttees=True, breeches=True, satchel=False,
          flaps=True):
    """Body kit before the arms: canvas breeches, puttee-wrapped shins, leather jerkin, belt crowded with pouches and
    leather flaps, a rope slung from the right shoulder and a rope coil at the left hip."""
    J = f.J
    jk = jerkin or K["LEATHER"]
    if breeches:
        f.trousers(K["CANVAS"], thick=0.2, to=0.25)
    if puttees:
        for sd in (R, L):
            kn, an = J["knee" + sd], J["ankle" + sd]
            sc.capsule(an + (kn - an) * 0.12, an + (kn - an) * 0.72, 0.58, 0.72, K["RAG"], k=0.12, sharp=0.9,
                       noise=(0.04, 7, 2))
    f.shirt(jk, thick=0.26, noise=(0.02, 5, 0))
    fw = rot(f, (0, -1, 0))
    for z in (20.0, 20.7, 21.4, 22.1):  # lacing up the front of the jerkin
        p = sc.surface(f.t(0, -5, z), -fw, reach=6)
        if p is not None:
            sc.capsule(p + rot(f, (-0.35, 0, 0.12)), p + rot(f, (0.35, 0, -0.12)), 0.07, None, K["LEATHER_DK"], k=0.02)
    c = f.belt(17.4, K["LEATHER_DK"], K["IRON"], thick=0.34)
    if flaps:  # two leather flaps over the front of the breeches
        for x in (-0.95, 0.95):
            p = c + np.array([x, -1.45, -1.25])
            sc.box(p, (0.75, 0.12, 1.05), 0.12, jk, axes=((1, 0, 0), unit((0, -1, -0.18))), k=0.15)
    xs = (-1.9, 1.9, -2.5, 2.5, -1.2, 1.2)[:pouches]
    for i, x in enumerate(xs):
        y = -1.0 if abs(x) < 2.2 else 0.35
        if abs(x) < 1.5:
            y = 1.4
        p = c + np.array([x, y, -0.45])
        sc.box(p, (0.42, 0.33, 0.48), 0.12, K["LEATHER"] if i % 2 else K["LEATHER_DK"], k=0.08)
        sc.box(p + (0, 0, 0.42), (0.45, 0.36, 0.1), 0.05, K["LEATHER_DK"], k=0.04)  # flap
        sc.sphere(p + (0, -0.36 if y < 0 else 0.36, 0.3), 0.08, K["IRON_LT"], k=0.02)
    if rope:  # rope slung from the right shoulder to the left hip
        body_loop(sc, f, K["ROPE"], r=0.24)
    if coil:  # a coil of rope hung at the left hip
        rope_coil(sc, c + np.array([2.45, 0.9, -1.4]), (1, 0.15, 0), R_=1.05, r=0.2)
        sc.capsule(c + np.array([2.2, 0.8, 0.0]), c + np.array([2.4, 0.9, -0.5]), 0.14, None, K["LEATHER_DK"], k=0.04)
    if satchel:
        b = f.t(0, 2.3, 20.4)
        sc.box(b, (1.6, 0.8, 1.7), 0.45, K["CANVAS"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.25)
        sc.box(b + rot(f, (0, 0.25, 1.35)), (1.65, 0.75, 0.25), 0.1, K["LEATHER"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))),
               k=0.1)
    return c


def uniform(sc, f, pad=True, bracers=True):
    """Arm kit after the arms are posed: the boiled-leather shoulder pad with the dragon-eye, forearm bracers."""
    J = f.J
    if pad:
        sh = J["shoulderL"]
        a = unit(J["elbowL"] - sh) if "elbowL" in J else np.array([0.3, 0, -1.0])
        pc = sh + a * 0.35 + np.array([0.15, 0, 0.45])
        nrm = unit(a * -0.35 + np.array([0.25, 0, 1.0]))
        sc.ellipsoid(pc, (1.4, 1.45, 1.2), K["LEATHER"], shell=0.2, k=0.1, sharp=0.95,
                     clip=(-nrm, pc - nrm * 0.15), clipk=0.05)
        sc.ellipsoid(pc - nrm * 0.1, (1.15, 1.2, 0.9), K["LEATHER"], k=0.2)  # padding so it stays on the arm
        out = unit(np.array([1.0, -0.55, 0.45]))
        q = sc.surface(pc + out * 3, -out, reach=3.5)
        if q is not None:
            dragon_eye(sc, q, out, (0, 0, 1), s=0.95)
    if bracers:
        for sd in (R, L):
            if "elbow" + sd in J:
                f.wraps(sd, K["LEATHER_DK"], 0.55)


def sleeves(sc, f, colour=None, to=0.3):
    for sd in (R, L):
        f.sleeve(sd, colour or K["LEATHER"], thick=0.2, to=to, folds=True)


def head_frame(f):
    """The kobold head sits low and forward on a thick neck (rig coords, before the KH scaling about the neck)."""
    c = f.hp(0, -0.45, -0.95)
    return Frame(c, f.hp(0, -1, 0) - f.J["head"], f.hp(0, 0, 1) - f.J["head"], 1.0)


def kb_head(sc, f, mouth="closed", horns=True, spines=True, seed=0, blood=None):
    """Draconic kobold head: domed skull, a broad rounded snout split by the warren's huge Pac-Man grin of chunky
    teeth (horde.kobold_grin; blood on the teeth for about one in four, by seed), a heavy brow over glossy amber
    slit-pupil eyes, finned ear frills, a pale throat. mouth: closed/snarl (grin) or open (wider, shouting).
    Draw inside sc.scaled(KH, pivot=f.J['neck'])."""
    skin = f._skin
    pale = shade(skin, 1.18)
    dk = shade(skin, 0.82)
    F = head_frame(f)
    nk = f.J["neck"]
    sc.capsule(nk + rot(f, (0, 0.15, -0.6)), F(0, -0.3, -0.6), 1.05, 0.95, skin, k=0.45)           # thick neck
    sc.ellipsoid(F(0, 0.2, -1.05) * 0.5 + (nk + rot(f, (0, -0.35, 0.2))) * 0.5, (0.9, 0.8, 1.1), pale, k=0.5,
                 sharp=0.6)                                                                          # throat
    with sc.dense(2.0):
        sc.ellipsoid(F(0, -0.25, 0.3), (1.5, 1.7, 1.45), skin, axes=(F.r, F.f), k=0.3)              # skull
        sc.ellipsoid(F(0, 1.35, -0.2), (1.0, 1.6, 0.85), skin, axes=(F.r, F.f), k=0.45)            # snout
        sc.ellipsoid(F(0, 2.55, -0.15), (0.85, 0.6, 0.55), skin, axes=(F.r, F.f), k=0.35)          # snout tip
        jaw_drop = {"closed": 0.0, "snarl": 0.18, "open": 0.55}[mouth]
        jd = F.d(0, 0.15, -1) * jaw_drop
        sc.ellipsoid(F(0, 1.1, -0.95) + jd * 0.6, (0.92, 1.45, 0.45), pale, axes=(F.r, unit(F.f - F.u * jaw_drop * 0.5)),
                     k=0.35, sharp=0.6)                                                              # lower jaw
        for x in (-1, 1):
            sc.sphere(F(x * 0.85, -0.45, -0.45), 0.5, skin, k=0.4)                                   # jaw hinge, set back
        F.grin = kobold_grin(sc, F, skin, zm=-0.6, span=1.42, gape=0.5 if mouth == "open" else 0.42,
                             centre=(0, 0.45), blood=kobold_bloody(seed) if blood is None else blood, seed=seed)  # rim
        for x in (-1, 1):  # nostrils on the snout tip
            sc.sphere(F(x * 0.24, 2.95, 0.05), 0.1, None, op="s", k=0.03)
        for x in (-1, 1):  # heavy brow ridge, then the eye under it
            sc.capsule(F(x * 0.3, 1.05, 0.85), F(x * 1.15, 0.55, 0.78), 0.3, 0.22, skin, k=0.15)
            e = F(x * 0.86, 0.72, 0.38)
            sc.sphere(e, 0.44, None, op="s", k=0.06)                                                 # socket
            sc.sphere(e, 0.36, K["EYE"], k=0.03, sharp=1.0, mat="gloss")
            look = F.d(x * 0.55, 1, 0.05)
            r_ = unit(np.cross(look, F.u))
            sc.ellipsoid(e + look * 0.31, (0.06, 0.05, 0.24), K["PUPIL"], axes=(r_, look), k=0.02, sharp=1.0,
                         mat="gloss")                                                                # slit pupil
            with sc.detail(0.05):
                q = sc.surface(e + F.d(x * 0.3, 0.6, 0.6) * 2, -F.d(x * 0.3, 0.6, 0.6), reach=2.2)
                if q is not None:
                    sc.point(q, "#fff4dc", mat="gloss")                                              # catchlight
            sc.ellipsoid(e + F.d(x * 0.2, 0.1, 0.32) * 0.3, (0.42, 0.36, 0.12), skin, axes=(F.r, F.f), k=0.08)  # lid
        for x in (-1, 1):  # finned ear frills
            b = F(x * 1.35, -0.55, -0.05)
            sc.ellipsoid(b + F.d(x, -0.6, 0.1) * 0.5, (0.12, 0.75, 0.55), dk, axes=(F.d(1, 0, 0), F.d(0, -1, 0.35)),
                         k=0.15)
            for i, (dy, dz) in enumerate(((-1.4, 0.55), (-1.6, 0.0), (-1.3, -0.5))):
                sc.capsule(b, b + F.r * x * 0.25 + F.f * dy + F.u * dz, 0.12, 0.05, dk, k=0.08)
        if horns:
            for x in (-1, 1):
                sc.chain([F(x * 0.75, -0.75, 1.3), F(x * 1.0, -1.8, 1.4), F(x * 1.15, -2.7, 1.1)], [0.3, 0.22, 0.1],
                         K["HORN"], k=0.08)
        if spines:  # a crest of small scutes down the back of the skull
            for i, t in enumerate(np.linspace(0.2, 1.0, 4)):
                q = sc.surface(F(0, -0.4 - 1.4 * t, 2.5), -F.u, reach=4)
                if q is not None:
                    sc.capsule(q - F.u * 0.05, q + F.u * 0.32 - F.f * 0.2, 0.17, 0.05, dk, k=0.05)
    return F


def kb_round_head(sc, f, seed=0, creepy=False):
    """The warren's round face: horde.kobold_head with the kobold_crossbow's look (big proud eyes with shines, a
    low brow, a wide closed grin with little fangs over the lip; creepy: the grin stretched ear to ear and crowded
    with needle fangs), set in head_frame(f) on the thick kobold neck. Draw inside sc.scaled(KH, pivot=neck)."""
    skin = f._skin
    F = head_frame(f)
    nk = f.J["neck"]
    sc.capsule(nk + rot(f, (0, 0.15, -0.6)), F(0, -0.25, -0.9), 0.95, 0.85, skin, k=0.45)          # thick neck
    F = kobold_head(sc, f, skin, horn=K["HORN"], eye=K["PUPIL"], seed=seed, soft=True, F=F, creepy=creepy)
    F.round = True
    return F


def _strap(sc, F, c, dirs, r, colour, out=2.8, probe=None):
    """A strap laid over the head: probed from `out` away toward c along each direction (head-local), just proud.
    A probe that starts inside something (the neck, the chest) is skipped. probe: a probe function (p, d, reach),
    e.g. hprobe for a head drawn in an earlier sc.scaled block; default sc.surface."""
    probe = probe or (lambda p, d, reach: sc.surface(p, d, reach=reach))
    pts = []
    for dv in dirs:
        dd = F.d(*dv)
        q = probe(c + dd * out, -dd, out)
        if q is not None and np.linalg.norm(q - (c + dd * out)) > 0.02:
            pts.append(q + dd * (r * 0.5))
    if len(pts) > 1:
        sc.chain(pts, [r] * len(pts), colour, k=0.04)
    return pts


def cap(sc, f, kind="candle", crest=False, seed=0, lit=True, mouth="closed", blood=None, flame=None, face="snout"):
    """The kobold head (scaled KH about the neck) under an iron miner's cap with a candle stub or an oil lamp on
    the brow; horns swept back out through the cap. kind=None: bare head. face: "snout" (the draconic kb_head) or
    "round" (kb_round_head, the kobold_crossbow's face; mouth="creepy" stretches its grin). Returns the head Frame
    (a round one has F.round and F.eyes)."""
    with sc.scaled(KH, pivot=f.J["neck"]):
        rnd = face == "round"
        if rnd:
            F = kb_round_head(sc, f, seed=seed, creepy=mouth == "creepy")
        else:
            F = kb_head(sc, f, mouth=mouth, horns=True, spines=kind is None, seed=seed, blood=blood)
        if kind is None:
            return F
        cn = F.d(0, 0.42, -1)          # removes the lower front: the rim rides high over the eyes
        if rnd:  # a bigger, rounder cap over the round skull, riding over the brow ridges
            hc, rad, cp = F(0, -0.1, 0.42), (1.98, 2.0, 1.86), F(0, 0, 1.12)
            dist = np.dot(hc - cp, cn)
            rim = (np.sqrt(rad[0] ** 2 - dist ** 2) + 0.09, np.sqrt(rad[1] ** 2 - dist ** 2) + 0.09)
        else:
            hc, rad, cp, rim = F(0, -0.3, 0.42), (1.72, 1.92, 1.62), F(0, 0, 0.98), (1.76, 1.98)
        with sc.dense(1.5):
            sc.ellipsoid(hc, rad, K["IRON"], axes=(F.r, F.f), k=0.12, sharp=0.95, clip=(cn, cp),
                         clipk=0.08, noise=(0.02, 6, 0))
            rc = hc - cn * np.dot(hc - cp, cn)
            sc.torus(rc + cn * 0.05, -cn, rim[0], 0.16, Rv=rim[1], colour=K["LEATHER_DK"], k=0.06)  # leather rim
            for a in np.linspace(0.25, 2 * np.pi - 0.25, 9):  # rivets round the crown
                dd = unit(F.d(np.cos(a), np.sin(a), 0.75))
                q = sc.surface(hc + dd * 4, -dd, reach=4)
                if q is not None:
                    sc.sphere(q, 0.1, K["IRON_LT"], k=0.02)
            q = sc.surface(hc + F.u * 4.0, -F.u, reach=4)  # riveted ridge over the crown
            if q is not None:
                ends = (F(0, 1.45, 1.6), F(0, -2.2, 1.0)) if rnd else (F(0, 1.25, 1.35), F(0, -2.0, 0.95))
                sc.chain([ends[0], q + F.u * 0.02, ends[1]], [0.15, 0.18, 0.15], K["IRON"], k=0.08)
                if crest:  # a raked brass fin like a dragon's crest
                    for i, t in enumerate(np.linspace(-0.9, 1.4, 6)):
                        b = sc.surface(F(0, -0.3 - t, 4.5), -F.u, reach=4.5)
                        if b is not None:
                            sc.capsule(b - F.u * 0.1, b + F.u * (0.95 - 0.08 * i) - F.f * 0.6, 0.2, 0.07,
                                       K["BRASS"], k=0.06)
            q = sc.surface(F(0, 4.5, 1.95 if rnd else 1.55), -F.f, reach=4.5)
            if q is not None:
                sc.box(q - F.f * 0.05, (0.38, 0.12, 0.36), 0.06, K["IRON_DK"], axes=(F.r, F.f), k=0.04)  # bracket
                sc.capsule(q - F.f * 0.05, hc + F.f * 0.6 + F.u * 0.7, 0.14, None, K["IRON_DK"], k=0.03)  # tie-in
                if kind == "candle":
                    cup = q + F.f * 0.32 + F.u * 0.1
                    sc.cylinder(cup, F.u, 0.32, 0.13, 0.05, K["IRON_DK"], k=0.04)
                    sc.capsule(q + F.f * 0.05, cup, 0.1, None, K["IRON_DK"], k=0.03)
                    sc.capsule(cup, cup + F.u * 0.85, 0.22, 0.2, K["WAX"], k=0.05)
                    sc.ellipsoid(cup + F.u * 0.5 + F.f * 0.19, (0.09, 0.09, 0.3), K["WAX"], axes=(F.r, F.f), k=0.08)
                    if lit:
                        sc.ellipsoid(cup + F.u * 1.25, (0.14, 0.14, 0.32), flame or K["FLAME"], axes=(F.r, F.f), k=0.04,
                                     mat="glow")
                    else:
                        sc.capsule(cup + F.u * 0.85, cup + F.u * 1.05, 0.04, None, K["SOOT"], k=0.01)
                elif kind == "lamp":
                    lc = q + F.f * 0.3 + F.u * 0.05
                    sc.cylinder(lc, F.f, 0.42, 0.28, 0.08, K["BRASS"], k=0.05)
                    sc.torus(lc + F.f * 0.3, F.f, 0.5, 0.09, colour=K["BRASS"], k=0.03)  # reflector rim
                    sc.cylinder(lc + F.f * 0.31, F.f, 0.36, 0.04, 0.02, K["FLAME"] if lit else K["IRON_LT"], k=0.02,
                                mat="glow" if lit else None)
                    sc.capsule(lc - F.f * 0.2 + F.u * 0.4, lc - F.f * 0.2 + F.u * 0.75, 0.09, None, K["IRON_DK"],
                               k=0.03)  # vent
            if rnd:  # chin strap laid over the cheeks from the rim to under the chin, buckled on the left cheek
                c0 = F(0, -0.1, 0.25)
                for x in (-1, 1):
                    pts = _strap(sc, F, c0, [(x * 1.0, 0.12, 0.45), (x * 1.0, 0.2, 0.05), (x * 0.9, 0.3, -0.4),
                                             (x * 0.6, 0.45, -0.75), (x * 0.25, 0.55, -0.9), (0.0, 0.55, -0.95)],
                                 0.12, K["LEATHER_DK"])
                    if x > 0 and len(pts) > 2:
                        bq = pts[1]
                        nb = unit(bq - c0)
                        sc.box(bq + nb * 0.06, (0.2, 0.06, 0.24), 0.04, K["BRASS"], axes=(unit(np.cross(F.f, nb)), nb),
                               k=0.02, mat="metal")
            else:
                for x in (-1, 1):  # chin strap
                    sc.capsule(F(x * 1.6, -0.35, 0.35), F(x * 0.85, 0.0, -1.2), 0.08, None, K["LEATHER_DK"], k=0.03)
    return F


def finish(sc, f):
    """Move the face close-up to the real (scaled) head, and match the joints to the KS scaling."""
    f.J["head"] = f.J["neck"] + KH * (head_frame(f).c - f.J["neck"])
    scale_joints(f, KS)
    return f


# ---------------------------------------------------------------- weapons
def hprobe(sc, f, p, d, reach):
    """Surface probe from inside a later sc.scaled(KH, pivot=neck) block: the head drawn earlier is already
    KH-scaled, so probe in scaled space and map the hit back. Returns None on a miss."""
    nk = f.J["neck"]
    q = sc.surface(nk + KH * (np.asarray(p, float) - nk), d, reach=reach * KH)
    return None if q is None else nk + (q - nk) / KH


def wscaled(sc, P0, d, u, s=WS):
    """Draw a gun s times bigger about its pistol grip (P0 = bore above the grip)."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    return sc.scaled(s, pivot=P0 - unit(u - d * 0.25) * 0.85)


def grip_pt(P0, d, u):
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    return P0 - unit(u - d * 0.25) * 0.85


def scaled_pt(P0, d, u, p, s=WS):
    """Where point p of a gun drawn by wscaled lands."""
    G = grip_pt(P0, d, u)
    return G + (np.asarray(p, float) - G) * s


def dragon_snout(sc, tip, d, u, r=0.3, colour=None):
    """Muzzle cast as a crude dragon's head: swollen snout, brow knobs, swept horns, open bore for a mouth."""
    d, u, v = frame(d, u)
    C = colour or K["IRON"]
    sc.ellipsoid(tip - d * 0.15, (r * 1.35, r * 2.4, r * 1.25), C, axes=(v, d), k=0.1, sharp=0.95, mat="metal")
    sc.ellipsoid(tip + d * r * 1.6 - u * r * 0.35, (r * 1.0, r * 1.2, r * 0.55), C, axes=(v, d), k=0.1, mat="metal")  # jaw
    for s_ in (-1, 1):
        sc.sphere(tip - d * r * 0.6 + u * r * 0.95 + v * s_ * r * 0.7, r * 0.42, C, k=0.06)  # brow knobs
        sc.capsule(tip - d * r * 0.9 + u * r * 1.0 + v * s_ * r * 0.75, tip - d * r * 3.6 + u * r * 1.9 + v * s_ * r * 1.1,
                   r * 0.3, r * 0.08, C, k=0.04)  # swept horns
        sc.sphere(tip - d * r * 0.5 + u * r * 0.8 + v * s_ * r * 0.72, r * 0.2, K["EYE"], k=0.02, mat="gloss")  # eyes
    sc.cylinder(tip + d * r * 1.9, d, r * 0.55, r * 1.2, 0.03, None, op="s", k=0.03)  # the bore: its mouth


def _musket(sc, P0, d, u, long=False, snout=True, bayonet=False):
    """Scrap-forged tunnel musket: short stock, iron barrel bound with rope and wire, a flintlock, dragon muzzle."""
    d, u, v = frame(d, u)
    ax, W, I = (v, d), K["WOOD"], K["IRON"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 1.05, 0.25, 0.23, W, k=0.06)                                  # hand grip
    sc.capsule(P0 - u * 0.4 + d * 0.1, P0 - d * 1.5 - u * 0.7, 0.27, 0.3, W, k=0.08)               # wrist
    sc.box(P0 - d * 2.55 - u * 0.8, (0.3, 1.1, 0.55), 0.15, W, axes=ax, k=0.15)                    # butt
    sc.box(P0 - d * 3.6 - u * 0.85, (0.33, 0.08, 0.6), 0.04, I, axes=ax, k=0.03)                  # butt plate
    sc.capsule(P0 + d * 0.2 - u * 0.25, P0 + d * 4.2 - u * 0.22, 0.3, 0.26, W, k=0.08)              # fore-stock
    Lb = 7.4 if long else 6.0
    sc.capsule(P0, P0 + d * Lb, 0.19, 0.18, I, k=0.03, sharp=1.0)                                  # barrel
    sc.box(P0 + d * 0.5 + v * 0.28, (0.06, 0.55, 0.28), 0.04, I, axes=ax, k=0.02)                  # lock plate
    sc.capsule(P0 + d * 0.25 + v * 0.32 + u * 0.1, P0 + d * 0.0 + v * 0.32 + u * 0.6, 0.09, 0.07, I, k=0.02)  # cock
    sc.box(P0 + d * 0.7 + v * 0.3 + u * 0.2, (0.08, 0.18, 0.12), 0.03, I, axes=ax, k=0.02)        # pan
    sc.torus(P0 + d * 0.3 - u * 0.62, v, 0.26, 0.07, colour=I, k=0.02, sharp=1.0)                 # trigger guard
    for t in (2.0, 3.6):
        sc.torus(P0 + d * t - u * 0.1, d, 0.36, 0.11, colour=K["ROPE"], k=0.03)                   # rope bindings
    sc.torus(P0 + d * 5.2, d, 0.24, 0.07, colour=K["BRASS"], k=0.02)                              # wire band
    if snout:
        dragon_snout(sc, P0 + d * (Lb + 0.2), d, u, r=0.3)
    else:
        sc.cylinder(P0 + d * Lb, d, 0.26, 0.2, 0.05, I, k=0.03)
    if bayonet:  # a spike bayonet lashed under the snout
        sc.capsule(P0 + d * (Lb - 1.0) - u * 0.42, P0 + d * (Lb + 2.6) - u * 0.42, 0.13, 0.03, K["IRON_LT"], k=0.03,
                   mat="metal")
    if long:  # brass spyglass-scope lashed on top
        sc.capsule(P0 + u * 0.62 - d * 0.6, P0 + u * 0.62 + d * 2.4, 0.22, 0.26, K["BRASS"], k=0.03)
        sc.cylinder(P0 + u * 0.62 + d * 2.5, d, 0.27, 0.06, 0.02, K["FLAME"], k=0.01)
        for t in (0.0, 1.8):
            sc.torus(P0 + d * t + u * 0.42, d, 0.2, 0.08, colour=K["ROPE"], k=0.02)


def musket(sc, P0, d, u, s=WS, **kw):
    with wscaled(sc, P0, d, u, s):
        _musket(sc, P0, d, u, **kw)


def shouldered(f, d, s=WS, lift=0.0):
    """P0 for a musket drawn at scale s with its butt in the right shoulder pocket, bore along d."""
    d = unit(d)
    u = unit(np.array([0, 0, 1.0]) - d * d[2])
    v = np.cross(d, u)
    g = unit(u - d * 0.25)
    S = f.J["shoulderR"] + rot(f, (0.5, -0.8, -0.35)) + np.array([0, 0, lift])
    o = -d * 3.6 - u * 0.6 + g * 0.85      # butt plate relative to the grip
    G = S - o * s
    return G + g * 0.85, d, u


def _blunderbuss(sc, P0, d, u):
    d, u, v = frame(d, u)
    ax, W, I = (v, d), K["WOOD_DK"], K["BRASS"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 1.05, 0.26, 0.24, W, k=0.06)
    sc.capsule(P0 - u * 0.4 + d * 0.1, P0 - d * 1.3 - u * 0.75, 0.28, 0.32, W, k=0.08)
    sc.box(P0 - d * 2.2 - u * 0.85, (0.32, 0.95, 0.55), 0.15, W, axes=ax, k=0.15)
    sc.capsule(P0 + d * 0.2 - u * 0.28, P0 + d * 2.8 - u * 0.25, 0.32, 0.28, W, k=0.08)
    pts = [P0 + d * t for t in np.linspace(0, 4.4, 7)]
    sc.chain(pts, [0.24, 0.24, 0.25, 0.28, 0.34, 0.45, 0.62], I, k=0.08)                         # flaring barrel
    sc.cylinder(P0 + d * 4.45, d, 0.66, 0.12, 0.05, I, k=0.05)
    sc.cylinder(P0 + d * 4.6, d, 0.45, 0.5, 0.03, None, op="s", k=0.03)
    for t in (1.0, 2.4):
        sc.torus(P0 + d * t, d, 0.3, 0.09, colour=K["IRON"], k=0.02)
    sc.box(P0 + d * 0.5 + v * 0.3, (0.06, 0.5, 0.28), 0.04, K["IRON"], axes=ax, k=0.02)
    sc.capsule(P0 + d * 0.25 + v * 0.34 + u * 0.1, P0 + d * 0.0 + v * 0.34 + u * 0.6, 0.09, 0.07, K["IRON"], k=0.02)
    sc.torus(P0 + d * 0.3 - u * 0.62, v, 0.26, 0.07, colour=K["IRON"], k=0.02)
    for a in np.linspace(0.3, 2 * np.pi, 6, endpoint=False):  # teeth round the bell: a gaping dragon mouth
        o = u * np.cos(a) + v * np.sin(a)
        sc.capsule(P0 + d * 4.5 + o * 0.6, P0 + d * 4.85 + o * 0.38, 0.1, 0.04, K["HORN"], k=0.02)


def _pistol(sc, g, gax, d):
    """Flintlock horse-pistol: grip through the fist along gax, bore along d, bell muzzle."""
    d, gax = unit(d), unit(gax)
    u = unit(gax - d * np.dot(gax, d))
    v = np.cross(d, u)
    P0 = g + u * 0.75
    sc.capsule(g - u * 0.6 - d * 0.2, P0 + d * 0.1, 0.26, 0.22, K["WOOD_DK"], k=0.05)
    sc.sphere(g - u * 0.7 - d * 0.25, 0.32, K["BRASS"], k=0.04)                                   # butt cap
    sc.capsule(P0, P0 + d * 2.9, 0.18, 0.17, K["IRON"], k=0.03)
    sc.capsule(P0 + d * 0.2 - u * 0.2, P0 + d * 2.0 - u * 0.2, 0.22, 0.2, K["WOOD_DK"], k=0.05)
    sc.cylinder(P0 + d * 3.0, d, 0.27, 0.15, 0.05, K["IRON"], k=0.03)
    sc.capsule(P0 + v * 0.25 + d * 0.15, P0 + v * 0.25 - d * 0.1 + u * 0.5, 0.08, 0.06, K["IRON"], k=0.02)


def pistol(sc, g, gax, d, s=1.7):
    with sc.scaled(s, pivot=g):
        _pistol(sc, g, gax, d)


def pick(sc, g, h, b, length=7.0, below=1.2, w=2.8):
    """Miner's pick: haft along h through the grip g, double head at the top, points toward +-b."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    top = g + h * (length - below)
    sc.capsule(g - h * below, top, 0.3, 0.27, K["WOOD"], k=0.04, noise=(0.025, 7, 1))
    sc.torus(top - h * 0.6, h, 0.34, 0.12, colour=K["IRON"], k=0.03)
    sc.box(top, (0.55, 0.5, 0.5), 0.12, K["IRON"], axes=(np.cross(h, b), h), k=0.05, mat="metal")
    for s_, ln in ((1, w), (-1, w * 0.85)):
        sc.chain([top, top + b * s_ * ln * 0.55 + h * 0.15, top + b * s_ * ln - h * 0.45], [0.42, 0.32, 0.1],
                 K["IRON"], k=0.05, sharp=1.0, mat="metal")
    return top


def shovel(sc, g, h, n, length=7.5, below=1.0):
    """Tunnelling spade, its blade ground to an edge for a weapon: haft along h, blade face normal n."""
    h = unit(h)
    n = unit(n - h * np.dot(n, h))
    s = np.cross(h, n)
    top = g + h * (length - below)
    sc.capsule(g - h * below, top, 0.28, 0.26, K["WOOD"], k=0.04, noise=(0.025, 7, 1))
    sc.box(g - h * (below + 0.1), (0.75, 0.2, 0.18), 0.08, K["WOOD_DK"], axes=(s, n), k=0.04)  # T handle
    c = top + h * 1.6
    sc.capsule(top - h * 0.3, c - h * 0.6, 0.3, 0.26, K["IRON"], k=0.05)  # socket
    sc.box(c, (1.05, 0.08, 1.4), 0.25, K["IRON"], axes=(s, n), k=0.08, sharp=1.0, mat="metal")
    sc.ellipsoid(c + h * 1.1, (1.0, 0.08, 0.7), K["IRON_LT"], axes=(s, n), k=0.08, mat="metal",
                 clip=(-h, c + h * 1.0))  # pointed edge
    return c


def cleaver(sc, g, h, b, length=5.0):
    """Heavy single-edged chopper, its back notched like a dragon's spine."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    sc.capsule(g - h * 0.8, g + h * 0.55, 0.24, 0.22, K["LEATHER_DK"], k=0.04, noise=(0.03, 10, 2))
    sc.sphere(g - h * 0.95, 0.3, K["IRON"], k=0.04)
    sc.box(g + h * 0.7, (0.75, 0.15, 0.22), 0.06, K["IRON"], axes=(b, h), k=0.04)
    for t in np.arange(1.0, length, 0.45):
        w = 0.55 + 0.12 * (t / length)
        sc.box(g + h * t + b * (w - 0.45), (w, 0.25, 0.08), 0.03, K["IRON_LT"], axes=(b, h), k=0.05, sharp=1.0,
               mat="metal")
    tip = g + h * length
    sc.box(tip + b * 0.3, (0.7, 0.35, 0.08), 0.03, K["IRON_LT"], axes=(b, h), k=0.05, mat="metal",
           clip=(unit(h + b * 0.9), tip + b * 0.4 + h * 0.1))
    for t in np.arange(1.4, length - 0.2, 0.7):  # notched spine
        sc.capsule(g + h * t - b * 0.0, g + h * (t + 0.25) - b * 0.32, 0.1, 0.04, K["IRON"], k=0.02)


def bomb(sc, c, r=0.7, fuse=True, lit=True):
    """Round iron powder bomb, claw-marked, a fuse fizzing from its plug."""
    sc.sphere(c, r, K["IRON_DK"], k=0.05, noise=(0.02, 8, 0))
    sc.cylinder(c + (0, 0, r * 0.95), (0, 0, 1), r * 0.32, r * 0.16, 0.04, K["BRASS"], k=0.03)
    if fuse:
        a = c + np.array([0, 0, r * 1.1])
        pts = [a, a + (0.15, 0.05, 0.35), a + (0.4, -0.05, 0.55)]
        sc.chain(pts, [0.08] * 3, K["SOOT"], k=0.02)
        if lit:
            sc.sphere(pts[-1] + (0.08, 0, 0.06), 0.2, K["FLAME"], k=0.03, mat="glow")


def _volley_gun(sc, P0, d, u):
    """Hand-cranked four-barrel volley gun: barrels bound with iron bands and rope, a drum hopper on top, a crank
    on the left, the barrels' common muzzle ring cast as a dragon's open jaws."""
    d, u, v = frame(d, u)
    ax, I, W = (v, d), K["IRON"], K["WOOD"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 1.05, 0.27, 0.25, W, k=0.05)                                 # grip
    sc.box(P0 - d * 1.6 - u * 0.3, (0.32, 1.0, 0.5), 0.15, W, axes=ax, k=0.12)                     # stock
    sc.box(P0 + d * 0.8, (0.6, 1.2, 0.62), 0.14, I, axes=ax, k=0.05, sharp=1.0)                   # breech
    C = P0 + d * 0.4
    for a in (0.785, 2.356, 3.927, 5.498):
        o = (u * np.cos(a) + v * np.sin(a)) * 0.38
        sc.capsule(C + o + d * 1.5, C + o + d * 6.4, 0.2, None, I, k=0.03, sharp=1.0)
        sc.cylinder(C + o + d * 6.5, d, 0.13, 0.25, 0.02, None, op="s", k=0.02)
    for t in (2.2, 5.2):
        sc.cylinder(C + d * t, d, 0.68, 0.16, 0.05, K["IRON_DK"], k=0.04)
    sc.torus(C + d * 3.7, d, 0.62, 0.15, colour=K["ROPE"], k=0.03)
    sc.cylinder(C + d * 6.25, d, 0.72, 0.2, 0.06, K["IRON_DK"], k=0.04)                           # muzzle ring
    for a in np.linspace(0.2, 2 * np.pi, 8, endpoint=False):
        o = u * np.cos(a) + v * np.sin(a)
        sc.capsule(C + d * 6.3 + o * 0.7, C + d * 6.75 + o * 0.5, 0.1, 0.04, K["HORN"], k=0.02)   # fangs
    sc.cylinder(P0 + d * 1.0 + u * 1.0, v, 0.72, 0.34, 0.1, K["IRON_DK"], k=0.06)                # drum hopper
    sc.cylinder(P0 + d * 1.0 + u * 1.0 + v * 0.36, v, 0.4, 0.05, 0.02, K["BRASS"], k=0.02)
    q = P0 + d * 1.0 - v * 0.62
    sc.capsule(q + v * 0.35, q - v * 0.55, 0.13, None, I, k=0.02)                                  # crank axle
    sc.capsule(q - v * 0.55, q - v * 0.55 - u * 0.95, 0.11, None, I, k=0.02)                        # crank arm
    sc.capsule(q - v * 0.55 - u * 0.95, q - v * 1.25 - u * 0.95, 0.17, None, W, k=0.03)             # handle
    return q - v * 0.9 - u * 0.95  # handle centre (unscaled)


def dragon_flamer(sc, f, P0, d, u):
    """Lamp-oil flamer: a bellows-fed iron lance whose nozzle is a dragon's head, hose to a riveted tank on the
    back. Returns the nozzle tip (drawn at WS)."""
    d, u, v = frame(d, u)
    with wscaled(sc, P0, d, u):
        g = unit(u - d * 0.25)
        sc.capsule(P0 - u * 0.3, P0 - g * 1.05, 0.25, 0.23, K["WOOD_DK"], k=0.05)
        sc.capsule(P0 - d * 0.8, P0 + d * 4.6, 0.3, 0.24, K["IRON"], k=0.04, sharp=1.0)
        sc.capsule(P0 + d * 2.0 - u * 0.35, P0 + d * 2.0 - u * 1.0, 0.22, 0.2, K["WOOD_DK"], k=0.04)  # fore grip
        for t in (0.6, 3.2):
            sc.torus(P0 + d * t, d, 0.34, 0.09, colour=K["BRASS"], k=0.02)
        sc.cylinder(P0 + d * 1.2 + u * 0.45, u, 0.22, 0.18, 0.05, K["BRASS"], k=0.03)  # pilot lamp
        sc.sphere(P0 + d * 1.2 + u * 0.7, 0.17, K["FLAME"], k=0.02, mat="glow")
        dragon_snout(sc, P0 + d * 5.0, d, u, r=0.42, colour=K["IRON_DK"])
        tip = scaled_pt(P0, d, u, P0 + d * 5.8)
    return tip


def oil_tank(sc, f, hose_to):
    """Riveted lamp-oil tank and a squeeze bellows on the back; hose looping round to hose_to."""
    b = f.t(0, 2.6, 21.0)
    ax = (rot(f, (1, 0, 0)), rot(f, (0, 1, 0)))
    sc.capsule(b - (0, 0, 1.9), b + (0, 0, 1.9), 1.35, None, K["IRON"], k=0.1)
    sc.sphere(b + (0, 0, 2.0), 0.9, K["IRON"], k=0.4)
    for z in (-1.2, 0.0, 1.2):
        sc.torus(b + (0, 0, z), (0, 0, 1), 1.38, 0.1, colour=K["IRON_DK"], k=0.03)
    out = unit(rot(f, (0, 1, 0)))
    q = sc.surface(b + out * 3 + (0, 0, 0.3), -out, reach=3)
    if q is not None:
        dragon_eye(sc, q, out, (0, 0, 1), s=1.3)
    bl = b + rot(f, (-1.6, 0.4, -1.4))  # bellows on the right side
    sc.box(bl, (0.25, 0.9, 1.1), 0.15, K["LEATHER"], axes=ax, k=0.1)
    for s_ in (-1, 1):
        sc.box(bl + rot(f, (s_ * 0.3, 0, 0)), (0.06, 1.0, 1.2), 0.04, K["WOOD"], axes=ax, k=0.03)
    for s_ in (-1, 1):  # straps over the shoulders
        sh = f.J["shoulder" + (L if s_ > 0 else R)]
        sc.chain([b + rot(f, (s_ * 0.9, -0.9, 1.8)), sh + (0, 0, 0.95), sh + rot(f, (-s_ * 0.3, -1.3, -1.6))],
                 [0.16, 0.16, 0.16], K["LEATHER_DK"], k=0.06)
    a = b + rot(f, (0.9, 0.5, -1.9))
    mid = a + rot(f, (0.9, -1.2, -2.0))
    sc.chain([a, mid, (mid + hose_to) / 2 + np.array([0, 0, -1.0]), hose_to], [0.26, 0.26, 0.26, 0.24],
             K["LEATHER_DK"], k=0.1, noise=(0.03, 8, 2))


def lantern(sc, top, s=1.0, lit=True):
    """Hand lantern hanging from `top` on a short chain."""
    sc.capsule(top, top + (0, 0, -0.8 * s), 0.15, None, K["IRON"], k=0.03)
    lc = top + np.array([0, 0, -1.9 * s])
    for z in (0.95, -0.95):
        sc.cylinder(lc + (0, 0, z * s), (0, 0, 1), 0.68 * s, 0.12 * s, 0.05, K["IRON"], k=0.04)
    sc.cylinder(lc, (0, 0, 1), 0.52 * s, 0.85 * s, 0.1, K["FLAME"] if lit else K["WAX"], k=0.05,
                mat="glow" if lit else None)
    for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):
        o = np.array([0.62 * np.cos(a), 0.62 * np.sin(a), 0]) * s
        sc.capsule(lc + o - (0, 0, 0.95 * s), lc + o + (0, 0, 0.95 * s), 0.1, None, K["IRON"], k=0.03)
    sc.cone(lc[0], lc[1], lc[2] + 1.0 * s, lc[2] + 1.5 * s, 0.6 * s, 0.15 * s, K["IRON"], folds=0, famp=0, k=0.05)


def aim(f, yaw=0.0, pitch=0.0):
    """Forward along the twisted torso, turned further by yaw, pitched up by pitch."""
    a = f.twist + yaw
    return unit((np.sin(a), -np.cos(a), pitch))


# ---------------------------------------------------------------- the infantry
def kobold_rifleman(sc):
    """Scurrying forward bent low, tunnel musket held across the body at the port, head snapped round to look."""
    seed = 1
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, STRIDE, drop=1.4, lean=0.32, twist=0.35, turn=-0.45, tilt=0.12, kit=dict(satchel=True))
        d = unit(rot(f, (0.55, -1, 0.45)))
        u = unit(np.array([0, 0, 1.0]) - d * d[2])
        P0 = f.t(-0.9, -3.4, 18.4)
        hold(f, P0, d, u, fore=2.6, scale=WS, poleR=(-1, 0.4, -0.8), poleL=(0.8, -0.2, -1))
        musket(sc, P0, d, u, bayonet=True)
        uniform(sc, f)
        cap(sc, f, "candle", seed=seed)
    return finish(sc, f)


def kobold_kneeling(sc):
    """Down on one knee, musket shouldered, cheek to the stock, tail curled round for balance."""
    seed = 2
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.22, twist=-0.45, turn=-0.05, tilt=0.25, kneel=True,
                   kit=dict(pouches=3))
        P0, d, u = shouldered(f, aim(f, 0.1, 0.03))
        hold(f, P0, d, u, fore=2.8, scale=WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
        musket(sc, P0, d, u)
        uniform(sc, f)
        cap(sc, f, "lamp", seed=seed)
    return finish(sc, f)


def kobold_gunner(sc):
    """Volley-gunner braced against the kick, grinding the crank with one claw: four barrels in a fanged
    dragon-ring, the drum hopper rattling on top, spent paper cartridges tumbling."""
    seed = 3
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, BRACED, drop=1.0, lean=-0.12, twist=-0.35, turn=0.1, tilt=-0.05, build="muscular",
                   kit=dict(rope=False))
        d = aim(f, 0.1, 0.06)
        u = np.array([0, 0, 1.0])
        P0 = f.J["shoulderR"] + rot(f, (1.4, -3.4, -3.4))
        hold(f, P0, d, u, left=False, poleR=(-1, 0.5, -0.6))
        with wscaled(sc, P0, d, u):
            hnd = _volley_gun(sc, P0, d, u)
        H = scaled_pt(P0, d, u, hnd)
        dd, uu, vv = frame(d, u)
        hold_shaft(f, L, H, -vv, dd, pole=(1, -0.2, -1))
        star_burst(sc, scaled_pt(P0, d, u, P0 + d * 7.2 + u * 0.4), K["FLAME"], count=10, r_in=0.2, r_out=1.8,
                   rad=0.14, seed=seed, min_z=-0.8)
        uniform(sc, f)
        strap_a, strap_b = f.J["shoulderL"] + (0, 0, 0.9), scaled_pt(P0, d, u, P0 + d * 2.0 - u * 0.6)
        sc.chain([strap_a, f.t(-1.2, -2.2, 21.0), strap_b], [0.16] * 3, K["LEATHER_DK"], k=0.05)
        for i in range(4):  # paper cartridges tumbling
            p = f.t(-2.6 - 0.2 * i, -2.0, 15.0 - 2.2 * i)
            sc.capsule(p, p + (0.4, 0.1, -0.2), 0.16, None, K["WAX"], k=0.02)
        cap(sc, f, "candle", seed=seed, face="round")
    return finish(sc, f)


def kobold_officer(sc):
    """Tunnel-captain urging the warren on: cleaver flung up overhead, horse-pistol levelled, brass lamp-cap with a
    dragon crest, a red sash and a necklace of dragon teeth."""
    seed = 4
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, STRIDE, drop=0.9, lean=0.08, twist=-0.4, turn=0.15, tilt=-0.15, build="muscular",
                   kit=dict(pouches=2, rope=False, jerkin="#4a3020"))
        body_loop(sc, f, "#6a2a1e", r=0.32, side=1)  # sash
        h = unit((-0.55, 0.05, 1))
        hold_shaft(f, R, f.J["shoulderR"] + np.array([-1.6, -0.4, 4.6]), h, (1, -0.3, 0), pole=(-1, 0.3, -0.4))
        cleaver(sc, f.J["gripR"], h, (1, 0, 0.5), length=5.8)
        d = aim(f, 0.25, 0.0)
        place_hand(f, L, f.J["shoulderL"] + rot(f, (-0.6, -4.8, -0.9)), d, (0, 0, -1), "grip", pole=(1, 0.3, -0.5))
        pistol(sc, f.J["gripL"], -np.asarray(f.J["gripaxisL"]) if f.J["gripaxisL"][2] < 0 else f.J["gripaxisL"], d)
        uniform(sc, f)
        nk = f.J["neck"]
        for i, a in enumerate(np.linspace(-1.1, 1.1, 7)):  # necklace of dragon teeth
            p = nk + rot(f, (1.2 * np.sin(a), -1.1 * np.cos(a) + 0.1, -0.9 - 0.25 * np.cos(a)))
            sc.capsule(p, p + rot(f, (0, -0.15, -0.6)), 0.15, 0.05, K["HORN"], k=0.03)
        cap(sc, f, "lamp", crest=True, seed=seed, face="round")
    return finish(sc, f)


def kobold_sergeant(sc):
    """Warren-sergeant at a halt, a claw on the T-handle of his planted spade, lantern hoisted high to call the next
    file through, mouth wide on an order."""
    seed = 5
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, BRACED, drop=0.8, lean=0.05, twist=0.3, turn=-0.25, tilt=-0.2, build="muscular")
        g = f.J["shoulderR"] + rot(f, (-1.6, -2.4, -4.6))
        h = unit(g - np.array([g[0] - 1.4, g[1] - 2.2, 3.0])) * -1  # haft runs from the grip down to the ground
        top = g + np.array([0, 0, 0.35])
        place_hand(f, R, top, rot(f, (0.2, -1, 0)), (0, 0, -1), "grip", pole=(-1, 0.3, -0.5))
        bl = np.array([g[0] - 1.4, g[1] - 2.2, 4.2])
        hd = unit(bl - top)
        sc.capsule(top, bl - hd * 1.0, 0.28, 0.26, K["WOOD"], k=0.04, noise=(0.025, 7, 1))
        sc.box(top, (0.75, 0.2, 0.2), 0.08, K["WOOD_DK"], axes=(rot(f, (1, 0, 0)), unit(np.cross(rot(f, (1, 0, 0)), hd))), k=0.04)
        n_ = unit(np.cross(hd, (1, 0, 0)))
        s_ = np.cross(hd, n_)
        sc.capsule(bl - hd * 1.2, bl - hd * 0.3, 0.3, 0.26, K["IRON"], k=0.05)
        sc.box(bl + hd * 0.6, (1.05, 0.08, 1.2), 0.25, K["IRON"], axes=(s_, n_), k=0.08, sharp=1.0, mat="metal")
        place_hand(f, L, f.J["shoulderL"] + rot(f, (2.2, -1.6, 5.0)), (0, 0, 1), rot(f, (-1, 0, 0)), "grip",
                   pole=(1, 0.2, -0.3))
        lantern(sc, f.J["gripL"] + (0, 0, 0.15), s=1.8)  # a big storm lantern, held out clear of the shoulder
        uniform(sc, f)
        cap(sc, f, "candle", seed=seed, mouth="open")
    return finish(sc, f)


def kobold_sniper(sc):
    """Perched on a boulder, knees up, a long dragon-muzzled wall-gun with a brass spyglass laid along the knee;
    candle snuffed so it won't give the hide away."""
    seed = 6
    SIT = (((-3.8, -4.6, 9.4), (-5.2, -6.2, 4.1), (-0.6, -0.8, 0)), ((-0.2, -5.0, 9.6), (-1.2, -6.9, 4.1), (-0.3, -1, 0)))
    kb_base(sc, seed, timber=False)
    with sc.part("base"):
        sc.ellipsoid((0.2, 1.0, 3.4), (3.4, 3.0, 2.05), ROCK, k=0.3, sharp=0.7, noise=(0.08, 3.0, 0))
    with sc.scaled(KS):
        f = kobold(sc, seed, SIT, drop=10.3, lean=0.3, twist=-0.62, turn=0.05, tilt=0.25,
                   kit=dict(pouches=3, satchel=True))
        P0, d, u = shouldered(f, aim(f, 0.0, -0.02))
        hold(f, P0, d, u, fore=3.8, scale=WS, poleR=(-0.4, 0.2, -1), poleL=(0.5, -0.2, -1))
        musket(sc, P0, d, u, long=True)
        uniform(sc, f)
        cap(sc, f, "candle", seed=seed, lit=False)
    return finish(sc, f)


def kobold_scout(sc):
    """Tunnel-runner sprinting low, back foot kicked up, grapnel and line in one claw and a horse-pistol in the
    other, candle snuffed for the dark."""
    seed = 7
    RUN = (((-2.0, 2.4, 10.4), (-2.2, 5.8, 7.6), (-0.2, -0.4, -1)), ((2.0, -3.2, 10.8), (2.2, -3.8, 4.1), (0.2, -1, 0)))
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, RUN, drop=0.7, lean=0.42, twist=-0.3, turn=0.35, tilt=0.15, lifted=R,
                   kit=dict(pouches=2, rope=False, coil=False, flaps=False))
        d = aim(f, 0.0, -0.25)
        place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.6, -4.2, -2.6)), d, (0, 0, -1), "grip", pole=(-1, 0.4, -0.6))
        pistol(sc, f.J["gripR"], f.J["gripaxisR"] if f.J["gripaxisR"][2] > 0 else -np.asarray(f.J["gripaxisR"]), d)
        place_hand(f, L, f.J["shoulderL"] + rot(f, (1.6, 1.2, -4.8)), (0.2, 0.3, -1), (-1, 0, 0), "grip",
                   pole=(1, 0.5, 0))
        g = f.J["gripL"]
        GS = 1.9  # a big, heroic grapnel
        with sc.scaled(GS, pivot=g.copy()):
            sc.capsule(g + (0, 0, 0.7), g - (0, 0, 1.6), 0.18, None, K["IRON"], k=0.03)  # grapnel shank
            for a in np.linspace(0, 2 * np.pi, 3, endpoint=False):
                o = np.array([np.cos(a), np.sin(a), 0])
                sc.chain([g - (0, 0, 1.6), g - (0, 0, 1.9) + o * 0.9, g - (0, 0, 1.1) + o * 1.25], [0.16, 0.13, 0.07],
                         K["IRON"], k=0.04)
            sc.torus(g + (0, 0, 0.9), (1, 0, 0), 0.3, 0.09, colour=K["IRON"], k=0.02)
        top = g + np.array([0, 0, 0.9 * GS])
        pts = [top + (0.1, 0.3, 0.3), f.t(2.6, 0.6, 17.0) + (0.6, 0.3, 0), f.t(2.0, 1.6, 15.8)]
        sc.chain([top] + pts, [0.13] * 4, K["ROPE"], k=0.06)  # line back to the belt coil
        rope_coil(sc, f.t(2.3, 1.4, 16.0), (1, 0.2, 0), R_=1.15, r=0.2, turns=4)
        uniform(sc, f, pad=True)
        cap(sc, f, "candle", seed=seed, lit=False)
    return finish(sc, f)


def kobold_medic(sc):
    """Warren bone-setter: bandage wound round the brow, a pair of oversized iron tooth-pullers raised in one claw,
    a stoppered jar of leeches in the other, a canvas satchel of rags and splints."""
    seed = 8
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, IDLE, drop=0.9, lean=0.25, twist=0.3, turn=-0.3, tilt=0.15,
                   kit=dict(pouches=3, rope=False, satchel=False))
        h = unit(rot(f, (-0.2, -0.5, 1)))
        hold_shaft(f, R, f.J["shoulderR"] + rot(f, (-1.0, -2.8, 1.2)), h, rot(f, (1, -0.2, 0)), pole=(-1, 0.3, -0.7))
        g = f.J["gripR"]
        b = unit(rot(f, (1, 0, 0)))
        for s_ in (-1, 1):  # huge tooth-pullers: two handles, jaws parted
            sc.chain([g - h * 1.6 + b * s_ * 0.2, g + h * 1.4 + b * s_ * 0.25, g + h * 2.8 + b * s_ * 0.8,
                      g + h * 4.2 + b * s_ * 0.45], [0.26, 0.26, 0.3, 0.2], K["IRON"], k=0.05)
        sc.sphere(g + h * 1.55, 0.38, K["IRON_LT"], k=0.03)  # pivot rivet
        place_hand(f, L, f.J["shoulderL"] + rot(f, (0.6, -3.2, -2.4)), rot(f, (-0.3, -1, 0.2)), (0, 0, 1), "open",
                   pole=(1, 0.2, -0.8))
        jc = f.J["gripL"] + np.array([0, 0, 1.25])  # a big leech jar balanced on the open claw
        sc.material("clear", "#cfd8c8")
        sc.capsule(jc - (0, 0, 0.85), jc + (0, 0, 1.0), 1.3, None, "#cfd8c8", k=0.05, mat="clear")  # jar
        sc.cylinder(jc + (0, 0, 1.75), (0, 0, 1), 0.95, 0.4, 0.12, K["WOOD"], k=0.05)  # cork
        for i in range(5):
            a = i * 1.6
            sc.ellipsoid(jc + (0.75 * np.cos(a), 0.75 * np.sin(a), -0.7 + 0.4 * i), (0.3, 0.3, 0.65), "#2a2420",
                         k=0.05)
        uniform(sc, f, pad=False, bracers=True)
        # the medic's pauldron: the usual shoulder shell, but bone-white with a magenta cross
        WH, MAG = "#ecebe4", "#c8287a"
        sh = f.J["shoulderL"]
        a = unit(f.J["elbowL"] - sh)
        pc = sh + a * 0.35 + np.array([0.15, 0, 0.45])
        nrm = unit(a * -0.35 + np.array([0.25, 0, 1.0]))
        sc.ellipsoid(pc, (1.5, 1.55, 1.3), WH, shell=0.2, k=0.1, sharp=0.95, clip=(-nrm, pc - nrm * 0.15), clipk=0.05)
        sc.ellipsoid(pc - nrm * 0.1, (1.2, 1.25, 0.95), WH, k=0.2)
        out = unit(np.array([0.4, -0.2, 1.0]))  # the cross sits on the crown of the pauldron, seen from above
        q = sc.surface(pc + out * 3, -out, reach=3.5)
        if q is not None:
            up_ = unit(np.array([0, -1.0, 0]) - out * out[1])
            ac = unit(np.cross(up_, out))
            with sc.detail(0.07):  # crisp arms: coarse samples smeared the cross into a blot on the curved crown
                sc.box(q, (0.62, 0.2, 0.12), 0.04, MAG, axes=(ac, up_), k=0.02, sharp=1.0)
                sc.box(q, (0.2, 0.62, 0.12), 0.04, MAG, axes=(ac, up_), k=0.02, sharp=1.0)
        sat = f.J["hipR"] + np.array([-1.9, 0.2, -0.4])  # medic satchel with a bone-white rag band
        sat = sat + np.array([-0.4, 0, 0])
        sc.box(sat, (1.2, 2.1, 1.75), 0.4, K["CANVAS"], k=0.12)
        sc.box(sat + (0, 0, 1.6), (1.3, 2.2, 0.24), 0.15, K["LEATHER"], k=0.06)
        sc.box(sat - (1.21, 0, 0), (0.08, 1.7, 0.5), 0.04, BONE, k=0.02)
        for i in range(3):  # splints poking out
            sc.capsule(sat + (0.4 - 0.4 * i, 1.1, 1.3), sat + (0.3 - 0.4 * i, 1.9, 3.6), 0.18, None, K["WOOD"], k=0.03)
        sc.chain([sat + (0.2, -0.8, 1.0), f.J["shoulderL"] + (0, -0.6, 0.9), f.t(-1.0, 1.6, 22.0)], [0.15] * 3,
                 K["LEATHER_DK"], k=0.05)
        for sd in (R, L):  # bone-white bands on the upper arms
            sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
            sc.torus(sh + (el - sh) * 0.58, unit(el - sh), 0.92, 0.17, colour=BONE, k=0.05)
        F = cap(sc, f, None, seed=seed)
        with sc.scaled(KH, pivot=f.J["neck"]):  # rag bandage round the brow, tails at the back
            # laid on the skull, probed all the way round: high over the brow ridges at the front (clear of the
            # eyes and the snout), dipping to the nape at the back where it is knotted
            hc = F(0, -0.25, 0.75)
            bn = F.d(0, -0.35, 1)
            a2 = unit(np.cross(bn, F.r))
            ring = []
            for a in np.linspace(0, 2 * np.pi, 25):
                dv = F.r * np.cos(a) + a2 * np.sin(a)
                q = hprobe(sc, f, hc + dv * 3.0, -dv, 3.0)
                if q is not None:
                    ring.append(q + dv * 0.1)
            sc.chain(ring, [0.2] * len(ring), BONE, k=0.08, noise=(0.03, 7, 2))
            q = hprobe(sc, f, hc - a2 * 3.0, a2, 3.0)
            kn = (q if q is not None else F(0, -1.9, 0.5)) - a2 * 0.15 + F.r * 0.3
            sc.sphere(kn, 0.3, BONE, k=0.08)
            for s_ in (-1, 1):
                sc.chain([kn, kn + F.d(s_ * 0.3, -1, -0.6) * 0.9, kn + F.d(s_ * 0.5, -1, -1.2) * 1.6], [0.2, 0.17, 0.12],
                         BONE, k=0.05)
    return finish(sc, f)


def kobold_radio(sc):
    """Signaller: a big wood-and-brass field radio set on its back (dials, a crank dynamo, a tall whip aerial with
    a pennant), the handset clamped to the side of its head on a coiled cord, bawling into the mouthpiece."""
    seed = 9
    kb_base(sc, seed)
    HS = "#2a2622"
    with sc.scaled(KS):
        f = kobold(sc, seed, STRIDE, drop=1.0, lean=0.12, twist=0.25, turn=-0.25, tilt=0.0,
                   kit=dict(pouches=2, rope=False))
        F0 = head_frame(f)
        nk = f.J["neck"]
        W = lambda p: nk + KH * (np.asarray(p, float) - nk)  # noqa: E731
        cap(sc, f, "lamp", seed=seed, mouth="open")  # head first, so the grin's probes never hit the handset
        # the handset beside the right of the face: earpiece at the ear frill, mouthpiece by the mouth corner
        ear = W(F0(1.75, -0.35, 0.25))
        mth = W(F0(1.5, 1.35, -0.85))
        out = unit(W(F0(1, 0, 0)) - W(F0(0, 0, 0)))
        bar = unit(mth - ear)
        e0, m0 = ear + out * 0.35, mth + out * 0.45
        mid = (e0 + m0) / 2 + out * 0.35
        sc.chain([e0, mid, m0], [0.36, 0.34, 0.36], HS, k=0.08)
        sc.cylinder(e0 - out * 0.05, out, 0.78, 0.32, 0.12, HS, k=0.06)                   # earpiece cup
        sc.cylinder(e0 - out * 0.3, out, 0.55, 0.08, 0.03, K["BRASS"], k=0.03)
        mn = unit(-out + bar * 0.5)
        sc.cylinder(m0 + mn * 0.2, mn, 0.72, 0.3, 0.12, HS, k=0.06)                       # mouthpiece
        sc.cylinder(m0 + mn * 0.48, mn, 0.5, 0.06, 0.03, K["BRASS"], k=0.03)
        sc.box(mid + out * 0.2, (0.22, 0.12, 0.3), 0.06, K["BRASS"], axes=(bar, out), k=0.03)  # press-to-talk
        hold_shaft(f, R, mid + out * 0.35, bar, -out, pole=(-1, 0.2, -1))
        # the radio set on the back
        b = f.t(0, 3.0, 20.6)
        X_, Y_ = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
        ax = (X_, Y_)
        sc.box(b, (2.0, 1.3, 2.5), 0.3, K["WOOD"], axes=ax, k=0.2)
        for z in (-1.9, 1.9):
            sc.box(b + (0, 0, z), (2.05, 1.35, 0.14), 0.05, K["IRON"], axes=ax, k=0.03)
        for sx in (-1, 1):  # brass corner straps
            sc.box(b + X_ * sx * 1.95, (0.12, 1.36, 2.4), 0.04, K["IRON"], axes=ax, k=0.03)
        fc = b + Y_ * 1.3  # dial panel facing back
        sc.box(fc, (1.6, 0.1, 1.6), 0.05, K["IRON_DK"], axes=ax, k=0.03)
        for i, (x, z, r_) in enumerate(((-0.8, 0.7, 0.55), (0.8, 0.7, 0.55), (0, -0.6, 0.7))):
            c = fc + X_ * x + np.array([0, 0, z]) + Y_ * 0.12
            sc.cylinder(c, Y_, r_, 0.08, 0.03, K["BRASS"], k=0.02)
            sc.cylinder(c + Y_ * 0.1, Y_, r_ * 0.8, 0.03, 0.01, "#d8c8a0", k=0.01)       # dial face
            sc.capsule(c + Y_ * 0.16, c + Y_ * 0.16 + (X_ * np.cos(1 + i) + np.array([0, 0, np.sin(1 + i)])) * r_ * 0.7,
                       0.06, None, K["PUPIL"], k=0.01)                                    # needle
        for x in (-1.0, -0.35, 0.35, 1.0):  # knobs
            sc.cylinder(fc + X_ * x + np.array([0, 0, -1.35]) + Y_ * 0.2, Y_, 0.18, 0.15, 0.05, K["IRON_LT"], k=0.02)
        cr = b + X_ * 2.05 + np.array([0, 0, -0.6])  # crank dynamo on the left side
        sc.cylinder(cr, X_, 0.8, 0.25, 0.08, K["IRON_DK"], k=0.04)
        sc.capsule(cr + X_ * 0.3, cr + X_ * 0.3 + np.array([0, 0, -1.1]) + Y_ * 0.3, 0.12, None, K["IRON"], k=0.02)
        sc.capsule(cr + X_ * 0.3 + np.array([0, 0, -1.1]) + Y_ * 0.3, cr + X_ * 0.9 + np.array([0, 0, -1.1]) + Y_ * 0.3,
                   0.17, None, K["WOOD"], k=0.03)
        hp_ = m0 - out * 0.1 - bar * 0.3  # coiled cord from the handset to the set
        side = b - X_ * 2.0 + np.array([0, 0, -0.8])
        pts = []
        u_, v_ = perp_frame(unit(side - hp_))
        for t in np.linspace(0, 1, 46):
            pts.append(hp_ + (side - hp_) * t - np.array([0, 0, 1.4 * np.sin(np.pi * t)])
                       + (u_ * np.cos(t * 9 * 2 * np.pi) + v_ * np.sin(t * 9 * 2 * np.pi)) * 0.22 * np.sin(np.pi * t) ** 0.3)
        sc.chain(pts, [0.09] * len(pts), HS, k=0.02)
        ab = b + X_ * 1.4 + Y_ * 0.6 + np.array([0, 0, 2.5])  # whip aerial and pennant
        top = ab + np.array([0.4, 0.8, 12.0])
        sc.cylinder(ab, (0, 0, 1), 0.35, 0.3, 0.06, K["IRON_DK"], k=0.03)
        sc.capsule(ab, top, 0.2, 0.1, K["IRON_LT"], k=0.03)
        sc.sphere(top, 0.3, K["BRASS"], k=0.03)
        for zz in (3.0, 6.5):
            sc.torus(ab + (top - ab) * (zz / 12.0), unit(top - ab), 0.25, 0.07, colour=K["BRASS"], k=0.02)
        fl = ab + (top - ab) * 0.82
        for i in range(4):
            t = i / 3
            sc.box(fl + np.array([0.15 + t * 0.3, 0.6 + t * 1.6, -0.6 - 0.25 * t * t]), (0.06, 0.6, 0.65 - 0.25 * t), 0.05,
                   "#6a2a1e", k=0.15)
        place_hand(f, L, f.J["shoulderL"] + rot(f, (0.9, -0.4, -4.9)), (0, 0, -1), (-1, 0, 0), "relaxed",
                   pole=(1, 0.3, -0.4))
        body_loop(sc, f, K["LEATHER_DK"], r=0.2, side=-1, amp=2.2)
        uniform(sc, f)
        q = sc.surface(b + X_ * -4 + np.array([0, 0, 0.8]), X_, reach=4)
        if q is not None:
            dragon_eye(sc, q, -X_, (0, 0, 1), s=1.2)
    return finish(sc, f)


def kobold_grenadier(sc):
    """Bomb-thrower mid-wind-up: a fizzing iron bomb cocked back behind the head, the other claw flung forward to
    aim, a bandolier of bombs and a smouldering slow-match at the belt."""
    seed = 10
    kb_base(sc, seed)
    THROW = (((-2.6, 2.6, 9.6), (-3.0, 5.4, 4.3), (-0.5, -1, 0.3)), ((2.4, -3.2, 9.8), (2.8, -4.4, 4.1), (0.3, -1, 0)))
    with sc.scaled(KS):
        f = kobold(sc, seed, THROW, drop=1.0, lean=-0.1, twist=-0.75, turn=0.6, tilt=-0.05, build="muscular",
                   kit=dict(pouches=2, rope=False))
        for i in range(5):  # bandolier of bombs
            q = sc.surface(f.t(-1.6 + 0.75 * i, -5, 19.2 + 0.85 * i), rot(f, (0, 1, 0)), reach=6)
            if q is not None:
                sc.sphere(q + rot(f, (0, -0.35, 0)), 0.45, K["IRON_DK"], k=0.05)
                sc.cylinder(q + rot(f, (0, -0.35, 0.45)), (0, 0, 1), 0.15, 0.08, 0.03, K["BRASS"], k=0.02)
        body_loop(sc, f, K["LEATHER_DK"], r=0.2, side=-1)
        sh = f.J["shoulderR"]
        place_hand(f, R, sh + np.array([0.4, 2.8, 2.9]), (0, -0.3, 1), (0, -1, 0), "fist", pole=(-0.6, 1, -0.6))
        place_hand(f, L, f.J["shoulderL"] + np.array([-0.6, -5.8, 1.6]), (-0.1, -1, 0.15), (0, 0, -1), "open",
                   pole=(1, 0, -1))
        g = f.J["gripR"]
        bomb(sc, g + np.array([0, 0.2, 0.55]), r=0.95)
        uniform(sc, f)
        m = f.J["hipR"] + np.array([-1.7, -0.6, -0.8])  # slow-match coil
        rope_coil(sc, m, (1, 0, 0), R_=0.6, r=0.14, turns=2)
        sc.sphere(m + np.array([0, -0.4, -0.85]), 0.17, K["FLAME_DK"], k=0.03, mat="glow")
        cap(sc, f, "candle", seed=seed, face="round")
    return finish(sc, f)


def kobold_shotgunner(sc):
    """Lunging round a corner, a brass blunderbuss with a fanged bell going off from the hip."""
    seed = 11
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, LUNGE, drop=1.8, lean=0.25, twist=-0.55, turn=0.1, tilt=0.15, build="muscular",
                   kit=dict(pouches=4))
        d = aim(f, 0.05, 0.08)
        u = np.array([0, 0, 1.0])
        P0 = f.J["shoulderR"] + rot(f, (1.3, -3.0, -3.0))
        hold(f, P0, d, u, fore=2.2, scale=WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
        with wscaled(sc, P0, d, u):
            _blunderbuss(sc, P0, d, u)
        tip = scaled_pt(P0, d, u, P0 + d * 4.7)
        star_burst(sc, tip + d * 0.6, K["FLAME"], count=12, r_in=0.3, r_out=2.2, rad=0.16, seed=seed, min_z=-0.9)
        sc.sphere(tip + d * 0.5, 0.55, "#fff1b8", k=0.05, mat="glow")
        uniform(sc, f)
        cap(sc, f, "lamp", seed=seed, mouth="snarl")
    return finish(sc, f)


def kobold_sword_pistol(sc):
    """Giving ground: weight back on the bent rear leg, notched cleaver up across the snout in a parry, the
    horse-pistol thrust out low in the other claw."""
    seed = 12
    BACKSTEP = (((-2.8, 0.8, 8.6), (-3.2, 4.8, 4.2), (-0.4, -1, 0)), ((2.0, -4.8, 9.6), (2.4, -6.6, 4.1), (0.2, -1, 0.2)))
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, BACKSTEP, drop=2.4, lean=-0.2, twist=-0.4, turn=0.3, tilt=-0.05,
                   kit=dict(pouches=3))
        h = unit((0.8, -0.2, 0.58))
        hold_shaft(f, R, f.J["shoulderR"] + rot(f, (-0.9, -5.2, 0.6)), h, (0, 1, -0.2), pole=(-1, 0.3, -0.6))
        cleaver(sc, f.J["gripR"], h, (-0.3, -0.2, 1), length=5.4)
        d = aim(f, 0.5, -0.05)
        place_hand(f, L, f.J["shoulderL"] + rot(f, (0.8, -4.8, -2.4)), d, (0, 0, -1), "grip", pole=(1, 0.3, -0.6))
        pistol(sc, f.J["gripL"], f.J["gripaxisL"] if f.J["gripaxisL"][2] > 0 else -np.asarray(f.J["gripaxisL"]), d)
        uniform(sc, f)
        cap(sc, f, "candle", seed=seed, face="round")
    return finish(sc, f)


def kobold_axe(sc):
    """Berserk tunnel-rat leaping into the charge, bloody-mouthed and shrieking, a mattock swung up overhead and
    a hatchet out wide in the other claw, cap lost, rope trailing."""
    seed = 13
    LEAP = (((-2.2, -2.6, 11.4), (-2.4, 0.2, 7.0), (-0.2, -1, -0.4)), ((2.2, -2.8, 9.8), (2.6, -3.4, 4.1), (0.2, -1, 0)))
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, LEAP, drop=0.6, lean=0.3, twist=0.4, turn=-0.2, tilt=-0.3, build="muscular", lifted=R,
                   kit=dict(pouches=2, coil=False))
        h = unit(rot(f, (0.3, 0.55, 0.8)))
        hold_shaft(f, R, f.J["shoulderR"] + rot(f, (-0.6, 0.4, 5.6)), h, rot(f, (1, -0.3, 0)), pole=(-1, 0.3, -0.2))
        top = pick(sc, f.J["gripR"], h, rot(f, (0, -1, 0.4)), length=7.6, below=1.6, w=3.0)
        hm = unit((1, -0.4, -0.3))
        hold_shaft(f, L, f.J["shoulderL"] + np.array([3.4, -2.4, -2.0]), hm, (0, 0.2, 1), pole=(0.4, 1, -0.8))
        gm = f.J["gripL"]
        sc.capsule(gm - hm * 1.0, gm + hm * 2.4, 0.24, 0.22, K["WOOD"], k=0.04)
        n = unit(np.cross(hm, (0, 0, 1)))
        hb = gm + hm * 2.3
        sc.box(hb - np.array([0, 0, 0.7]), (0.45, 0.08, 0.85), 0.05, K["IRON_LT"], axes=(hm, n), k=0.05, mat="metal")
        sc.capsule(hb + np.array([0, 0, 0.2]), hb - np.array([0, 0, 1.6]), 0.07, None, K["IRON"], k=0.03)
        rng = np.random.default_rng(seed)
        for i in range(8):  # blood on the blades
            sc.point(hb - np.array([rng.uniform(-0.3, 0.3), 0, rng.uniform(0.3, 1.4)]) + n * 0.1, K["BLOOD"], mat="gloss")
        uniform(sc, f)
        cap(sc, f, None, seed=seed, mouth="open", blood=True)
    return finish(sc, f)


def kobold_cursed_blade(sc):
    """Low side-lunge, tail lashing: a living sword grown into the kobold's bloodstream, black veins bursting from
    the scaled forearm into a fleshy hilt, the blade wavy and blood-red, toothed and spined with bone, dripping."""
    seed = 14
    SIDE = (((-4.6, -3.4, 9.0), (-5.4, -1.6, 4.1), (-0.5, -1, 0)), ((4.9, 0.8, 8.2), (8.0, 1.4, 4.0), (0.3, -1, 0)))
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, SIDE, drop=3.6, lean=0.3, twist=0.5, turn=-0.5, tilt=0.05, kit=dict(pouches=3))
        h = unit((-0.45, 0.4, 0.8))
        hold_shaft(f, R, f.J["shoulderR"] + np.array([-4.0, 1.6, 0.6]), h, (0, -0.6, -0.4), pole=(-0.4, 0.6, -1))
        g = f.J["gripR"]
        with sc.scaled(1.25, pivot=g):
            gc, s_ = mr.cursed_blade(sc, g, h, (0, -1, -0.3), L=7.0)
        place_hand(f, L, f.J["shoulderL"] + np.array([1.6, -4.4, 0.2]), (0.2, -1, 0.1), (0, 0, -1), "open",
                   pole=(1, 0.4, -1))
        uniform(sc, f, bracers=False)
        el, wr = f.J["elbowR"], f.J["wristR"]
        ends = []
        for k_, a0 in enumerate((-0.7, 0.0, 0.7)):
            path = [(t, a0 + 0.25 * np.sin(t * 9 + k_)) for t in np.linspace(-0.05, 0.85, 7)]
            q = mr.on_limb(sc, el, wr, path, mr.CURSE_DK, [0.16, 0.16, 0.15, 0.15, 0.15, 0.14, 0.14], sink=0.05)
            if q:
                ends.append(q[-1])
        top = unit(np.array([0, 0, 1.0]) - unit(wr - el) * unit(wr - el)[2])
        for i, q in enumerate(ends):
            tgt = (g - h * 0.6, gc, gc + s_ * 0.2)[i % 3]
            mid = (q + tgt) / 2 + top * 0.9
            sc.chain([q, mid, tgt], [0.17, 0.16, 0.15], mr.CURSE, k=0.05, mat="gloss")
        cap(sc, f, "candle", seed=seed, mouth="snarl", blood=True)
    with sc.part("base"):
        rng = np.random.default_rng(seed)
        for i in range(8):
            x, y = -4.5 + rng.uniform(-2.0, 2.0), 1.5 + rng.uniform(-2.5, 2.5)
            r = rng.uniform(0.3, 0.7)
            sc.ellipsoid((x, y, 3.12), (r, r * rng.uniform(0.5, 1.0), 0.1), mr.CURSE, k=0.05, mat="gloss")
    return finish(sc, f)


def kobold_psycho(sc):
    """Tunnel-touched psychic reeling back, claws dug into the sides of its skull, its candle burned down to a
    cold blue-white flame and psychic wisps boiling out of its eyes and from under its cap."""
    seed = 15
    STAGGER = (((-3.4, -0.6, 9.6), (-4.6, 0.6, 4.2), (-0.6, -1, 0)), ((1.6, -2.6, 9.2), (2.6, -1.2, 4.1), (0.5, -1, 0)))
    kb_base(sc, seed)
    sc.material("glow", *WISPS)
    with sc.scaled(KS):
        f = kobold(sc, seed, STAGGER, drop=1.2, lean=-0.2, twist=0.3, turn=-0.3, tilt=-0.35, kit=dict(pouches=2))
        F0 = head_frame(f)
        nk = f.J["neck"]
        W = lambda p: nk + KH * (np.asarray(p) - nk)  # noqa: E731
        for sd, x in ((R, -1), (L, 1)):
            side = W(F0(x * 1.9, -0.3, 0.2))
            n = unit(W(F0(0, -0.3, 0.2)) - side)
            fw = unit(W(F0(x * 1.0, 0.4, 2.0)) - W(F0(x * 1.0, 0, 0)))
            place_hand(f, sd, side - n * 0.35 + fw * 0.6, fw, n, "relaxed", pole=(x, -0.4, -0.6))
        uniform(sc, f)
        F = cap(sc, f, "candle", seed=seed, mouth="open", flame=WISPS[3])
        rng = np.random.default_rng(seed)
        hc = W(F.c)
        for i in range(9):  # wisps boiling out from under the cap rim and the eyes
            a = rng.uniform(0, 2 * np.pi)
            p0 = W(F(1.7 * np.cos(a), -0.3 + 1.8 * np.sin(a), 0.9))
            o = unit(p0 - hc)
            dd = unit(o + np.array([0, 0, rng.uniform(0.3, 1.0)]))
            wisp(sc, p0 - o * 0.2, p0 + dd * rng.uniform(2.0, 3.6), WISPS[i % 5], seed=150 + i, curl=0.5, r0=0.17,
                 r1=0.11)
        for x in (-1, 1):
            e = W(F(x * 0.86, 0.72, 0.38))
            dd = unit(W(F(x * 1.2, 2.0, 0.6)) - e)
            wisp(sc, e, e + dd * 2.6 + np.array([0, 0, 0.8]), WISPS[2], seed=170 + x, curl=0.35, r0=0.2, r1=0.1)
            sc.sphere(e + dd * 0.15, 0.33, WISPS[3], k=0.03, mat="glow")
    return finish(sc, f)


def kobold_ghillie(sc):
    """Prone in a scrape on an oversized base under a shag of cave-moss, sacking and rock-dust rags, the long
    dragon-muzzled wall-gun on a forked rest, candle snuffed, only the snout and eyes clear."""
    seed = 16
    STRIPS = ("#4e463a", "#5e5444", "#3e3a30", "#6a5e48", "#4a4a34", "#575040")
    MOSS = ("#4a5a2e", "#56662f", "#3e4e28")
    kb_base(sc, seed, radius=12.5, timber=False)
    a, yaw = 1.32, -0.75
    c_, s_ = np.cos(a), np.sin(a)
    Rm = np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]])
    q_pel = np.array([0, 0.1, 16.9])
    P = np.array([0, 1.0, 5.3])
    A_ = (np.eye(3) - Rm)[1:, 1:]
    pv = np.zeros(3)
    pv[1:] = np.linalg.solve(A_, (P - Rm @ q_pel)[1:])
    Wd = lambda p: pv + Rm @ (np.asarray(p, float) - pv)  # noqa: E731
    B = lambda p: pv + Rm.T @ (np.asarray(p, float) - pv)  # noqa: E731
    Bd = lambda v: Rm.T @ np.asarray(v, float)  # noqa: E731
    hR, hL = Wd((-1.2, 0.1, 16.3)), Wd((1.2, 0.1, 16.3))
    knR = hR + np.array([-3.8, 4.4, 0]); knR[2] = 4.0
    anR = knR + np.array([1.4, 4.8, 0]); anR[2] = 4.1
    knL = hL + np.array([1.8, 5.4, 0]); knL[2] = 4.0
    anL = knL + np.array([0.6, 5.0, 0]); anL[2] = 4.1
    toes_ = {R: unit((-0.5, 0.8, -0.2)), L: unit((0.5, 0.8, -0.2))}
    legs_ = ((B(knR), B(anR), Bd(toes_[R])), (B(knL), B(anL), Bd(toes_[L])))
    with sc.scaled(KS):
        with sc.rotated((0, 0, 1), yaw):
            with sc.rotated((1, 0, 0), a, pivot=pv):
                f = kobold(sc, seed, legs_, drop=0.0, lean=0.0, turn=-0.1, tilt=-1.15, grounded=False,
                           kit=dict(rope=False, coil=False, flaps=False, pouches=2), tail_dir=Bd((0.35, 1, -0.32)))
                for sd in (R, L):
                    free_foot(sc, f, sd, Bd(toes_[sd]))
                u_w = np.array([0, 0, 1.0])
                d_w = unit((0, -1, -0.02))
                butt = Wd(f.J["shoulderR"] + np.array([0.6, -0.8, -0.1])) + u_w * 0.4
                g_w = unit(u_w - d_w * 0.25)
                o = -d_w * 3.6 - u_w * 0.6 + g_w * 0.85
                G = butt - o * WS
                P0_w = G + g_w * 0.85
                P0, d, u = B(P0_w), Bd(d_w), Bd(u_w)
                hold(f, P0, d, u, fore=3.4, scale=WS, poleR=Bd((-1, 0.2, -1.2)), poleL=Bd((1, 0.2, -1.2)))
                musket(sc, P0, d, u, long=True)
                uniform(sc, f, pad=False)
                F = cap(sc, f, "candle", seed=seed, lit=False)
                for c, r in ((f.t(0, 0.9, 21.5), (2.7, 1.7, 3.6)), (f.t(0, 0.9, 17.2), (2.5, 1.6, 2.2))):  # shag mantle
                    sc.ellipsoid(c, r, STRIPS[5], k=0.4, sharp=0.8, noise=(0.15, 3.5, 1))
                nk = f.J["neck"]
                J = {k_: Wd(v_) for k_, v_ in f.J.items() if np.ndim(v_) == 1 and len(v_) == 3}
                J["headc"] = Wd(nk + KH * (F.c - nk))
                rest = Wd(scaled_pt(P0, d, u, P0 + d * 5.6))
            # forked rest stick under the barrel, planted in the floor
            for sx in (-1, 1):
                sc.capsule(rest - np.array([0, 0, 0.35]) + np.array([sx * 0.45, 0, 0.55]), rest - np.array([0, 0, 0.5]),
                           0.17, 0.17, K["WOOD_DK"], k=0.05)
            sc.capsule(rest - np.array([0, 0, 0.5]), np.array([rest[0], rest[1] + 0.3, 2.6]), 0.2, 0.18, K["WOOD_DK"],
                       k=0.05)
            rng = np.random.default_rng(seed)
            segs = [("pelvis", "neck", 1.9, 60), ("hipR", "kneeR", 1.1, 22), ("kneeR", "ankleR", 0.9, 14),
                    ("hipL", "kneeL", 1.1, 22), ("kneeL", "ankleL", 0.9, 14), ("shoulderR", "elbowR", 0.9, 10),
                    ("shoulderL", "elbowL", 0.9, 10)]
            for a_, b_, w_, n_ in segs:  # sacking and moss strips over everything that faces the roof
                for i in range(n_):
                    t = rng.uniform(-0.05, 1.0)
                    p = J[a_] + (J[b_] - J[a_]) * t + np.array([rng.uniform(-w_, w_), rng.uniform(-0.5, 0.5), 0])
                    q = sc.surface(p + np.array([0, 0, 4.5]), (0, 0, -1), reach=6)
                    if q is None or q[2] < 4.0:
                        continue
                    if np.linalg.norm(q - J["headc"]) < 3.0:
                        continue  # keep the face clear
                    bk = unit(np.array([rng.uniform(-0.6, 0.6), 1.0, 0]))
                    ln = rng.uniform(1.4, 2.6)
                    p2 = q + bk * ln + np.array([0, 0, -rng.uniform(0.3, 1.0)])
                    p2[2] = max(p2[2], 3.4)
                    sc.chain([q - np.array([0, 0, 0.14]), q + bk * ln * 0.5 + np.array([0, 0, 0.05]), p2],
                             [0.26, 0.21, 0.15], (STRIPS + MOSS)[i % 9], k=0.06)
            for i in range(10):  # moss pads and pebbles caught in the shag
                a_, b_ = (("pelvis", "neck"), ("hipL", "kneeL"), ("hipR", "kneeR"))[i % 3]
                p = J[a_] + (J[b_] - J[a_]) * rng.uniform(0.1, 0.9) + np.array([rng.uniform(-1, 1), 0, 0])
                q = sc.surface(p + np.array([0, 0, 4.5]), (0, 0, -1), reach=6)
                if q is not None and q[2] > 4.0:
                    sc.ellipsoid(q, (0.7, 0.55, 0.3), MOSS[i % 3], k=0.15, noise=(0.05, 8, 0))
                    if i % 2:
                        sc.ellipsoid(q + np.array([0.4, 0.2, 0.2]), (0.3, 0.25, 0.22), ROCK, k=0.08)
            # the whole kobold buried in one big clump of moss: lumpy mounds along the back and banked down both
            # flanks to the floor, so the body's outline melts into the ground (the face stays clear)
            clump = (("pelvis", "neck", 2.0, 7), ("hipR", "kneeR", 1.1, 3), ("hipL", "kneeL", 1.1, 3),
                     ("kneeR", "ankleR", 0.9, 2), ("kneeL", "ankleL", 0.9, 2), ("shoulderR", "elbowR", 0.9, 2),
                     ("shoulderL", "elbowL", 0.9, 2))
            for j, (a_, b_, w_, n_) in enumerate(clump):
                lat = unit(np.cross(J[b_] - J[a_], (0, 0, 1)))
                for i in range(n_):
                    p = J[a_] + (J[b_] - J[a_]) * (i + 0.5) / n_
                    if np.linalg.norm(p - J["headc"]) < 3.4:
                        continue
                    top = sc.surface(p + np.array([0, 0, 4.5]), (0, 0, -1), reach=6)
                    zt = top[2] if top is not None else p[2] + 0.8
                    for s in (-1, 0, 1):
                        c = p + lat * s * (w_ + 0.7)
                        if s == 0:
                            c[2], r = zt + 0.1, (w_ * 0.8 + 0.5, 1.2, 0.75)
                        else:
                            c[2], r = (zt + 2.6) / 2, (1.25, 1.35, (zt - 2.6) / 2 + 0.3)
                        sc.ellipsoid(c, r, (MOSS + STRIPS[:2])[(i + j + s) % 5], k=0.5, sharp=0.8,
                                     noise=(0.08, 6, 0))
                        if s and rng.uniform() < 0.6:  # tufts on the banks
                            sc.ellipsoid(c + lat * s * 0.6 + np.array([0, rng.uniform(-0.6, 0.6), r[2] * 0.7]),
                                         (0.5, 0.45, 0.4), MOSS[(i + 1) % 3], k=0.2, noise=(0.06, 8, 0))
    for k_, v_ in J.items():
        f.J[k_] = rot_point(v_, (0, 0, 1), yaw)
    hcw = f.J.pop("headc")
    for k_ in list(f.J):
        if np.ndim(f.J[k_]) == 1 and len(f.J[k_]) == 3 and "axis" not in k_ and not k_.startswith("foot"):
            f.J[k_] = np.array([0, 0, 3.0]) + KS * (f.J[k_] - np.array([0, 0, 3.0]))
    f.J["head"] = np.array([0, 0, 3.0]) + KS * (hcw - np.array([0, 0, 3.0]))
    return f


FIRE_MAGIC = ("#ff8a2a", "#ffc04a", "#ffe8a0")


def kobold_arcanist(sc):
    """Warren ember-mage leaning into a casting: a claw thrust out spewing a lopsided sheaf of dragonfire, the
    other gripping a crooked staff tipped with a glowing ore crystal; a string of crystal charms round the neck."""
    seed = 17
    kb_base(sc, seed)
    sc.material("glow", *FIRE_MAGIC)
    with sc.scaled(KS):
        f = kobold(sc, seed, LUNGE, drop=1.6, lean=0.28, twist=-0.45, turn=0.05, tilt=0.05,
                   kit=dict(pouches=4, rope=False, jerkin="#4e2e22"))
        d = aim(f, 0.25, 0.1)
        place_hand(f, R, f.J["shoulderR"] + rot(f, (0.6, -5.2, 0.4)), d, np.cross(d, (0, 0, 1)), "open",
                   pole=(-1, 0.2, -0.6))
        palm = f.J["gripR"]
        thrust_rays(sc, palm + d * 0.2, d, FIRE_MAGIC[0], count=9, length=4.5, spread=0.6, bias=(0.1, 0, 0.15),
                    rad=0.2, seed=seed)
        thrust_rays(sc, palm + d * 0.2, d, FIRE_MAGIC[1], count=6, length=3.0, spread=0.4, rad=0.15, seed=seed + 1)
        sc.sphere(palm + d * 0.5, 0.55, FIRE_MAGIC[2], k=0.1, mat="glow")
        h = unit((0.15, -0.1, 1))
        hold_shaft(f, L, f.J["shoulderL"] + rot(f, (1.6, -1.6, -3.0)), h, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.6))
        g = f.J["gripL"]
        rng = np.random.default_rng(seed)
        pts = [g - h * 8.0 + np.array([0, 0, 0]), g - h * 3.5 + rng.normal(0, 0.15, 3), g + rng.normal(0, 0.15, 3),
               g + h * 3.5 + rng.normal(0, 0.2, 3), g + h * 6.0 + np.array([0.4, 0, 0])]
        pts[0][2] = 3.2
        sc.chain(pts, [0.3, 0.3, 0.28, 0.28, 0.32], K["WOOD_DK"], k=0.1, noise=(0.04, 6, 1))
        tip = pts[-1]
        for a in np.linspace(0, 2 * np.pi, 3, endpoint=False):  # claw prongs gripping the crystal
            o = np.array([np.cos(a), np.sin(a), 0])
            sc.chain([tip, tip + o * 0.6 + (0, 0, 0.5), tip + o * 0.35 + (0, 0, 1.4)], [0.16, 0.12, 0.06], K["WOOD_DK"],
                     k=0.05)
        sc.octa(tip + (0, 0, 0.9), 0.55, 2.0, FIRE_MAGIC[1], k=0.04, mat="glow")
        uniform(sc, f)
        nk = f.J["neck"]
        for i, a in enumerate(np.linspace(-1.0, 1.0, 5)):  # crystal charms
            p = nk + rot(f, (1.2 * np.sin(a), -1.1 * np.cos(a) + 0.1, -0.9 - 0.25 * np.cos(a)))
            sc.octa(p + rot(f, (0, -0.15, -0.35)), 0.2, 1.8, (K["ORE"], "#7a9aa0")[i % 2], k=0.03)
        sc.torus(nk + rot(f, (0, 0, -0.75)), unit(rot(f, (0, 0.3, 1))), 1.2, 0.07, Rv=1.15, colour=K["LEATHER_DK"], k=0.03)
        F = cap(sc, f, None, seed=seed, mouth="open")
        with sc.scaled(KH, pivot=f.J["neck"]):  # ember-scarred hood of leather over the skull
            hn = F.u
            sc.ellipsoid(F(0, -0.45, 0.45), (1.75, 1.9, 1.65), "#4e2e22", axes=(F.r, F.f), shell=0.15, k=0.15,
                         clip=(F.d(0, 0.55, -1), F(0, 0, 0.9)), clipk=0.08)
            sc.cone(*F(0, -1.0, 0)[:2], F(0, -1.0, -1.6)[2], F(0, -1.0, 0.3)[2], 1.9, 1.5, "#4e2e22", folds=5, famp=0.15,
                    shell=0.15, k=0.2, clip=(F.f, F(0, -0.2, 0)))  # cowl over the nape
    return finish(sc, f)


def brazier(sc, hand, bottom):
    """Iron fire-pot on three chains, cast as a dragon's head with coals glowing in its jaws; smoke trailing."""
    hand, bottom = np.asarray(hand, float), np.asarray(bottom, float)
    d = unit(bottom - hand)
    u, v = perp_frame(d)
    top = bottom - d * 0.75
    for i in range(3):
        a = i * 2 * np.pi / 3
        sc.capsule(hand, top + (u * np.cos(a) + v * np.sin(a)) * 0.55, 0.08, None, K["IRON_DK"], k=0.02)
    sc.ellipsoid(bottom, (0.9, 0.9, 0.95), K["IRON"], axes=(u, v), k=0.1)
    sc.cylinder(top, d, 0.62, 0.12, 0.05, K["IRON_DK"], k=0.04)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        sc.sphere(bottom + (u * np.cos(a) + v * np.sin(a)) * 0.86, 0.2, None, op="s", k=0.02)
    sc.sphere(bottom, 0.6, K["FLAME_DK"], k=0.05, mat="glow")
    p = top
    pts = [p]
    for i in range(4):
        p = p + (0.35 * np.sin(i), 0.8, 0.75)
        pts.append(p)
    sc.chain(pts, [0.3, 0.45, 0.6, 0.75, 0.85], "#7a7470", k=0.3, noise=(0.1, 3, 0))


def kobold_chaplain(sc):
    """Priest of the Sleeping Wyrm: a long ochre tabard with the dragon-eye, a horned skull-mask of a drakeling
    pushed up on the brow, a fire-pot swung on chains and a claw raised in benediction; holy light streams from its
    eyes."""
    seed = 18
    kb_base(sc, seed)
    TAB = "#7a5a2a"
    with sc.scaled(KS):
        f = kobold(sc, seed, STRIDE, drop=0.8, lean=0.05, twist=0.25, turn=-0.15, tilt=-0.2,
                   kit=dict(pouches=2, rope=False, flaps=False))
        c = f.t(0, 0, 17.4)
        for side_ in (-1, 1):  # tabard front and back hanging from the belt to the shins
            n_ = np.array([0, side_, 0.0])
            top = f.t(0, side_ * 1.55, 23.2)
            sc.box(top + np.array([0, side_ * 0.15, -4.6]), (1.35, 0.14, 5.0), 0.2, TAB,
                   axes=((1, 0, 0), unit((0, side_, -0.06 * side_))), k=0.3, noise=(0.02, 5, 0))
        q = sc.surface(f.t(0, -5, 18.2), (0, 1, 0), reach=6)
        if q is not None:
            dragon_eye(sc, q, (0, -1, 0), (0, 0, 1), s=1.6)
        place_hand(f, L, f.J["shoulderL"] + rot(f, (0.8, -2.6, 3.2)), (0, -0.2, 1), (0, -1, 0), "open", pole=(1, 0.3, -0.6))
        place_hand(f, R, f.J["shoulderR"] + rot(f, (-1.6, -2.4, -2.6)), (0, -0.3, -1), (1, 0, 0), "fist",
                   pole=(-1, 0.2, -0.6))
        g = f.J["gripR"]
        brazier(sc, g, g + np.array([-1.0, -1.4, -3.4]))
        uniform(sc, f)
        F = cap(sc, f, None, seed=seed, mouth="closed")
        with sc.scaled(KH, pivot=f.J["neck"]):  # drakeling skull-mask pushed up on the brow
            c = F(0, 0.1, 1.55)
            sc.ellipsoid(c, (1.2, 1.5, 0.6), BONE, axes=(F.r, F.d(0, 1, 0.5)), k=0.15)
            sc.ellipsoid(c + F.d(0, 1, 0.3) * 1.4, (0.7, 1.0, 0.4), BONE, axes=(F.r, F.d(0, 1, 0.3)), k=0.15)
            for x in (-1, 1):
                sc.sphere(c + F.r * x * 0.55 + F.d(0, 0.6, 0.6) * 0.5, 0.26, "#2a1e16", k=0.03)
                sc.chain([c + F.r * x * 0.8 - F.f * 0.4, c + F.r * x * 1.3 - F.f * 1.4 + F.u * 0.6,
                          c + F.r * x * 1.2 - F.f * 2.4 + F.u * 0.4], [0.25, 0.18, 0.07], K["HORN"], k=0.06)
            # faith magic: the Wyrm's holy light blazing from both eyes, a short sheaf of rays streaming forward
            from specialists import HOLY, HOLY_LT
            sc.material("glow", HOLY, HOLY_LT)
            rng = np.random.default_rng(seed)
            for x in (-1, 1):
                e = F(x * 0.86, 0.72, 0.38)
                sc.sphere(e + F.d(x * 0.3, 1, 0.05) * 0.08, 0.34, HOLY_LT, k=0.02, mat="glow")
                for j, (dx, dz) in enumerate(((0.15, 0.35), (0.45, 0.1), (0.25, -0.2), (0.6, 0.45), (0.0, 0.05))):
                    dr = unit(F.d(x * dx, 1, dz))
                    ln = (1.6, 2.3, 1.4, 1.2, 2.6)[j] * rng.uniform(0.9, 1.1)
                    p0 = e + dr * 0.15
                    sc.capsule(p0, p0 + dr * ln, 0.17 if j != 4 else 0.2, 0.06, HOLY if j % 2 else HOLY_LT, k=0.05,
                               sharp=0.9, mat="glow")
    return finish(sc, f)


def kobold_bard(sc):
    """War-drummer of the warren: an iron cook-pot kettle-drum skinned in hide slung on the belly, beating it
    with two thigh-bone sticks, singing, tail up."""
    seed = 19
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, BRACED, drop=1.2, lean=-0.05, twist=-0.2, turn=0.2, tilt=-0.25,
                   kit=dict(pouches=2, rope=False))
        dc = f.t(0, -3.3, 17.6)
        sc.ellipsoid(dc - np.array([0, 0, 0.5]), (2.2, 2.0, 1.5), K["IRON"], k=0.15,
                     clip=((0, 0, 1), dc + (0, 0, 0.3)), clipk=0.05)
        sc.cylinder(dc + (0, 0, 0.35), (0, 0, 1), 2.15, 0.1, 0.05, "#b89a6a", k=0.05)  # hide head
        sc.torus(dc + (0, 0, 0.35), (0, 0, 1), 2.2, 0.15, colour=K["LEATHER_DK"], k=0.04)
        for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):  # lacing
            p = dc + np.array([2.15 * np.cos(a), 1.95 * np.sin(a), 0.2])
            sc.capsule(p, p + np.array([0.25 * np.cos(a), 0.25 * np.sin(a), -1.2]), 0.08, None, K["ROPE"], k=0.02)
        q = sc.surface(dc + np.array([0, -5, -0.6]), (0, 1, 0), reach=5)
        if q is not None:
            dragon_eye(sc, q, (0, -1, 0), (0, 0, 1), s=1.3)
        for s_ in (-1, 1):  # drum straps up to the shoulders
            sc.chain([dc + np.array([s_ * 2.0, 0.6, 0.3]), f.J["shoulder" + (L if s_ > 0 else R)] + np.array([0, -0.3, 0.9])],
                     [0.15, 0.15], K["LEATHER_DK"], k=0.05)
        hi = f.J["shoulderR"] + rot(f, (-0.4, -2.2, 3.0))
        place_hand(f, R, hi, rot(f, (0.3, -0.4, 0.6)), (1, 0, 0), "grip", pole=(-1, 0.2, -0.3))
        place_hand(f, L, dc + np.array([1.2, -0.4, 2.0]), rot(f, (-0.3, -0.6, -0.4)), (-1, 0, 0), "grip",
                   pole=(1, 0.2, -0.8))
        for sd, tgt in ((R, None), (L, dc + np.array([0.6, -0.6, 0.45]))):
            g, ax = f.J["grip" + sd], unit(f.J["gripaxis" + sd])
            end = g + ax * 3.0 if tgt is None else tgt
            sc.capsule(g - unit(end - g) * 0.6, end, 0.18, 0.16, BONE, k=0.04)
            sc.sphere(end, 0.32, BONE, k=0.05)
            sc.sphere(g - unit(end - g) * 0.7, 0.28, BONE, k=0.05)
        uniform(sc, f)
        cap(sc, f, "candle", seed=seed, mouth="open")
    return finish(sc, f)


def kobold_druid(sc):
    """Cave-druid overgrown by the deep fungus: shelf-mushrooms and pale caps sprouting from its shoulders, arms
    and skull, glowing spore-lamps on the stalks, leaning on a giant mushroom-stalk staff, spores drifting."""
    seed = 20
    kb_base(sc, seed, ore=False)
    CAP, STEM, GLOW = "#8a6a4a", "#d8ccaa", "#9cffd0"
    sc.material("glow", GLOW)
    rng = np.random.default_rng(seed)
    with sc.part("base"):
        for i in range(5):
            a_ = rng.uniform(0, 2 * np.pi); r_ = rng.uniform(5.5, 8.5)
            x, y, h = r_ * np.cos(a_), r_ * np.sin(a_), rng.uniform(0.6, 1.4)
            sc.capsule((x, y, 2.9), (x, y, 3.0 + h), 0.22, 0.18, STEM, k=0.1)
            sc.ellipsoid((x, y, 3.05 + h), (0.6 * h, 0.6 * h, 0.3), (CAP, GLOW)[i % 2], k=0.1,
                         mat="glow" if i % 2 else None, clip=((0, 0, -1), (x, y, 3.0 + h)))
    with sc.scaled(KS):
        f = kobold(sc, seed, IDLE, drop=1.4, lean=0.35, twist=0.2, turn=-0.3, tilt=0.2, build="avg",
                   kit=dict(pouches=2, rope=False, jerkin="#4a3a2a"))
        h = unit((0.05, -0.15, 1))
        hold_shaft(f, R, f.J["shoulderR"] + rot(f, (-1.2, -2.6, -0.8)), h, (1, 0, 0), pole=(-1, 0.3, -0.6))
        g = f.J["gripR"]
        bot = g - h * (g[2] - 3.1) / h[2]
        top = g + h * 5.0
        sc.chain([bot, (bot + g) / 2 + np.array([0.2, 0, 0]), g, top], [0.42, 0.38, 0.35, 0.4], STEM, k=0.12,
                 noise=(0.03, 6, 1))
        sc.ellipsoid(top + (0, 0, 0.6), (1.9, 1.9, 0.9), CAP, k=0.12, clip=((0, 0, -1), top + (0, 0, 0.3)))
        sc.ellipsoid(top + (0, 0, 0.25), (1.75, 1.75, 0.15), STEM, k=0.05)
        for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
            sc.sphere(top + np.array([1.4 * np.cos(a), 1.4 * np.sin(a), 0.85]), 0.22, GLOW, k=0.05, mat="glow")
        place_hand(f, L, f.J["shoulderL"] + rot(f, (0.6, -3.4, -1.8)), rot(f, (0.2, -1, 0.3)), (0, 0, 1), "open",
                   pole=(1, 0.2, -0.8))
        palm = f.J["gripL"]
        for i in range(7):  # drifting spores over the open palm
            sc.sphere(palm + np.array([rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.4), 0.6 + i * 0.35]),
                      rng.uniform(0.12, 0.2), GLOW, k=0.02, mat="glow")
        uniform(sc, f, bracers=False)
        for sd in (R, L):  # bracket fungi up the arms and shoulders
            sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
            for t in (0.15, 0.55):
                c = sh + (el - sh) * t
                out = unit(np.array([sgn(sd), -0.3, 0.6]))
                q = sc.surface(c + out * 3, -out, reach=3.5)
                if q is not None:
                    sc.ellipsoid(q + out * 0.15, (0.75, 0.75, 0.18), CAP, k=0.1)
                    sc.ellipsoid(q + out * 0.1 - np.array([0, 0, 0.12]), (0.7, 0.7, 0.08), STEM, k=0.05)
        F = cap(sc, f, None, seed=seed, mouth="closed")
        with sc.scaled(KH, pivot=f.J["neck"]):  # caps sprouting from the skull
            for i, (x, y) in enumerate(((0.6, -0.5), (-0.7, -0.9), (0.1, -1.5), (-0.2, 0.1))):
                q = hprobe(sc, f, F(x, y, 4), -F.u, 4)
                if q is not None:
                    hgt = (0.9, 0.7, 0.6, 0.5)[i]
                    sc.capsule(q - F.u * 0.1, q + F.u * hgt, 0.16, 0.14, STEM, k=0.06)
                    sc.ellipsoid(q + F.u * (hgt + 0.1), (0.55, 0.55, 0.28), (CAP, GLOW)[i % 2], axes=(F.r, F.f), k=0.06,
                                 mat="glow" if i % 2 else None, clip=(-F.u, q + F.u * (hgt - 0.05)))
    return finish(sc, f)


def kobold_martial(sc):
    """Tail-fighter: empty-clawed in a low spinning sweep, one leg whipped out with the tail, claws raised in
    guard; the pick stowed across the back."""
    seed = 21
    SWEEP = (((-3.6, -1.4, 6.8), (-6.8, -2.6, 4.0), (-0.9, -0.3, 0)), ((2.4, -2.0, 8.4), (2.6, 0.2, 4.1), (0.3, -1, 0)))
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, SWEEP, drop=3.8, lean=0.35, twist=0.5, turn=-0.6, tilt=0.1, build="muscular",
                   kit=dict(pouches=3, rope=False))
        place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.8, -3.6, 1.0)), rot(f, (0.2, -0.3, 1)), (0.6, -0.6, 0), "open",
                   pole=(-1, 0.2, -0.6))
        place_hand(f, L, f.J["shoulderL"] + rot(f, (-0.6, -3.0, -0.8)), rot(f, (-0.3, -1, 0.2)), (-0.6, 0, 1), "fist",
                   pole=(1, 0.2, -0.8))
        b = f.t(0, 2.3, 20.8)  # pick slung across the back
        d = unit(rot(f, (1, 0.15, 0.9)))
        pick(sc, b - d * 3.0, d, rot(f, (0, 1, -0.3)), length=7.0, below=0.0, w=2.6)
        body_loop(sc, f, K["LEATHER_DK"], r=0.17, side=1, amp=2.4)
        uniform(sc, f)
        cap(sc, f, "candle", seed=seed, mouth="snarl")
    return finish(sc, f)


def kobold_bearer(sc):
    """Standard bearer of the warren holding up a huge war-banner: a broad scorched-leather hide on a crossbar
    under a horned drake skull, the great dragon-eye and claw-marks painted across it, candles burning on the bar,
    tails of rope and trophy teeth hanging."""
    seed = 22
    kb_base(sc, seed)
    HIDE, HIDE_DK = "#7a4a2a", "#5a341e"
    with sc.scaled(KS):
        f = kobold(sc, seed, STRIDE, drop=0.9, lean=0.0, twist=0.2, turn=-0.2, tilt=-0.2, build="muscular",
                   kit=dict(pouches=3))
        px = f.J["shoulderR"] + rot(f, (-1.3, -1.6, 0))
        pole_lo = np.array([px[0], px[1], 3.2])
        top = np.array([px[0] + 0.4, px[1] + 0.3, 52.0])
        h = unit(top - pole_lo)
        # right fist high on the pole by the shoulder, left fist low across the belly below it
        g1 = pole_lo + h * (23.0 - 3.2) / h[2]
        g2 = pole_lo + h * (17.6 - 3.2) / h[2]
        hold_shaft(f, R, g1, h, (1, 0, 0), pole=(-1, 0.2, -0.8))
        hold_shaft(f, L, g2, h, (-1, -0.2, 0), pole=(0.6, -0.3, -1))
        sc.capsule(pole_lo, top, 0.36, 0.32, K["WOOD_DK"], k=0.04, noise=(0.025, 7, 1))
        for t in (0.25, 0.55):
            sc.torus(pole_lo + (top - pole_lo) * t, h, 0.4, 0.12, colour=K["IRON"], k=0.03)
        bar_c = top - h * 2.2
        across = np.array([1.0, 0, 0])
        W, H = 17.0, 15.0
        tl = bar_c - across * (W * 0.45)
        sc.capsule(tl - across * 0.6, tl + across * (W + 0.6), 0.3, None, K["WOOD_DK"], k=0.05)
        for e in (tl - across * 0.6, tl + across * (W + 0.6)):
            sc.sphere(e, 0.45, K["IRON"], k=0.05)
        at = sp.cloth(sc, tl + np.array([0, 0, -0.2]), across, W, H, HIDE, seed=seed, amp=0.22, n=26, thick=0.16,
                      ragged=0.08, noise=(0.02, 5, 0))
        _, n_ = at(0.5, 0.5)
        down = np.array([0, 0, -1.0])
        ec, cc = (0.5 * W, 0.36 * H), (0.5 * W, 0.76 * H)
        cl = unit(np.array([0.45, 1.0]))

        def emblem(x, y):  # the great dragon-eye over three raked claw-marks, painted onto the hide
            dx, dy = x - ec[0], y - ec[1]
            if (dx / 0.65) ** 2 + (dy / 2.2) ** 2 < 1:
                return K["PUPIL"]
            if (dx / 4.8) ** 2 + (dy / 2.4) ** 2 < 1:
                return K["EYE"]
            if (dx / 5.4) ** 2 + (dy / 2.9) ** 2 < 1:
                return HIDE_DK
            for i in (-1, 0, 1):
                ox, oy = x - (cc[0] + i * 1.5), y - cc[1]
                al = ox * cl[0] + oy * cl[1]
                if abs(ox * cl[1] - oy * cl[0]) < 0.28 and abs(al) < 2.3 - 0.4 * abs(i):
                    return "#8a2a1e"
            return None
        with sc.detail(0.08):
            for x in np.arange(ec[0] - 5.6, ec[0] + 5.7, 0.22):
                for y in np.arange(ec[1] - 3.1, cc[1] + 2.6, 0.22):
                    col = emblem(x, y)
                    if col is None:
                        continue
                    o = tl + np.array([0, 0, -0.2]) + across * x + down * y
                    q = sc.surface(o + n_ * 3.0, -n_, reach=4.5)
                    if q is not None:
                        sc.point(q, col)
        sk = top + np.array([0, -0.2, 0.6])  # horned drake skull on the pole top
        sc.ellipsoid(sk, (1.1, 1.6, 0.9), BONE, k=0.1)
        sc.ellipsoid(sk + np.array([0, -1.7, -0.25]), (0.7, 1.2, 0.5), BONE, k=0.1)
        for x in (-1, 1):
            sc.sphere(sk + np.array([x * 0.55, -0.9, 0.35]), 0.3, "#2a1e16", k=0.03)
            sc.chain([sk + np.array([x * 0.7, 0.4, 0.5]), sk + np.array([x * 1.6, 1.4, 1.6]),
                      sk + np.array([x * 1.5, 2.2, 3.0])], [0.35, 0.25, 0.08], K["HORN"], k=0.06)
        for x in (0.1, 0.9):  # candles burning on the crossbar
            c = tl + across * (W * x) + np.array([0, 0, 0.3])
            sc.capsule(c, c + np.array([0, 0, 1.1]), 0.3, 0.28, K["WAX"], k=0.05)
            sc.ellipsoid(c + np.array([0, 0, 1.6]), (0.18, 0.18, 0.4), K["FLAME"], k=0.04, mat="glow")
        for x in (0.0, 1.0):  # rope tails with trophy teeth
            c = tl + across * (W * x) + np.array([0, 0, -0.3])
            sc.chain([c, c + np.array([0, -0.2, -3.0]), c + np.array([0.2, -0.1, -6.0])], [0.18, 0.16, 0.14], K["ROPE"],
                     k=0.05)
            sc.capsule(c + np.array([0.2, -0.1, -6.0]), c + np.array([0.2, -0.1, -7.4]), 0.25, 0.06, K["HORN"], k=0.04)
        uniform(sc, f)
        cap(sc, f, "lamp", seed=seed, mouth="open")
    return finish(sc, f)


def kobold_flamer(sc):
    """Dragonbreath trooper: a riveted lamp-oil tank and bellows on its back, an iron lance with a dragon's-head
    nozzle roaring a gout of fire, sooted to the elbows."""
    seed = 23
    kb_base(sc, seed)
    with sc.scaled(KS):
        f = kobold(sc, seed, BRACED, drop=1.2, lean=0.15, twist=-0.3, turn=0.0, tilt=0.05, build="muscular",
                   kit=dict(pouches=2, rope=False, coil=False))
        d = aim(f, 0.05, 0.12)
        u = np.array([0, 0, 1.0])
        P0 = f.J["shoulderR"] + rot(f, (1.4, -2.8, -3.2))
        hold(f, P0, d, u, fore=2.0, scale=WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
        tip = dragon_flamer(sc, f, P0, d, u)
        fire_gout(sc, tip, d, u, length=6.0, r1=1.6, seed=seed)
        oil_tank(sc, f, grip_pt(P0, d, u) + rot(f, (0, 0.4, -0.6)))
        uniform(sc, f)
        cap(sc, f, "lamp", seed=seed, mouth="snarl")
    return finish(sc, f)


def _repeater(sc, P0, d, u):
    """Crank-driven repeating crossbow: a heavy timber stock, iron-sprung bow arms, a hopper of bolts on top and a
    big crank wheel on the side; the nose carved as a dragon's head."""
    d, u, v = frame(d, u)
    ax = (v, d)
    sc.box(P0 + d * 2.0, (0.55, 3.2, 0.55), 0.15, K["WOOD"], axes=ax, k=0.08)                # stock
    for t in (0.0, 3.0):
        sc.box(P0 + d * (0.5 + t), (0.6, 0.15, 0.6), 0.05, K["IRON"], axes=ax, k=0.03)
    tip = P0 + d * 4.9
    for s_ in (-1, 1):  # bow arms
        sc.chain([tip, tip + v * s_ * 2.4 - d * 0.4, tip + v * s_ * 4.0 - d * 1.6], [0.32, 0.24, 0.14], K["IRON"],
                 k=0.06)
        sc.capsule(tip + v * s_ * 4.0 - d * 1.6, P0 + d * 1.6 + u * 0.55, 0.06, None, K["ROPE"], k=0.02)
    sc.box(P0 + d * 2.0 + u * 1.3, (0.65, 1.0, 0.75), 0.1, K["WOOD_DK"], axes=ax, k=0.05)    # hopper
    for i in range(4):
        sc.capsule(P0 + d * (1.3 + 0.45 * i) + u * 2.05 - v * 0.3, P0 + d * (1.3 + 0.45 * i) + u * 2.05 + v * 0.3,
                   0.09, None, K["WOOD"], k=0.02)  # bolt ends in the hopper
    sc.capsule(P0 + d * 2.0 + u * 0.6, P0 + d * 6.6 + u * 0.6, 0.12, None, K["WOOD"], k=0.02)  # bolt in the groove
    sc.octa(P0 + d * 6.8 + u * 0.6, 0.25, 2.2, K["IRON"], k=0.02)
    wc = P0 + d * 1.2 - v * 0.9
    sc.torus(wc, v, 1.0, 0.13, colour=K["IRON"], k=0.03)                                     # crank wheel
    for a in np.linspace(0, np.pi, 3, endpoint=False):
        o = u * np.cos(a) + d * np.sin(a)
        sc.capsule(wc - o * 1.0, wc + o * 1.0, 0.09, None, K["IRON"], k=0.02)
    sc.capsule(wc, wc + v * 0.9, 0.12, None, K["IRON"], k=0.02)
    hnd = wc + u * 1.0 - v * 0.35
    sc.capsule(hnd, hnd - v * 0.6, 0.17, None, K["WOOD_DK"], k=0.02)
    dragon_snout(sc, P0 + d * 5.4 - u * 0.1, d, u, r=0.45, colour=K["WOOD_DK"])
    for s_ in (-1, 1):  # spade grips at the back
        sc.capsule(P0 - d * 0.6 + v * s_ * 0.7 - u * 0.9, P0 - d * 0.6 + v * s_ * 0.7 + u * 0.2, 0.2, None,
                   K["WOOD_DK"], k=0.04)
        sc.capsule(P0 - d * 0.6 + v * s_ * 0.7, P0 + d * 0.3 + v * s_ * 0.3, 0.12, None, K["IRON"], k=0.03)
    return hnd


def mine_cart(sc, c, yaw=0.0, tipped=False, load=True, s=1.0):
    """Riveted iron ore-cart on four flanged wheels, heaped with ore."""
    ca, sa = np.cos(yaw), np.sin(yaw)
    X, Y = np.array([ca, sa, 0]), np.array([-sa, ca, 0])
    c = np.asarray(c, float)
    sc.box(c + np.array([0, 0, 1.9 * s]), (2.4 * s, 1.7 * s, 1.4 * s), 0.25, K["IRON"], axes=(X, Y), k=0.08,
           noise=(0.02, 5, 0))
    sc.box(c + np.array([0, 0, 3.2 * s]), (2.55 * s, 1.85 * s, 0.14 * s), 0.1, K["IRON_DK"], axes=(X, Y), k=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            w = c + X * sx * 1.6 * s + Y * sy * 1.75 * s + np.array([0, 0, 0.75 * s])
            sc.cylinder(w, Y, 0.75 * s, 0.2 * s, 0.08, K["IRON_DK"], k=0.04)
        for z in (1.2, 2.4):
            for sy in (-1, 1):
                sc.sphere(c + X * sx * 2.0 * s + Y * sy * 1.75 * s + np.array([0, 0, z * s]), 0.15 * s, K["IRON_LT"],
                          k=0.02)
    if load:
        rng = np.random.default_rng(int(abs(c[0] * 10 + c[1] * 7)))
        for i in range(9):
            p = c + X * rng.uniform(-1.8, 1.8) * s + Y * rng.uniform(-1.2, 1.2) * s + np.array([0, 0, 3.4 * s])
            sc.ellipsoid(p, (0.6 * s, 0.5 * s, 0.45 * s), (ROCK, K["ORE"])[i % 3 == 0], k=0.1, noise=(0.05, 5, 0))
    return c + np.array([0, 0, 3.3 * s])


def kobold_emplacement(sc):
    """Crank-gunner kneeling behind a heaped ore-cart, working a repeating crossbow on a timber tripod set on the
    cart: one claw on the spade grip, the other winding the crank wheel."""
    seed = 24
    kb_base(sc, seed, timber=False)
    with sc.scaled(KS):
        f = kobold(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.22, twist=0.0, turn=0.0, tilt=0.25, kneel=True,
                   kit=dict(pouches=3, rope=False))
        cy = -9.6
        top = mine_cart(sc, (0.0, cy, 3.0), yaw=0.0, s=1.45)[2]
        d, u = unit((0, -1, 0.04)), np.array([0, 0, 1.0])
        P0 = np.array([0.0, f.J["shoulderR"][1] - 4.0, top + 2.6])
        hnd = _repeater(sc, P0, d, u)
        dd, uu, vv = frame(d, u)
        pv = P0 + d * 2.0 - u * 0.6
        for foot in (pv + vv * 1.6 + d * 1.0, pv - vv * 1.6 + d * 1.0, pv - d * 1.4):  # timber tripod on the cart
            sc.capsule(pv, np.array([foot[0], foot[1], top - 0.2]), 0.22, 0.2, K["WOOD_DK"], k=0.05)
        sc.sphere(pv, 0.4, K["IRON"], k=0.05)
        gp = P0 - d * 0.6 + vv * 0.7 - u * 0.35
        place_hand(f, R, gp, d, -vv, "grip", pole=(-1, 0.4, -0.7))
        hold_shaft(f, L, hnd - vv * 0.3, -vv, d, pole=(1, 0.4, -0.7))
        uniform(sc, f)
        cap(sc, f, "candle", seed=seed, face="round")
    return finish(sc, f)


# ---------------------------------------------------------------- hypnotist and engineer
VIOLET, VIOLET_LT, MAGENTA = "#9a5cff", "#e2c4ff", "#e05ad0"


def kobold_hypnotist(sc):
    """Deep-vein mesmerist: a big violet ore crystal caged in iron claws, swinging mid-arc on a brass miner's chain
    from one raised claw; the other claw splayed at the viewer, a violet spiral turning off the palm; violet light
    in the eyes, a magenta candle-flame on the cap. The musket is slung across the back."""
    seed = 25
    kb_base(sc, seed)
    sc.material("glow", VIOLET, VIOLET_LT, MAGENTA)
    with sc.scaled(KS):
        f = kobold(sc, seed, IDLE, drop=0.9, lean=0.1, twist=-0.25, turn=0.15, tilt=0.12, female=True,
                   kit=dict(pouches=3, rope=False))
        place_hand(f, R, f.J["shoulderR"] + rot(f, (-2.6, -3.0, 4.2)), rot(f, (0.1, -0.5, 0.2)), (0, 0, -1), "relaxed",
                   pole=(-1, 0.3, -0.6))
        place_hand(f, L, f.J["shoulderL"] + rot(f, (0.4, -5.4, 0.6)), (0.1, 0, 1), rot(f, (0, -1, 0)), "open",
                   pole=(1, 0.3, -1))
        # musket slung across the back on a strap from the left shoulder
        b = f.t(0, 2.7, 20.0)
        dd = unit(rot(f, (1, 0.12, 0.9)))
        musket(sc, b - dd * 2.2, dd, rot(f, (0, 1, 0)))
        body_loop(sc, f, K["LEATHER_DK"], r=0.17, side=1, amp=2.4)
        uniform(sc, f)
        # the pendulum: chain from the pinched claws, swung toward the body's middle, caught mid-arc
        top = f.J["gripR"] + np.array([0, 0, -0.1])
        sc.sphere(top, 0.4, K["BRASS"], k=0.05)
        sc.capsule(top, f.J["wristR"], 0.3, None, K["BRASS"], k=0.05)  # chain wound over the claws
        sw = 0.42
        dn = unit(np.array([np.sin(sw), -0.25, -np.cos(sw)]))
        Lc = 7.2
        pts = [top + dn * t for t in np.linspace(0, Lc, 16)]
        sc.chain(pts, [0.2] * len(pts), K["BRASS"], k=0.04, mat="metal")
        for p in pts[1:-1:2]:  # links
            sc.torus(p, unit(np.cross(dn, (0, 1, 0))), 0.26, 0.09, colour=K["BRASS"], k=0.03)
        wc = top + dn * (Lc + 1.3)
        sc.octa(wc, 0.85, 1.9, VIOLET, k=0.04, mat="glow")
        sc.sphere(wc, 0.7, VIOLET_LT, k=0.08, mat="glow")
        sc.cylinder(top + dn * Lc, dn, 0.42, 0.22, 0.08, K["IRON_DK"], k=0.04)  # cap of the cage
        for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):  # iron claws gripping the crystal
            u_, v_ = perp_frame(dn)
            o = u_ * np.cos(a) + v_ * np.sin(a)
            sc.chain([top + dn * Lc, wc - dn * 0.7 + o * 0.85, wc + o * 0.7, wc + dn * 0.6 + o * 0.25],
                     [0.15, 0.14, 0.12, 0.06], K["IRON_DK"], k=0.04)
        sc.torus(wc, (0, 1, 0), 1.9, 0.12, colour=MAGENTA, k=0.03, mat="glow")  # halo round the stone
        for a in (0.4, 2.0, 3.5, 5.1):
            sc.capsule(wc + np.array([np.cos(a), 0, np.sin(a)]) * 0.9, wc + np.array([np.cos(a), 0, np.sin(a)]) * 1.9,
                       0.11, None, MAGENTA, k=0.03, mat="glow")
        for k_, back in enumerate((1, 2)):  # ghost arcs of the swing, joined to the chain
            a0 = sw - 0.24 * back
            d0 = unit(np.array([np.sin(a0), -0.25, -np.cos(a0)]))
            arc = [top + unit(dn + (d0 - dn) * t) * (Lc + 1.3) for t in np.linspace(0, 1, 6)]
            sc.chain(arc, [0.26, 0.23, 0.2, 0.17, 0.14, 0.12], VIOLET if k_ == 0 else VIOLET_LT, k=0.05, mat="glow")
        # spiral off the splayed palm, in a plane facing the viewer
        g = f.J["gripL"]
        c = (f.J["wristL"] + g) / 2 + rot(f, (0, -0.6, 0.35))
        ex, ez = rot(f, (1.0, 0, 0)), np.array([0, 0, 1.0])
        fy = rot(f, (0, -1, 0))
        spl = [c + (ex * np.cos(t) + ez * np.sin(t)) * (0.15 + 0.3 * t) + fy * 0.08 * t
               for t in np.linspace(0, 3.4 * np.pi, 32)]
        sc.chain(spl, list(np.linspace(0.2, 0.12, 32)), VIOLET, k=0.04, mat="glow")
        sc.sphere(c, 0.32, VIOLET_LT, k=0.08, mat="glow")
        sc.capsule(c, (f.J["wristL"] + g) / 2, 0.22, None, VIOLET_LT, k=0.05, mat="glow")
        F = cap(sc, f, "candle", seed=seed, mouth="creepy", flame=MAGENTA, face="round")
        with sc.scaled(KH, pivot=f.J["neck"]):
            for x, e in zip((-1, 1), F.eyes):  # violet light glowing in the middle of each wide black pupil
                sc.sphere(e + F.d(x * 0.05, 1, 0.05) * 0.52, 0.2, VIOLET, k=0.02, mat="glow")
    return finish(sc, f)


def big_wrench(sc, g, h, b, length=8.5, below=1.3):
    """Heroically huge adjustable spanner: an octagon iron haft along h through the grip g, a U jaw at the top
    opening along h, its face normal b."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    s = np.cross(h, b)
    sc.box(g + h * (length - below) * 0.5 - h * below * 0.5, (0.42, 0.3, (length + below) * 0.5), 0.15, K["IRON"],
           axes=(s, b), k=0.06, mat="metal")
    sc.capsule(g - h * below, g + h * 1.4, 0.48, 0.46, K["LEATHER_DK"], k=0.04, noise=(0.03, 10, 2))  # bound grip
    E = g + h * (length - below + 1.0)
    sc.torus(E, b, 1.15, 0.5, u=h, colour=K["IRON"], k=0.06, clip=(h, E + h * 0.35), clipk=0.05,
             mat="metal")
    sc.cylinder(E - h * 1.0 + s * 0.5, h, 0.32, 0.45, 0.1, K["IRON_LT"], k=0.04)  # adjusting worm
    for t in np.linspace(-0.35, 0.35, 4):
        sc.torus(E - h * (1.0 + t) + s * 0.5, h, 0.33, 0.06, colour=K["IRON_DK"], k=0.02)
    sc.sphere(g - h * below, 0.5, K["IRON"], k=0.05)
    return E


def spring_trap(sc, T, X, R_=3.0):
    """Great iron jaw-trap set open on the floor: toothed jaws laid flat, V leaf-springs at the hinges, a brass
    pan with the warren's eye. T: centre on the ground, X: hinge axis."""
    T = np.asarray(T, float)
    X = unit(np.array([X[0], X[1], 0.0]))
    Y = np.cross((0, 0, 1), X)
    z = np.array([0, 0, 1.0])
    sc.torus(T + z * 0.35, z, R_, 0.3, colour=K["IRON"], k=0.06, mat="metal")
    sc.capsule(T - X * (R_ + 0.5) + z * 0.35, T + X * (R_ + 0.5) + z * 0.35, 0.3, None, K["IRON_DK"], k=0.05)
    for a in np.linspace(0, 2 * np.pi, 22, endpoint=False):
        if abs(np.cos(a)) > 0.93:
            continue
        o = X * np.cos(a) + Y * np.sin(a)
        p = T + o * R_ + z * 0.5
        sc.capsule(p, p + z * 0.85 - o * 0.25, 0.26, 0.05, K["IRON_LT"], k=0.04, mat="metal")
    for sx in (-1, 1):  # V leaf springs past each hinge
        h0 = T + X * sx * (R_ + 0.4) + z * 0.4
        tip = h0 + X * sx * 3.0 + z * 0.2
        sc.chain([h0 + Y * 0.45, tip], [0.22, 0.18], K["IRON_DK"], k=0.05)
        sc.chain([h0 - Y * 0.45, tip + z * 0.3], [0.22, 0.18], K["IRON_DK"], k=0.05)
        sc.torus(h0 + X * sx * 1.0 + z * 0.15, X, 0.6, 0.14, colour=K["IRON"], k=0.03)
        sc.sphere(tip + z * 0.1, 0.3, K["IRON"], k=0.05)
    sc.cylinder(T + z * 0.5, z, 1.2, 0.12, 0.05, K["BRASS"], k=0.04)
    sc.capsule(T + z * 0.4, T - X * 1.2 + z * 0.5, 0.15, None, K["IRON_DK"], k=0.03)  # trigger dog
    dragon_eye(sc, T + z * 0.63, z, up=Y, s=1.3)
    return T + X * (R_ + 3.4) + z * 0.5


def kobold_engineer(sc):
    """Warren trap-smith winching a great spring-trap open: one claw on the crank of a ratchet winch, a huge
    spanner hoisted on the other shoulder; multi-lensed goggles on the cap, a tool belt bristling with gadgets, a
    mine-cart of spare jaws and springs behind. The musket is slung on the back."""
    seed = 26
    kb_base(sc, seed, timber=False)
    with sc.scaled(KS):
        f = kobold(sc, seed, CROUCH, drop=1.8, lean=0.28, twist=0.3, turn=0.15, tilt=0.15, build="muscular",
                   kit=dict(pouches=2, rope=False, coil=False))
        Xw = rot(f, (1, 0, 0))
        Xw = unit(np.array([Xw[0], Xw[1], 0]))
        Yw = np.cross((0, 0, 1), Xw)   # figure's back
        # the ratchet winch at the left: handle toward the body, axle running outward
        H = f.J["shoulderL"] + rot(f, (1.6, -3.4, -6.4))
        hold_shaft(f, L, H, Xw, (0, 0, -1), pole=(1, 0.3, -0.6))
        A = H + Xw * 0.6
        sc.capsule(H - Xw * 0.8, A, 0.3, 0.28, K["WOOD"], k=0.04)                  # crank handle
        Hb = A + unit(Yw * 0.5 - np.array([0, 0, 1.0])) * 2.0
        sc.capsule(A, Hb, 0.3, 0.34, K["IRON"], k=0.05)                            # crank arm
        sc.capsule(Hb, Hb + Xw * 4.0, 0.32, None, K["IRON_DK"], k=0.04)            # axle
        rw = Hb + Xw * 0.6
        sc.cylinder(rw, Xw, 1.3, 0.22, 0.06, K["IRON"], k=0.04, mat="metal")       # ratchet wheel
        for a in np.linspace(0, 2 * np.pi, 14, endpoint=False):
            u_, v_ = perp_frame(Xw)
            o = u_ * np.cos(a) + v_ * np.sin(a)
            t_ = np.cross(Xw, o)
            sc.capsule(rw + o * 1.2, rw + o * 1.55 + t_ * 0.25, 0.17, 0.06, K["IRON"], k=0.02)
        drum = Hb + Xw * 2.2
        sc.cylinder(drum, Xw, 0.85, 0.75, 0.1, K["WOOD_DK"], k=0.05)
        for t in np.linspace(-0.55, 0.55, 5):
            sc.torus(drum + Xw * t, Xw, 0.9, 0.12, colour=K["IRON_DK"], k=0.03)   # chain wound on the drum
        for xs in (1.1, 3.6):  # A-frame uprights
            p = Hb + Xw * xs
            sc.sphere(p, 0.42, K["IRON"], k=0.05)
            for sy in (-1, 1):
                gpt = p + Yw * sy * 2.6
                gpt[2] = 3.0
                sc.capsule(p, gpt, 0.36, 0.32, K["WOOD"], k=0.05, noise=(0.03, 6, 1))
            sc.capsule(p + Yw * 2.4 + np.array([0, 0, 3.2 - p[2] + 0.3]), p - Yw * 2.4 + np.array([0, 0, 3.2 - p[2] + 0.3]),
                       0.3, None, K["WOOD_DK"], k=0.05)
        pw = Hb + Xw * 1.1
        sc.capsule(pw + np.array([0, 0, 0.4]), rw + np.array([0, 0, 1.45]) + Yw * 0.2, 0.14, None, K["IRON_DK"],
                   k=0.03)                                                         # pawl
        # the spring trap in front, its chain run back to the drum
        T = f.J["pelvis"] + rot(f, (-0.5, -8.0, 0))
        T[2] = 3.0
        hook = spring_trap(sc, T, Xw)
        q0 = drum - Yw * 0.3 - np.array([0, 0, 0.8])
        sag = [q0 + (hook - q0) * t - np.array([0, 0, 0.8 * np.sin(np.pi * t)]) for t in np.linspace(0, 1, 9)]
        sag[-1] = hook
        sc.chain(sag, [0.16] * 9, K["IRON_DK"], k=0.04)
        # huge spanner hoisted on the right shoulder
        g = f.J["shoulderR"] + rot(f, (-1.0, -2.4, -1.4))
        h = unit(rot(f, (-0.3, 0.6, 1)))
        hold_shaft(f, R, g, h, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.6))
        big_wrench(sc, f.J["gripR"], h, rot(f, (1, 0, 0)))
        # musket slung on the back
        b = f.t(0, 2.7, 20.0)
        dd = unit(rot(f, (-1, 0.12, 0.9)))
        musket(sc, b - dd * 2.2, dd, rot(f, (0, 1, 0)))
        body_loop(sc, f, K["LEATHER_DK"], r=0.17, side=-1, amp=2.4)
        uniform(sc, f)
        # tool belt bristling with gadgets
        bc = f.t(0, 0, 17.0)
        down = np.array([0, 0, -1.0])
        for i, a in enumerate((-2.5, -2.0, -1.15, -0.6, 0.0, 3.0)):
            dr = rot(f, (np.cos(a), np.sin(a), 0))
            q = sc.surface(bc + dr * 6.0, -dr, reach=6.0)
            if q is None:
                continue
            q = q + dr * 0.15
            sc.box(q, (0.3, 0.18, 0.32), 0.06, K["LEATHER_DK"], axes=(np.cross((0, 0, 1), dr), dr), k=0.04)  # loop
            p = q + dr * 0.35
            if i == 0:    # small spanner
                sc.capsule(p, p + down * 2.4, 0.14, None, K["IRON_LT"], k=0.03)
                sc.torus(p + down * 2.7, dr, 0.38, 0.14, colour=K["IRON_LT"], k=0.03)
            elif i == 1:  # screwdriver
                sc.capsule(p + down * 0.2, p + down * 1.3, 0.24, 0.2, K["WOOD"], k=0.04)
                sc.capsule(p + down * 1.3, p + down * 2.6, 0.08, None, K["IRON_LT"], k=0.02)
            elif i == 2:  # oil can
                oc = p + down * 0.9 + dr * 0.35
                sc.cylinder(oc, (0, 0, 1), 0.55, 0.45, 0.15, K["BRASS"], k=0.05)
                sc.capsule(oc + np.array([0, 0, 0.45]), oc + np.array([0, 0, 0.45]) + dr * 0.9 + np.array([0, 0, 0.9]),
                           0.12, 0.05, K["BRASS"], k=0.03)
            elif i == 3:  # cog
                cg = p + down * 1.0 + dr * 0.2
                sc.cylinder(cg, dr, 0.6, 0.12, 0.05, K["IRON"], k=0.03)
                for t in np.linspace(0, 2 * np.pi, 8, endpoint=False):
                    u_, v_ = perp_frame(dr)
                    sc.sphere(cg + (u_ * np.cos(t) + v_ * np.sin(t)) * 0.68, 0.13, K["IRON"], k=0.03)
                sc.capsule(p, cg, 0.08, None, K["IRON_DK"], k=0.02)
            elif i == 4:  # hammer
                sc.capsule(p, p + down * 2.2, 0.16, None, K["WOOD"], k=0.03)
                sc.box(p + down * 0.1 + dr * 0.1, (0.55, 0.25, 0.25), 0.06, K["IRON"], axes=(np.cross((0, 0, 1), dr), dr),
                       k=0.03)
            else:         # coiled spring
                for t in range(4):
                    sc.torus(p + down * (0.4 + 0.3 * t), (0, 0, 1), 0.38, 0.09, colour=K["IRON_LT"], k=0.03)
        # mine-cart of spare jaws and springs behind
        mc = f.J["pelvis"] + rot(f, (-8.0, 7.0, 0))
        mc[2] = 3.0
        top = mine_cart(sc, mc, yaw=np.arctan2(Xw[1], Xw[0]) + 0.35, s=1.05, load=False)
        for i in range(3):
            sc.torus(top + Xw * (i - 1) * 1.3 + np.array([0, 0, 0.1]), unit(Yw + np.array([0, 0, 0.6 * (i - 1)])), 0.9,
                     0.2, colour=K["IRON"], k=0.05)
        for t in range(5):
            sc.torus(top + Yw * 0.6 + np.array([0, 0, 0.35 + 0.28 * t]), Xw, 0.45, 0.1, colour=K["IRON_LT"], k=0.03)
        F = cap(sc, f, "lamp", seed=seed, mouth="snarl")
        with sc.scaled(KH, pivot=f.J["neck"]):  # goggles with extra lenses on the cap brim
            for x in (-1, 1):
                q = hprobe(sc, f, F(x * 0.98, 4.5, 1.3), -F.f, 4.5)
                if q is None:
                    continue
                nn = unit(F.d(x * 0.35, 1, 0.25))
                sc.cylinder(q + nn * 0.12, nn, 0.38, 0.2, 0.06, K["BRASS"], k=0.04)
                sc.cylinder(q + nn * 0.3, nn, 0.29, 0.04, 0.02, "#6e8c7a", k=0.02, mat="gloss")
                if x == -1:  # swing-out jeweller's loupe
                    p2 = q + nn * 0.75 + F.r * (-0.55) - F.u * 0.15
                    sc.capsule(q + F.r * (-0.3), p2, 0.07, None, K["BRASS"], k=0.02)
                    sc.cylinder(p2, nn, 0.22, 0.1, 0.03, K["BRASS"], k=0.02)
                    sc.cylinder(p2 + nn * 0.1, nn, 0.16, 0.03, 0.01, "#8ab0a0", k=0.01, mat="gloss")
                else:        # flip-up second lens
                    p2 = q + F.u * 0.6 + nn * 0.15
                    nu = unit(F.d(0.3, 0.4, 1))
                    sc.cylinder(p2, nu, 0.3, 0.1, 0.03, K["BRASS"], k=0.02)
                    sc.cylinder(p2 + nu * 0.1, nu, 0.22, 0.03, 0.01, "#a08a5a", k=0.01, mat="gloss")
                    sc.capsule(q + F.u * 0.3, p2, 0.07, None, K["BRASS"], k=0.02)
    return finish(sc, f)


# ---------------------------------------------------------------- cavalry: a drake-rider
DSKIN, DBAND, DBELLY, DCLAW = "#6a5440", "#4a3a2c", "#a08a68", "#2a221c"


def cave_drake(sc, seed=27):
    """Low-slung, rust-brown cave drake walking with a monitor's side-to-side bend, right forefoot lifted, head up
    and turned toward the viewer, a row of dorsal spines broken by the saddle. Returns (spine, tangents, sides,
    head Frame)."""
    sc.material("satin", DSKIN, DBAND, DBELLY, DCLAW)
    n = 18
    sp = bez([(0, -12.5, 8.6), (0.4, -8.5, 8.0), (0.6, -3.5, 6.8), (0.0, 1.5, 6.6), (-1.0, 6.0, 6.0), (-4.0, 10.5, 4.4),
              (-9.0, 12.5, 3.7), (-13.5, 10.0, 3.7)], n)
    rad = np.interp(np.arange(n), [0, 3, 6, 9, 11, 17], [1.3, 1.9, 2.1, 1.8, 1.2, 0.22])
    limb(sc, sp, rad, DSKIN, k=0.6)
    tang = [unit(sp[min(i + 1, n - 1)] - sp[max(i - 1, 0)]) for i in range(n)]
    side = [unit(np.cross(t, (0, 0, 1))) for t in tang]
    for i in range(1, 11):  # pale underside
        sc.ellipsoid(sp[i] + (0, 0, -rad[i] * 0.42), (rad[i] * 0.85, 1.2, rad[i] * 0.6), DBELLY, axes=(side[i], tang[i]),
                     k=0.6, sharp=0.6)
    for i in range(2, 16, 2):  # dark bands flush across the back
        q = hit(sc, sp[i] + (0, 0, 8), (0, 0, -1))
        if q is not None:
            ra = q[2] - sp[i][2] + 0.04
            sc.ellipsoid(sp[i], (ra, 0.5, ra), DBAND, axes=(side[i], tang[i]), k=0.15, sharp=0.9,
                         clip=((0, 0, -1), sp[i] + (0, 0, ra * 0.25)), clipk=0.1)
    for ia, legs_ in ((4, (("L", 4.8, -1.8, 0.0), ("R", 4.4, -2.8, 1.8))), (9, (("L", 4.8, 2.2, 0.0), ("R", 4.8, -1.2, 0.0)))):
        c, t, s_ = sp[ia], tang[ia], side[ia]
        r = 0.85 if ia == 4 else 1.0
        for sd_, out, fwd_, lift in legs_:
            x = 1 if sd_ == "L" else -1
            sh = c + s_ * x * 1.4 - np.array([0, 0, 0.3])
            fc = c + s_ * x * out - t * fwd_
            fc[2] = 3.4 + lift
            el = (sh + fc) / 2 + s_ * x * 1.3 + np.array([0, 0, 1.6 + lift * 0.3])
            limb(sc, [sh, el, fc], [r * 1.35, r, r * 0.8], DSKIN, k=0.4)
            sc.ellipsoid(fc, (r * 0.9, r * 1.0, 0.4), DSKIN, axes=(s_, t), k=0.3)
            toes(sc, fc, -t + s_ * x * 0.4, 5, 0.9, 1.15 * r, 0.22, DSKIN, DCLAW, claw_len=0.5)
    hd = unit((0.2, -1, 0.18))
    F = Frame(sp[0] + hd * 1.5 + np.array([0, 0, 0.3]), hd, (0, 0, 1), 1.45)
    with sc.dense(1.6):
        jaws_head(sc, F, DSKIN, length=2.4, width=0.95, height=0.78, gape=0.28, n_teeth=6, eye=K["EYE"],
                  tooth_len=0.22)
        for x in (-1, 1):  # swept-back horns
            sc.chain([F(x * 0.45, -0.2, 0.55), F(x * 0.85, -1.4, 0.95), F(x * 1.0, -2.4, 0.7)], [0.26, 0.17, 0.06],
                     K["HORN"], k=0.06)
    for i in (1, 2, 3, 4, 10, 11, 12, 13, 14):  # dorsal spines, none under the saddle
        q = hit(sc, sp[i] + (0, 0, 8), (0, 0, -1))
        if q is not None:
            hgt = 0.55 * rad[i] + 0.2
            sc.capsule(q - np.array([0, 0, 0.1]), q + np.array([0, 0, hgt]) + tang[i] * 0.35, 0.24, 0.05, DBAND, k=0.06)
    return sp, rad, tang, side, F


def kobold_cavalry(sc):
    """Drake-rider: a kobold outrider astride a saddled cave drake, reins in one claw, a long hooked pick-lance with
    a pennon in the other, a lantern swinging from the cantle, the warren's eye on the saddle blanket."""
    seed = 27
    kb_base(sc, seed, radius=16, timber=False)
    sp, rad, tang, side, F = cave_drake(sc, seed)
    z = np.array([0, 0, 1.0])
    i_s = 6
    c6, t6, s6 = sp[i_s], tang[i_s], side[i_s]
    S0 = hit(sc, c6 + z * 8, (0, 0, -1))
    # blanket, girth and saddle
    BL = "#6e2e1e"
    sc.ellipsoid(c6, (rad[i_s] * 1.1, 2.7, rad[i_s] * 1.1), BL, axes=(s6, t6), shell=0.32, k=0.15,
                 clip=((0, 0, -1), c6 - z * 1.1), clipk=0.1)
    for x in (-1, 1):
        q = sc.surface(c6 + s6 * x * 6 - z * 0.2 + t6 * 0.8, -s6 * x, reach=6)
        if q is not None:
            dragon_eye(sc, q, s6 * x, (0, 0, 1), s=1.1)
    sc.torus(c6 - t6 * 1.3, t6, rad[i_s] * 1.12, 0.15, colour=K["LEATHER_DK"], k=0.05)
    sc.ellipsoid(S0 + z * 0.1, (1.25, 1.9, 0.38), K["LEATHER"], axes=(s6, t6), k=0.2)
    sc.ellipsoid(S0 - t6 * 1.6 + z * 0.4, (0.7, 0.45, 0.55), K["LEATHER"], axes=(s6, t6), k=0.2)   # pommel
    sc.ellipsoid(S0 + t6 * 1.7 + z * 0.45, (1.1, 0.4, 0.65), K["LEATHER"], axes=(s6, t6), k=0.2)  # cantle
    # the rider: built at kobold scale about a pivot that puts the seat on the saddle
    Sw = S0 + z * 0.5 - t6 * 0.2
    q_seat = np.array([0, 0.1, 14.9])
    P = (Sw - KS * q_seat) / (1 - KS)
    rig = lambda w: P + (np.asarray(w, float) - P) / KS  # noqa: E731
    wld = lambda p: P + KS * (np.asarray(p, float) - P)  # noqa: E731
    legs_ = []
    for x in (-1, 1):
        kn = Sw + np.array([x * 2.5, -2.2, -1.2])
        an = Sw + np.array([x * 2.75, -1.4, -4.6])
        legs_.append((rig(kn), rig(an), (x * 0.2, -1, -0.3)))
    with sc.scaled(KS, pivot=P):
        f = kobold(sc, seed, tuple(legs_), drop=0.0, lean=0.12, twist=0.1, turn=0.2, tilt=0.05, grounded=False,
                   kit=dict(pouches=2, rope=False, coil=False), tail_dir=(0.2, 1, -0.6))
        for sd, x in ((R, -1), (L, 1)):
            free_foot(sc, f, sd, (x * 0.2, -1, -0.3))
        # reins in the left claw
        place_hand(f, L, f.J["shoulderL"] + rot(f, (-1.2, -4.4, -4.2)), rot(f, (-0.3, -0.4, -1)), rot(f, (0, -1, 0)),
                   "fist", pole=(1, 0.3, -0.6))
        hand_w = wld(f.J["gripL"])
        # hooked pick-lance in the right
        h = unit(rot(f, (-0.1, -0.35, 1)))
        hold_shaft(f, R, f.J["shoulderR"] + rot(f, (-0.9, -2.4, -3.2)), h, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.6))
        g = f.J["gripR"]
        lo, tip = g - h * 5.5, g + h * 21.0
        sc.capsule(lo, tip, 0.34, 0.3, K["WOOD_DK"], k=0.04, noise=(0.025, 7, 1))
        sc.sphere(lo, 0.42, K["IRON"], k=0.04)
        for t in (2.0, 12.0):
            sc.torus(g + h * t, h, 0.38, 0.12, colour=K["IRON"], k=0.03)
        b_ = unit(np.cross(h, rot(f, (0, 1, 0))))
        sc.capsule(tip - h * 0.6, tip + h * 2.6, 0.42, 0.05, K["IRON_LT"], k=0.05, mat="metal")       # spike
        sc.chain([tip - h * 0.2, tip - h * 0.2 + b_ * 1.5, tip + h * 0.6 + b_ * 2.0], [0.32, 0.22, 0.06], K["IRON"],
                 k=0.04, mat="metal")                                                                # hook
        sc.chain([tip - h * 0.4, tip - h * 0.4 - b_ * 1.2 - h * 0.6], [0.3, 0.08], K["IRON"], k=0.04)  # back-spur
        fl = tip - h * 1.6
        for i in range(5):  # tattered pennon
            t = i / 4
            sc.box(fl - b_ * (0.4 + t * 3.0) - h * (0.2 * t * t), (0.4, 0.07, 1.2 - 0.45 * t), 0.06,
                   ("#6e2e1e", "#5a2418")[i % 2], axes=(-b_, unit(np.cross(-b_, h))), k=0.2)
        q = sc.surface(fl - b_ * 1.4 + unit(np.cross(-b_, h)) * 3, -unit(np.cross(-b_, h)), reach=4)
        if q is not None:
            dragon_eye(sc, q, unit(np.cross(-b_, h)), h, s=0.8)
        uniform(sc, f)
        cap(sc, f, "candle", seed=seed, mouth="open")
    # reins from the bit to the claw, a lantern from the cantle
    for x in (-1, 1):
        q = sc.surface(F(x * 2.5, 1.0, -0.3), -F.r * x, reach=3.0)
        if q is None:
            continue
        sc.torus(q, F.r, 0.3, 0.09, colour=K["IRON"], k=0.02)
        mid = (q + hand_w) / 2 - z * 0.9
        sc.chain([q, (q + mid) / 2 - z * 0.15, mid, (mid + hand_w) / 2, hand_w], [0.1] * 5, K["LEATHER_DK"], k=0.04)
    for x in (-1, 1):  # noseband
        q = sc.surface(F(x * 2.5, 1.6, 0.1), -F.r * x, reach=3.0)
        if q is not None:
            sc.capsule(q, F(0, 1.6, 0.85), 0.12, None, K["LEATHER_DK"], k=0.04)
    ct = S0 + t6 * 1.7 + z * 0.6
    hook = ct + s6 * 1.3
    sc.capsule(ct, hook, 0.13, None, K["IRON"], k=0.03)
    lantern(sc, hook, s=0.6)
    J = finish_at(f, P)
    return J


def finish_at(f, pivot):
    """finish() for a kobold built about a pivot other than the base centre."""
    f.J["head"] = f.J["neck"] + KH * (head_frame(f).c - f.J["neck"])
    scale_joints(f, KS, pivot=pivot)
    return f


# ---------------------------------------------------------------- vehicles (no bases; see vehicles.py)
KV = dict(body="#5e4a38", dark=K["IRON_DK"], trim=K["BRASS"], metal=K["IRON_LT"], glass="#2e2620", tyre="#3a2c20",
          accent=K["FLAME_DK"], mark=K["EYE"], light=K["FLAME"], spokes=True)
PLANK, PLANK_DK = "#6a4a2e", "#4e3622"


def kv_materials(sc):
    veh.materials(sc, KV)
    materials(sc)
    sc.material("satin", PLANK, PLANK_DK)


def planks(sc, c, half, n_axis, along, colour=PLANK, n=5, seed=0):
    """A timber panel: n planks laid along `along` on a face whose normal is n_axis."""
    rng = np.random.default_rng(seed)
    n_axis, along = unit(n_axis), unit(along)
    acr = np.cross(n_axis, along)
    w = half[1] / n
    for i in range(n):
        o = acr * (-half[1] + w * (2 * i + 1))
        sc.box(c + o + n_axis * rng.uniform(-0.03, 0.03), (half[0], w * 0.92, half[2]), 0.08,
               (colour, PLANK_DK)[i % 2 == 1 and rng.random() < 0.4], axes=(along, acr), k=0.04, noise=(0.03, 5, 1))


def drill(sc, base_c, d, length=8.0, r0=3.0, turns=3.5, colour=None):
    """Spiral-fluted conical drill along d from base_c."""
    d = unit(d)
    C = colour or K["IRON"]
    sc.capsule(base_c, base_c + d * length * 0.85, r0 * 0.75, 0.25, C, k=0.15)
    sc.cylinder(base_c, d, r0, 0.5, 0.15, K["IRON_DK"], k=0.08)
    pts = veh.spiral(base_c + d * 0.3, base_c + d * length, lambda t: r0 * 0.78 * (1 - t) + 0.2, turns, n=40)
    sc.chain(pts, list(np.linspace(0.45, 0.12, len(pts))), K["IRON_LT"], k=0.05, mat="metal")
    sc.sphere(base_c + d * length, 0.22, K["IRON_LT"], k=0.05)
    for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        u, v = perp_frame(d)
        sc.sphere(base_c - d * 0.1 + (u * np.cos(a) + v * np.sin(a)) * r0 * 0.85, 0.25, K["BRASS"], k=0.02)


def iron_wheel(sc, c, r, w, n_spokes=8):
    """Iron-tyred wooden wheel with a flange (it runs on rails as well as rock)."""
    c = np.asarray(c, float)
    side = 1.0 if c[0] >= 0 else -1.0
    sc.cylinder(c, veh.X, r, w / 2, 0.15, K["IRON_DK"], k=0.06)
    sc.cylinder(c - veh.X * side * (w / 2), veh.X, r + 0.35, 0.12, 0.05, K["IRON_DK"], k=0.04)  # flange
    sc.cylinder(c + veh.X * side * 0.05, veh.X, r - 0.45, w / 2 + 0.05, 0.1, PLANK, k=0.05)
    o = c + veh.X * side * (w / 2 + 0.1)
    for a in np.linspace(0, 2 * np.pi, n_spokes, endpoint=False):
        rr = np.array([0, np.cos(a), np.sin(a)])
        sc.capsule(o + rr * r * 0.2, o + rr * (r - 0.5), 0.18, None, PLANK_DK, k=0.03)
    sc.cylinder(o, veh.X, r * 0.26, 0.25, 0.08, K["IRON"], k=0.04)


def stack(sc, c, h=6.0, r=0.7, smoke=True):
    c = np.asarray(c, float)
    sc.capsule(c, c + veh.ZUP * h, r, r * 0.9, K["IRON_DK"], k=0.08)
    sc.cylinder(c + veh.ZUP * (h + 0.2), veh.ZUP, r * 1.45, 0.35, 0.1, K["IRON_DK"], k=0.05)
    sc.cylinder(c + veh.ZUP * (h + 0.4), veh.ZUP, r * 0.8, 0.4, 0.05, None, op="s", k=0.03)
    if smoke:
        pts = [c + veh.ZUP * (h + 0.6)]
        for i in range(4):
            pts.append(pts[-1] + np.array([0.3 * np.sin(i), 1.3, 1.3]))
        sc.chain(pts, [0.6, 0.9, 1.2, 1.5, 1.7], "#6a6460", k=0.4, noise=(0.15, 3, 0))


def flank_eye(sc, c, n, s=2.0):
    q = sc.surface(np.asarray(c, float) + unit(n) * 6, -unit(n), reach=8)
    if q is not None:
        dragon_eye(sc, q, n, (0, 0, 1), s=s)
    return q


def _kobold_tank_kit(sc, S, Lf, lt, bk):
    """Warren clutter for the drill-tank: ore sacks, a crate and an oil keg on the left guard, a pick, shovel and
    chain on the right, horn spikes at the bow, a glowing firebox door, ladder and hanging bucket at the stern,
    turret vision slits, a periscope and a clutch of candles, loose ore on the deck."""
    Z = veh.ZUP
    rng = np.random.default_rng(23)
    for i, y in enumerate((-8.5, -5.6)):  # left guard (guard top z 7.2): ore sacks spilling lumps
        c = np.array([-8.7, y, 8.3])
        sc.ellipsoid(c, (1.3, 1.4, 1.15), K["CANVAS"], k=0.3, noise=(0.04, 6, 0))
        sc.torus(c + Z * 0.95, Z, 0.4, 0.13, colour=K["ROPE"], k=0.03)
        for j in range(3):
            sc.ellipsoid(c + Z * 1.1 + np.array([rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0]),
                         (0.4, 0.35, 0.3), K["ORE"], k=0.05, noise=(0.05, 6, 0), mat="metal")
    sc.box((-8.7, -1.6, 8.1), (1.3, 1.5, 0.95), 0.15, PLANK, k=0.05)  # crate
    for e in (-1.0, 1.0):
        sc.box((-8.7, -1.6 + e, 8.1), (1.35, 0.1, 1.0), 0.03, K["IRON_DK"], k=0.02)
    kc = np.array([-8.7, 3.2, 8.35])  # oil keg on its side
    sc.capsule(kc - veh.X * 1.0, kc + veh.X * 1.0, 1.2, None, PLANK, k=0.15)
    for e in (-0.6, 0.6):
        sc.torus(kc + veh.X * e, veh.X, 1.25, 0.13, colour=K["IRON_DK"], k=0.03)
    # right guard: a pick and a shovel strapped along it, a heap of chain
    sc.capsule((8.4, -10.5, 7.4), (8.4, -2.5, 7.4), 0.22, None, K["WOOD"], k=0.03)
    sc.capsule((7.6, -10.5, 7.4), (9.2, -10.5, 7.8), 0.3, 0.1, K["IRON"], k=0.03)
    sc.capsule((9.4, -9.0, 7.4), (9.4, -2.0, 7.4), 0.22, None, K["WOOD"], k=0.03)
    sc.box((9.4, -1.4, 7.3), (0.75, 0.9, 0.1), 0.06, K["IRON"], k=0.03)
    for y in (-8.0, -4.5):
        sc.box((8.9, y, 7.45), (1.0, 0.15, 0.2), 0.04, K["LEATHER_DK"], k=0.02)
    for i in range(4):
        sc.torus((8.7 + 0.25 * (i % 2), 3.0 + 0.3 * i, 7.45 + 0.22 * i), unit((0.3 * (i % 2 - 0.5), 1, 1)), 0.75,
                 0.16, colour=K["IRON_DK"], k=0.04)
    # horn spikes curving up off the bow corners
    for sx in (-1, 1):
        sc.chain([(sx * 6.0, -13.6, 9.4), (sx * 6.6, -15.0, 10.6), (sx * 6.9, -15.6, 12.4)], [0.55, 0.35, 0.08],
                 K["HORN"], k=0.1)
    veh.rivet_line(sc, (-5.6, -14.25, 9.5), (5.6, -14.25, 9.5), 9, K["BRASS"])
    # stern: glowing firebox door, a ladder, a bucket on a hook, tow chain
    sc.box((-2.6, 14.5, 7.2), (1.4, 0.2, 1.2), 0.1, K["IRON_DK"], k=0.04)
    for z in (6.7, 7.2, 7.7):
        sc.box((-2.6, 14.68, z), (1.0, 0.08, 0.1), 0.03, K["FLAME_DK"], k=0.02, mat="glow")
    sc.capsule((-1.0, 14.75, 7.8), (-1.0, 14.75, 6.6), 0.12, None, K["BRASS"], k=0.02)
    for x in (1.6, 3.4):
        sc.capsule((x, 14.5, 4.6), (x, 14.5, 10.2), 0.15, None, K["IRON"], k=0.03)
    for z in np.linspace(5.2, 9.6, 5):
        sc.capsule((1.6, 14.55, z), (3.4, 14.55, z), 0.12, None, K["IRON"], k=0.02)
    sc.capsule((5.4, 14.5, 9.0), (5.4, 15.2, 9.0), 0.12, None, K["IRON"], k=0.02)
    sc.capsule((5.4, 15.2, 9.0), (5.4, 15.2, 8.2), 0.1, None, K["IRON"], k=0.02)
    sc.cylinder((5.4, 15.2, 7.4), Z, 0.75, 0.75, 0.1, PLANK_DK, k=0.05)
    sc.torus((5.4, 15.2, 7.4), veh.X, 0.85, 0.08, colour=K["IRON"], k=0.02)
    # turret: vision slits, a periscope, a clutch of candles at the back
    for sx in (-1, 1):
        q = sc.surface(Lf(sx * 6.0, -1.0, 2.2), -lt * sx, reach=6)
        if q is not None:
            sc.box(q, (0.9, 0.25, 0.2), 0.05, K["IRON_DK"], axes=(bk, lt * sx), k=0.03)
            sc.box(q + lt * sx * 0.12, (0.7, 0.12, 0.08), 0.02, K["FLAME"], axes=(bk, lt * sx), k=0.01, mat="glow")
    pz = Lf(-1.6, -0.8, 4.0)
    sc.capsule(pz, pz + Z * 1.4, 0.3, None, K["IRON"], k=0.03)
    sc.box(pz + Z * 1.6, (0.4, 0.3, 0.3), 0.08, K["IRON_DK"], axes=(lt, bk), k=0.03)
    for i, (x, y, h) in enumerate(((-1.4, 3.6, 1.2), (-0.6, 4.0, 0.8), (0.4, 3.8, 1.5))):
        q = sc.surface(Lf(x, y, 6.0), -Z, reach=6)
        if q is not None:
            sc.capsule(q, q + Z * h, 0.24, 0.22, K["WAX"], k=0.04)
            sc.ellipsoid(q + Z * (h + 0.45), (0.15, 0.15, 0.35), K["FLAME"], k=0.03, mat="glow")
    for i in range(5):  # loose ore on the deck
        sc.ellipsoid((rng.uniform(-5.5, 5.5), rng.uniform(-11.0, -6.0), 10.1), (0.45, 0.4, 0.3), K["ORE"], k=0.08,
                     noise=(0.05, 6, 0), mat="metal")


def kobold_tank(sc):
    """Drill-tank: a riveted iron-and-timber ore hull on wooden-shod tracks, a great spiral drill screwing out of
    the bow, a squat turret with a dragon-mouthed cannon, a smoking boiler stack and candle-lamps."""
    S = KV
    kv_materials(sc)
    r, w = 3.2, 3.0
    for x in (-8.2, 8.2):
        veh.track(sc, x, -12.0, 13.5, r, w, S, n=6)
    veh.body_box(sc, (0, 1.0, 7.4), (6.8, 13.4, 2.6), 0.25, S["body"], k=0.12)
    for sx in (-1, 1):
        planks(sc, np.array([sx * 6.95, 1.0, 7.4]), (13.0, 2.4, 0.15), (sx, 0, 0), (0, 1, 0), seed=3 + sx)
        veh.rivet_line(sc, (sx * 7.1, -12.0, 9.8), (sx * 7.1, 14.0, 9.8), 16, S["metal"])
        veh.rivet_line(sc, (sx * 7.1, -12.0, 5.0), (sx * 7.1, 14.0, 5.0), 16, S["metal"])
        sc.box((sx * 8.6, 1.0, 7.0), (2.1, 14.0, 0.2), 0.1, S["dark"], k=0.08)
        lamp(sc, (sx * 5.0, -14.0, 9.3), (0, -1, 0.1), 0.55, S)
    sc.box((0, -12.8, 7.2), (6.2, 1.4, 2.6), 0.4, S["dark"], k=0.15)  # drill housing
    drill(sc, np.array([0, -14.0, 7.2]), (0, -1, -0.03), length=9.0, r0=3.6, turns=4.0)
    stack(sc, (4.4, 11.0, 9.8), h=6.5)
    sc.box((0, 9.5, 10.6), (3.2, 2.6, 1.0), 0.3, PLANK_DK, k=0.1)  # coal bunker
    for i in range(6):
        sc.ellipsoid((-2.0 + 0.8 * i, 9.0 + 0.4 * (i % 2), 11.7), (0.6, 0.5, 0.45), "#2a2622", k=0.1)
    d = veh.aim(0.45)
    Lf, lt, bk = veh.turret_frame((0, 0.5, 9.8), d)
    sc.cylinder(Lf(0, 0, 0.4), veh.ZUP, 4.2, 0.6, 0.2, S["dark"], k=0.1)
    sc.ellipsoid(Lf(0, 0.5, 1.9), (4.0, 4.6, 2.6), S["body"], axes=(lt, bk), k=0.15, clip=((0, 0, -1), Lf(0, 0, 0.4)))
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        dd = lt * np.cos(a) + bk * np.sin(a)
        sc.sphere(Lf(0, 0.5, 1.2) + dd * 4.0 * 0.98 + veh.ZUP * 0.2, 0.2, S["metal"], k=0.02)
    m = Lf(0, -4.0, 2.0)
    sc.box(m, (1.6, 0.9, 1.2), 0.3, S["dark"], axes=(lt, bk), k=0.1)
    sc.capsule(m, m + d * 8.5, 0.62, 0.55, K["IRON"], k=0.04)
    for t in (2.5, 5.0):
        sc.torus(m + d * t, d, 0.62, 0.18, colour=K["ROPE"], k=0.03)
    dragon_snout(sc, m + d * 9.2, d, veh.ZUP, r=0.75, colour=K["IRON_DK"])
    hatch = Lf(1.2, 1.4, 4.3)
    sc.cylinder(hatch, veh.ZUP, 1.3, 0.25, 0.1, S["dark"], k=0.05)
    sc.capsule(hatch + veh.ZUP * 0.3, hatch + veh.ZUP * 0.3 + np.array([0, 0, 1.6]), 0.3, 0.28, K["WAX"], k=0.05)
    sc.ellipsoid(hatch + np.array([0, 0, 2.5]), (0.25, 0.25, 0.55), K["FLAME"], k=0.04, mat="glow")  # candle on the hatch
    flank_eye(sc, (-7.0, 2.0, 7.4), (-1, 0, 0), s=2.6)
    flank_eye(sc, (7.0, 2.0, 7.4), (1, 0, 0), s=2.6)
    q = sc.surface(Lf(0, 0.5, 1.9) + lt * -6 + veh.ZUP * 0.6, lt, reach=6)
    if q is not None:
        claw_marks(sc, q, -lt, (0, 0, 1), s=2.2, colour="#8a2a1e")
    rope_coil(sc, np.array([-5.5, 9.5, 10.6]), (0, 0, 1), R_=1.3, r=0.3, turns=3)
    _kobold_tank_kit(sc, S, Lf, lt, bk)
    veh.ground_cut(sc)
    return _beast_fig({"head": m + d * 4.0})


def kobold_jeep(sc):
    """Ore-cart runabout: a heaped ore-cart on four flanged iron wheels pushed by a little pot-boiler engine, a
    tiller at the back, a volley gun on a timber post and lanterns swinging from the corners."""
    S = KV
    kv_materials(sc)
    r, w = 2.6, 1.6
    WY = (-8.0, 7.0)
    for x in (-5.8, 5.8):
        for y in WY:
            iron_wheel(sc, (x, y, r), r, w)
    veh.running_gear(sc, 5.0, WY, r, 4.6, S)
    sc.box((0, -1.0, 6.8), (5.0, 7.4, 2.4), 0.3, S["body"], k=0.1, noise=(0.02, 5, 0))  # the cart tub
    sc.box((0, -1.0, 9.3), (5.25, 7.65, 0.25), 0.1, S["dark"], k=0.05)
    rng = np.random.default_rng(3)
    for sx in (-1, 1):
        veh.rivet_line(sc, (sx * 5.15, -8.0, 8.6), (sx * 5.15, 6.0, 8.6), 10, S["metal"])
        veh.rivet_line(sc, (sx * 5.15, -8.0, 5.0), (sx * 5.15, 6.0, 5.0), 10, S["metal"])
    for i in range(10):  # ore heaped in the front half
        p = np.array([rng.uniform(-3.8, 3.8), rng.uniform(-7.5, -2.5), 9.6])
        sc.ellipsoid(p, (1.0, 0.9, 0.7), (ROCK, K["ORE"])[i % 3 == 0], k=0.15, noise=(0.05, 5, 0))
    sc.box((0, 0.5, 9.9), (3.5, 1.2, 0.8), 0.3, PLANK, k=0.1)  # driver's plank seat
    bc = np.array([0, 9.6, 7.8])  # pot-boiler engine at the back
    sc.capsule(bc - (0, 0, 2.6), bc + (0, 0, 1.6), 2.6, 2.4, K["IRON"], k=0.15)
    for z in (-1.6, 0.0, 1.4):
        sc.torus(bc + (0, 0, z), (0, 0, 1), 2.6, 0.15, colour=K["IRON_DK"], k=0.04)
    sc.sphere(bc + np.array([0, -2.45, -1.0]), 0.6, K["FLAME_DK"], k=0.05, mat="glow")  # firebox glow
    stack(sc, bc + (0, 0, 2.6), h=4.5, r=0.6)
    sc.chain([bc + np.array([0, 1.8, 0.4]), bc + np.array([0, 4.2, 2.6]), bc + np.array([0, 4.4, 4.4])], [0.25] * 3,
             PLANK_DK, k=0.05)  # tiller
    post = np.array([-2.6, -2.5, 9.3])
    g = post + np.array([0, 0, 4.0])
    sc.capsule(post, g, 0.45, 0.4, PLANK_DK, k=0.05)
    dd = veh.aim(0.6, 0.06)
    with sc.scaled(1.5, pivot=g):
        _volley_gun(sc, g + np.array([0, 0, 0.6]), dd, veh.ZUP)
    for o in (dd * 0.8, -dd * 1.6 - veh.ZUP * 0.3):  # iron yoke: post top into the breech and the stock
        sc.capsule(g - veh.ZUP * 0.5, g + 1.5 * (np.array([0, 0, 0.6]) + o), 0.38, 0.32, K["IRON_DK"], k=0.05)
    for sx in (-1, 1):
        c = np.array([sx * 5.2, -8.4, 9.4])
        sc.capsule(c, c + np.array([sx * 0.8, -0.8, 1.2]), 0.15, None, K["IRON"], k=0.03)
        lantern(sc, c + np.array([sx * 0.8, -0.8, 1.2]), s=1.0)
    flank_eye(sc, (-5.2, 0.0, 7.0), (-1, 0, 0), s=2.0)
    flank_eye(sc, (5.2, 0.0, 7.0), (1, 0, 0), s=2.0)
    veh.ground_cut(sc)
    return _beast_fig({"head": g})


def _kobold_apc_kit(sc, S):
    """Warren clutter for the burrow-wagon: a planked roof deck with a candle-lit hatch, a crate, ore sacks and an
    oil keg lashed on top, a pick and shovel strapped along the roof edge, riveted scrap patches over the flank
    planks, horn spikes and a tow chain at the nose, lanterns on brackets and a bucket at the stern."""
    Z, X = veh.ZUP, veh.X
    rng = np.random.default_rng(31)
    planks(sc, np.array([0, 1.0, 13.45]), (11.6, 4.8, 0.12), (0, 0, 1), (0, 1, 0), colour=PLANK_DK, n=7, seed=5)
    hc = np.array([-2.6, -6.4, 13.6])  # roof hatch, propped open a crack, candles on its rim
    sc.cylinder(hc, Z, 1.5, 0.2, 0.1, S["dark"], k=0.05)
    sc.cylinder(hc + Z * 0.35, unit((0.25, 0, 1)), 1.3, 0.14, 0.08, K["IRON"], k=0.04)
    sc.capsule(hc + np.array([-1.4, -0.6, 0.3]), hc + np.array([-1.4, 0.6, 0.3]), 0.18, None, K["IRON_DK"], k=0.03)
    veh.rivet_line(sc, hc + np.array([-0.9, -0.9, 0.52]), hc + np.array([0.9, 0.9, 0.62]), 4, S["metal"])
    for i, (a, h) in enumerate(((0.6, 1.3), (1.4, 0.8), (2.3, 1.1))):
        q = hc + np.array([1.2 * np.cos(a), 1.2 * np.sin(a), 0.2])
        sc.capsule(q, q + Z * h, 0.24, 0.22, K["WAX"], k=0.04)
        sc.ellipsoid(q + Z * (h + 0.45), (0.15, 0.15, 0.35), K["FLAME"], k=0.03, mat="glow")
    cc = np.array([2.6, -8.2, 14.45])  # crate with iron bands
    sc.box(cc, (1.4, 1.3, 0.95), 0.15, PLANK, k=0.05)
    for e in (-0.8, 0.8):
        sc.box(cc + np.array([e, 0, 0]), (0.1, 1.35, 1.0), 0.03, K["IRON_DK"], k=0.02)
    for i, y in enumerate((-2.2, -0.2)):  # ore sacks spilling lumps
        c = np.array([3.4 - 0.6 * i, y, 14.4])
        sc.ellipsoid(c, (1.2, 1.1, 0.95), K["CANVAS"], k=0.3, noise=(0.04, 6, 0))
        sc.torus(c + Z * 0.8, Z, 0.35, 0.12, colour=K["ROPE"], k=0.03)
        for j in range(3):
            sc.ellipsoid(c + Z * 0.95 + np.array([rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 0]),
                         (0.35, 0.3, 0.26), K["ORE"], k=0.05, noise=(0.05, 6, 0), mat="metal")
    kc = np.array([-1.0, 10.8, 14.6])  # oil keg on its side, roped down
    sc.capsule(kc - X * 1.0, kc + X * 1.0, 1.1, None, PLANK, k=0.15)
    for e in (-0.6, 0.6):
        sc.torus(kc + X * e, X, 1.15, 0.12, colour=K["IRON_DK"], k=0.03)
    sc.torus(kc, X * 0 + np.array([0, 1.0, 0]), 1.2, 0.1, colour=K["ROPE"], k=0.03)
    # pick and shovel strapped along the left roof edge
    sc.capsule((-4.7, -10.0, 13.75), (-4.7, -2.0, 13.75), 0.22, None, K["WOOD"], k=0.03)
    sc.capsule((-5.3, -10.0, 13.75), (-3.9, -10.0, 14.2), 0.3, 0.1, K["IRON"], k=0.03)
    sc.capsule((-4.85, 0.0, 13.75), (-4.85, 7.0, 13.75), 0.22, None, K["WOOD"], k=0.03)
    sc.box((-4.6, 7.7, 13.7), (0.7, 0.9, 0.1), 0.06, K["IRON"], k=0.03)
    for y in (-8.0, -4.0, 2.0, 5.5):
        x = -4.7 if y < 0 else -4.85
        sc.box((x, y, 13.75), (0.5, 0.15, 0.3), 0.04, K["LEATHER_DK"], k=0.02)
    for sx in (-1, 1):  # riveted scrap patches over the flank planks, off the firing loops and the eye
        for y, z, hy, hz in ((-9.6, 7.0, 1.7, 1.3), (9.4, 7.4, 1.9, 1.5), (3.0, 6.0, 1.1, 0.8)):
            p = np.array([sx * 6.4, y, z])
            sc.box(p, (0.12, hy, hz), 0.05, K["IRON"] if y < 0 else K["IRON_DK"], k=0.03, noise=(0.02, 5, 0))
            for dy in (-1, 1):
                for dz in (-1, 1):
                    sc.sphere(p + np.array([sx * 0.12, dy * (hy - 0.3), dz * (hz - 0.3)]), 0.14, S["metal"], k=0.02)
        q = sc.surface(np.array([sx * 9.0, 9.4, 7.4]), (-sx, 0, 0), reach=4)
        if q is not None:
            claw_marks(sc, q, (sx, 0, 0), (0, 0, 1), s=1.6, colour="#8a2a1e")
        sc.chain([(sx * 4.6, -12.2, 12.0), (sx * 5.2, -13.6, 13.0), (sx * 5.5, -14.2, 14.6)], [0.5, 0.32, 0.08],
                 K["HORN"], k=0.1)  # horn spikes off the brow of the nose
        b = np.array([sx * 5.6, 13.0, 12.0])  # stern lantern on a bracket driven into the hull
        sc.capsule(b, b + np.array([sx * 1.6, 1.2, 0.4]), 0.2, None, K["IRON"], k=0.03)
        lantern(sc, b + np.array([sx * 1.6, 1.2, 0.4]), s=1.0)
    sc.capsule((4.6, 13.5, 11.0), (4.6, 15.0, 11.0), 0.16, None, K["IRON"], k=0.02)  # bucket on a hook
    sc.capsule((4.6, 15.0, 11.0), (4.6, 15.0, 9.9), 0.14, None, K["IRON"], k=0.02)
    sc.cylinder((4.6, 15.0, 9.5), Z, 0.75, 0.75, 0.1, PLANK_DK, k=0.05)
    sc.torus((4.6, 15.0, 9.5), X, 0.85, 0.08, colour=K["IRON"], k=0.02)


def kobold_apc(sc):
    """Burrow-wagon: a long plank-walled iron crawler on six iron wheels, a blunt boring head on the nose, firing
    loops with lamplight behind them, a ladder, rope coils and a rear door."""
    S = KV
    kv_materials(sc)
    r, w = 2.8, 1.8
    WY = (-10.0, 0.0, 10.0)
    for x in (-7.0, 7.0):
        for y in WY:
            iron_wheel(sc, (x, y, r), r, w)
    veh.running_gear(sc, 6.2, WY, r, 5.0, S)
    veh.body_box(sc, (0, 0.5, 8.6), (6.1, 13.4, 3.8), 0.3, S["body"], k=0.12)
    veh.body_box(sc, (0, 1.0, 12.8), (5.4, 12.0, 0.6), 0.3, S["dark"], k=0.1)  # roof
    for sx in (-1, 1):
        planks(sc, np.array([sx * 6.2, 0.5, 8.6]), (13.2, 3.6, 0.15), (sx, 0, 0), (0, 1, 0), seed=7 + sx, n=6)
        for y in (-6.0, 0.0, 6.0):  # firing loops, lamplit
            c = np.array([sx * 6.4, y, 10.2])
            sc.box(c, (0.25, 0.9, 0.5), 0.1, S["dark"], k=0.05)
            sc.box(c + np.array([sx * 0.2, 0, 0]), (0.1, 0.6, 0.18), 0.04, K["FLAME"], k=0.02, mat="glow")
        for y in (-12.0, -3.0, 3.0, 12.0):
            veh.rivet_line(sc, (sx * 6.35, y, 5.4), (sx * 6.35, y, 12.0), 5, S["metal"])
        sc.box((sx * 7.0, 0.5, 6.6), (1.8, 13.6, 0.2), 0.1, S["dark"], k=0.08)  # running boards / fenders
    nose = np.array([0, -13.6, 8.0])
    sc.ellipsoid(nose, (5.6, 3.0, 4.2), K["IRON"], k=0.2, clip=((0, 1, 0), nose + (0, 0.6, 0)))
    for a in np.linspace(0, 2 * np.pi, 9, endpoint=False):  # boring teeth on the blunt head
        o = np.array([np.cos(a) * 3.6, 0, np.sin(a) * 2.6])
        q = nose + o + np.array([0, -1.6, 0])
        if q[2] > 1.0:
            sc.capsule(q, q + np.array([o[0] * 0.15, -1.4, o[2] * 0.15]), 0.5, 0.1, K["IRON_LT"], k=0.04)
    sc.cylinder(nose + np.array([0, -3.0, 0]), (0, -1, 0), 1.0, 0.4, 0.2, K["IRON_DK"], k=0.05)
    drill(sc, nose + np.array([0, -3.2, 0]), (0, -1, 0), length=3.5, r0=1.0, turns=2.0)
    for sx in (-1, 1):
        lamp(sc, (sx * 4.4, -12.4, 12.0), (0, -1, 0.1), 0.6, S)
    for z in np.arange(6.0, 12.6, 1.3):  # ladder up the back
        sc.capsule((-4.4, 14.1, z), (-2.6, 14.1, z), 0.15, None, PLANK_DK, k=0.03)
    for x in (-4.4, -2.6):
        sc.capsule((x, 14.1, 5.0), (x, 14.1, 13.6), 0.2, None, PLANK_DK, k=0.03)
        for z in (6.0, 12.4):  # brackets into the hull
            sc.capsule((x, 13.2, z), (x, 14.1, z), 0.22, None, K["IRON_DK"], k=0.03)
    sc.box((2.0, 14.05, 8.6), (2.2, 0.2, 3.0), 0.1, PLANK_DK, k=0.05)  # rear door
    sc.sphere((0.4, 14.3, 8.6), 0.3, K["IRON"], k=0.03)
    for x in (-3.0, 0.5, 3.6):
        rope_coil(sc, np.array([x, 4.0 + x, 13.7]), (0, 0, 1), R_=1.2, r=0.28, turns=2)
    stack(sc, (4.2, 11.0, 13.2), h=4.0, r=0.6)
    flank_eye(sc, (-6.4, -2.5, 8.0), (-1, 0, 0), s=2.4)
    flank_eye(sc, (6.4, -2.5, 8.0), (1, 0, 0), s=2.4)
    _kobold_apc_kit(sc, S)
    veh.ground_cut(sc)
    return _beast_fig({"head": nose})


def kobold_car(sc):
    """Pump-trolley: a timber handcar on flanged wheels, a see-saw pump beam over a gear box, a bench, a hanging
    lantern on a pole and a crate of bombs; well used, one plank split."""
    S = KV
    kv_materials(sc)
    r, w = 2.2, 1.4
    WY = (-6.0, 6.0)
    for x in (-5.0, 5.0):
        for y in WY:
            iron_wheel(sc, (x, y, r), r, w, n_spokes=6)
    veh.running_gear(sc, 4.4, WY, r, 4.0, S)
    planks(sc, np.array([0, 0, 4.8]), (8.8, 4.6, 0.35), (0, 0, 1), (0, 1, 0), seed=11, n=6)  # deck
    sc.box((0, 0, 4.2), (4.0, 8.4, 0.5), 0.15, S["dark"], k=0.08)
    gb = np.array([0, 0, 6.6])
    sc.box(gb, (1.4, 1.4, 1.6), 0.25, K["IRON"], k=0.08)
    for sx in (-1, 1):
        sc.capsule(gb + np.array([sx * 1.3, 0, 0.6]), gb + np.array([sx * 0.8, 0, 4.0]), 0.3, 0.25, K["IRON"], k=0.05)
    piv = gb + np.array([0, 0, 4.2])
    sc.cylinder(piv, veh.X, 0.5, 1.2, 0.1, K["IRON_DK"], k=0.05)
    beam = unit((0, 1.0, 0.22))
    sc.box(piv, (0.4, 6.0, 0.35), 0.15, PLANK, axes=(veh.X, beam), k=0.05)  # pump beam
    for e in (-1, 1):
        c = piv + beam * e * 6.0
        sc.capsule(c - veh.X * 2.6, c + veh.X * 2.6, 0.32, None, PLANK_DK, k=0.05)  # hand bars
        for sx in (-1, 1):
            sc.capsule(c + veh.X * sx * 0.3, c + veh.X * sx * 2.6, 0.34, None, K["LEATHER_DK"], k=0.03)
    sc.box((0, -7.6, 6.0), (3.4, 0.9, 0.9), 0.2, PLANK, k=0.08)  # bench
    sc.box((3.0, 6.4, 6.3), (1.4, 1.3, 1.1), 0.12, PLANK_DK, k=0.05)  # bomb crate
    for i in range(3):
        bomb(sc, np.array([2.4 + 0.65 * i, 6.4, 7.7]), r=0.55, lit=False)
    pole = np.array([-3.8, 7.8, 5.0])
    sc.capsule(pole, pole + np.array([0, 0, 8.0]), 0.25, 0.22, PLANK_DK, k=0.04)
    sc.capsule(pole + np.array([0, 0, 7.8]), pole + np.array([0, -1.8, 8.2]), 0.18, None, PLANK_DK, k=0.04)
    lantern(sc, pole + np.array([0, -1.8, 8.2]), s=1.2)
    sc.box((-2.0, 0.0, 5.25), (0.1, 6.0, 0.1), 0.02, "#1e1812", k=0.01)  # the split plank
    for sx in (-1, 1):
        lamp(sc, (sx * 3.4, -8.6, 5.4), (0, -1, 0), 0.5, S)
    q = sc.surface(np.array([0, -12, 4.2]), (0, 1, 0), reach=8)
    if q is not None:
        dragon_eye(sc, q, (0, -1, 0), (0, 0, 1), s=1.4)
    veh.ground_cut(sc)
    return _beast_fig({"head": piv})


def kobold_tanker(sc):
    """Lamp-oil dray: a great iron-hooped stave barrel of oil on a six-wheeled timber wagon, a dragon-head spout and
    tap at the back, spare kegs lashed on, a boiler cab up front with a candle-lit lamp."""
    S = KV
    kv_materials(sc)
    r, w = 2.6, 1.6
    WY = (-11.0, 1.0, 10.0)
    for x in (-6.0, 6.0):
        for y in WY:
            iron_wheel(sc, (x, y, r), r, w)
    veh.running_gear(sc, 5.2, WY, r, 5.0, S)
    planks(sc, np.array([0, 0.5, 5.4]), (13.0, 5.4, 0.35), (0, 0, 1), (0, 1, 0), seed=21, n=6)
    bc = np.array([0, 3.0, 10.6])
    rng = np.random.default_rng(21)
    sc.cylinder(bc, (0, 1, 0), 4.6, 8.0, 0.5, PLANK, k=0.2)  # the barrel
    for y in (-7.9, 7.9):  # chime hoops and the stave ends painted wood (no bleed from the cab or spout)
        sc.torus(bc + np.array([0, y, 0]), (0, 1, 0), 4.45, 0.3, colour=K["IRON_DK"], k=0.05)
        for rr in np.arange(0.0, 4.1, 0.5):
            for a in np.linspace(0, 2 * np.pi, max(1, int(rr * 9)), endpoint=False):
                o = bc + np.array([rr * np.cos(a), np.sign(y) * 9.0, rr * np.sin(a)])
                q = sc.surface(o, (0, -np.sign(y), 0), reach=3.0)
                if q is not None and abs(q[1] - bc[1] - y) < 0.6:
                    sc.point(q, PLANK)
    for a in np.linspace(0, 2 * np.pi, 18, endpoint=False):  # stave seams
        o = np.array([np.cos(a), 0, np.sin(a)]) * 4.62
        if (bc + o)[2] > 5.8:
            sc.capsule(bc + o - np.array([0, 7.6, 0]), bc + o + np.array([0, 7.6, 0]), 0.06, None, PLANK_DK, k=0.02)
    for y in (-6.5, -2.5, 2.5, 6.5):
        sc.torus(bc + np.array([0, y, 0]), (0, 1, 0), 4.7, 0.28, colour=K["IRON_DK"], k=0.05)
    for sx in (-1, 1):
        sc.box((sx * 3.6, 3.0, 6.6), (0.6, 7.0, 1.2), 0.2, PLANK_DK, k=0.08)  # cradle
    sp_ = bc + np.array([0, 12.4, -2.0])
    sc.capsule(bc + np.array([0, 8.0, -2.0]), sp_, 0.6, 0.5, K["IRON"], k=0.05)
    dragon_snout(sc, sp_ + np.array([0, 0.6, 0]), (0, 1, -0.3), veh.ZUP, r=0.55, colour=K["BRASS"])
    sc.capsule(sp_ + np.array([0.6, 0, 0.6]), sp_ + np.array([1.4, 0, 0.6]), 0.2, None, K["IRON"], k=0.03)  # tap
    cab = np.array([0, -10.5, 8.8])
    sc.box(cab, (4.6, 2.2, 3.4), 0.3, S["body"], k=0.1)
    sc.box(cab + np.array([0, 0, 3.6]), (5.0, 2.6, 0.3), 0.1, S["dark"], k=0.05)
    sc.box(cab + np.array([0, -2.25, 1.0]), (3.2, 0.12, 1.2), 0.05, KV["glass"], k=0.02)
    lamp(sc, cab + np.array([0, -2.4, -1.2]), (0, -1, 0), 0.7, S)
    stack(sc, cab + np.array([3.0, 1.0, 3.6]), h=3.5, r=0.55)
    for i, (x, y) in enumerate(((-4.2, 9.6), (4.2, 9.6))):  # spare kegs
        k_ = np.array([x, y, 7.6])
        sc.capsule(k_ - np.array([0, 0, 1.4]), k_ + np.array([0, 0, 1.4]), 1.3, None, PLANK, k=0.15)
        for z in (-0.9, 0.9):
            sc.torus(k_ + np.array([0, 0, z]), (0, 0, 1), 1.4, 0.15, colour=K["IRON_DK"], k=0.03)
    q = sc.surface(bc + np.array([-8, -2.0, 0.5]), (1, 0, 0), reach=8)
    if q is not None:
        dragon_eye(sc, q, (-1, 0, 0), (0, 0, 1), s=2.8)
    q = sc.surface(bc + np.array([8, -2.0, 0.5]), (-1, 0, 0), reach=8)
    if q is not None:
        dragon_eye(sc, q, (1, 0, 0), (0, 0, 1), s=2.8)
    _kobold_tanker_front(sc, S, cab)
    veh.ground_cut(sc)
    return _beast_fig({"head": cab})


def _kobold_tanker_front(sc, S, cab):
    """The dray's front: a timber cow-catcher shod in iron, a bumper beam, a brass dragon figurehead on the cab
    roof, a glowing firebox door and a brass pressure gauge and whistle under the screen, lanterns swinging from
    corner brackets, riveted cab edges, mudguards over the front wheels and a rope coil on the bumper."""
    Z = veh.ZUP
    fy = cab[1] - 2.2  # the cab's front face
    for x in np.linspace(-4.0, 4.0, 5):  # cow-catcher
        sc.capsule((x * 0.8, fy - 0.3, 5.3), (x, fy - 3.4, 0.9), 0.32, 0.28, PLANK_DK, k=0.05)
    sc.capsule((-4.8, fy - 3.4, 0.9), (4.8, fy - 3.4, 0.9), 0.38, None, K["IRON_DK"], k=0.05)
    sc.capsule((-3.6, fy - 1.9, 3.1), (3.6, fy - 1.9, 3.1), 0.2, None, K["IRON"], k=0.03)
    sc.capsule((-4.8, fy - 0.2, 5.4), (4.8, fy - 0.2, 5.4), 0.45, None, K["WOOD"], k=0.05)  # bumper beam
    for sx in (-1, 1):
        sc.cylinder((sx * 4.8, fy - 0.2, 5.4), veh.X, 0.52, 0.2, 0.06, K["IRON_DK"], k=0.03)
    rope_coil(sc, np.array([-2.8, fy - 0.6, 5.9]), (0, -1, 0.2), R_=0.75, r=0.2, turns=2)
    # firebox door, gauge and whistle under the screen
    sc.box((-2.4, fy - 0.1, 6.6), (1.1, 0.18, 0.85), 0.08, K["IRON_DK"], k=0.04)
    for z in (6.2, 6.6, 7.0):
        sc.box((-2.4, fy - 0.3, z), (0.8, 0.06, 0.08), 0.02, K["FLAME_DK"], k=0.02, mat="glow")
    sc.cylinder((2.5, fy - 0.08, 7.0), (0, -1, 0), 0.6, 0.15, 0.05, K["BRASS"], k=0.04)
    sc.cylinder((2.5, fy - 0.3, 7.0), (0, -1, 0), 0.45, 0.03, 0.02, K["WAX"], k=0.02)
    sc.capsule((2.5, fy - 0.35, 7.0), (2.75, fy - 0.35, 7.3), 0.05, None, K["BLOOD"], k=0.01)
    sc.capsule((3.6, fy + 0.4, 12.4), (3.6, fy + 0.4, 13.6), 0.18, None, K["BRASS"], k=0.03)  # whistle
    sc.cylinder((3.6, fy + 0.4, 13.8), Z, 0.3, 0.3, 0.06, K["BRASS"], k=0.03)
    # dragon figurehead on the roof front
    sc.capsule(cab + (0, -1.4, 3.8), cab + (0, -2.6, 4.6), 0.6, 0.5, K["BRASS"], k=0.1)
    dragon_snout(sc, cab + (0, -3.6, 4.8), (0, -1, 0.15), Z, r=0.6, colour=K["BRASS"])
    # riveted front edges of the cab
    for sx in (-1, 1):
        veh.rivet_line(sc, (sx * 4.5, fy - 0.08, 5.8), (sx * 4.5, fy - 0.08, 11.8), 7, K["IRON_LT"])
    veh.rivet_line(sc, (-4.2, fy - 0.08, 12.0), (4.2, fy - 0.08, 12.0), 9, K["IRON_LT"])
    # lanterns swinging from brackets at the cab's front corners
    for sx in (-1, 1):
        a = np.array([sx * 4.6, fy + 0.4, 11.6])
        b = a + np.array([sx * 1.2, -0.8, 0])
        sc.capsule(a, b, 0.14, None, K["IRON"], k=0.03)
        lantern(sc, b, s=0.7)
    # mudguards over the front wheels
    for sx in (-1, 1):
        veh.fender(sc, (sx * 6.0, -11.0, 2.6), 2.6, 1.6, PLANK_DK)



KOBOLDS = {"kobold_rifleman": kobold_rifleman, "kobold_kneeling": kobold_kneeling, "kobold_gunner": kobold_gunner,
           "kobold_officer": kobold_officer, "kobold_sergeant": kobold_sergeant, "kobold_sniper": kobold_sniper,
           "kobold_scout": kobold_scout, "kobold_medic": kobold_medic, "kobold_radio": kobold_radio,
           "kobold_grenadier": kobold_grenadier, "kobold_shotgunner": kobold_shotgunner,
           "kobold_sword_pistol": kobold_sword_pistol, "kobold_axe": kobold_axe,
           "kobold_cursed_blade": kobold_cursed_blade, "kobold_psycho": kobold_psycho, "kobold_ghillie": kobold_ghillie,
           "kobold_arcanist": kobold_arcanist, "kobold_chaplain": kobold_chaplain, "kobold_bard": kobold_bard,
           "kobold_druid": kobold_druid, "kobold_martial": kobold_martial, "kobold_bearer": kobold_bearer,
           "kobold_flamer": kobold_flamer, "kobold_emplacement": kobold_emplacement,
           "kobold_hypnotist": kobold_hypnotist, "kobold_engineer": kobold_engineer, "kobold_cavalry": kobold_cavalry,
           "kobold_tank": veh._mk(kobold_tank), "kobold_jeep": veh._mk(kobold_jeep), "kobold_apc": veh._mk(kobold_apc),
           "kobold_car": veh._mk(kobold_car), "kobold_tanker": veh._mk(kobold_tanker)}
