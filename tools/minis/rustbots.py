"""Rustbots: the creepy machines of the rust apocalypse. Earnestly scary, not cute: emaciated pipe-and-rebar
bodies, limbs too long and bending the wrong way, cracked porcelain doll faces with one live eye, tendons of cable,
predatory poses. All on rusty bases.
  rb_hollow   a hunched thing in a wired-on porcelain face plate, head cocked, one hand reaching with needle fingers
  rb_skitter  a centipede spine walking on eight human arms, its front reared up with a gaping doll face
  rb_nanny    a stooped IV-stand nanny in a rebar crinoline, cradling a specimen jar of eyes, shears raised
  rb_stalker  a crouched digitigrade hunter with a cluster of camera lenses for a face and scythe fingers
  rb_husk     a mannequin clawing its way out of the dirt, its skull broken open and spider drones pouring out
Helpers: pipe, cable, claw_hand, doll_face, lens_cluster, drone.
"""
import numpy as np

from scene import unit, perp_frame
from characters2 import _beast_fig
from machines import (rust_materials, rust_base, rust_spots, blood, BLOOD, BLOOD_DK, RUST, RUST_DK, RUST_LT, IRON_,
                      IRON_DK, CHROME, EYE)

PORC, PORC_DK, CRACK = "#e2d9c8", "#b8ab94", "#2a2018"
CABLE, RAG, RAG_DK = "#1c1a18", "#8e8676", "#5a5246"
CORE = "#ff5a1a"


def materials(sc):
    rust_materials(sc)
    sc.material("gloss", PORC, PORC_DK)
    sc.material("glow", EYE, CORE, "#ff8a3a")
    sc.material("gloss", "#7a8a62")


def pipe(sc, a, b, r, colour=IRON_, r2=None, sleeve=True):
    """A rusted pipe bone with a piston sleeve over its middle and a knuckle at each end."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    sc.capsule(a, b, r, r2 or r * 0.85, colour, k=0.08, noise=(0.035, 6, 0))
    if sleeve:
        sc.capsule(a + (b - a) * 0.15, a + (b - a) * 0.55, r * 1.3, r * 1.2, RUST, k=0.05, noise=(0.05, 5, 0))


def knuckle(sc, p, r):
    sc.sphere(p, r, RUST_DK, k=0.1, noise=(0.04, 5, 0))


def cable(sc, a, b, sag=0.6, r=0.1, colour=CABLE, n=6):
    """A drooping cable from a to b (both ends should sit inside something)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    pts = [a + (b - a) * t - np.array([0, 0, sag * 4 * t * (1 - t)]) for t in np.linspace(0, 1, n)]
    sc.chain(pts, [r] * n, colour, k=0.04)


def limb(sc, a, b, c, r=0.42, tendons=True):
    """Two-bone pipe limb a-b-c with knuckles and a pair of cable tendons running past the joint."""
    knuckle(sc, a, r * 1.6)
    pipe(sc, a, b, r)
    knuckle(sc, b, r * 1.45)
    pipe(sc, b, c, r * 0.9, r2=r * 0.7)
    if tendons:
        a, b, c = (np.asarray(p, float) for p in (a, b, c))
        side = unit(np.cross(c - a, b - a + 1e-6)) * r * 1.2
        cable(sc, a + (b - a) * 0.3 + side, b + (c - b) * 0.45 + side, sag=-0.3, r=0.08)


def claw_hand(sc, wr, d, palm, n=4, length=2.8, curl=0.35, spread=0.32, r=0.15, colour=IRON_, bloody=0):
    """A thin hand of long jointed fingers ending in needle points; palm = the side the fingers curl towards."""
    d, palm = unit(d), unit(palm)
    side = unit(np.cross(d, palm))
    wr = np.asarray(wr, float)
    sc.box(wr + d * 0.4, (0.55, 0.45, 0.22), 0.12, colour, axes=(side, d), k=0.1)
    for i in range(n):
        s = (i - (n - 1) / 2)
        fd = unit(d + side * s * spread)
        L = length * (1.0 - 0.12 * abs(s))
        p0 = wr + d * 0.7 + side * s * 0.32
        p1 = p0 + fd * L * 0.42
        p2 = p1 + unit(fd + palm * curl) * L * 0.34
        p3 = p2 + unit(fd + palm * curl * 2.4) * L * 0.3
        sc.chain([p0, p1, p2, p3], [r, r * 0.9, r * 0.7, 0.04], colour, k=0.03, sharp=0.95)
        for p in (p1, p2):
            sc.sphere(p, r * 1.25, RUST_DK, k=0.02)
        if i < bloody:  # stained from the second joint to the point
            sc.chain([p2, p3], [r * 0.78, 0.07], BLOOD_DK if i % 2 else BLOOD, k=0.01, sharp=0.97)


