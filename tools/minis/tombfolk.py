"""Tomb folk: the mummy, the ghoul, the wraith and the death knight (undead), the mud-wading troll and the hyena
person with its staff (demihuman). Each stands on its own base in its own pose. See GUIDE.md and NOTES.md.

Shared helpers: `strip_loop` (a flat strip of cloth laid round a closed loop), `wrap_limb` / `wrap_probe`
(bandage turns round a limb, or round whatever the probes find), `claw_hand` (long bony fingers ending in claws),
`ik2` (a two-bone elbow for arms of any length), `drip` (a hanging droplet run)."""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L
from monsters import Frame, tail, beast_head
from scene import unit, perp_frame, rot_point
from characters2 import (std_material, cape, skirt, plate, plate_armour, head_frame, socket_eye, _beast_fig,
                         BONE, IVORY, GOLD)
from squad import place_hand, hold
from horde import hold_shaft
from oddities import catmull, splat, eyeball, BLOOD, BLOOD_DK

MOUTH_, TEETH_ = "#4a141a", "#ece4cf"


# ---------------------------------------------------------------- helpers
def strip_loop(sc, pts, outs, colour, width=0.42, thick=0.1, k=0.05, closed=True, noise=(0.03, 7.0, 0)):
    """A flat strip of cloth through pts, lying on a surface whose outward normals at the points are outs."""
    P = list(pts) + ([pts[0]] if closed else [])
    O = list(outs) + ([outs[0]] if closed else [])
    for i in range(len(P) - 1):
        a, b = np.asarray(P[i], float), np.asarray(P[i + 1], float)
        ln = np.linalg.norm(b - a)
        if ln < 1e-4:
            continue
        t = (b - a) / ln
        o = unit(np.asarray(O[i]) + O[i + 1])
        o = o - t * np.dot(o, t)
        if np.linalg.norm(o) < 1e-6:
            continue
        sc.box((a + b) / 2, (ln / 2 + 0.06, thick, width / 2), 0.07, colour, axes=(t, unit(o)), k=k, noise=noise)