def doll_face(sc, c, fwd, up, seed=0, s=1.0, eyes=(True, False), mouth="slit", smile=False, chip=True, porc=PORC,
              pmat="gloss"):
    """A cracked porcelain doll mask over a rusty skull: hollow sockets, one (or two) live red pupils.
    porc / pmat: the face's colour and material (a grimy matte bisque for a buried one)."""
    rng = np.random.default_rng(seed)
    fwd = unit(fwd)
    up = unit(np.asarray(up, float) - fwd * np.dot(up, fwd))
    right = np.cross(fwd, up)
    c = np.asarray(c, float)
    with sc.dense(1.8):
        sc.sphere(c - fwd * 0.55 * s, 1.4 * s, IRON_DK, k=0.15, noise=(0.04, 5, 0))   # the skull behind
        sc.ellipsoid(c, (1.3 * s, 1.0 * s, 1.7 * s), porc, axes=(right, fwd), k=0.12, sharp=0.97, mat=pmat)
        sc.ellipsoid(c + fwd * 0.75 * s - up * 0.1 * s, (0.28 * s, 0.35 * s, 0.25 * s), porc, axes=(right, fwd),
                     k=0.15, sharp=0.97, mat=pmat)  # little nose
        for k_, sd in enumerate((-1, 1)):
            e = c + right * sd * 0.5 * s + up * 0.35 * s
            sc.sphere(e + fwd * 0.95 * s, 0.34 * s, None, op="s", k=0.12)               # deep socket
            sc.sphere(e + fwd * 0.55 * s, 0.3 * s, CRACK, k=0.05)
            if eyes[k_]:
                sc.sphere(e + fwd * 0.72 * s, 0.13 * s, EYE, k=0.01, mat="glow")
        if mouth == "slit":
            sc.box(c + fwd * 0.95 * s - up * 0.75 * s, (0.48 * s, 0.4 * s, 0.05 * s), 0.03, None, axes=(right, fwd),
                   op="s", k=0.05)
        elif mouth == "gape":  # jaw hanging open on a dark throat lined with filed teeth
            m = c + fwd * 0.8 * s - up * 0.85 * s
            sc.ellipsoid(m, (0.55 * s, 0.6 * s, 0.6 * s), None, axes=(right, fwd), op="s", k=0.08)
            sc.sphere(m - fwd * 0.3 * s, 0.5 * s, CRACK, k=0.05)
            for t in np.linspace(-0.4, 0.4, 5):
                for zz in (0.45, -0.5):
                    p = m + right * t * s + up * zz * s + fwd * 0.05 * s
                    sc.capsule(p, p - up * np.sign(zz) * 0.3 * s, 0.07 * s, 0.015, CHROME, k=0.02)
        if chip:  # a piece broken out of the temple, showing the dark inside
            sc.sphere(c + right * 1.0 * s + up * 1.0 * s + fwd * 0.4 * s, 0.5 * s, None, op="s", k=0.05)
        # cracks: jagged random walks painted onto the porcelain
        for k_ in range(3):
            x, y = rng.uniform(-0.9, 0.9), rng.choice([-1, 1]) * rng.uniform(1.0, 1.5)
            ang = np.arctan2(-y, -x) + rng.uniform(-0.6, 0.6)
            for step in range(22):
                q = sc.surface(c + (right * x + up * y) * s + fwd * 3 * s, -fwd, reach=3 * s)
                if q is not None:
                    sc.point(q + fwd * 0.02, CRACK, mat="gloss")
                ang += rng.uniform(-0.7, 0.7)
                x, y = x + 0.07 * np.cos(ang), y + 0.07 * np.sin(ang)
                if abs(x) > 1.2 or abs(y) > 1.6:
                    break
        if smile:  # a painted rosebud smile, too wide
            for t in np.linspace(-0.75, 0.75, 13):
                q = sc.surface(c + (right * t + up * (-0.7 + 0.35 * t * t)) * s + fwd * 3 * s, -fwd, reach=3 * s)
                if q is not None:
                    sc.point(q + fwd * 0.02, "#8a1e1e", mat="gloss")
        for sd in (-1, 1):  # faded rouge
            q = sc.surface(c + (right * sd * 0.75 - up * 0.2) * s + fwd * 3 * s, -fwd, reach=3 * s)
            if q is not None:
                sc.point(q + fwd * 0.02, "#c88a80", mat="gloss")
    return c


def porcelain_mask(sc, c, fwd, up, seed=0, s=1.0):
    """A serene porcelain face plate wired over a riveted iron skull: a thin shell sculpted with brow, nose,
    cheekbones and closed doll lips; one eye hole dark with a red lens deep inside, the other painted half-lidded
    and blind; a piece broken out of the jaw showing the rusted iron jaw and its steel teeth underneath; the plate's edge showing all round so it reads as a mask, held on by wire bands round the skull."""
    rng = np.random.default_rng(seed)
    fwd = unit(fwd)
    up = unit(np.asarray(up, float) - fwd * np.dot(up, fwd))
    rt = np.cross(fwd, up)
    c = np.asarray(c, float)
    F = lambda x, y, z: c + (rt * x + fwd * y + up * z) * s  # noqa: E731
    with sc.dense(1.8):
        # the skull: iron cranium with a riveted seam, a jaw slung under it
        sc.ellipsoid(F(0, -0.55, 0.15), (1.25 * s, 1.4 * s, 1.45 * s), RUST_DK, axes=(rt, fwd), k=0.15,
                     noise=(0.04, 6, 0))
        sc.ellipsoid(F(0, -0.1, -0.9), (0.85 * s, 0.9 * s, 0.6 * s), RUST_DK, axes=(rt, fwd), k=0.15,
                     noise=(0.04, 6, 0))
        # the face plate: an oval shell, sculpted relief on it
        sc.ellipsoid(F(0, 0.05, -0.05), (1.12 * s, 0.85 * s, 1.5 * s), PORC, axes=(rt, fwd), shell=0.1 * s, k=0.08,
                     sharp=0.97, clip=(-fwd, F(0, 0.15, 0)), clipk=0.03, mat="gloss")
        sc.capsule(F(-0.62, 0.78, 0.5), F(0.62, 0.78, 0.5), 0.17 * s, None, PORC, k=0.12 * s, mat="gloss")  # brow
        sc.capsule(F(0, 0.82, 0.38), F(0, 0.98, -0.18), 0.1 * s, 0.16 * s, PORC, k=0.1 * s, mat="gloss")  # nose
        for sd in (-1, 1):
            sc.ellipsoid(F(sd * 0.55, 0.7, -0.25), (0.32 * s, 0.18 * s, 0.24 * s), PORC, axes=(rt, fwd), k=0.15 * s,
                         mat="gloss")  # cheekbones
        sc.ellipsoid(F(0, 0.84, -0.66), (0.24 * s, 0.1 * s, 0.07 * s), "#a8665e", axes=(rt, fwd), k=0.05 * s,
                     mat="gloss")  # closed doll lips
        sc.capsule(F(-0.22, 0.9, -0.66), F(0.22, 0.9, -0.66), 0.025 * s, None, CRACK, k=0.01)
        # eye holes through the plate
        live = F(-0.42, 0.85, 0.2)
        sc.ellipsoid(live, (0.28 * s, 0.6 * s, 0.17 * s), None, axes=(rt, fwd), op="s", k=0.03 * s)
        sc.sphere(F(-0.42, 0.25, 0.2), 0.3 * s, CRACK, k=0.05)
        sc.sphere(F(-0.42, 0.42, 0.2), 0.15 * s, EYE, k=0.01, mat="glow")
        blind = F(0.42, 0.82, 0.2)
        sc.ellipsoid(blind, (0.28 * s, 0.6 * s, 0.17 * s), None, axes=(rt, fwd), op="s", k=0.03 * s)
        sc.sphere(F(0.42, 0.3, 0.2), 0.3 * s, PORC_DK, k=0.05, mat="gloss")  # a blind white glass eye
        sc.capsule(F(0.24, 0.62, 0.3), F(0.6, 0.6, 0.3), 0.08 * s, None, PORC, k=0.05, mat="gloss")  # heavy lid
        # a chunk broken out of the jaw, the iron jaw and its teeth showing through
        sc.sphere(F(0.62, 0.85, -0.95), 0.45 * s, None, op="s", k=0.04 * s)
        for t in np.linspace(0.2, 0.75, 4):
            p = F(t, 0.55, -0.68)
            sc.capsule(p, p - up * 0.3 * s, 0.07 * s, 0.02, CHROME, k=0.02)
        cable(sc, F(0.35, 0.3, -0.95), F(0.8, 0.4, -0.55), sag=0.1, r=0.07 * s, colour=CABLE)
        # wire bands round the back of the skull hold the plate on
        for z in (0.45, -0.45):
            sc.torus(F(0, -0.45, z), unit(up + fwd * 0.08 * np.sign(z)), 1.3 * s, 0.07 * s, Rv=1.5 * s,
                     u=rt, colour=RUST, k=0.03, clip=(fwd, F(0, 0.05, 0)))  # round the back only
        for sd in (-1, 1):
            sc.sphere(F(sd * 1.1, -0.05, 0.0), 0.14 * s, RUST_DK, k=0.03)  # the bolts at its temples
        for a in np.linspace(0, 2 * np.pi, 9, endpoint=False):  # rivets on the skull seam
            p = F(np.sin(a) * 1.28, -0.55 + np.cos(a) * 1.42, 0.75)
            if np.dot(p - c, fwd) < 0:
                sc.sphere(p, 0.08 * s, RUST, k=0.02)
    return c


def lens_cluster(sc, c, fwd, up, s=1.0):
    """A face made of mismatched camera lenses, the biggest one red and staring."""
    fwd = unit(fwd)
    up = unit(np.asarray(up, float) - fwd * np.dot(up, fwd))
    right = np.cross(fwd, up)
    sc.ellipsoid(c - fwd * 0.4 * s, (1.6 * s, 1.5 * s, 1.3 * s), IRON_DK, axes=(right, fwd), k=0.2,
                 noise=(0.05, 5, 0))
    for (x, y, r, glow) in ((0.1, 0.1, 0.75, True), (-0.95, 0.55, 0.42, False), (-0.85, -0.55, 0.35, True),
                            (0.95, -0.6, 0.38, False), (0.9, 0.7, 0.28, True), (-0.1, -1.0, 0.25, False)):
        p = c + (right * x + up * y) * s + fwd * 0.6 * s
        sc.cylinder(p, fwd, r * 1.25 * s, 0.35 * s, 0.06, RUST_DK if r < 0.5 else IRON_, k=0.05)
        sc.sphere(p + fwd * 0.25 * s, r * s, EYE if glow else "#1a2a30", k=0.02, mat="glow" if glow else "gloss")


def drone(sc, c, fwd, up=(0, 0, 1), s=1.0, ground=None):
    """A spider drone: riveted body, three red eyes, six thin legs reaching down to whatever is below."""
    fwd = unit(fwd)
    up = unit(np.asarray(up, float) - fwd * np.dot(up, fwd))
    side = np.cross(fwd, up)
    c = np.asarray(c, float)
    sc.ellipsoid(c + fwd * -0.4 * s, (0.8 * s, 1.1 * s, 0.6 * s), RUST, axes=(side, fwd), k=0.2)
    sc.ellipsoid(c + fwd * 0.75 * s, (0.55 * s, 0.5 * s, 0.45 * s), IRON_DK, axes=(side, fwd), k=0.2)
    for x, z in ((-0.2, 0.15), (0.2, 0.15), (0.0, -0.1)):
        sc.sphere(c + fwd * 1.18 * s + side * x * s + up * z * s, 0.11 * s, EYE, k=0.01, mat="glow")
    for i in range(3):
        for sd in (-1, 1):
            hip = c + side * sd * 0.5 * s + fwd * (0.4 - 0.55 * i) * s
            knee = hip + side * sd * 1.1 * s + up * 0.8 * s + fwd * (0.5 - 0.5 * i) * s
            want = hip + side * sd * 1.9 * s + fwd * (0.9 - 0.9 * i) * s - up * 0.9 * s
            if ground is not None:
                foot = np.array([want[0], want[1], ground - 0.15])
            else:
                foot = sc.surface(want + up * 1.2 * s, -up, reach=3.0 * s)
                foot = want if foot is None else foot - up * 0.05
            sc.chain([hip, knee, foot], [0.13 * s, 0.11 * s, 0.08 * s], IRON_, k=0.03)