def wrap_limb(sc, a, b, ra, rb, colour, seed=0, gaps=0.18, pitch=0.42, tilt=0.32, width=0.44, start=0.0, end=1.0,
              m=12, colours=None):
    """Bandage turns round the limb a->b (radius ra..rb), each tilted a little the other way from the last, with
    random turns left out so the skin shows through. colours: optional list to pick each turn's colour from."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    ln = np.linalg.norm(b - a)
    u0, v0 = perp_frame(d)
    rng = np.random.default_rng(seed)
    n = max(1, int(round(ln * (end - start) / pitch)))
    for i in range(n):
        t = start + (end - start) * (i + 0.5) / n
        skip = rng.random() < gaps
        ang = rng.uniform(0, 2 * np.pi)
        tl = tilt * rng.uniform(0.4, 1.0) * (1 if i % 2 else -1)
        col = colours[rng.integers(len(colours))] if colours else colour
        if skip:
            continue
        r = ra + (rb - ra) * t + 0.05
        w = u0 * np.cos(ang) + v0 * np.sin(ang)
        nrm = unit(d + w * tl)
        uu = unit(w - nrm * np.dot(w, nrm))
        vv = np.cross(nrm, uu)
        c = a + (b - a) * t
        pts, outs = [], []
        for th in np.linspace(0, 2 * np.pi, m, endpoint=False):
            e = uu * np.cos(th) * np.sqrt(1 + tl * tl) + vv * np.sin(th)
            pts.append(c + e * r)
            outs.append(unit(e - d * np.dot(e, d)))
        strip_loop(sc, pts, outs, col, width=width)


def wrap_probe(sc, c, nrm, ref, colour, m=16, reach=7.0, lift=0.04, width=0.44):
    """A bandage turn round whatever has been built so far, in the plane through c with normal nrm: each point
    is probed from outside. Returns False when a probe missed (the turn is then left out)."""
    nrm = unit(nrm)
    u = unit(np.asarray(ref, float) - nrm * np.dot(ref, nrm))
    v = np.cross(nrm, u)
    pts, outs = [], []
    for th in np.linspace(0, 2 * np.pi, m, endpoint=False):
        e = u * np.cos(th) + v * np.sin(th)
        q = sc.surface(c + e * reach, -e, reach=reach)
        if q is None:
            return False
        pts.append(q + e * lift)
        outs.append(e)
    strip_loop(sc, pts, outs, colour, width=width)
    return True


def strip(sc, ctrl, colour, width=0.5, thick=0.1, n=10, twist=0.0, up=(0, 0, 1), k=0.08, noise=(0.03, 6.0, 0)):
    """A loose hanging strip (bandage end, rag) along a Catmull-Rom path; its flat faces roughly `up`-ish."""
    P = catmull(ctrl, n)
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        t = unit(b - a)
        o = np.asarray(up, float) - t * np.dot(up, t)
        if np.linalg.norm(o) < 1e-3:
            o = perp_frame(t)[0]
        o = unit(o)
        if twist:
            w = np.cross(t, o)
            ang = twist * i / len(P)
            o = unit(o * np.cos(ang) + w * np.sin(ang))
        sc.box((a + b) / 2, (np.linalg.norm(b - a) / 2 + 0.06, thick, width / 2 * (1 - 0.3 * i / len(P))), 0.07,
               colour, axes=(t, o), k=k, noise=noise)
    return P


def ik2(sh, wr, pole, l1, l2):
    """Elbow for a two-bone limb of bone lengths l1, l2 from sh to wr, bending toward pole."""
    sh, wr = np.asarray(sh, float), np.asarray(wr, float)
    v = wr - sh
    dd = min(np.linalg.norm(v), l1 + l2 - 1e-3)
    a = (l1 ** 2 - l2 ** 2 + dd ** 2) / (2 * dd)
    h = np.sqrt(max(l1 ** 2 - a ** 2, 0.0))
    v = unit(v)
    p = np.asarray(pole, float) - v * np.dot(pole, v)
    p = unit(p) if np.linalg.norm(p) > 1e-6 else perp_frame(v)[0]
    return sh + v * a + p * h


def claw_hand(sc, wr, fwd, palm, side, skin, claw_col, size=1.0, curl=0.45, splay=0.3, finger=1.0, claw_len=0.8,
              claw_r=0.11):
    """Long bony hand: a narrow palm, four three-jointed fingers fanned by `splay` and curled by `curl` (radians
    per joint), a thumb, and a hooked claw on every tip. Returns the fingertips."""
    f = unit(fwd)
    n = unit(np.asarray(palm, float) - f * np.dot(palm, f))
    s = np.cross(f, n) * (1 if side == R else -1)  # toward the thumb
    wr = np.asarray(wr, float)
    sc.ellipsoid(wr + f * 0.5 * size, (0.42 * size, 0.62 * size, 0.19 * size), skin, axes=(s, f), k=0.12, sharp=0.97)
    tips = []
    for i, a in enumerate(np.linspace(splay, -splay, 4)):
        p = wr + f * 0.95 * size + s * (0.33 - 0.22 * i) * size
        d0 = unit(f * np.cos(a) + s * np.sin(a))
        pts, ang = [p], 0.0
        for ln in (0.62, 0.46, 0.34):
            ang += curl
            d = unit(d0 * np.cos(ang) + n * np.sin(ang))
            p = p + d * ln * size * finger * (0.85 if i == 3 else 1.0)
            pts.append(p)
        sc.chain(pts, [0.15 * size, 0.13 * size, 0.115 * size, 0.1 * size], skin, k=0.05, sharp=0.97)
        for q in pts[1:-1]:
            sc.sphere(q, 0.14 * size, skin, k=0.05, sharp=0.97)  # knobbly knuckles
        hook = unit(d * np.cos(curl) + n * np.sin(curl))
        sc.chain([p, p + d * claw_len * 0.5 * size + n * 0.05, p + hook * claw_len * size],
                 [claw_r * size, claw_r * 0.75 * size, 0.07], claw_col, k=0.03, sharp=1.0, mat="gloss")
        tips.append(p)
    tb = wr + f * 0.3 * size + s * 0.38 * size
    d1 = unit(f * 0.5 + s * 0.7 + n * 0.35)
    d2 = unit(f * 0.8 + s * 0.2 + n * 0.45)
    p1 = tb + d1 * 0.55 * size
    p2 = p1 + d2 * 0.5 * size
    sc.chain([tb, p1, p2], [0.17 * size, 0.14 * size, 0.11 * size], skin, k=0.06, sharp=0.97)
    sc.chain([p2, p2 + d2 * claw_len * 0.6 * size], [claw_r * size, 0.07], claw_col, k=0.03, sharp=1.0, mat="gloss")
    return tips


def drip(sc, top, length, r, colour, mat="gloss", wobble=(0.0, 0.0)):
    """A run of liquid hanging from `top`: a thin neck swelling to a drop."""
    top = np.asarray(top, float)
    mid = top + np.array([wobble[0], wobble[1], -length * 0.55])
    end = top + np.array([wobble[0] * 1.3, wobble[1] * 1.3, -length])
    sc.chain([top, mid, end], [r * 0.9, max(r * 0.55, 0.11), r * 0.95], colour, k=0.08, mat=mat, sharp=0.9)
    sc.sphere(end + np.array([0, 0, -r * 0.3]), r * 1.15, colour, k=0.1, mat=mat, sharp=0.9)


def bony_arm(sc, sh, el, wr, skin, r=(0.62, 0.46, 0.36)):
    """A thin arm drawn straight from joints (for creatures whose hands are drawn by claw_hand)."""
    sc.capsule(sh, el, r[0], r[1], skin, k=0.3, sharp=0.97)
    sc.sphere(el, r[1] * 1.12, skin, k=0.2, sharp=0.97)
    sc.capsule(el, wr, r[1], r[2], skin, k=0.25, sharp=0.97)


# ---------------------------------------------------------------- mummy
def khopesh(sc, g, d, toward, bronze, grip_col, gold, size=1.0):
    """Sickle-sword: wrapped grip, a straight neck, then a broad blade hooking round toward `toward`."""
    d = unit(d)
    w = unit(np.asarray(toward, float) - d * np.dot(toward, d))
    nface = np.cross(d, w)
    S = size
    sc.capsule(g - d * 0.8 * S, g + d * 0.7 * S, 0.2 * S, 0.19 * S, grip_col, k=0.04, noise=(0.02, 12, 2))
    sc.sphere(g - d * 0.95 * S, 0.27 * S, gold, k=0.05, sharp=1.0)
    sc.box(g + d * 0.85 * S, (0.55 * S, 0.13 * S, 0.2 * S), 0.06, gold, axes=(w, d), k=0.04, sharp=1.0)
    top = g + d * 3.0 * S
    sc.box((g + d * 0.9 * S + top) / 2, (0.24 * S, np.linalg.norm(top - g - d * 0.9 * S) / 2 + 0.05, 0.1 * S), 0.06,
           bronze, axes=(w, d), k=0.04, sharp=1.0)
    Rc = 1.75 * S
    C = top + w * Rc
    arc = [C + Rc * (-w * np.cos(p) + d * np.sin(p)) for p in np.linspace(0, 2.5, 12)]
    for i in range(len(arc) - 1):
        a, b = arc[i], arc[i + 1]
        t = unit(b - a)
        mid = (a + b) / 2
        out = unit(mid - C)
        wd = (0.62 - 0.38 * (i / (len(arc) - 2)) ** 1.5) * S
        sc.box(mid + out * wd * 0.35, (np.linalg.norm(b - a) / 2 + 0.06, wd, 0.09 * S), 0.04, bronze,
               axes=(t, out), k=0.03, sharp=1.0)
    for i in range(1, len(arc) - 2):  # a bright honed edge along the outside of the hook
        mid = arc[i]
        out = unit(mid - C)
        wd = (0.62 - 0.38 * (i / (len(arc) - 2)) ** 1.5) * S
        q = mid + out * (wd * 1.33)
        sc.point(q + nface * 0.1 * S, "#e0c890")
        sc.point(q - nface * 0.1 * S, "#e0c890")
    return arc[-1]


def mummy(sc):
    """A mummy lurching out of its tomb: a bronze khopesh raised high to cleave, the other hand clawing forward,
    linen wrappings worn through to the dark resin-cured skin, a beaded broad collar, a scarab amulet and gold
    arm rings, loose strips trailing to the sand. Cold pinpoints of light in its sunken eyes."""
    SKIN, LINEN, LINEN_DK, LINEN_LT = "#4e3626", "#cbbd98", "#9e8b64", "#ddd2b2"
    LAPIS, CARNELIAN, TURQ, BRONZE, GRIP = "#24428c", "#9a3220", "#3c9c8c", "#a8783a", "#3a2a1a"
    SAND, STONE, JAR, EYE = "#b49c70", "#a8977a", "#ddd2ba", "#a6f0de"
    std_material(sc)
    sc.material("metal", GOLD, BRONZE)
    sc.material("gloss", LAPIS, CARNELIAN, TURQ)
    sc.material("matte", LINEN, LINEN_DK, LINEN_LT)
    sc.material("glow", EYE)
    sc.material("satin", JAR)
    sc.texture((0.05, 6.0, 0), SKIN)
    base(sc, ground=SAND, rock=STONE, radius=12.0, rocks=[(9.0, 2.5, 1.5, 1.2, 0.6)])
    with sc.part("base"):
        ax = (0.86, -0.5, 0)
        sc.box((-5.6, 5.2, 3.4), (3.3, 1.7, 0.5), 0.2, STONE, axes=(ax, (0.5, 0.86, 0)), k=0.1,
               noise=(0.05, 3.0, 0))  # a toppled lid slab
        for t in (-2.2, -0.6, 1.0, 2.6):  # carved bands on it
            c = np.array([-5.6, 5.2, 3.9]) + np.array(ax) * t
            sc.box(c, (0.12, 1.5, 0.1), 0.04, None, axes=(ax, (0.5, 0.86, 0)), op="s", k=0.03)
        jc, jd = np.array([6.2, -4.4, 3.75]), unit((0.6, 0.8, 0.12))  # a fallen canopic jar
        sc.capsule(jc - jd * 0.9, jc + jd * 0.6, 0.85, 0.75, JAR, k=0.3)
        sc.ellipsoid(jc + jd * 1.45, (0.7, 0.7, 0.55), JAR, axes=(perp_frame(jd)[0], perp_frame(jd)[1]), k=0.2)
        sc.torus(jc + jd * 1.1, jd, 0.72, 0.12, colour=GOLD, k=0.05, sharp=1.0)
        for x, y, a in ((2.5, 7.5, 0.4), (-8.5, -3.0, -0.8)):  # scattered beads and a scrap of linen
            sc.box((x, y, 3.15), (1.0, 0.45, 0.1), 0.06, LINEN_DK, axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)),
                   k=0.1, noise=(0.03, 6, 0))
    f = Figure(sc, SKIN, build="slim", lean=0.2, head_tilt=0.05, head_turn=-0.25, twist=0.22, eye="#1a120c", nose=0.8,
               drop=0.3)
    f.leg(R, (-1.9, 1.3, 10.2), (-2.1, 3.5, 4.3), foot=(-0.3, -1, 0))
    f.leg(L, (1.9, -2.4, 10.2), (2.2, -2.3, 4.1), foot=(0.25, -1, 0))
    f.torso(chest=False)
    for i, z in enumerate(np.linspace(19.6, 23.2, 5)):  # ribs standing proud of the shrunken chest
        sc.torus(f.t(0, 0.15, z), unit((0, -0.25, 1)), 2.05 * f.w, 0.16, Rv=1.25, colour=SKIN, k=0.15,
                 clip=((0, 1, 0), f.t(0, 0.6, z)), clipk=0.1)
    # kilt of pleated linen under a belt
    skirt(sc, f, 17.9, 12.6, 1.85, 2.9, LINEN_DK, folds=16, famp=0.12, shell=0.14, k=0.3, noise=(0.03, 6, 0))
    rng = np.random.default_rng(5)
    for i, z in enumerate(np.arange(18.1, 24.2, 0.42)):  # torso wrappings, worn through here and there
        if rng.random() < 0.22 or (20.4 < z < 21.4 and i % 2):
            continue
        tl = rng.uniform(0.12, 0.3) * (1 if i % 2 else -1)
        wrap_probe(sc, f.t(0, 0.1, z), (tl, -f.lean * 0.6 + rng.uniform(-0.1, 0.1), 1), (1, 0, 0),
                   LINEN if rng.random() < 0.7 else LINEN_LT)
    f.belt(17.7, LINEN_LT, GOLD, thick=0.3)
    # legs: wrapped from the kilt down, the shins half bare, feet bound
    for s_, seed in ((R, 11), (L, 12)):
        hip, kn, an = f.J["hip" + s_], f.J["knee" + s_], f.J["ankle" + s_]
        wrap_limb(sc, hip, kn, 0.95, 0.72, LINEN, seed=seed, gaps=0.15, start=0.45)
        wrap_limb(sc, kn, an, 0.7, 0.44, LINEN, seed=seed + 5, gaps=0.3, colours=[LINEN, LINEN_DK, LINEN])
    # arms: the right raised high with the khopesh, the left clawing forward
    g = f.J["shoulderR"] + np.array([-2.7, 1.0, 5.2])
    bd = unit((-0.3, 0.75, 0.6))
    hold_shaft(f, R, g, bd, (0.5, -0.2, 0.2), pole=(-1, 0.6, -0.2))
    with sc.tag("khopesh"):
        khopesh(sc, f.J["gripR"], bd, (0, -1, 0.3), BRONZE, GRIP, GOLD, size=1.35)
    place_hand(f, L, f.J["shoulderL"] + np.array([0.8, -5.6, -1.0]), (0.1, -1, 0.05), (0.1, 0.0, -1), "open",
               pole=(1, 0.2, -1))
    for s_, seed in ((R, 21), (L, 22)):
        sh, el, wr = f.J["shoulder" + s_], f.J["elbow" + s_], f.J["wrist" + s_]
        wrap_limb(sc, sh, el, 0.66, 0.52, LINEN, seed=seed, gaps=0.2, start=0.15)
        wrap_limb(sc, el, wr, 0.54, 0.38, LINEN, seed=seed + 7, gaps=0.25, colours=[LINEN, LINEN_LT])
        sc.torus(sh + (el - sh) * 0.45, el - sh, 0.78, 0.17, colour=GOLD, k=0.05, sharp=1.0)  # arm rings
        sc.torus(wr + (el - wr) * 0.12, el - wr, 0.5, 0.14, colour=GOLD, k=0.05, sharp=1.0)
    # loose strips: from the left forearm, swinging, and a long one from the hip trailing on the sand
    wL, eL = f.J["wristL"], f.J["elbowL"]
    a0 = wL + (eL - wL) * 0.35 + np.array([0, 0, -0.3])
    strip(sc, [a0, a0 + (0.2, 0.3, -1.4), a0 + (0.5, 0.9, -2.8), a0 + (0.4, 1.6, -3.9)], LINEN_LT, width=0.75,
          up=(0, 1, 1), twist=0.9)
    a1 = f.t(1.5, 1.1, 16.7)
    strip(sc, [a1, np.array([2.5, 2.7, 12.4]), np.array([3.1, 4.0, 7.8]), np.array([3.3, 5.0, 4.3]),
               np.array([3.2, 6.4, 3.28]), np.array([2.6, 8.3, 3.22])], LINEN, width=0.85, n=16, up=(0, 1, 1), twist=0.5)
    a2 = f.t(-1.9, 0.9, 21.4)
    strip(sc, [a2, a2 + (-0.4, 0.5, -1.4), a2 + (-0.6, 1.0, -2.7)], LINEN_DK, width=0.7, up=(0, 1, 1))
    # broad collar: tight bands of gold, lapis, carnelian and turquoise lying over the shoulders
    for i, col in enumerate((GOLD, LAPIS, GOLD, CARNELIAN, TURQ, LAPIS, GOLD)):
        sc.torus(f.t(0, 0.3 - 0.06 * i, 24.4 - 0.2 * i), unit((0, -0.55, 1)), 1.7 + 0.27 * i, 0.16,
                 Rv=1.36 + 0.22 * i, colour=col, k=0.1, sharp=1.0)
    q = sc.surface(f.t(0.15, -6, 20.6), (0, 1, 0))
    if q is not None:  # scarab amulet
        sc.ellipsoid(q + (0, -0.12, 0), (0.55, 0.28, 0.7), TURQ, k=0.05, sharp=1.0)
        sc.torus(q + (0, -0.1, 0), (0, -1, 0.1), 0.6, 0.1, Rv=0.76, colour=GOLD, k=0.03, sharp=1.0)
        sc.capsule(q + (0, -0.3, 0.75), f.t(0, -0.2, 23.6), 0.1, None, GOLD, k=0.05)
    # head: shrunken face, deep sockets with a cold pinpoint, bandaged over the crown and jaw
    f.head(ears=False)
    hc = f.J["head"]
    fwd = unit(f.hp(0, -1, 0) - hc)
    up = unit(f.hp(0, 0, 1) - hc)
    for s_ in (-1, 1):
        sc.sphere(f.hp(s_ * 0.82, -1.0, -0.65), 0.3, None, op="s", k=0.25)  # sunken cheeks
        socket_eye(sc, f.hp(s_ * 0.52, -1.55, 0.0), 0.3, EYE, out=fwd)
    for i, z in enumerate(np.arange(-2.0, 2.0, 0.4)):
        if -0.55 < z < 0.3:
            continue  # the band over the eyes is left bare
        if -1.3 < z < -0.85 and i % 2 == 0:
            continue  # gap at the mouth
        tl = 0.18 * (1 if i % 2 else -1)
        wrap_probe(sc, f.hp(0, 0.1, z), up + f.hp(tl, 0, 0) - hc, f.hp(1, 0, 0) - hc, LINEN if i % 3 else LINEN_LT,
                   m=18, reach=4.0)
    sc.ellipsoid(f.hp(0, 0.15, 1.15), (1.45, 1.65, 0.95), LINEN, k=0.3, noise=(0.04, 6, 0))  # crown wrapping
    # one strip slanting across the left eye, and a loose end hanging from the jaw
    band = []
    for t in np.linspace(0, 1, 9):
        x, z = -1.45 + 2.9 * t, 0.95 - 1.5 * t
        q = sc.surface(f.hp(x, -4.0, z), fwd * -1, reach=5)
        if q is not None:
            band.append(q - fwd * 0.03)
    strip_loop(sc, band, [fwd] * len(band), LINEN_LT, closed=False, width=0.5)
    sc.torus(f.hp(0, 0.15, 1.05), up, 1.5, 0.13, Rv=1.65, colour=GOLD, k=0.05, sharp=1.0)  # circlet
    sc.ellipsoid(f.hp(0, -1.55, 1.1), (0.3, 0.12, 0.38), LAPIS, axes=(f.hp(1, 0, 0) - hc, fwd), k=0.05, sharp=1.0)
    return f


# ---------------------------------------------------------------- ghoul
def ghoul(sc):
    """A ghoul hunched over a shroud-wrapped corpse it has dragged from the grave: one long-clawed hand buried in
    the torn-open chest, the other lifting a dripping string of gut; head snapped up at the viewer, jaw hanging
    open on a long tongue and a mouthful of needle fangs."""
    SKIN, SKIN_DK, CLAW_, EYE = "#8d918a", "#5d6260", "#1c1a18", "#d8d26a"
    SHROUD, SHROUD_DK, TWINE, GUT, EARTH = "#b4aa92", "#8a8070", "#5a4a32", "#b0505a", "#4a4236"
    TONGUE, STONE = "#7a3040", "#6e6a62"
    std_material(sc)
    sc.material("gloss", GUT, TONGUE, CLAW_)
    sc.material("matte", SHROUD, SHROUD_DK)
    sc.material("satin", STONE)
    sc.texture((0.04, 7.0, 0), SKIN)
    base(sc, ground=EARTH, rock=STONE, radius=13.0, rocks=[(-9.5, 5.5, 1.4, 1.1, 0.5), (9.0, -3.5, 1.1, 0.9, 0.4)],
         tufts=[(-3.0, 10.0, 4, 1.0)], grass="#4e5032")
    with sc.part("figure"):  # a cracked headstone leaning at the back: it shapes the profile (impostor)
        sc.box((-6.2, 8.0, 6.2), (2.0, 0.55, 3.2), 0.5, STONE, axes=((0.95, -0.3, 0.0), (0.28, 0.9, -0.33)), k=0.1,
               noise=(0.05, 3.0, 0))
        sc.box((-5.9, 7.5, 7.3), (1.0, 0.12, 0.08), 0.03, None, axes=((0.95, -0.3, 0), (0.28, 0.9, -0.33)), op="s", k=0.02)
    with sc.part("base"):  # a scatter of grave dirt
        for (x, y, r) in ((4.5, 7.5, 1.6), (7.0, 5.0, 1.2), (-9.0, 0.5, 1.0)):
            sc.ellipsoid((x, y, 3.0), (r, r * 0.8, r * 0.45), "#3e372c", k=0.3, noise=(0.08, 3.0, 0))
    # ---- the corpse in its shroud, lying across the base, head to the front left
    A = unit((0.83, 0.55, 0.0))
    Pp = unit((0.55, -0.83, 0.0))
    O = np.array([-8.6, -5.5, 0.0])

    def at(s, z, side=0.0):
        return O + A * s + Pp * side + np.array([0, 0, z])
    ax2 = (A, Pp)
    with sc.tag("corpse"):
        sc.ellipsoid(at(0.0, 4.25), (1.35, 1.25, 1.2), SHROUD, axes=ax2, k=0.3, noise=(0.04, 5, 0))
        sc.capsule(at(0.6, 4.1), at(2.4, 4.1), 0.75, None, SHROUD, k=0.5)
        sc.ellipsoid(at(5.0, 4.3), (2.7, 2.35, 1.3), SHROUD, axes=ax2, k=0.6, noise=(0.04, 5, 0))
        sc.ellipsoid(at(8.4, 4.05), (2.0, 2.0, 1.1), SHROUD, axes=ax2, k=0.6, noise=(0.04, 5, 0))
        sc.ellipsoid(at(10.6, 4.0), (1.8, 2.1, 1.05), SHROUD, axes=ax2, k=0.6, noise=(0.04, 5, 0))
        sc.capsule(at(11.5, 3.95), at(20.4, 3.75), 1.85, 0.85, SHROUD, k=0.6, noise=(0.04, 5, 0))
        for sd in (-0.45, 0.45):  # feet poking up under the cloth
            sc.ellipsoid(at(21.0, 4.3, sd), (0.5, 0.45, 0.8), SHROUD, axes=ax2, k=0.4)
        for s_, rr in ((1.4, 0.85), (7.0, 2.1), (13.5, 1.75), (18.6, 1.1)):  # twine ties
            sc.torus(at(s_, 4.05), A, rr + 0.02, 0.12, Rv=rr * 0.62, colour=TWINE, k=0.05, sharp=1.0)
        # torn open over the chest: a ragged hole, ribs and the dark wet cavity inside
        hole = at(4.8, 5.3)
        sc.ellipsoid(hole, (1.7, 1.15, 0.85), None, axes=ax2, op="s", k=0.25)
        sc.ellipsoid(at(4.8, 4.45), (1.5, 1.0, 0.55), BLOOD_DK, axes=ax2, k=0.2, mat="gloss")
        for t in (-1.0, -0.35, 0.3, 0.95):
            c = at(4.8 + t, 4.45)
            sc.torus(c, A, 1.1, 0.13, Rv=0.6, colour=BONE, k=0.05, clip=((0, 0, -1), c + (0, 0, 0.15)), clipk=0.05)
        for t, sd in ((-1.4, 1.1), (0.4, -1.2), (1.5, 0.9)):  # torn flaps of shroud curling up at the edge
            c = at(4.8 + t, 5.15, sd)
            sc.ellipsoid(c, (0.7, 0.35, 0.12), SHROUD_DK, axes=(A, unit(Pp * np.sign(sd) + (0, 0, 1.2))), k=0.15)
        sc.capsule(at(-0.3, 3.85, -1.1), at(-1.2, 3.55, -2.6), 0.3, 0.26, SHROUD_DK, k=0.2)  # a corner of shroud
    # ---- the ghoul: squatting behind the body, spine arched, head up
    pel = np.array([-1.5, 5.6, 9.0])
    S1, S2, S3 = np.array([-1.7, 4.4, 12.0]), np.array([-1.9, 2.2, 13.9]), np.array([-2.1, 0.4, 14.4])
    t_ = unit(S2 - pel)
    dors = unit(np.cross(t_, (1, 0, 0)))
    sc.ellipsoid(pel, (1.7, 1.35, 1.25), SKIN, k=0.5)
    sc.chain([pel, S1, S2, S3], [1.05, 0.95, 1.2, 1.0], SKIN, k=0.6)
    rc = np.array([-1.85, 2.9, 12.9])
    sc.ellipsoid(rc, (2.05, 2.5, 1.55), SKIN, axes=((1, 0, 0), t_), k=0.6)  # ribcage
    for o in np.linspace(-1.5, 1.6, 7):  # ribs
        sl = np.sqrt(max(1 - (o / 2.6) ** 2, 0.05))
        sc.torus(rc + t_ * o, t_, 2.05 * sl + 0.03, 0.16, Rv=1.55 * sl + 0.03, u=(1, 0, 0), colour=SKIN, k=0.12)
    for i, p in enumerate(catmull([pel + dors * 1.0, S1 + dors * 1.2, S2 + dors * 1.6, S3 + dors * 1.0], 12)):
        sc.sphere(p, 0.34 if i % 2 else 0.4, SKIN, k=0.2)  # spine knuckles along the back
    for sx in (-1, 1):  # jutting shoulder blades
        sc.ellipsoid(S2 + np.array([sx * 1.3, 0.3, 0.1]) + dors * 1.25, (0.95, 1.1, 0.28), SKIN,
                     axes=((1, 0, sx * 0.3), t_), k=0.35)
    # legs: thighs up to the knees, long shins down to splayed, clawed feet
    for side, hip, kn, an, fdir in ((R, (-2.5, 6.0, 9.0), (-5.0, 2.0, 10.9), (-4.8, 3.9, 4.3), (-0.35, -1, 0)),
                                    (L, (-0.5, 6.0, 9.0), (2.0, 2.6, 10.7), (1.7, 4.9, 4.3), (0.3, -1, 0))):
        hip, kn, an = (np.asarray(v, float) for v in (hip, kn, an))
        sc.capsule(hip, kn, 0.95, 0.62, SKIN, k=0.4)
        sc.sphere(kn, 0.7, SKIN, k=0.25)
        sc.capsule(kn, an, 0.58, 0.38, SKIN, k=0.3)
        sc.ellipsoid(kn + (an - kn) * 0.3 + (0, 0.3, 0), (0.55, 0.55, 1.4), SKIN, axes=perp_frame(unit(an - kn)), k=0.3)
        fd = unit(fdir)
        heel = an + np.array([0, 0, -0.75]) - fd * 0.3
        sc.capsule(an, heel, 0.42, 0.45, SKIN, k=0.25)
        mid = heel + fd * 1.4 + np.array([0, 0, -0.15])
        sc.ellipsoid(mid, (0.75, 1.3, 0.38), SKIN, axes=(np.cross(fd, (0, 0, 1)), fd), k=0.3)
        side_ = np.cross(fd, (0, 0, 1))
        for a in np.linspace(-0.45, 0.45, 4):
            d = unit(fd * np.cos(a) + side_ * np.sin(a))
            b0 = mid + d * 0.9 + np.array([0, 0, -0.05])
            tip = b0 + d * 1.0 + np.array([0, 0, 0.12])
            sc.chain([b0, tip, tip + d * 0.35 + (0, 0, -0.3)], [0.22, 0.17, 0.12], SKIN, k=0.08)
            c0 = tip + d * 0.35 + np.array([0, 0, -0.3])
            sc.chain([c0, c0 + d * 0.45 + (0, 0, -0.15)], [0.12, 0.07], CLAW_, k=0.03, mat="gloss")
    # arms
    shR, shL = np.array([-4.1, 0.6, 13.9]), np.array([0.1, 0.2, 14.2])
    for sh in (shR, shL):
        sc.capsule(S3 + dors * 0.2, sh, 0.75, 0.7, SKIN, k=0.4)
    elR, wrR = np.array([-6.6, -0.2, 10.4]), np.array([-5.1, -3.2, 6.7])
    elL, wrL = np.array([2.7, -0.9, 10.3]), np.array([1.7, -3.8, 12.8])
    bony_arm(sc, shR, elR, wrR, SKIN)
    bony_arm(sc, shL, elL, wrL, SKIN)
    claw_hand(sc, wrR, unit(wrR - elR) + np.array([0, -0.1, -0.5]), (0.3, 0.6, -1), R, SKIN, CLAW_, size=1.15,
              curl=0.42, splay=0.32, finger=1.3, claw_len=0.85)
    claw_hand(sc, wrL, (0.15, -0.55, 0.85), (-0.9, -0.3, -0.1), L, SKIN, CLAW_, size=1.1, curl=0.75, splay=0.15,
              finger=1.25, claw_len=0.75)
    # a string of gut from the cavity up into the raised hand, dripping
    gpath = catmull([at(4.8, 4.9), np.array([-2.2, -4.0, 6.5]), np.array([0.4, -5.2, 9.2]), wrL + np.array([0.1, -0.9, 0.8])], 16)
    for i, p in enumerate(gpath):
        sc.sphere(p, 0.36 + 0.08 * np.sin(i * 1.7), GUT, k=0.2, mat="gloss")
    sc.chain(list(gpath), [0.3] * len(gpath), GUT, k=0.2, mat="gloss")
    drip(sc, gpath[7] + (0, 0, -0.3), 1.3, 0.2, BLOOD)
    drip(sc, gpath[10] + (0, 0, -0.3), 0.9, 0.18, BLOOD)
    # neck and head
    H = np.array([-2.3, -2.9, 15.3])
    F = Frame(H, (0.12, -1, 0.42), (0.0, 0.35, 1.0), 1.0)
    sc.capsule(S3 + dors * 0.3, F(0, -0.7, -0.6), 0.78, 0.7, SKIN, k=0.4)
    with sc.dense(2.0):
        sc.ellipsoid(F(0, -0.15, 0.3), (1.2, 1.55, 1.3), SKIN, axes=(F.r, F.f), k=0.3)  # cranium
        sc.capsule(F(-0.78, 1.1, 0.42), F(0.78, 1.1, 0.42), 0.3, None, SKIN, k=0.25)  # heavy brow
        for x in (-1, 1):
            sc.sphere(F(x * 0.82, 0.95, -0.2), 0.32, SKIN, k=0.25)  # cheekbones
            sc.capsule(F(x * 1.05, -0.2, 0.1), F(x * 2.35, -0.75, 0.95), 0.42, 0.05, SKIN, k=0.15)  # long ears
        sc.ellipsoid(F(0, 1.05, -0.5), (0.85, 0.65, 0.5), SKIN, axes=(F.r, F.f), k=0.3)  # upper jaw
        sc.capsule(F(0, 1.25, 0.1), F(0, 1.72, -0.35), 0.17, 0.24, SKIN, k=0.15)  # flat nose
        for x in (-1, 1):
            sc.sphere(F(x * 0.13, 1.85, -0.42), 0.08, None, op="s", k=0.03)
            sc.sphere(F(x * 0.95, 0.85, -0.85), 0.42, None, op="s", k=0.25)  # sunken cheeks
        jaw_d = F.d(0, 0.55, -0.85)
        hinge = F(0, 0.2, -0.75)
        sc.capsule(hinge, hinge + jaw_d * 1.9, 0.55, 0.38, SKIN, k=0.3)  # lower jaw, hanging open
        for x in (-1, 1):
            sc.capsule(F(x * 0.75, -0.1, -0.5), hinge + jaw_d * 1.2 + F.r * x * 0.45, 0.3, 0.25, SKIN, k=0.25)
        sc.ellipsoid(F(0, 1.25, -1.15), (0.58, 0.55, 0.5), None, axes=(F.r, F.f), op="s", k=0.12)  # the open mouth
        sc.ellipsoid(F(0, 0.75, -1.15), (0.55, 0.45, 0.48), MOUTH_, axes=(F.r, F.f), k=0.1, mat="gloss")
        for i, x in enumerate(np.linspace(-0.5, 0.5, 7)):  # needle teeth above and below, fangs at the corners
            ln = 0.42 if i in (1, 5) else 0.24
            b = F(x, 1.55 - 0.55 * x * x, -0.82)
            sc.capsule(b, b + F.d(0, 0.1, -1) * ln, 0.075, 0.03, TEETH_, k=0.02, sharp=1.0, mat="gloss")
            b2 = hinge + jaw_d * (1.55 - 0.5 * x * x) + F.r * x * 0.85 + F.u * 0.3
            sc.capsule(b2, b2 + F.u * (0.3 if i in (1, 5) else 0.2), 0.07, 0.03, TEETH_, k=0.02, sharp=1.0, mat="gloss")
        tpath = catmull([F(0, 0.8, -1.2), F(0, 1.55, -1.35), F(0.05, 2.1, -1.8), F(0.25, 2.25, -2.7),
                         F(0.1, 2.0, -3.5)], 10)
        for a, b in zip(tpath, tpath[1:]):  # long tongue lolling over the lower teeth
            t = unit(b - a)
            sc.ellipsoid((a + b) / 2, (0.29, np.linalg.norm(b - a) / 2 + 0.12, 0.13), TONGUE,
                         axes=(F.r, t), k=0.1, mat="gloss")
        for x in (-1, 1):  # sunken eyes under the brow, glossy, a catchlight each
            sc.sphere(F(x * 0.48, 1.25, 0.05), 0.33, None, op="s", k=0.08)
            e = eyeball(sc, F(x * 0.48, 1.05, 0.05), 0.26, F.d(x * 0.1, 1, 0.1), EYE, veins="#a04030")
            sc.point(e + F.u * 0.12 + F.r * 0.06, "#ffffff", mat="gloss")
        for x in (-1, 1):  # veins on the bald scalp
            sc.daub([F(x * 0.3, 0.6, 1.9), F(x * 0.55, -0.1, 1.9), F(x * 0.5, -0.9, 1.6)], -F.u, SKIN_DK, width=0.12)
    # blood: the corpse's wound, the hands, the mouth and chin
    splat(sc, at(4.8, 7.5), (0, 0, 1), 2.4, BLOOD, seed=3)
    splat(sc, at(8.0, 7.5, 1.0), (0, 0, 1), 1.0, BLOOD, seed=4)
    splat(sc, wrR + np.array([0, -1.5, -0.5]), (0.3, -0.5, 0.5), 1.0, BLOOD, seed=6)
    splat(sc, F(0, 2.4, -1.6), F.f, 0.7, BLOOD, seed=7)
    splat(sc, np.array([-3.0, -6.0, 3.6]), (0, 0, 1), 1.6, BLOOD, seed=8)
    return _beast_fig({"head": H})


# ---------------------------------------------------------------- wraith
def wraith(sc):
    """A hooded wraith surging forward, one clawed hand thrust out at the viewer and the other raking low, its
    tattered robe thinning below the waist into twisting wisps of cold light that pool on the ground and hold it up.
    Nothing inside the deep cowl but two slanted eyes."""
    ROBE_, RAG, HAND, VOID = "#2a2e36", "#3a404a", "#7c8a92", "#050608"
    W1, W2, W3, MIST, EYE = "#43505c", "#5f7c86", "#8cc4c2", "#c2f4ea", "#e4fff8"
    std_material(sc)
    sc.material("matte", ROBE_, RAG, VOID, W1)
    sc.material("satin", W2)
    sc.material("glow", W3, MIST, EYE)
    base(sc, ground="#2e3034", rock="#44464c", radius=12.0, rocks=[(-8.5, -4.0, 1.4, 1.1, 0.5), (8.0, 5.0, 1.2, 1.0, 0.5)])
    with sc.part("base"):
        for (x, y, a) in ((6.0, -6.0, 0.6), (-6.5, 6.5, -0.4)):  # grave-dust streaks
            sc.box((x, y, 3.05), (1.4, 0.06, 0.05), 0.02, "#1e2024", axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)),
                   k=0.02)
    f = Figure(sc, HAND, build="slim", lean=0.45, head_tilt=0.2, head_turn=-0.1, twist=0.22, drop=-2.0)

    def tier(z):
        return ROBE_ if z > 12.5 else W1 if z > 9.6 else W2 if z > 7.0 else W3 if z > 5.0 else MIST
    f.torso(colour=ROBE_, chest=False)
    top = f.t(0, 0.25, 23.4)
    bot = np.array([0.0, 2.6, 11.2])
    sc.cone(bot[0], bot[1], bot[2], top[2], 3.4, 2.75, ROBE_, folds=8, famp=0.5, expo=1.0, k=0.4,
            lean=(top[0] - bot[0], top[1] - bot[1]), noise=(0.05, 3.0, 0))
    # the body trails into a twisting tail of wisps, tendrils curling round it, all pooling on the ground
    rng = np.random.default_rng(17)
    core = catmull([np.array([0.0, 2.6, 12.4]), np.array([0.8, 4.6, 9.2]), np.array([-0.6, 4.4, 6.2]),
                    np.array([0.4, 2.6, 4.4]), np.array([0.6, 1.4, 3.4])], 16)
    rad = np.linspace(2.7, 1.3, len(core))
    for a, b, ra, rb in zip(core, core[1:], rad, rad[1:]):
        sc.capsule(a, b, ra, rb, tier((a[2] + b[2]) / 2), k=0.5, sharp=0.35)
    for i, ang in enumerate(np.linspace(0, 2 * np.pi, 9, endpoint=False)):
        e = np.array([np.cos(ang), np.sin(ang) * 0.8, 0])
        p0 = bot + e * 3.0 + np.array([0, 0, rng.uniform(0.2, 1.2)])
        sw = rng.choice([-1, 1]) * rng.uniform(0.6, 1.2)
        ctrl = [p0, p0 + e * 0.8 + np.array([0, 1.0, -2.6]),
                np.array([np.cos(ang + sw) * 3.2, 3.6 + np.sin(ang + sw) * 2.4, 6.4 + rng.uniform(-0.8, 0.8)]),
                np.array([np.cos(ang + 2 * sw) * 2.8, 2.2 + np.sin(ang + 2 * sw) * 2.6, 4.0]),
                np.array([np.cos(ang + 2.4 * sw) * 3.6, 1.6 + np.sin(ang + 2.4 * sw) * 3.2, 3.3])]
        P = catmull(ctrl, 12)
        r_ = np.linspace(0.95, 0.42, len(P))
        r_[-3:] = [0.5, 0.6, 0.7]
        for a, b, ra, rb in zip(P, P[1:], r_, r_[1:]):
            sc.capsule(a, b, ra, rb, tier((a[2] + b[2]) / 2), k=0.35, sharp=0.35)
    for (x, y, rx, ry) in ((0.6, 1.8, 3.4, 2.8), (-2.2, 3.6, 2.0, 1.6), (2.6, 3.4, 1.8, 1.5), (0.3, -0.6, 1.8, 1.4)):
        sc.ellipsoid((x, y, 3.1), (rx, ry, 0.55), MIST, k=0.6, noise=(0.08, 2.5, 0), sharp=0.4)  # the pooled mist
    # a ragged mantle and cape streaming back, rags hanging off the robe
    cape(sc, f, ROBE_, z0=10.5, r0=4.6, collar=False)
    for i, ang in enumerate(np.linspace(0.3, 2 * np.pi + 0.3, 12, endpoint=False)):
        e = np.array([np.cos(ang), np.sin(ang) * 0.85, 0])
        z0 = rng.uniform(12.5, 17.0)
        cpt = bot + (top - bot) * (z0 - bot[2]) / (top[2] - bot[2])
        c0 = sc.surface(cpt + e * 6, -e, reach=6)
        if c0 is None:
            continue
        c0 = c0 - e * 0.15
        ln = rng.uniform(3.0, 5.0)
        strip(sc, [c0, c0 + e * 0.6 + np.array([0, 1.0, -ln * 0.5]), c0 + e * 1.0 + np.array([0, 2.3, -ln])],
              RAG if i % 3 else ROBE_, width=1.0, thick=0.12, up=tuple(e), n=6)
    # arms: the right thrust out at the viewer, the left raking low and wide; sleeves flaring into long rags
    shR, shL = f.J["shoulderR"], f.J["shoulderL"]
    wrR = shR + np.array([-1.3, -6.2, 1.6])
    wrL = shL + np.array([3.4, -4.4, -2.6])
    elR = ik2(shR, wrR, (-1, 0.5, -0.7), 3.9, 3.7)
    elL = ik2(shL, wrL, (1, 0.6, -0.2), 3.9, 3.7)
    for s_, el, wr in ((R, elR, wrR), (L, elL, wrL)):
        f.J["elbow" + s_], f.J["wrist" + s_] = el, wr
        bony_arm(sc, f.J["shoulder" + s_], el, wr, HAND, r=(0.55, 0.4, 0.3))
        b = unit(wr - el)
        end = el + (wr - el) * 0.72
        sh = f.J["shoulder" + s_]
        sc.capsule(sh, el, 0.9, 0.78, ROBE_, k=0.35, noise=(0.05, 3.0, 0))  # a wide bell sleeve, open at the end
        sc.capsule(el, end, 0.78, 1.1, ROBE_, shell=0.15, k=0.3, noise=(0.05, 3.0, 0), clip=(b, end - b * 0.05),
                   clipk=0.05)
        u_, v_ = perp_frame(b)
        for j in range(4):  # rags hanging from the sleeve's mouth, trailing back
            o = u_ * np.cos(j * 1.6 + 0.4) + v_ * np.sin(j * 1.6 + 0.4)
            c0 = end + o * 1.05 - b * 0.3
            ln = 2.2 + 0.6 * (j % 3)
            strip(sc, [c0, c0 + np.array([0, 0.6, -ln * 0.4]) + o * 0.25, c0 + np.array([o[0] * 0.2, 1.3, -ln * 0.75]),
                       c0 + np.array([o[0] * 0.5, 2.2, -ln])], RAG, width=0.55, thick=0.11, n=8, up=tuple(o),
                  noise=(0.05, 5.0, 0))
    claw_hand(sc, wrR, unit(wrR - elR) + np.array([0, 0, 0.15]), (0.1, -0.3, -1), R, HAND, "#1a1c20", size=1.15,
              curl=0.28, splay=0.45, finger=1.4, claw_len=0.75)
    claw_hand(sc, wrL, unit(wrL - elL) + np.array([0, -0.2, 0]), (-0.4, -0.3, -1), L, HAND, "#1a1c20", size=1.15,
              curl=0.5, splay=0.4, finger=1.4, claw_len=0.75)
    # hood: a deep cowl peaked forward over a slanted opening, darkness inside and two cold eyes
    hc = f.J["head"]
    fwd = unit(f.hp(0, -1, 0) - hc)
    up = unit(f.hp(0, 0, 1) - hc)
    rt = unit(f.hp(1, 0, 0) - hc)
    # (anything seen inside the cowl must lie in front of its clip plane: a shell's hollow counts as solid for paint)
    sc.ellipsoid(f.hp(0, 0.1, 0.45), (1.95, 2.45, 2.4), ROBE_, shell=0.24, k=0.3, noise=(0.04, 4.0, 0), axes=(rt, fwd),
                 clip=(unit(fwd - up * 0.4), f.hp(0, -1.3, 0)), clipk=0.15)
    sc.ellipsoid(f.hp(0, 0.0, 0.1), (1.85, 1.45, 2.0), VOID, axes=(rt, fwd), k=0.2)  # darkness filling the opening
    with sc.detail(0.12):  # hand-placed, since most of it sits inside the hood's hollow and its own paint is dropped
        for x in np.arange(-1.3, 1.31, 0.12):
            for z in np.arange(-1.6, 1.61, 0.12):
                if (x / 1.3) ** 2 + (z / 1.6) ** 2 <= 1:
                    q = sc.surface(f.hp(x, -4.5, z), -fwd, reach=4.0)
                    if q is not None:
                        sc.point(q, VOID)
    sc.chain([f.hp(0, 1.6, 1.4), f.hp(0, 2.7, 0.4), f.hp(0.2, 3.3, -1.1)], [1.1, 0.65, 0.25], ROBE_, k=0.45)  # hood tail
    sc.ellipsoid(f.t(0, 0.6, 24.0), (3.2, 2.5, 1.4), ROBE_, k=0.5, noise=(0.05, 3.0, 0))  # cowl over the shoulders
    for s_ in (-1, 1):
        a = s_ * 0.35
        ex = unit(rt * np.cos(a) + up * np.sin(a))
        c = f.hp(s_ * 0.42, -1.5, -0.1)
        sc.ellipsoid(c, (0.27, 0.13, 0.12), EYE, axes=(ex, fwd), k=0.04, mat="glow", sharp=1.0)
    return f


# ---------------------------------------------------------------- death knight
def greatsword(sc, g, d, face, blade, hilt, grip, rune, length=13.0, width=0.62):
    """Cursed two-hander: long wrapped grip, spiked pommel, down-swept spiked guard with a skull boss, a broad
    blade notched near the guard, runes glowing down the fuller."""
    d = unit(d)
    w = unit(np.asarray(face, float) - d * np.dot(face, d))
    n = np.cross(d, w)
    sc.capsule(g - d * 1.9, g + d * 0.75, 0.21, 0.2, grip, k=0.04, noise=(0.02, 12, 2))
    sc.sphere(g - d * 2.1, 0.36, hilt, k=0.05, sharp=1.0)
    sc.capsule(g - d * 2.3, g - d * 2.9, 0.18, 0.05, hilt, k=0.03, sharp=1.0)
    for sx in (-1, 1):
        sc.chain([g + d * 0.9, g + d * 0.95 + w * sx * 1.0, g + d * 0.55 + w * sx * 1.9], [0.24, 0.18, 0.08], hilt,
                 k=0.05, sharp=1.0)
    sc.sphere(g + d * 1.05, 0.42, BONE, k=0.08, sharp=1.0)  # skull boss on the guard
    for sx in (-1, 1):
        sc.sphere(g + d * 1.12 + w * sx * 0.15 + n * 0.36, 0.1, None, op="s", k=0.02)
    b0 = g + d * 1.3
    sc.box(b0 + d * length * 0.45, (width, length * 0.45, 0.12), 0.04, blade, axes=(w, d), k=0.04, sharp=1.0)
    sc.ellipsoid(b0 + d * length * 0.9, (width, length * 0.12, 0.12), blade, axes=(w, d), k=0.04, sharp=1.0,
                 clip=(-d, b0 + d * length * 0.9))
    for t in (0.6, 1.5, 2.4):  # notches near the guard
        for sx in (-1, 1):
            sc.ellipsoid(b0 + d * t + w * sx * width * 1.05, (0.22, 0.28, 0.4), None, axes=(w, d), op="s", k=0.03)
    sc.box(b0 + d * length * 0.42, (0.13, length * 0.36, 0.06), 0.03, None, axes=(w, d), op="s", k=0.03)  # fuller
    for t in np.arange(1.0, length * 0.75, 0.75):  # runes in the fuller
        for sn in (-1, 1):
            c = b0 + d * t + n * sn * 0.07
            sc.box(c, (0.1, 0.22, 0.05), 0.02, rune, axes=(w, unit(d + w * 0.6 * np.sin(t * 2.3))), k=0.02,
                   sharp=1.0, mat="glow")
    return b0 + d * length


def death_knight(sc):
    """A fallen knight in blackened, fluted plate with dull bronze edging, stalking forward with its cursed
    greatsword trailing from one hand, the point scoring the flagstones behind it, the other gauntlet clenched before
    it. A bare skull looks out of the open-faced helm with burning eyes, and a tattered cloak drags behind."""
    MAIL, PLATE, PLATE_LT, TRIM, CLOAK, CLOAK_IN = "#45474d", "#42454c", "#62666f", "#8a7248", "#3a1618", "#4e2224"
    BLADE, HILT, GRIP, FIRE, FIRE_LT = "#3e4149", "#5a5a60", "#1c1414", "#ff3a24", "#ffb090"
    std_material(sc)
    sc.material("metal", MAIL, PLATE, PLATE_LT, TRIM, BLADE, HILT)
    sc.material("satin", CLOAK, CLOAK_IN)
    sc.material("glow", FIRE, FIRE_LT)
    sc.material("leather", GRIP)
    base(sc, ground="#3a3632", rock="#55504a", radius=12.0, rocks=[(-8.5, -3.5, 1.5, 1.2, 0.6), (8.5, 5.5, 1.3, 1.0, 0.5)])
    with sc.part("base"):  # broken flagstones, a gouge where the blade has dragged, and a cracked skull
        for (x, y, a, w_, h_) in ((-4.5, -6.0, 0.3, 2.4, 1.8), (4.8, -5.8, -0.2, 2.0, 1.6), (-5.2, 5.6, 0.5, 2.6, 2.2)):
            sc.box((x, y, 3.1), (w_, h_, 0.22), 0.1, "#5e5850", axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)),
                   k=0.05, noise=(0.04, 3.0, 0))
        sc.sphere((7.2, -2.8, 3.7), 0.85, BONE, k=0.2)
        sc.sphere((7.2, -3.5, 3.7), 0.28, None, op="s", k=0.05)
    f = Figure(sc, MAIL, build="muscular", lean=0.14, head_turn=0.3, head_tilt=0.1, twist=-0.3, drop=0.5)
    f.leg(R, (-2.0, 1.4, 9.8), (-2.5, 3.6, 4.3), foot=(-0.35, -1, 0))
    f.leg(L, (2.1, -2.3, 10.0), (2.4, -2.1, 4.1), foot=(0.3, -1, 0))
    f.torso(chest=False)
    # right hand low at the side, the greatsword trailing back from it, point on the ground behind
    g = f.J["shoulderR"] + np.array([-1.3, 1.0, -7.6])
    T = np.array([-8.4, 6.2, 3.05])
    bd = unit(T - g)
    hold_shaft(f, R, g, bd, (1.0, 0.0, 0.2), pole=(-0.6, 1.0, -0.2))
    # left fist clenched before it
    place_hand(f, L, f.J["shoulderL"] + np.array([0.3, -4.2, -1.2]), (-0.25, -0.5, 0.8), (-1, 0.2, 0.1), "fist",
               pole=(1, 0.3, -1))
    plate_ = lambda *a, **k: plate(sc, *a, **k)  # noqa: E731
    with sc.tag("armour"):
        plate_armour(sc, f, PLATE, trim=PLATE_LT, breast=False)
        ch = f.J["chest"]
        plate_(ch + (0, 0.0, -0.3), (2.7, 1.75, 2.6), (0, -1, 0), 0.25, PLATE, th=0.18)  # cuirass: a flatter front
        plate_(ch + (0, 0.25, 0.0), (2.65, 1.85, 2.4), (0, 1, 0), 0.45, PLATE)
        sc.box(ch + (0, -1.95, -0.2), (0.14, 0.2, 2.0), 0.1, PLATE_LT, k=0.25)  # keel down the middle
        for x in (-1, 1):  # flutes sweeping out from the keel
            sc.chain([ch + (x * 0.45, -1.92, 1.6), ch + (x * 0.95, -1.82, 0.4), ch + (x * 1.1, -1.6, -1.2)], [0.1] * 3,
                     PLATE_LT, k=0.15)
        sc.torus(ch + (0, 0.1, 2.05), unit((0, 0.25, 1)), 1.55, 0.13, Rv=1.2, colour=TRIM, k=0.06, sharp=1.0)
        sc.torus(ch + (0, 0.05, -2.55), (0, 0, 1), 2.45, 0.12, Rv=1.6, colour=TRIM, k=0.06, sharp=1.0)
        # faulds and tassets: stacked lames over the hips
        for i, z in enumerate((17.6, 16.8, 16.0)):
            skirt(sc, f, z + 0.5, z - 0.4, 2.25 + 0.2 * i, 2.5 + 0.25 * i, PLATE if i % 2 == 0 else PLATE_LT, folds=0,
                  famp=0.0, shell=0.12, k=0.12)
        sc.torus(f.t(0, 0.1, 15.55), (0, 0, 1), 2.85, 0.12, Rv=2.3, colour=TRIM, k=0.05, sharp=1.0)
        for s_ in (R, L):  # big layered, spiked pauldrons, edged in bronze
            sh = f.J["shoulder" + s_]
            o = np.array([sgn(s_), 0, 0])
            for j in range(3):
                plate_(sh + o * (0.55 + 0.15 * j) + (0, 0, 0.55 - 0.55 * j), (1.85 - 0.1 * j, 1.75, 1.15), o * 0.5 + (0, 0, 1),
                       -0.15, PLATE if j % 2 == 0 else PLATE_LT, th=0.16)
            sc.torus(sh + o * 0.55 + (0, 0, 0.25), unit(o * 0.5 + (0, 0, 1)), 1.7, 0.1, Rv=1.6, colour=TRIM, k=0.04,
                     sharp=1.0)
            for j, (dy, h_) in enumerate(((-0.6, 1.1), (0.2, 1.5), (1.0, 1.0))):
                b_ = sh + o * 0.8 + (0, dy, 1.3)
                sc.capsule(b_, b_ + unit(o * 0.4 + (0, 0.2, 1)) * h_, 0.24, 0.04, HILT, k=0.06, sharp=1.0)
        for s_ in (R, L):  # sabatons and knee fans
            an, kn = f.J["ankle" + s_], f.J["knee" + s_]
            fd = unit(f.J["foot" + s_] * (1, 1, 0))
            for j in range(3):
                sc.ellipsoid(an + fd * (0.6 + 0.45 * j) + (0, 0, -0.9 - 0.12 * j), (0.72, 0.5, 0.42), PLATE,
                             axes=(np.cross(fd, (0, 0, 1)), fd), shell=0.1, k=0.05, clip=((0, 0, -1), (0, 0, 3.05)))
            sc.ellipsoid(kn + (sgn(s_) * 0.65, -0.55, 0), (0.15, 0.7, 0.75), PLATE_LT, k=0.08)
        for s_ in (R, L):  # gauntlet cuffs flaring over the wrists
            el, wr = f.J["elbow" + s_], f.J["wrist" + s_]
            b = unit(wr - el)
            sc.capsule(wr - b * 0.9, wr + b * 0.1, 0.62, 0.78, PLATE, shell=0.1, k=0.05, clip=(b, wr + b * 0.05))
    greatsword(sc, f.J["gripR"], bd, (1, 0.0, 0.25), BLADE, HILT, GRIP, FIRE, length=(np.linalg.norm(T - f.J["gripR"]) - 1.3) / 1.02)
    # tattered cloak behind, rags hanging below its torn hem
    cape(sc, f, CLOAK, z0=7.0, r0=5.4, lining=CLOAK_IN, collar=False)
    rng = np.random.default_rng(23)
    for i, ang in enumerate(np.linspace(0.5, np.pi - 0.5, 9)):
        x = np.cos(ang) * 5.0
        y = 0.6 + np.sin(ang) * 5.4 / 1.6 + 0.2
        ln = rng.uniform(1.6, 3.6)
        c0 = np.array([x, y, 7.6])
        e = unit((np.cos(ang), np.sin(ang), 0))
        strip(sc, [c0, c0 + e * 0.25 + (0, 0.3, -ln * 0.5), c0 + e * 0.4 + (0, 0.6, -ln)], CLOAK, width=1.1, thick=0.12,
              up=tuple(e), n=5)
    # an open-faced helm, then the skull inside it with burning eyes
    hc = f.J["head"]
    up = unit(f.hp(0, 0, 1) - hc)
    fwd = unit(f.hp(0, -1, 0) - hc)
    rt = unit(f.hp(1, 0, 0) - hc)
    with sc.dense(2.0):
        C = f.hp(0, 0.1, 0.3)
        # the face is clipped open, not carved: the skull inside must lie in front of the clip plane to take paint
        sc.ellipsoid(C, (1.5, 1.75, 1.75), PLATE, shell=0.18, k=0.15, axes=(rt, fwd),
                     clip=(unit(fwd - up * 0.25), f.hp(0, -0.5, 0)), clip2=(-up, f.hp(0, 0, -1.9)), clipk=0.1)
        sc.ellipsoid(f.hp(0, 0.9, -1.7), (1.55, 1.0, 0.7), PLATE, shell=0.14, k=0.15, axes=(rt, fwd),
                     clip=(up, f.hp(0, 0, -1.4)), clipk=0.1)  # flared neck guard
        sc.torus(f.hp(0, 0.1, 0.35), up, 1.66, 0.13, Rv=1.92, colour=TRIM, k=0.06, sharp=1.0,
                 clip=(unit(fwd - up * 0.25), f.hp(0, -0.35, 0)))  # bronze band round the brow
        for i, a in enumerate(np.linspace(-0.35, 1.8, 6)):  # a serrated crest from brow to nape
            d_ = unit(up * np.cos(a) - fwd * np.sin(a))
            p0 = C + d_ * 1.85
            sc.capsule(p0 - d_ * 0.2, p0 + d_ * (0.75 - 0.06 * i) - fwd * 0.25, 0.26, 0.05, PLATE_LT, k=0.08, sharp=1.0)
        for x in (-1, 1):  # cheek plates sweeping down to points
            sc.chain([f.hp(x * 1.5, -0.55, 0.4), f.hp(x * 1.35, -1.15, -0.6), f.hp(x * 0.95, -1.45, -1.8)],
                     [0.24, 0.22, 0.08], PLATE_LT, k=0.12)
        hf = head_frame(f, 1.2)
        beast_head(sc, "skull", hf, BONE, dark="#0d0d0d")
        for x in (-1, 1):
            sc.sphere(hf(x * 0.35, 0.82, 0.05), 0.2, FIRE, k=0.05, mat="glow")
            sc.sphere(hf(x * 0.35, 0.92, 0.07), 0.08, FIRE_LT, k=0.03, mat="glow")
        sc.torus(f.J["neck"] + (0, 0, -0.3), (0, 0.15, 1), 1.3, 0.42, colour=PLATE, k=0.15)  # gorget
        sc.torus(f.J["neck"] + (0, 0, -0.6), (0, 0.15, 1), 1.7, 0.2, colour=TRIM, k=0.08, sharp=1.0)
    return f


# ---------------------------------------------------------------- troll
def rivulet(sc, pts, into, colour, r=0.15, mat="gloss"):
    """Liquid running over a surface: each point (held in front of the surface) is probed along `into`, and the
    hits are joined by a thin raised run that swells toward its end."""
    hits = []
    for p in pts:
        q = sc.surface(np.asarray(p, float), into, reach=6)
        if q is not None:
            hits.append(q)
    if len(hits) > 1:
        sc.chain(hits, list(np.linspace(r * 0.8, r * 1.25, len(hits))), colour, k=0.08, mat=mat, sharp=0.9)
    return hits


def fumes(sc, c, colour, h=2.6, strands=3, r0=0.26, r1=0.11, seed=0, colour2=None):
    """Smoke curling up from c: a few thin tendrils twisting round each other as they rise and thin out."""
    rng = np.random.default_rng(seed)
    c = np.asarray(c, float)
    for j in range(strands):
        a0 = rng.uniform(0, 2 * np.pi)
        turns = rng.uniform(0.8, 1.3) * rng.choice([-1, 1])
        hj = h * rng.uniform(0.75, 1.1)
        pts = []
        for t in np.linspace(0, 1, 12):
            a = a0 + 2 * np.pi * turns * t
            rr = 0.15 + 0.35 * t
            pts.append(c + np.array([np.cos(a) * rr + 0.4 * t * t, np.sin(a) * rr, hj * t]))
        rad = np.linspace(r0, r1, len(pts))
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            col = colour if (colour2 is None or i < len(pts) * 0.55) else colour2
            sc.capsule(a, b, rad[i], rad[i + 1], col, k=0.08, sharp=0.5)


def troll(sc):
    """A long-armed, hump-backed troll wading through a bubbling, steaming mud pool. It hunches forward, one arm
    dangling to its shins, the other raising a giant's thighbone club; blood runs off the bone down its forearm and
    drips from its elbow into the mud. What is left of an adventurer lies in the pool beside it. Pale pink patches
    show where its warty hide has already grown back. The pool, the runs and the steam each have their own hex, so a
    colour scheme can turn them into something else: one scheme makes it an acid pool the troll shrugs off."""
    HIDE, WART, SCAR, HAIR = "#7d7460", "#968a6e", "#c48e7e", "#2a221a"
    POOL, POOL_LT, GORE, FUME, FUME_LT, MUD = "#3e2e1e", "#6a5436", "#6e1c14", "#aca89e", "#d8d4cc", "#3a3428"
    CLOTH, EYE = "#4a3a2a", "#c89a20"
    std_material(sc)
    sc.material("gloss", POOL, POOL_LT, GORE)
    sc.material("satin", WART, SCAR)
    sc.material("matte", FUME, FUME_LT)
    sc.material("leather", CLOTH)
    sc.texture((0.06, 5.0, 0), HIDE)
    base(sc, ground=MUD, rock="#5a554c", radius=15.0, rocks=[(-11.0, 6.0, 2.0, 1.6, 0.9), (10.5, -6.5, 1.6, 1.3, 0.7)])
    with sc.part("base"):  # the pool: glossy, lobed, bubbling, with a dead adventurer's remains in it
        for (x, y, rx, ry) in ((0.5, 0.0, 11.4, 10.6), (-5.0, -4.5, 5.0, 4.6), (5.5, 4.5, 4.5, 4.0)):
            sc.ellipsoid((x, y, 3.05), (rx, ry, 0.65), POOL, k=0.8, sharp=0.6, mat="gloss")
        rng = np.random.default_rng(41)
        for _ in range(18):  # bubbles, some burst into rings
            a, r = rng.uniform(0, 2 * np.pi), rng.uniform(2.5, 9.5)
            p = np.array([np.cos(a) * r, np.sin(a) * r * 0.85, 3.55])
            if rng.random() < 0.4:
                sc.torus(p, (0, 0, 1), rng.uniform(0.3, 0.55), 0.1, colour=POOL_LT, k=0.05, mat="gloss")
            else:
                sc.sphere(p, rng.uniform(0.22, 0.5), POOL_LT, k=0.08, mat="gloss")
        sc.ellipsoid((-7.0, -2.0, 3.6), (1.2, 1.3, 1.1), BONE, k=0.2)  # skull, half sunk
        for x in (-1, 1):
            sc.sphere((-7.0 + x * 0.42, -3.1, 3.8), 0.3, None, op="s", k=0.05)
        sc.ellipsoid((-7.4, -0.6, 4.1), (1.45, 1.5, 0.55), "#6a6e72", shell=0.12, k=0.1, mat="metal",
                     clip=((0.3, -0.5, -1), (-7.4, -0.6, 4.0)))  # helmet rolled off
        for i, t in enumerate(np.linspace(0, 1, 5)):  # ribs breaking the surface
            c = np.array([-5.5 + 2.4 * t, 4.4 + 1.2 * t, 3.4])
            sc.torus(c, unit((0.85, 0.5, 0)), 1.2, 0.15, Rv=0.9, colour=BONE, k=0.05,
                     clip=((0, 0, -1), c + (0, 0, 0.15)), clipk=0.05)
        sc.box((2.0, -8.6, 3.55), (2.4, 0.22, 0.08), 0.05, "#7c8086", axes=((0.9, 0.4, 0), (-0.4, 0.9, 0)), k=0.05,
               mat="metal")  # a pitted sword blade
    S, A = 1.45, 0.5  # scale, and the hunch: the upper body pitched forward about the pelvis
    X = (1.0, 0.0, 0.0)
    with sc.scaled(S):
        f = Figure(sc, HIDE, build="slim", lean=0.0, drop=1.8, head_tilt=-0.55, head_turn=-0.25, twist=0.2,
                   nose=1.6, eye="#1a1410")
        f.hand_mult = 1.5
        f.leg(R, (-2.7, -0.5, 9.0), (-3.0, 1.8, 4.0), foot=(-0.35, -1, 0))
        f.leg(L, (2.7, -2.8, 9.2), (3.0, -1.2, 4.0), foot=(0.3, -1, 0))
        for s_ in (R, L):  # long, knobbly toes in the mud
            an = f.J["ankle" + s_]
            fd = unit(f.J["foot" + s_] * (1, 1, 0))
            side_ = np.cross(fd, (0, 0, 1))
            for a in np.linspace(-0.4, 0.4, 3):
                d = unit(fd * np.cos(a) + side_ * np.sin(a))
                sc.capsule(an + fd * 1.3 + (0, 0, -0.7), an + fd * 1.3 + d * 1.2 + (0, 0, -0.85), 0.28, 0.2, HIDE, k=0.15)
        piv = f.J["pelvis"].copy()
        # loincloth of rotten hide hanging straight from a rope belt (outside the hunch, so it hangs plumb)
        sc.box(piv + (0, -1.42, -1.9), (1.1, 0.12, 1.8), 0.08, CLOTH, k=0.25, noise=(0.05, 4, 0))
        sc.box(piv + (0, 1.32, -1.7), (1.4, 0.12, 1.7), 0.08, CLOTH, k=0.25, noise=(0.05, 4, 0))
        sc.ellipsoid(piv + (0, 0, 0.2), (2.0 * f.w + 0.05, 1.5, 1.5), HIDE, k=0.5)

        def unrot(p):
            return rot_point(p, X, -A, piv)

        def rotd(v, a=A):
            return rot_point(v, X, a, (0, 0, 0))
        with sc.rotated(X, A, pivot=piv):
            f.torso(chest=False)
            f.belt(17.2, "#3a2e22", thick=0.26)
            sc.ellipsoid(f.t(0, 1.6, 23.2), (2.8, 2.0, 2.5), HIDE, k=1.0)  # the hump
            sc.ellipsoid(f.t(0, -0.4, 18.8), (2.05, 1.7, 2.0), HIDE, k=0.8)  # pot belly
            shR, shL = f.J["shoulderR"], f.J["shoulderL"]
            # right arm up, the club raised back over the head (aimed in world space, built unrotated)
            g_w = rot_point(shR, X, A, piv) + np.array([-1.7, 0.9, 5.6])
            cd_w = unit((0.3, 0.75, 0.6))
            g, cd = unrot(g_w), rotd(cd_w, -A)
            h_ = rotd(np.array([-1.0, -0.2, 0.0]), -A)
            nR = unit(h_ - cd * np.dot(h_, cd))
            fwdR = np.cross(nR, cd)
            wrR = g - fwdR * 0.95 * 1.5 - nR * 0.42 * 1.5
            elR = ik2(shR, wrR, rotd(np.array([-1.0, 0.4, -0.3]), -A), 4.8, 4.6)
            f.arm(R, elR, wrR, "grip", palm=nR, fwd=fwdR)
            # left arm hanging long, knuckles down by the shin
            wrL = unrot(np.array([4.7, -5.6, 8.2]))
            elL = ik2(shL, wrL, rotd(np.array([0.7, 0.7, 0.0]), -A), 6.4, 6.2)
            f.arm(L, elL, wrL, "relaxed", palm=rotd(np.array([-0.7, 0.3, 0.0]), -A),
                  fwd=unit(wrL - elL) + rotd(np.array([0, -0.3, 0]), -A))
            for s_ in (R, L):  # bony elbows
                sc.sphere(f.J["elbow" + s_], 0.62, HIDE, k=0.3)
            g = f.J["gripR"]
            top = g + cd * 7.2  # the club: a giant's thighbone, knuckle end up
            sc.capsule(g - cd * 1.6, top, 0.42, 0.62, BONE, k=0.2, noise=(0.03, 6, 0))
            sc.sphere(g - cd * 1.9, 0.62, BONE, k=0.2)
            side_ = unit(np.cross(cd, rotd(np.array([0, 0, 1.0]), -A)))
            for x in (-1, 1):
                sc.ellipsoid(top + side_ * x * 0.6 + cd * 0.3, (0.8, 0.8, 1.0), BONE, axes=(side_, cd), k=0.25)
            # head: low brow, small deep eyes, a great drooping nose, cauliflower ears, crooked underbite
            f.head(ears=False)
            hc = f.J["head"]
            fwd = unit(f.hp(0, -1, 0) - hc)
            sc.capsule(f.hp(-1.0, -1.42, 0.5), f.hp(1.0, -1.42, 0.5), 0.34, None, HIDE, k=0.25)  # brow ridge
            sc.capsule(f.hp(0, -1.4, 0.2), f.hp(0, -2.35, -0.8), 0.3, 0.46, HIDE, k=0.2)  # nose
            sc.sphere(f.hp(0, -2.35, -1.1), 0.55, HIDE, k=0.25)
            for x in (-1, 1):
                sc.sphere(f.hp(x * 0.3, -2.55, -1.35), 0.13, None, op="s", k=0.04)
                sc.ellipsoid(f.hp(x * 1.45, 0.1, -0.1), (0.3, 0.55, 0.62), HIDE, k=0.2, noise=(0.08, 6, 0))  # ears
            sc.ellipsoid(f.hp(0, -1.35, -1.55), (1.05, 0.6, 0.42), HIDE, k=0.3)  # jutting lower jaw
            for x in (-0.55, -0.2, 0.25, 0.6):  # crooked lower teeth over the lip
                b = f.hp(x, -1.82, -1.3)
                sc.capsule(b, b + (f.hp(x * 0.1, -0.08, 0.3) - hc), 0.12, 0.08, IVORY, k=0.03)
            for x in (-1, 1):
                sc.sphere(f.hp(x * 0.55, -1.55, 0.02), 0.3, None, op="s", k=0.08)
                e = eyeball(sc, f.hp(x * 0.55, -1.42, 0.02), 0.2, f.hp(x * 0.1, -1, 0.05) - hc, EYE,
                            white="#d8cc98", veins="#9a4a30")
                sc.point(e + (f.hp(0, 0, 1) - hc) * 0.1, "#ffffff", mat="gloss")
            f.brows(HAIR, 1.2)
            # blood running down from the club over the hand and along the raised forearm to the elbow
            el_, wr_ = f.J["elbowR"], f.J["wristR"]
            out = unit(np.cross(wr_ - el_, rotd(np.array([1.0, 0, 0]), -A)))
            if np.dot(out, rotd(np.array([0, -1.0, 0]), -A)) < 0:
                out = -out
            run1 = [wr_ + (el_ - wr_) * t + out * 2.0 for t in np.linspace(-0.1, 1.0, 9)]
            hits = rivulet(sc, run1, -out, GORE)
            run2 = [top + cd * 0.6 + (g - top) * t + rotd(np.array([0, -2.0, 0]), -A) for t in np.linspace(0, 0.5, 7)]
            rivulet(sc, run2, rotd(np.array([0, 1.0, 0]), -A), GORE)
            for x0, z0, ln in ((-1.7, 24.3, 6.5), (-0.6, 23.0, 4.0)):  # and down the chest from the shoulder
                run3 = [f.t(x0 + 0.15 * np.sin(t * 5), -6.0, z0 - ln * t) for t in np.linspace(0, 1, 10)]
                rivulet(sc, run3, np.array([0, 1.0, 0]), GORE, r=0.13)
        J = f.J
        for k_ in ("chest", "neck", "head", "shoulderR", "shoulderL", "elbowR", "elbowL", "wristR", "wristL", "gripR",
                   "gripL"):
            if k_ in J:
                J[k_] = rot_point(J[k_], X, A, piv)
        top, g = rot_point(top, X, A, piv), rot_point(g, X, A, piv)
        cd, side_ = rotd(cd), rotd(side_)
        elb_drop = rot_point(hits[-1], X, A, piv) if hits else J["elbowR"]
    scale_joints(f, S)
    J = f.J
    W = lambda p: np.array([0, 0, 3.0]) + S * (np.asarray(p, float) - (0, 0, 3.0))  # noqa: E731  scaled-block points
    top, g, elb_drop = W(top), W(g), W(elb_drop)
    # coarse hair in tufts over the hump and shoulders
    rng = np.random.default_rng(3)
    with sc.tag("hair"):
        for i in range(16):
            p = J["neck"] + np.array([rng.uniform(-3.0, 3.0), rng.uniform(1.5, 4.0), rng.uniform(-5.0, 1.5)])
            q = sc.surface(p + np.array([0, 5, 4]), unit((0, -1, -0.8)), reach=12)
            if q is not None:
                d = unit(np.array([rng.uniform(-0.3, 0.3), 0.8, -0.4]))
                sc.chain([q - d * 0.3, q + d * 0.6, q + d * 1.1 + (0, 0, -0.3)], [0.32, 0.22, 0.1], HAIR, k=0.15,
                         noise=(0.04, 8, 1))
    # warts all over, pink regrown patches
    for part, n_ in (("chest", 30), ("pelvis", 10), ("shoulderR", 8), ("shoulderL", 8), ("elbowR", 8),
                     ("elbowL", 8), ("kneeR", 8), ("kneeL", 8), ("head", 6)):
        c = J[part]
        for _ in range(n_):
            d = unit(rng.normal(size=3))
            q = sc.surface(c + d * 8, -d, reach=8)
            if q is not None and np.linalg.norm(q - c) < 5.5 and q[2] > 5.0:
                sc.sphere(q - d * 0.08, rng.uniform(0.14, 0.28), WART, k=0.08)
    for part, off, r, sd in (("chest", (-2.2, -3.2, -0.6), 1.1, 1), ("shoulderL", (1.0, -1.5, -2.5), 0.8, 2),
                             ("kneeR", (-0.2, -1.6, 0.4), 0.8, 3), ("pelvis", (2.0, -2.4, 0.8), 0.7, 4)):
        splat(sc, J[part] + np.array(off) * 0.5, unit(off), r, SCAR, seed=sd, mat="satin")
    # blood on the club head, dripping from the bone and the elbow, splashing into the steaming pool
    splat(sc, top + cd * 0.9 * S + np.array([0, -1.0, 0.6]), (0, -0.6, 1), 1.4, GORE, seed=11)
    for p, ln in ((top + (side_ * 0.7 + cd * 0.2) * S + np.array([0, 0, -0.5]), 2.2),
                  (top + (-side_ * 0.6 + cd * 0.1) * S + np.array([0, 0, -0.5]), 1.6),
                  (elb_drop + np.array([0, 0, -0.2]), 2.0),
                  (J["wristL"] + np.array([0.2, -1.8, -1.2]), 1.2)):
        drip(sc, p, ln, 0.24, GORE)
    for i, (x, y) in enumerate(((elb_drop[0], elb_drop[1]), (J["wristL"][0] + 0.2, J["wristL"][1] - 1.8),
                                (-3.5, -7.5))):
        e2 = ((x - 0.5) / 11.4) ** 2 + (y / 10.6) ** 2
        if e2 > 0.7:  # keep the splash inside the pool
            k2 = np.sqrt(0.7 / e2)
            x, y = 0.5 + (x - 0.5) * k2, y * k2
        c = np.array([x, y, 3.62])
        sc.torus(c, (0, 0, 1), 0.85, 0.13, colour=POOL_LT, k=0.08, mat="gloss")  # splash ring
        for a in np.linspace(0, 2 * np.pi, 7, endpoint=False):  # splash crown
            e = np.array([np.cos(a), np.sin(a), 0])
            sc.chain([c + e * 0.7, c + e * 0.95 + (0, 0, 0.55)], [0.15, 0.1], POOL_LT, k=0.06, mat="gloss")
        fumes(sc, c + (0, 0, 0.1), FUME, h=2.8, seed=i, colour2=FUME_LT)
    fumes(sc, top + cd * 1.0 * S + np.array([0, -0.5, 0.0]), FUME, h=2.0, strands=2, r0=0.22, seed=9, colour2=FUME_LT)
    for s_ in (R, L):  # ripples round the shins at the surface
        an = J["ankle" + s_]
        sc.torus(np.array([an[0], an[1], 3.75]), (0, 0, 1), 1.35, 0.13, colour=POOL_LT, k=0.1, mat="gloss")
    return f


# ---------------------------------------------------------------- hyena person
def hyena_head(sc, F, fur, mask, mane, eye, teeth=TEETH_, mouth=MOUTH_):
    """Hyena head in frame F (mm units): domed skull, heavy cheeks, short blunt muzzle with a dark mask, round ears,
    jaws parted on fangs, amber eyes under a brow, a crest of mane."""
    sc.ellipsoid(F(0, -0.2, 0.3), (1.2, 1.4, 1.2), fur, axes=(F.r, F.f), k=0.3)
    for x in (-1, 1):
        sc.sphere(F(x * 0.8, 0.25, -0.35), 0.78, fur, k=0.35)  # jaw muscles
    sc.capsule(F(0, 0.9, -0.05), F(0, 2.4, -0.3), 0.7, 0.46, fur, k=0.35)  # muzzle
    sc.capsule(F(0, 1.6, -0.12), F(0, 2.3, -0.28), 0.62, 0.47, mask, k=0.15, sharp=0.6)
    sc.ellipsoid(F(0, 2.72, -0.12), (0.3, 0.2, 0.22), "#141010", axes=(F.r, F.f), k=0.06, sharp=1.0, mat="gloss")
    jaw0, jaw1 = F(0, 0.7, -0.85), F(0, 2.2, -1.3)
    sc.capsule(jaw0, jaw1, 0.5, 0.36, fur, k=0.25)
    sc.capsule(F(0, 1.4, -1.25), F(0, 2.25, -1.35), 0.38, 0.32, mask, k=0.12, sharp=0.6)
    sc.capsule(F(-0.45, 1.4, -0.72), F(0.45, 1.4, -0.72), 0.12, None, None, op="s", k=0.05)
    sc.ellipsoid(F(0, 1.9, -0.78), (0.42, 0.75, 0.2), mouth, axes=(F.r, F.f), k=0.05, mat="gloss")  # parted jaws
    for x in (-1, 1):
        sc.capsule(F(x * 0.36, 2.25, -0.55), F(x * 0.36, 2.32, -1.05), 0.1, 0.03, teeth, k=0.02, sharp=1.0, mat="gloss")
        sc.capsule(F(x * 0.33, 2.05, -1.12), F(x * 0.33, 2.12, -0.7), 0.09, 0.03, teeth, k=0.02, sharp=1.0, mat="gloss")
        for y in (1.55, 1.8):
            sc.capsule(F(x * 0.45, y, -0.6), F(x * 0.45, y, -0.85), 0.06, 0.025, teeth, k=0.02, sharp=1.0)
        sc.capsule(F(x * 0.3, 0.75, 0.45), F(x * 0.75, 0.85, 0.35), 0.22, 0.16, fur, k=0.15)  # brow
        sc.sphere(F(x * 0.55, 1.0, 0.18), 0.28, None, op="s", k=0.06)
        e = eyeball(sc, F(x * 0.55, 0.88, 0.18), 0.22, F.d(x * 0.25, 1, 0.05), eye, white="#e8dcc0", veins="#c8a880")
        sc.point(e + F.u * 0.1, "#ffffff", mat="gloss")
        sc.ellipsoid(F(x * 0.95, -0.55, 1.2), (0.62, 0.18, 0.75), fur, axes=(unit(F.r * 1 + F.f * x * 0.2), F.u),
                     k=0.15)  # round ears
        sc.ellipsoid(F(x * 0.95, -0.42, 1.2), (0.42, 0.08, 0.52), mask, axes=(unit(F.r * 1 + F.f * x * 0.2), F.u), k=0.05)
    with sc.tag("mane"):
        for i, t in enumerate(np.linspace(0, 1, 6)):
            p = F(0, 0.4 - 1.6 * t, 1.25 - 0.4 * t)
            sc.ellipsoid(p, (0.18, 0.45, 0.6 - 0.1 * t), mane, axes=(F.r, F.f), k=0.15, noise=(0.04, 9, 1))


def hyena_feet(sc, f, fur, dirs):
    """Digitigrade hyena feet: from each raised ankle a long foot down to a padded ball with four clawed toes.
    dirs: ((side, foot direction), ...). Legs are built with grounded=False."""
    for s_, fd in dirs:
        an = f.J["ankle" + s_]
        fd = unit(fd)
        ball = an + fd * 1.3 + np.array([0, 0, -2.0])
        sc.capsule(an, ball, 0.42, 0.42, fur, k=0.25)
        sc.ellipsoid(ball + fd * 0.5 + (0, 0, -0.2), (0.62, 0.95, 0.4), fur, axes=(np.cross(fd, (0, 0, 1)), fd), k=0.25)
        side_ = np.cross(fd, (0, 0, 1))
        for a in np.linspace(-0.35, 0.35, 4):
            d = unit(fd * np.cos(a) + side_ * np.sin(a))
            tp = ball + fd * 0.6 + d * 0.65 + np.array([0, 0, -0.3])
            sc.sphere(tp, 0.22, fur, k=0.12)
            sc.chain([tp + d * 0.15, tp + d * 0.5 + (0, 0, -0.18)], [0.1, 0.06], "#1e1814", k=0.03, mat="gloss")


def hyena_neck_mane(sc, f, mane):
    """The mane bristling from the back of the head down the neck and spine (probed onto the back)."""
    with sc.tag("mane"):
        for i, t in enumerate(np.linspace(0, 1, 11)):
            p = f.hp(0, 1.2 + 0.4 * t, -0.2) * (1 - t) + f.t(0, 1.9, 22.5 - 4.0 * t) * t
            q = sc.surface(p + np.array([0, 5, 1]), (0, -1, -0.2), reach=8)
            if q is not None:
                sc.ellipsoid(q + np.array([0, 0.35, 0.3]), (0.22, 0.55, 0.85 - 0.35 * t), mane,
                             axes=((1, 0, 0), (0, 0.6, -0.8)), k=0.2, noise=(0.04, 9, 1))


def hyena_spots(sc, f, spot, seed=53):
    """Painted spots over the pelt: discs of points probed onto the surface around the body joints."""
    rng = np.random.default_rng(seed)
    J = f.J
    with sc.detail(0.1), sc.tag("spots"):
        for part, n_ in (("chest", 30), ("pelvis", 12), ("elbowR", 6), ("elbowL", 6), ("kneeR", 8), ("kneeL", 8),
                         ("shoulderR", 5), ("shoulderL", 5)):
            c = J[part]
            for _ in range(n_):
                dd = unit(rng.normal(size=3) + np.array([0, 0.4, 0]))
                q = sc.surface(c + dd * 7, -dd, reach=7)
                if q is None or np.linalg.norm(q - c) > 4.0:
                    continue
                u, v = perp_frame(dd)
                r = rng.uniform(0.25, 0.42)
                for x in np.arange(-r, r + 1e-6, 0.1):
                    for y in np.arange(-r, r + 1e-6, 0.1):
                        if x * x + y * y <= r * r:
                            sc.point(q + u * x + v * y, spot, 0.9)


def wicked_staff(sc, base_, d, side, wood, iron, bone, cord, bead, feather):
    """A long staff with a jagged hooked iron head, a lashed animal skull, hanging fetishes of bone, beads and
    feathers on cords, iron bands, and a spiked iron butt. base_ is the butt end, d runs to the head, side lies
    in the blades' plane. Returns the head point."""
    d = unit(d)
    w = unit(np.asarray(side, float) - d * np.dot(side, d))
    n = np.cross(d, w)
    Ls = 24.0
    top = base_ + d * Ls
    pts = [base_ + d * Ls * t + w * 0.18 * np.sin(t * 9.0) + n * 0.12 * np.cos(t * 7.0) for t in np.linspace(0, 1, 9)]
    sc.chain(pts, [0.3, 0.3, 0.31, 0.32, 0.32, 0.31, 0.3, 0.32, 0.36], wood, k=0.1, noise=(0.03, 7, 1))
    for t in (0.9, 3.6, 18.5, 22.8):  # iron bands
        sc.torus(base_ + d * t, d, 0.36, 0.11, colour=iron, k=0.04, sharp=1.0)
    for a in np.linspace(0, 2 * np.pi, 3, endpoint=False):  # spiked butt
        e = w * np.cos(a) + n * np.sin(a)
        sc.capsule(base_ + d * 0.6, base_ + d * 0.1 + e * 0.75 - d * 0.6, 0.15, 0.05, iron, k=0.04, sharp=1.0)
    sc.capsule(base_ + d * 0.3, base_ - d * 1.2, 0.22, 0.05, iron, k=0.04, sharp=1.0)
    # the head: a long jagged sickle blade on one side, a back hook, and a spike at the tip
    sc.capsule(top - d * 1.5, top + d * 0.5, 0.42, 0.34, iron, k=0.08, sharp=1.0)  # socket
    blade = [top - d * 0.7, top + w * 1.4 + d * 0.4, top + w * 2.8 + d * 1.8, top + w * 3.2 + d * 3.5,
             top + w * 2.5 + d * 5.0, top + w * 1.2 + d * 5.8]
    P = catmull(blade, 12)
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        t = unit(b - a)
        out = unit(np.cross(t, n))
        if np.dot(out, (a + b) / 2 - (top + w * 1.0 + d * 2.6)) < 0:
            out = -out
        wd = 0.75 * (1 - 0.55 * i / (len(P) - 2))
        sc.box((a + b) / 2 - out * wd * 0.35, (np.linalg.norm(b - a) / 2 + 0.06, wd, 0.11), 0.04, iron,
               axes=(t, out), k=0.03, sharp=1.0)
        if i % 2 == 0 and 0 < i < len(P) - 2:  # jagged teeth along the outer edge
            tp = (a + b) / 2 + out * 0.55
            sc.capsule((a + b) / 2, tp + t * 0.25, 0.14, 0.04, iron, k=0.03, sharp=1.0)
    sc.chain([top + d * 0.3, top - w * 1.2 + d * 0.9, top - w * 1.9 + d * 0.0, top - w * 1.6 - d * 0.8],
             [0.3, 0.26, 0.18, 0.07], iron, k=0.06, sharp=1.0)  # back hook
    sc.capsule(top + d * 0.4, top + d * 3.4 - w * 0.3, 0.3, 0.05, iron, k=0.06, sharp=1.0)  # top spike
    # a small skull lashed below the head, cord wraps, and fetishes hanging on cords
    sk = top - d * 2.4 - n * 0.55
    sc.ellipsoid(sk, (0.6, 0.55, 0.75), bone, axes=(w, d), k=0.15)
    sc.capsule(sk - d * 0.1 - n * 0.3, sk - d * 0.9 - n * 0.8, 0.32, 0.2, bone, k=0.15)  # snout down
    for x in (-1, 1):
        sc.sphere(sk + w * x * 0.25 - n * 0.48 + d * 0.15, 0.15, None, op="s", k=0.03)
        sc.capsule(sk + w * x * 0.4 + d * 0.4, sk + w * x * 0.9 + d * 1.3 - n * 0.2, 0.14, 0.06, bone, k=0.05)
    for t in (2.0, 2.9):
        sc.torus(top - d * t, d, 0.38, 0.1, colour=cord, k=0.04)
    hangs = []
    for j, (t, ang, ln) in enumerate(((3.2, 0.6, 3.0), (3.4, -1.0, 2.2), (3.6, 2.4, 3.6))):
        e = w * np.cos(ang) + n * np.sin(ang)
        a0 = top - d * t + e * 0.32
        end = a0 + np.array([0.15 * j, -0.1, -ln])
        P = catmull([a0, a0 + e * 0.3 + (0, 0, -ln * 0.4), end], 6)
        sc.chain(P, [0.12] * 6, cord, k=0.04)
        hangs.append(end)
        for k_, p in enumerate(P[2::2]):
            sc.sphere(p, 0.2, bead if k_ % 2 == 0 else bone, k=0.04, sharp=1.0, mat="gloss" if k_ % 2 == 0 else None)
    e0, e1, e2 = hangs
    sc.capsule(e0, e0 + np.array([0.05, 0.0, -1.1]), 0.18, 0.12, bone, k=0.04)  # a finger bone
    sc.capsule(e1 + (0, 0, 0.1), e1 + np.array([0.25, -0.3, -1.6]), 0.24, 0.05, feather, k=0.05)  # feather
    sc.ellipsoid(e1 + np.array([0.15, -0.15, -0.8]), (0.32, 0.08, 0.75), feather, k=0.05)
    sc.capsule(e2 + (0, 0, 0.1), e2 + np.array([0.1, 0.1, -0.9]), 0.16, 0.06, "#f0e8d8", k=0.04, mat="gloss")  # a fang
    return top