# ---------------------------------------------------------------- the bots
def rb_hollow(sc):
    """Hunched and stalking: a rebar ribcage round a glowing core, a doll mask cocked on a bent neck, one hand
    dragging needle fingers by its knee, the other reaching out over the base edge."""
    materials(sc)
    rust_base(sc, radius=10.5, seed=31)
    for hip, knee, foot in (((-1.3, 0.6, 13.6), (-2.3, -1.6, 9.0), (-2.0, 1.6, 3.9)),
                            ((1.3, 0.4, 13.6), (2.7, -3.6, 8.8), (2.0, -2.4, 3.9))):
        limb(sc, hip, knee, foot, r=0.4)
        f = np.array(foot)
        sc.capsule(f + (0, 0.6, -0.4), f + (0, -1.6, -0.55), 0.38, 0.22, IRON_DK, k=0.2)  # blade foot
        sc.capsule(f + (0, 0.5, -0.5), f + (0, 1.4, -0.3), 0.2, 0.06, IRON_DK, k=0.1)     # heel spur
    sc.ellipsoid((0, 0.5, 14.0), (1.9, 1.0, 0.8), RUST_DK, k=0.2, noise=(0.05, 5, 0))       # pelvis
    spine = [np.array(p, float) for p in ((0, 0.8, 14.2), (0, 1.5, 16.6), (0, 1.1, 19.1), (0, -0.4, 21.6),
                                           (0, -1.8, 23.2))]
    sc.chain(spine, [0.45] * 5, IRON_DK, k=0.08)
    for a, b in zip(spine[:-1], spine[1:]):
        sc.torus((a + b) / 2, unit(b - a), 0.5, 0.18, colour=RUST, k=0.05)
    for i, z in enumerate((17.4, 18.6, 19.8, 21.0)):  # rebar ribs, one snapped and splayed
        t = (z - 16.6) / (21.6 - 16.6)
        sp = spine[1] + (spine[3] - spine[1]) * t
        for sd in (-1, 1):
            pts = [sp + (sd * 0.3, 0.1, 0), sp + (sd * 1.9, -0.4, -0.25), sp + (sd * 2.1, -1.8, -0.5),
                   sp + (sd * 1.2, -2.9, -0.7)]
            if i == 2 and sd == 1:
                pts = pts[:3] + [sp + (2.9, -2.4, -0.2)]
            sc.chain(pts, [0.17, 0.16, 0.15, 0.1], RUST, k=0.05, noise=(0.04, 7, 0))
    core = spine[2] + (0, -1.5, -0.2)
    sc.sphere(core, 0.85, CORE, k=0.05, mat="glow")
    sc.torus(core, (0, 0, 1), 0.85, 0.12, colour=IRON_DK, k=0.03)
    for p in (spine[1], spine[3]):
        cable(sc, p, core, sag=0.2, r=0.09)
    sh_r, sh_l = np.array([-2.5, -1.4, 23.0]), np.array([2.5, -1.4, 23.3])
    sc.capsule(sh_r, sh_l, 0.4, 0.4, IRON_, k=0.1, noise=(0.04, 6, 0))                     # shoulder yoke
    # dragging arm: elbow kinked back, fingers trailing towards the ground
    el, wr = np.array([-4.1, 0.2, 17.0]), np.array([-3.9, -2.5, 10.6])
    limb(sc, sh_r, el, wr, r=0.36)
    claw_hand(sc, wr, (0, -0.35, -1), (0, 1, 0), length=3.2, curl=0.25, bloody=3)
    # reaching arm: elbow up high, long fingers splayed for a grab
    el, wr = np.array([4.5, -3.4, 24.6]), np.array([3.2, -7.6, 22.0])
    limb(sc, sh_l, el, wr, r=0.36)
    claw_hand(sc, wr, (-0.2, -1, -0.25), (0, 0, -1), length=3.4, curl=0.45, spread=0.45, bloody=2)
    neck = [spine[-1], np.array([0.2, -2.8, 24.6]), np.array([0.6, -3.4, 25.5])]
    sc.chain(neck, [0.32, 0.3, 0.3], IRON_DK, k=0.06)
    cable(sc, spine[-2], neck[-1] + (0.5, 0.3, -0.3), sag=-0.2, r=0.08)
    hc = np.array([0.9, -4.0, 26.4])
    porcelain_mask(sc, hc, (0.1, -1, -0.25), (0.75, 0, 1), seed=3, s=1.1)
    blood(sc, hc + (0.3, -0.9, -1.3), (0, -1, -0.3), n=3, size=0.3, seed=3, spread=0.4)   # dribbled down the chin
    blood(sc, core + (0, -0.6, -1.0), (0, -1, 0), n=3, size=0.4, seed=4)
    rng = np.random.default_rng(5)
    for x in (-1.8, -0.8, 0.4, 1.5):  # what's left of a shirt, hanging off the yoke in strips
        ln = rng.uniform(3.0, 5.0)
        top = np.array([x, -0.9, 23.2])
        sc.box(top + (rng.uniform(-0.3, 0.3), 0.5, -ln / 2), (0.38, 0.06, ln / 2), 0.05, RAG,
               axes=((1, 0, 0), (0, 0.97, 0.24)), k=0.15, noise=(0.06, 4, 0))
    rust_spots(sc, (0, -0.5, 18), 6, 22, 4)
    return _beast_fig({"head": hc})


def rb_skitter(sc):
    """A segmented spine scuttling low on eight human arms, palms flat on the dirt, its front reared up with two
    more arms reaching and a doll face with its jaw hanging open."""
    materials(sc)
    rust_base(sc, radius=12.5, seed=32)
    spine = [np.array(p, float) for p in ((0, 9.0, 4.3), (0.4, 6.0, 4.7), (-0.3, 3.0, 5.1), (0, 0.0, 5.9),
                                           (0, -2.5, 8.1), (0, -3.8, 11.4), (0, -4.4, 13.4))]
    sc.chain(spine, [0.55, 0.6, 0.65, 0.7, 0.65, 0.55, 0.45], IRON_DK, k=0.1)
    for i, p in enumerate(spine[:-1]):  # carapace plates
        d = unit(spine[i + 1] - p)
        sc.ellipsoid(p + (0, 0, 0.5), (1.5 - 0.08 * i, 1.0, 0.75), RUST if i % 2 else RUST_LT,
                     axes=((1, 0, 0), d), k=0.15, noise=(0.05, 5, 0))
    for i in range(4):  # the walking arms
        p = spine[i]
        for sd in (-1, 1):
            sh = p + (sd * 1.2, 0, 0.3)
            el = p + (sd * 3.6, 0.6 * sd * (1 if i % 2 else -1), 4.4)
            wr = np.array([sd * 5.0, p[1] - 0.8, 4.0])
            limb(sc, sh, el, wr, r=0.32, tendons=False)
            claw_hand(sc, wr, (sd * 0.5, -1, -0.45), (0, 0, -1), length=2.2, curl=0.15, spread=0.4, r=0.13)
    for sd in (-1, 1):  # the front pair, rearing up and reaching
        sh = spine[4] + (sd * 1.4, 0, 1.2)
        el = np.array([sd * 3.4, -4.0, 13.8])
        wr = np.array([sd * 2.4, -8.0, 12.2])
        limb(sc, sh, el, wr, r=0.34)
        claw_hand(sc, wr, (-sd * 0.25, -1, 0.15), (0, 0, -1), length=3.0, curl=0.45, spread=0.45, bloody=4)
    hc = np.array([0, -5.2, 14.4])
    doll_face(sc, hc, (0, -1, 0.25), (-0.35, 0.2, 1), seed=8, eyes=(True, True), mouth="gape", s=1.05)
    blood(sc, hc + (0, -0.6, -1.4), (0, -1, 0.1), n=4, size=0.32, seed=8, spread=0.5)
    for k_ in range(3):  # torn wires trailing from its tail end
        a = spine[0] + (0, 0.4, 0)
        b = np.array([(k_ - 1) * 1.6, 11.0 + k_ * 0.3, 3.15])
        cable(sc, a, b, sag=-0.2, r=0.1)
    rust_spots(sc, (0, 2, 6), 6, 18, 5)
    return _beast_fig({"head": hc})