def hyena_person(sc):
    """A lanky, hunched hyena-headed raider stalking low, spotted pelt and a dark bristling mane, grinning over a
    long wicked staff: a jagged hooked iron head, a lashed skull and dangling fetishes of bone and beads."""
    FUR, FUR_LT, SPOT, MANE, MASK = "#b39468", "#d4c29a", "#3e2e22", "#2e2219", "#2a201a"
    HIDE, STRAP, BONE_, WOOD_, IRON_, CORD, BEAD, FEATHER = ("#7a5a3a", "#4a3422", "#ddd2b4", "#4e3a26", "#4a4644",
                                                             "#6a5034", "#2a8a8a", "#3a3a40")
    EYE = "#d89a20"
    std_material(sc)
    sc.material("satin", BONE_, FEATHER)
    sc.material("leather", HIDE, STRAP)
    sc.material("metal", IRON_)
    sc.material("gloss", BEAD)
    sc.texture((0.04, 9.0, 1), FUR, FUR_LT)
    base(sc, ground="#9a8460", rock="#8a7a62", radius=12.0, rocks=[(-9.0, 5.0, 1.6, 1.3, 0.6)],
         tufts=[(8.5, 5.5, 6, 1.3), (-7.0, -6.5, 5, 1.1)], grass="#a89a5a")
    with sc.part("base"):  # a gnawed bone and a jawbone in the dust
        sc.capsule((5.5, -6.5, 3.35), (8.0, -4.6, 3.35), 0.3, None, BONE_, k=0.1)
        for p in ((5.5, -6.5, 3.4), (8.0, -4.6, 3.4)):
            sc.sphere(p, 0.48, BONE_, k=0.15)
    f = Figure(sc, FUR, build="slim", lean=0.46, drop=2.2, twist=0.3, head_tilt=0.38, head_turn=-0.45)
    # digitigrade legs: long feet, heels off the ground
    f.leg(R, (-2.6, 0.2, 9.0), (-2.9, 3.6, 5.6), grounded=False)
    f.leg(L, (2.5, -3.2, 9.2), (2.8, -1.0, 5.5), grounded=False)
    hyena_feet(sc, f, FUR, ((R, (-0.3, -1, 0)), (L, (0.25, -1, 0))))
    f.torso(chest=False)
    sc.ellipsoid(f.t(0, 0.9, 23.4), (2.6, 1.7, 1.9), FUR, k=0.9)  # high, hunched shoulders
    sc.ellipsoid(f.t(0, -1.0, 21.6), (1.6, 0.9, 1.6), FUR_LT, k=0.6, sharp=0.6)  # paler chest
    # ragged hide kilt on a strap belt hung with bones
    skirt(sc, f, 17.6, 12.8, 1.95, 2.7, HIDE, folds=6, famp=0.35, shell=0.16, k=0.3, noise=(0.05, 4, 0))
    with sc.tag("kilt"):
        rng = np.random.default_rng(29)
        for i, a in enumerate(np.linspace(0, 2 * np.pi, 8, endpoint=False)):  # ragged tails
            e = np.array([np.cos(a), np.sin(a), 0])
            c0 = f.t(0, 0.1, 13.6) + e * 2.5
            ln = rng.uniform(0.8, 1.8)
            strip(sc, [c0, c0 + e * 0.3 + (0, 0, -ln)], HIDE, width=0.7, thick=0.13, up=tuple(e), n=3)
    c = f.belt(17.5, STRAP, IRON_, thick=0.3)
    for a in (-0.6, -0.2, 0.9, 2.2):  # little bones hanging from the belt
        e = np.array([np.sin(a), -np.cos(a), 0])
        p = c + e * np.array([2.1, 1.6, 0]) + (0, 0, -0.2)
        sc.capsule(p, p + e * 0.2 + (0, 0, -1.1), 0.14, 0.12, BONE_, k=0.05)
        sc.sphere(p + e * 0.2 + (0, 0, -1.15), 0.2, BONE_, k=0.05)
    # the staff: two hands, head up and out to the left, the butt trailing low behind
    d = unit((0.42, -0.55, 0.72))
    gR = f.t(-2.6, -2.7, 17.6)
    gL = gR + d * 5.2
    hold_shaft(f, R, gR, d, (1, 0.4, -0.2), pole=(-1, 0.5, -0.6))
    hold_shaft(f, L, gL, d, (-1, 0.3, 0.3), pole=(1, 0.3, -1))
    for s_ in (R, L):  # leather wraps on the forearms, claws on the fingers
        f.wraps(s_, STRAP, upto=0.6)
    with sc.tag("staff"):
        wicked_staff(sc, f.J["gripR"] - d * 7.0, d, (0.7, 0.7, -0.3), WOOD_, IRON_, BONE_, CORD, BEAD, FEATHER)
    # a bone shoulder guard on a strap, a necklace of teeth
    shL = f.J["shoulderL"]
    sc.ellipsoid(shL + (0.5, 0, 0.55), (1.35, 1.3, 0.8), BONE_, shell=0.14, k=0.08,
                 clip=((0, 0, -1), shL + (0, 0, 0.2)), axes=((1, 0, 0.5), (0, 1, 0)))
    for i in range(3):
        sc.capsule(shL + (0.5 + 0.3 * i, -1.0 + 1.0 * i, 1.35 - 0.1 * abs(i - 1)),
                   shL + (0.8 + 0.3 * i, -1.2 + 1.0 * i, 2.1 - 0.15 * abs(i - 1)), 0.18, 0.04, BONE_, k=0.04)
    sc.capsule(shL + (0.3, -1.3, 0.5), f.t(-1.8, -1.6, 18.2), 0.22, None, STRAP, k=0.1)
    sc.capsule(shL + (0.3, 1.2, 0.5), f.t(-1.8, 1.3, 18.2), 0.22, None, STRAP, k=0.1)
    for i, a in enumerate(np.linspace(-0.9, 0.9, 7)):
        p = f.t(np.sin(a) * 1.55, -1.25 - 0.35 * np.cos(a), 23.8 - 0.55 * np.cos(a))
        q = sc.surface(p + np.array([0, -3, 0]), (0, 1, 0))
        if q is not None:
            sc.capsule(q + np.array([0, 0.05, 0.1]), q + np.array([0, -0.25, -0.75]), 0.17, 0.05, "#f0e8d8", k=0.03,
                       sharp=1.0, mat="gloss")
    sc.torus(f.t(0, -0.1, 24.0), unit((0, -0.5, 1)), 1.75, 0.08, Rv=1.45, colour=CORD, k=0.04)
    # head and mane
    with sc.dense(2.0):
        hyena_head(sc, head_frame(f, 1.0), FUR, MASK, MANE, EYE)
    hyena_neck_mane(sc, f, MANE)
    hyena_spots(sc, f, SPOT, seed=53)  # spots over the pelt (painted)
    tail(sc, f.J["pelvis"] + (0, 1.5, 0.2), (0.2, 1, -0.4), 4.5, 0.55, MANE, droop=0.5, curl=0.3)
    return f