def rb_nanny(sc):
    """Tall and stooped on a three-caster IV stand, a rebar crinoline hung with rags, a bonnet round a smiling doll
    face that looks down at the specimen jar of floating eyes cradled in its arm; the other hand raises open shears."""
    materials(sc)
    rust_base(sc, radius=10.5, seed=33)
    hub = np.array([0, 0.5, 4.4])
    for k_ in range(3):  # caster feet
        a = np.radians(90 + 120 * k_)
        w = hub + (4.0 * np.cos(a), 4.0 * np.sin(a), -0.65)
        sc.capsule(hub, w + (0, 0, 0.55), 0.3, 0.25, IRON_, k=0.08)
        sc.torus(w, (-np.sin(a), np.cos(a), 0), 0.45, 0.22, colour=IRON_DK, k=0.05)
    sc.capsule(hub, hub + (0, 0, 9.4), 0.35, 0.3, CHROME, k=0.05)                             # the pole
    hoops = [(5.4, 3.9), (8.2, 3.4), (11.0, 2.6), (13.4, 1.7)]
    for z, R in hoops:
        sc.torus((0, 0.5, z), (0, 0, 1), R, 0.14, colour=RUST, k=0.05, noise=(0.03, 7, 0))
    for k_ in range(6):  # crinoline ribs, from the waist out to each hoop
        a = np.radians(30 + 60 * k_)
        pts = [np.array([R * np.cos(a), 0.5 + R * np.sin(a), z]) for z, R in hoops[::-1]]
        sc.chain([np.array([0, 0.5, 14.0])] + pts, [0.13] * 5, RUST_DK, k=0.05)
    sc.capsule((0, 0.5, 13.4), (0, 0.5, 5.4), 0.4, 0.4, CHROME, k=0.1)
    rng = np.random.default_rng(9)
    for k_ in range(7):  # rags of the old dress hanging off the hoops
        a = rng.uniform(0, 2 * np.pi)
        z, R = hoops[rng.integers(1, 4)]
        top = np.array([R * np.cos(a), 0.5 + R * np.sin(a), z])
        ln = rng.uniform(2.5, 4.5)
        out = np.array([np.cos(a), np.sin(a), 0])
        sc.box(top + out * 0.25 - (0, 0, ln / 2 - 0.2), (0.4, 0.06, ln / 2), 0.05, RAG if k_ % 2 else RAG_DK,
               axes=(np.cross((0, 0, 1), out), out), k=0.12, noise=(0.06, 4, 0))
    spine = [np.array(p, float) for p in ((0, 0.5, 13.6), (0, 0.9, 16.6), (0, 0.1, 19.6), (0, -1.6, 22.1))]
    sc.chain(spine, [0.45] * 4, IRON_DK, k=0.08)
    sc.ellipsoid((0, 0.2, 18.4), (1.9, 1.35, 3.0), "#5e4c50", k=0.3, noise=(0.05, 4, 0))  # bodice, faded mauve
    sc.ellipsoid((0, -0.6, 17.6), (1.45, 0.75, 2.4), "#a89c88", k=0.2, sharp=0.9, noise=(0.06, 4, 0))  # apron
    sh_r, sh_l = np.array([-2.2, -1.6, 22.0]), np.array([2.2, -1.6, 22.2])
    sc.capsule(sh_r, sh_l, 0.42, 0.42, IRON_, k=0.15)
    neck = [spine[-1], np.array([0, -2.8, 24.1]), np.array([0.3, -3.7, 25.4])]
    sc.chain(neck, [0.32, 0.28, 0.28], IRON_DK, k=0.06)
    for o in (-0.35, 0.35):
        cable(sc, spine[-1] + (o, 0.2, -0.3), neck[-1] + (o, 0, -0.2), sag=-0.25, r=0.08)
    hc = np.array([0.6, -4.3, 26.0])
    fwd, up = unit((0, -1, -0.6)), (0.5, -0.3, 1)
    doll_face(sc, hc, fwd, up, seed=11, eyes=(False, True), mouth=None, smile=True, chip=False)
    upv = unit(np.asarray(up) - fwd * np.dot(up, fwd))
    sc.ellipsoid(hc - fwd * 0.5 + upv * 0.25, (1.95, 1.6, 2.15), "#4a3e3c", shell=0.16, k=0.1,
                 clip=(fwd, hc + fwd * 0.25), noise=(0.04, 5, 0))                                # bonnet
    sc.torus(hc + fwd * 0.2, fwd, 1.8, 0.24, Rv=2.05, colour="#8a7e70", k=0.1, noise=(0.08, 9, 0))  # frill
    # cradling arm, forearm across the body with the bundle on it
    el, wr = np.array([2.7, -2.6, 17.4]), np.array([-0.8, -3.8, 17.6])
    limb(sc, sh_l, el, wr, r=0.33)
    claw_hand(sc, wr, (-1, -0.2, 0.3), (0, 1, 0.4), n=4, length=1.8, curl=0.8)
    # cradled like a baby: a big specimen jar of cloudy fluid with eyes floating in it, a rusted lid wired on and a
    # paper label; two of the eyes still glow
    jc = np.array([0.7, -3.75, 19.2])
    up_ = np.array([0, 0, 1.0])
    sc.cylinder(jc, up_, 1.05, 1.45, 0.25, "#7a8a62", k=0.05, mat="gloss")  # murky green glass full of fluid
    rng_j = np.random.default_rng(13)
    for k_, (a, z) in enumerate(((-1.9, 0.35), (-1.2, -0.55), (-2.5, -0.5), (-0.6, 0.6), (-1.6, -0.1))):
        d = np.array([np.cos(a), np.sin(a), 0])
        e = jc + d * 0.92 + up_ * z  # pressed up against the glass, bulging through the murk
        look = unit(d + rng_j.normal(size=3) * 0.25)
        sc.sphere(e, 0.32, "#e8e0cc", k=0.02, sharp=1.0, mat="gloss")
        sc.sphere(e + look * 0.24, 0.13, EYE if k_ < 2 else "#3a5a4a", k=0.01, sharp=1.0,
                  mat="glow" if k_ < 2 else "gloss")
    sc.cylinder(jc + up_ * 1.5, up_, 1.12, 0.2, 0.06, RUST_DK, k=0.05, noise=(0.04, 6, 0))     # lid
    sc.torus(jc + up_ * 1.25, up_, 1.08, 0.07, colour=IRON_, k=0.02)                          # wire bail
    sc.box(jc + unit((-0.3, -1, 0)) * 1.08 + up_ * 0.1, (0.55, 0.04, 0.45), 0.04, "#c8b88a",
           axes=(unit((1, -0.3, 0)), unit((-0.3, -1, 0))), k=0.03)                           # label
    for zz in (0.2, 0.0):
        sc.capsule(jc + unit((-0.3, -1, 0)) * 1.12 + up_ * zz + unit((1, -0.3, 0)) * -0.35,
                   jc + unit((-0.3, -1, 0)) * 1.12 + up_ * zz + unit((1, -0.3, 0)) * 0.3, 0.025, None, CRACK, k=0.01)
    # shears hand, raised and open
    el, wr = np.array([-4.2, -0.8, 18.8]), np.array([-4.0, -3.6, 21.4])
    limb(sc, sh_r, el, wr, r=0.33)
    claw_hand(sc, wr, (0.1, -0.4, 1), (1, 0, 0), n=4, length=1.6, curl=0.9)
    piv = wr + np.array([0.3, -0.3, 1.6])
    for sd in (-1, 1):
        d = unit((sd * 0.35, -0.55, 1))
        sc.box(piv + d * 2.2, (0.35, 2.3, 0.06), 0.04, CHROME, axes=(unit(np.cross(d, (1, 0, 0))), d), k=0.03)
        sc.torus(piv - d * 1.0, (1, 0, 0), 0.5, 0.13, colour=IRON_DK, k=0.05)
        sc.capsule(piv, piv - d * 0.6, 0.15, 0.13, IRON_DK, k=0.05)
    sc.sphere(piv, 0.3, IRON_DK, k=0.05)
    for sd in (-1, 1):
        d = unit((sd * 0.35, -0.55, 1))
        blood(sc, piv + d * 3.2, np.cross(d, (1, 0, 0)) * sd, n=2, size=0.3, seed=20 + sd, spread=0.4)
    blood(sc, (0, -1.4, 16.6), (0, -1, 0), n=3, size=0.45, seed=21)  # the apron
    rust_spots(sc, (0, -0.5, 16), 6, 20, 6)
    return _beast_fig({"head": hc})


def rb_stalker(sc):
    """Crouched low on backward-bending legs, spine bristling, a long neck pushing a lens-cluster face forward;
    one arm hooked into the dirt, the other a scythe of four long fingers held up to strike."""
    materials(sc)
    rust_base(sc, radius=10.5, seed=34)
    for sd in (-1, 1):
        hip = np.array([sd * 1.4, 1.8, 13.4])
        knee = np.array([sd * 2.1, -1.8, 10.4])
        hock = np.array([sd * 1.9, 3.0, 6.6])
        toe = np.array([sd * 2.0, 0.2, 3.6])
        limb(sc, hip, knee, hock, r=0.42)
        pipe(sc, hock, toe, 0.32, sleeve=False)
        knuckle(sc, hock, 0.55)
        for t in (-0.5, 0.0, 0.5):  # three hooked toes
            d = unit((t, -1, -0.15))
            sc.chain([toe, toe + d * 1.3 + (0, 0, 0.2), toe + d * 2.0 - (0, 0, 0.45)], [0.25, 0.18, 0.05], IRON_DK,
                     k=0.05)
    spine = [np.array(p, float) for p in ((0, 1.8, 14.0), (0, 0.6, 16.6), (0, -1.8, 18.6), (0, -4.2, 19.4))]
    sc.chain(spine, [0.6, 0.7, 0.65, 0.5], IRON_DK, k=0.1)
    sc.ellipsoid((0, -0.2, 17.0), (2.0, 2.6, 1.5), RUST, axes=((1, 0, 0), unit((0, -1, 0.55))), k=0.3,
                 noise=(0.05, 5, 0))
    for t in np.linspace(0.1, 0.9, 6):  # dorsal spikes of bent rebar
        i = int(t * 3)
        p = spine[i] + (spine[i + 1] - spine[i]) * (t * 3 - i)
        sc.capsule(p + (0, 0, 0.5), p + (0, 0.8, 2.6 - abs(t - 0.5) * 1.6), 0.22, 0.03, RUST_DK, k=0.06)
    neck = [spine[-1], np.array([0, -6.0, 20.6]), np.array([0, -7.4, 20.8])]
    sc.chain(neck, [0.42, 0.36, 0.35], IRON_DK, k=0.06)
    for o in (-0.4, 0.4):
        cable(sc, spine[-2] + (o, 0, 0.2), neck[-1] + (o, 0.3, -0.2), sag=0.5, r=0.08)
    hc = np.array([0, -8.4, 20.7])
    lens_cluster(sc, hc, (0, -1, -0.1), (0.25, 0, 1))
    sh_r, sh_l = spine[2] + (-1.7, -0.4, 0.4), spine[2] + (1.7, -0.4, 0.4)
    sc.capsule(sh_r, sh_l, 0.45, 0.45, IRON_, k=0.15)
    # left arm propped on its knuckles in the dirt ahead
    el, wr = np.array([3.6, -3.4, 14.6]), np.array([3.2, -6.0, 5.2])
    limb(sc, sh_l, el, wr, r=0.38)
    claw_hand(sc, wr, (0.2, -0.6, -1), (0, 1, -0.2), n=3, length=2.4, curl=0.5, bloody=1)
    # right arm raised high, the scythe fingers curled forward
    el, wr = np.array([-4.2, 0.2, 22.6]), np.array([-3.6, -3.4, 25.6])
    limb(sc, sh_r, el, wr, r=0.38)
    claw_hand(sc, wr, (0.1, -0.5, 1), (0, -1, -0.2), n=4, length=4.6, curl=0.55, spread=0.18, r=0.17, colour=CHROME,
              bloody=4)
    rust_spots(sc, (0, -1, 17), 5, 18, 7)
    return _beast_fig({"head": hc})