def lever_carbine(sc, P0, d, u, wood, iron, brass, strap, bone, bead, T=1.4):
    """A short lever-action saddle carbine, heroic scale: P0 is the bore point above the hand (squad.hold()
    convention: grip at P0 - unit(u - d/4) * 0.85). Stubby barrel over a tube magazine with two bands, a short
    brass-tacked stock, a lever loop round the gripping fingers, a saddle ring, and a sagging leather sling hung
    with a bead and a fang. About 10 mm long, butt to muzzle."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    v = np.cross(d, u)
    ax = (v, d)
    g = unit(u - d * 0.25)
    G = P0 - g * 0.85
    bd = unit(d + u * 0.16)  # the stock drops toward the butt
    # stock: a curved wrist down through the fist, then a short butt with an iron plate
    sc.chain([P0 + d * 0.3 - u * 0.2, G + d * 0.05, P0 - d * 1.3 - u * 0.75], [0.32 * T, 0.3 * T, 0.34 * T], wood,
             k=0.1, noise=(0.02, 7, 1))
    bc = P0 - d * 2.45 - u * 0.92
    sc.box(bc, (0.3 * T, 1.3, 0.52 * T), 0.2, wood, axes=(v, bd), k=0.2, noise=(0.02, 7, 1))
    sc.box(bc - bd * 1.32, (0.33 * T, 0.09, 0.58 * T), 0.05, iron, axes=(v, bd), k=0.04, sharp=1.0)
    for x in (0.35, 0.65):  # a rawhide binding round the butt
        sc.box(bc + bd * x, (0.3 * T + 0.08, 0.1, 0.52 * T + 0.08), 0.2, strap, axes=(v, bd), k=0.03, sharp=1.0)
    # receiver, hammer, loading gate, saddle ring
    sc.box(P0 + d * 0.6 - u * 0.05, (0.3 * T, 0.95, 0.38 * T), 0.1, iron, axes=ax, k=0.05, sharp=1.0)
    sc.capsule(P0 - d * 0.2 + u * 0.3, P0 - d * 0.55 + u * 0.6, 0.1 * T, 0.08 * T, iron, k=0.03, sharp=1.0)
    sc.box(P0 + d * 0.9 - u * 0.1 + v * 0.38 * T, (0.04, 0.4, 0.14), 0.03, brass, axes=ax, k=0.02, sharp=1.0)
    sc.torus(P0 + d * 0.3 - u * 0.1 - v * 0.44 * T, v, 0.26, 0.07, colour=iron, k=0.02, sharp=1.0)
    # the lever: from under the receiver round the front of the fingers, back to the bottom of the wrist
    sc.chain([P0 + d * 1.0 - u * 0.5, G + d * 0.75 - g * 0.15, G + d * 0.55 - g * 0.75, G - g * 0.75 - d * 0.1],
             [0.1 * T, 0.1 * T, 0.1 * T, 0.1 * T], iron, k=0.03, sharp=1.0)
    # fore-end, barrel, magazine tube, bands, sights
    sc.capsule(P0 + d * 1.4 - u * 0.12, P0 + d * 3.9 - u * 0.12, 0.33 * T, 0.31 * T, wood, k=0.08, noise=(0.02, 7, 1))
    b0 = P0 + u * 0.1
    sc.capsule(b0 + d * 1.2, b0 + d * 6.4, 0.18 * T, 0.17 * T, iron, k=0.03, sharp=1.0)
    sc.capsule(P0 + d * 3.6 - u * 0.33, P0 + d * 6.0 - u * 0.33, 0.13 * T, None, iron, k=0.03, sharp=1.0)
    for t in (3.95, 5.8):
        sc.capsule(P0 + d * t + u * 0.12, P0 + d * t - u * 0.36, 0.28 * T, 0.24 * T, brass if t < 4 else iron,
                   k=0.03, sharp=1.0, mat="metal" if t < 4 else None)
    sc.box(b0 + d * 6.05 + u * 0.34 * T, (0.05 * T, 0.12, 0.13 * T), 0.03, brass, axes=ax, k=0.02, sharp=1.0)
    sc.box(b0 + d * 1.9 + u * 0.3 * T, (0.16 * T, 0.12, 0.09 * T), 0.03, iron, axes=ax, k=0.02, sharp=1.0)
    sc.cylinder(b0 + d * 6.45, d, 0.08 * T, 0.2, 0.02, None, op="s", k=0.02)
    # sling: swivel under the front band to the bottom of the butt, sagging; a bead and a fang hung from it
    s0 = P0 + d * 3.95 - u * 0.62
    s1 = bc - bd * 1.0 - u * 0.62 * T
    sc.torus(s0 + u * 0.08, v, 0.16, 0.06, colour=iron, k=0.02, sharp=1.0)
    mid = (s0 + s1) / 2 + np.array([0, 0, -1.7])
    P = catmull([s0, mid, s1], 8)
    with sc.tag("sling"):
        sc.chain(P, [0.13] * len(P), strap, k=0.04)
    m = P[len(P) // 2]
    sc.chain([m, m + (0, 0, -0.55)], [0.07, 0.07], strap, k=0.03)
    sc.sphere(m + (0, 0, -0.62), 0.2, bead, k=0.03, sharp=1.0, mat="gloss")
    sc.capsule(m + (0, 0, -0.75), m + (0.05, -0.1, -1.45), 0.15, 0.05, bone, k=0.03, mat="gloss")
    return b0 + d * 6.45


def hyena_carbine(sc):
    """A rangy hyena-headed raider stalking forward in a crouch, a short lever-action carbine shouldered at the low
    ready, muzzle down toward its quarry; cartridge bandolier across the chest, hide kilt, spotted pelt."""
    FUR, FUR_LT, SPOT, MANE, MASK = "#a8865a", "#cbb68c", "#3a2a1e", "#2a1f16", "#261c16"
    HIDE, STRAP, BONE_, WOOD_, IRON_, BRASS, BEAD = ("#6e4e34", "#3e2c1c", "#ddd2b4", "#6a4426", "#3e3c3c",
                                                     "#b08a3a", "#b83a28")
    EYE = "#d89a20"
    std_material(sc)
    sc.material("satin", BONE_)
    sc.material("leather", HIDE, STRAP)
    sc.material("metal", IRON_, BRASS)
    sc.material("gloss", BEAD)
    sc.texture((0.04, 9.0, 1), FUR, FUR_LT)
    base(sc, ground="#8e7c5c", rock="#7e705c", radius=12.0, rocks=[(8.0, 5.5, 1.5, 1.2, 0.6), (-8.5, -5.0, 1.1, 0.9, 0.5)],
         tufts=[(-8.5, 5.0, 6, 1.3), (6.5, -7.0, 5, 1.1)], grass="#a09456")
    with sc.part("base"):  # spent brass in the dust
        for p, a in (((4.6, -7.4), 0.4), ((5.6, -6.6), 1.9), ((-4.8, -8.0), -0.7)):
            e = np.array([np.cos(a), np.sin(a), 0])
            q = np.array([p[0], p[1], 3.3])
            sc.capsule(q - e * 0.35, q + e * 0.35, 0.2, 0.17, BRASS, k=0.05, sharp=1.0, mat="metal")
    f = Figure(sc, FUR, build="slim", lean=0.5, drop=2.6, twist=-0.2, head_tilt=0.3, head_turn=0.1)
    # stalking crouch: left foot forward, right back with the heel well up
    f.leg(R, (-2.4, 2.6, 9.0), (-2.6, 5.6, 5.8), grounded=False)
    f.leg(L, (2.2, -3.6, 9.4), (2.6, -2.2, 5.5), grounded=False)
    hyena_feet(sc, f, FUR, ((R, (-0.25, -1, 0)), (L, (0.15, -1, 0))))
    f.torso(chest=False)
    sc.ellipsoid(f.t(0, 0.9, 23.4), (2.6, 1.7, 1.9), FUR, k=0.9)  # high, hunched shoulders
    sc.ellipsoid(f.t(0, -1.0, 21.6), (1.6, 0.9, 1.6), FUR_LT, k=0.6, sharp=0.6)  # paler chest
    skirt(sc, f, 17.6, 13.2, 1.95, 2.6, HIDE, folds=6, famp=0.35, shell=0.16, k=0.3, noise=(0.05, 4, 0))
    with sc.tag("kilt"):
        rng = np.random.default_rng(31)
        for a in np.linspace(0.3, 2 * np.pi + 0.3, 7, endpoint=False):  # ragged tails
            e = np.array([np.cos(a), np.sin(a), 0])
            c0 = f.t(0, 0.1, 14.0) + e * 2.45
            ln = rng.uniform(0.8, 1.7)
            strip(sc, [c0, c0 + e * 0.3 + (0, 0, -ln)], HIDE, width=0.7, thick=0.13, up=tuple(e), n=3)
    c = f.belt(17.5, STRAP, IRON_, thick=0.3)
    pc = c + np.array([1.6, -1.45, -0.55])  # cartridge pouch on the belt, front left
    sc.box(pc, (0.55, 0.35, 0.5), 0.12, STRAP, axes=((1, 0.5, 0), (-0.5, 1, 0)), k=0.1)
    for i, a in enumerate(np.linspace(-0.9, 0.9, 7)):  # necklace of teeth
        p = f.t(np.sin(a) * 1.55, -1.25 - 0.35 * np.cos(a), 23.8 - 0.55 * np.cos(a))
        q = sc.surface(p + np.array([0, -3, 0]), (0, 1, 0))
        if q is not None:
            sc.capsule(q + np.array([0, 0.05, 0.1]), q + np.array([0, -0.25, -0.75]), 0.17, 0.05, "#f0e8d8", k=0.03,
                       sharp=1.0, mat="gloss")
    sc.torus(f.t(0, -0.1, 24.0), unit((0, -0.5, 1)), 1.75, 0.08, Rv=1.45, colour=STRAP, k=0.04)
    # a bandolier of brass cartridges from the left shoulder to the right hip (laid on the torso before the arms)
    a0, a1 = f.t(2.4, -0.2, 24.6), f.t(-2.2, -0.2, 17.9)
    loops, outs = [], []
    for i, t in enumerate(np.linspace(0, 1, 10)):
        p = a0 * (1 - t) + a1 * t
        q = sc.surface(p + np.array([0, -4, 0.6]), (0, 1, -0.15), reach=6)
        q = q if q is not None else p
        loops.append(q)
        o = q - f.t(0, 0.3, q[2] + 2.6)
        outs.append(unit(o - np.array([0, 0, 0.6 * o[2]])))
    sc.chain([q + n * 0.08 for q, n in zip(loops, outs)], [0.3] * len(loops), STRAP, k=0.12)
    sdir = unit(a1 - a0)
    with sc.tag("cartridges"):
        for q, n in list(zip(loops, outs))[1:-1]:
            ax_ = unit(np.cross(n, sdir))
            c_ = q + n * 0.4
            sc.capsule(c_ - ax_ * 0.45, c_ + ax_ * 0.38, 0.16, 0.1, BRASS, k=0.03, sharp=1.0, mat="metal")
    # the carbine: butt in the right shoulder pocket, muzzle angled down and forward, both hands on it
    d = unit((-0.1, -1, -0.6))
    u = np.array([0, 0, 1.0])
    u = unit(u - d * np.dot(u, d))
    T = 1.4
    butt = f.J["shoulderR"] + np.array([0.7, -1.3, 0.25])
    bd = unit(d + u * 0.16)
    P0 = butt + bd * 1.32 + d * 2.45 + u * 0.92
    hold(f, P0, d, u, fore=2.7, girth=0.42, poleR=(-1, 0.6, -0.5), poleL=(0.6, 0.0, -1))
    for s_ in (R, L):
        f.wraps(s_, STRAP, upto=0.6)
    with sc.tag("carbine"):
        lever_carbine(sc, P0, d, u, WOOD_, IRON_, BRASS, STRAP, BONE_, BEAD, T=T)
    with sc.dense(2.0):
        hyena_head(sc, head_frame(f, 1.0), FUR, MASK, MANE, EYE)
    hyena_neck_mane(sc, f, MANE)
    hyena_spots(sc, f, SPOT, seed=71)
    tail(sc, f.J["pelvis"] + (0, 1.5, 0.2), (-0.3, 1, -0.2), 4.5, 0.55, MANE, droop=0.4, curl=0.4)
    return f


TOMBFOLK = {"mummy": mummy, "ghoul": ghoul, "wraith": wraith, "death_knight": death_knight, "troll": troll,
            "hyena_person": hyena_person, "hyena_carbine": hyena_carbine}