def rb_husk(sc):
    """A mannequin dragging itself up out of the dirt: one arm clawing at the sky, its face tipped back with the top
    of the skull broken away, and spider drones pouring out of the hole and across the base. Long buried: a riveted
    iron mannequin frame with only flakes of its old bisque skin left, grimed with dirt and rust bleed."""
    materials(sc)
    rust_base(sc, radius=10.5, seed=35)
    BISQUE, GRIME = "#a89a82", "#6e5e44"
    tc = np.array([1.0, 2.2, 3.6])
    tax = (unit((1, 0.3, 0)), unit((-0.3, 1, 0.9)))
    sc.ellipsoid(tc, (3.2, 2.2, 2.4), IRON_, axes=tax, k=0.3, sharp=0.9, noise=(0.04, 6, 0))  # iron torso, half buried
    rng = np.random.default_rng(15)
    for k_ in range(4):  # flakes of the old bisque skin still clinging on
        d = unit(np.array([rng.uniform(-1, 1), rng.uniform(-1, 0.2), rng.uniform(0.5, 1.0)]))
        q = sc.surface(tc + d * 5, -d)
        if q is not None:
            u, v = perp_frame(d)
            sc.ellipsoid(q, (rng.uniform(0.6, 1.1), rng.uniform(0.5, 0.9), 0.12), BISQUE, axes=(u, v), k=0.06,
                         sharp=0.95, noise=(0.05, 6, 0))
    for k_ in range(5):  # dirt heaped round it
        a = k_ * 1.3
        sc.ellipsoid(tc + (3.2 * np.cos(a), 2.6 * np.sin(a), -0.6), (1.6, 1.3, 0.7), "#6e5e44", k=0.5,
                     noise=(0.1, 3, 0))
    hc = np.array([-0.4, -0.8, 6.8])
    sc.capsule(tc + (-0.6, -1.0, 1.2), hc + (0.2, 0.6, -0.4), 0.7, 0.55, IRON_DK, k=0.2, noise=(0.04, 6, 0))  # neck
    for t in (0.3, 0.6):
        p = tc + (-0.6, -1.0, 1.2) + (hc + (0.2, 0.6, -0.4) - tc - (-0.6, -1.0, 1.2)) * t
        sc.torus(p, hc - tc, 0.68, 0.13, colour=RUST, k=0.04)  # neck rings
    fwd, up = unit((0.2, -0.75, 0.65)), (0.1, 0.65, 0.75)
    doll_face(sc, hc, fwd, up, seed=14, eyes=(True, False), mouth="gape", s=1.3, chip=False, porc=BISQUE, pmat=None)
    upv = unit(np.asarray(up) - fwd * np.dot(up, fwd))
    hole = hc + upv * 1.7 * 1.3 - fwd * 0.4
    sc.sphere(hole, 1.15, None, op="s", k=0.08)  # the skull broken open
    sc.sphere(hole - upv * 0.9, 0.9, CRACK, k=0.1)
    # grime: dirt caked in the face's hollows and rust bleeding down from the break
    side = np.cross(fwd, upv)
    for k_ in range(9):
        o = side * rng.uniform(-1.1, 1.1) + upv * rng.uniform(-1.6, 1.4)
        q = sc.surface(hc + o * 1.3 + fwd * 4, -fwd, reach=5)
        if q is not None:
            sc.ellipsoid(q, (rng.uniform(0.25, 0.5), rng.uniform(0.2, 0.4), 0.08), GRIME if k_ % 3 else RUST,
                         axes=(side, upv), k=0.05, sharp=0.95, noise=(0.05, 7, 0))
    for x in (-0.5, 0.35, 0.8):  # rust streaks running down from the broken crown
        pts = []
        for t in np.linspace(1.5, 0.2, 5):
            q = sc.surface(hc + (side * x + upv * t) * 1.3 + fwd * 4, -fwd, reach=5)
            if q is not None:
                pts.append(q)
        if len(pts) > 1:
            sc.chain(pts, list(np.linspace(0.18, 0.08, len(pts))), RUST, k=0.03, sharp=0.97)
    # arm clawing upwards out of the ground: iron limb, a shard of bisque left on the forearm
    sh = tc + (2.6, -0.4, 1.6)
    el, wr = np.array([5.2, -1.4, 9.2]), np.array([4.0, -3.4, 13.4])
    knuckle(sc, sh, 0.9)
    pipe(sc, sh, el, 0.55)
    knuckle(sc, el, 0.65)
    sc.capsule(el, wr, 0.6, 0.45, IRON_, k=0.1, noise=(0.04, 6, 0))
    sc.capsule(el + (wr - el) * 0.45, el + (wr - el) * 0.8, 0.66, 0.56, BISQUE, k=0.08, noise=(0.05, 6, 0),
               clip=((-0.2, -1, 0.1), el + (wr - el) * 0.6))  # a shard of the bisque skin left on the back of it
    sc.capsule(el + (0.2, -0.4, 0.8), el + (-0.1, -1.0, 2.4), 0.32, None, None, op="s", k=0.05)  # bisque broken
    sc.capsule(el + (-0.1, -0.5, 0.6), el + (-0.25, -1.05, 2.5), 0.22, None, IRON_DK, k=0.05)    # the bone rod inside
    cable(sc, el + (0.1, -0.3, 0.6), el + (-0.2, -1.2, 2.6), sag=-0.1, r=0.1, colour=RUST_DK)       # wires showing
    for t in (0.6, 0.85):
        sc.torus(el + (wr - el) * t, wr - el, 0.5, 0.1, colour=GRIME, k=0.05, noise=(0.04, 8, 0))  # dirt rings
    claw_hand(sc, wr, (-0.2, -0.4, 1), (0, -1, 0.3), n=4, length=2.6, curl=0.6, spread=0.5, r=0.16, colour=IRON_,
              bloody=2)
    blood(sc, hc + fwd * 1.2 - upv * 1.2, fwd, n=3, size=0.4, seed=14)
    # the drones: two crawling out of the skull, the rest fanning out over the base
    drone(sc, hole + upv * 0.3 + fwd * 0.6, unit(fwd + upv * 0.5), upv, s=0.7)
    drone(sc, hc + upv * 1.2 + np.cross(fwd, upv) * 1.4, unit((-1, -0.3, 0.6)), unit((-0.6, 0.2, 1)), s=0.6)
    for (x, y, a) in ((-5.4, -2.6, 200), (-3.2, -6.4, 250), (3.8, -6.2, 290), (6.4, 3.0, 20), (-5.8, 3.2, 150)):
        f = np.radians(a)
        drone(sc, (x, y, 3.9), (np.cos(f), np.sin(f), 0), s=0.75, ground=3.05)
    rust_spots(sc, tc + (0, 0, 2), 4, 14, 8, colours=(RUST, RUST_LT, GRIME))
    return _beast_fig({"head": hc})


RUSTBOTS = {"rb_hollow": rb_hollow, "rb_skitter": rb_skitter, "rb_nanny": rb_nanny, "rb_stalker": rb_stalker,
            "rb_husk": rb_husk}
