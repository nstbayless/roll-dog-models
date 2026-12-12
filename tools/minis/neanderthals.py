"""Neanderthal adventurers.

neanderthal_m: a hunter in a braced lunge behind a stone-tipped thrusting spear, a fur cape over his shoulders,
               ochre bars across his chest and face, a bear-tooth necklace, a pouch and a fire-carrying horn.
neanderthal_f: a tracker crouched on one knee over a line of hoof prints, a flint hand-axe in her right fist and
               her left hand high on a planted, fire-hardened spear; hide tunic with sewn seams, fur cowl, shell
               necklace, ochre dots on her cheeks.

Anatomy over caricature: stocky barrel chests, short forearms and shins, and a head of their own (neander_head):
a long low vault with an occipital bun, a continuous brow ridge, a big forward midface with a broad nose, and a
chin that slopes back behind the lips.
"""
import numpy as np

from body import Figure, base, sgn, R, L
from scene import unit, shade
from characters2 import cape, mantle, skirt, hood_down

UPPER, FORE = 3.9, 3.1  # short upper arms and forearms (the standard rig reaches about 4.2 + 3.6)


# ---------------------------------------------------------------- rig helpers
def _hs(f):
    return (1.1 if f.m > 1.1 else (0.92 if f.female else 1.0)) * getattr(f, "hand_mult", 1.0)


def ik(sh, wr, pole, up=UPPER, fo=FORE):
    """Elbow of a two-bone arm with short limbs, bending toward `pole`."""
    v = wr - sh
    d = np.linalg.norm(v)
    if d > up + fo - 0.05:
        print(f"  neanderthals: arm overreach {d:.2f} > {up + fo:.2f}")
    d = min(d, up + fo - 1e-3)
    a = (up ** 2 - fo ** 2 + d ** 2) / (2 * d)
    h = np.sqrt(max(up ** 2 - a ** 2, 0.0))
    v = unit(v)
    pole = np.asarray(pole, float)
    p = pole - v * np.dot(pole, v)
    p = unit(p) if np.linalg.norm(p) > 1e-6 else np.array([0.0, 0.0, -1.0])
    return sh + v * a + p * h


def grip_shaft(f, side, G, d, pole, toward=None, thumb=1.0, style="grip"):
    """Close a hand round a shaft along d at G: the fingers continue the line from the shoulder (or `toward`),
    squared to the shaft, the thumb toward thumb*d; the elbow is solved by IK."""
    sh = f.J["shoulder" + side]
    d = unit(d)
    v = G - sh if toward is None else np.asarray(toward, float)
    fwd = unit(v - d * np.dot(v, d))
    n = np.cross(d, fwd) * thumb * (1.0 if side == R else -1.0)
    hs = _hs(f)
    wr = G - fwd * 0.95 * hs - n * 0.42 * hs
    f.arm(side, ik(sh, wr, pole), wr, style, palm=n, fwd=fwd)
    return fwd, n


def fist_at(f, side, wr, fwd, palm, pole, style="grip"):
    """Hand with its wrist at wr, fingers along fwd, palm facing palm; elbow by IK."""
    sh = f.J["shoulder" + side]
    f.arm(side, ik(sh, np.asarray(wr, float), pole), wr, style, palm=palm, fwd=fwd)


# ---------------------------------------------------------------- the head
def neander_head(f, female=False, lips=None):
    """Long low vault, occipital bun, continuous brow ridge, big forward midface and broad nose, receding chin."""
    sc, sk, hp, H = f.sc, f.skin, f.hp, f.J["head"]
    g = 0.92 if female else 1.0  # a touch more gracile
    ey = f.hp(0, 1, 0) - H        # head-space +Y (backward) in the world
    lips = lips or f.lips
    with sc.dense(2.0):
        sc.ellipsoid(hp(0, 0.4, 0.0), (1.5 * g, 1.88, 1.5 * g), sk, sharp=0.8, k=0.3)        # long, low vault
        sc.ellipsoid(hp(0, 1.9, -0.25), (1.05 * g, 0.7, 0.82 * g), sk, sharp=0.8, k=0.45)    # occipital bun
        sc.ellipsoid(hp(0, -0.55, -1.0), (1.12 * g, 1.12, 0.95), sk, sharp=0.8, k=0.5)       # long, deep jaw
        sc.ellipsoid(hp(0, -1.25, -0.55), (0.92 * g, 0.72, 0.62), sk, sharp=0.8, k=0.4)      # forward midface
        sc.sphere(hp(0, -1.0, -1.68), 0.42 * g, sk, sharp=0.8, k=0.45)                       # chin, set back
        sc.ellipsoid(hp(0, -0.7, 0.15), (1.38 * g, 1.0, 1.05), sk, sharp=0.8, k=0.5)          # broad temples
        for s in (-1, 1):                                                                    # brow ridge
            sc.chain([hp(0, -1.7, 0.42), hp(s * 0.55, -1.64, 0.47), hp(s * 0.98, -1.32, 0.36), hp(s * 1.05, -0.9, 0.2)],
                     [0.29 * g, 0.27 * g, 0.2 * g, 0.12], sk, k=0.3, sharp=0.8)
            sc.sphere(hp(s * 0.95, -0.85, -0.4), 0.3, sk, sharp=0.8, k=0.35)                  # swept-back cheek
            sc.sphere(hp(s * 1.02 * g, -0.1, -0.95), 0.32, sk, sharp=0.8, k=0.5)              # jaw angle
        nw = f.nose
        sc.capsule(hp(0, -1.75, 0.2), hp(0, -2.12, -0.42), 0.16, 0.23 * nw, sk, sharp=0.8, k=0.15)  # broad nose
        sc.ellipsoid(hp(0, -1.92, -0.6), (0.36 * nw, 0.26, 0.17), sk, sharp=0.8, k=0.15)
        for s in (-1, 1):
            sc.sphere(hp(s * 0.3 * nw, -1.85, -0.56), 0.15, sk, sharp=0.8, k=0.1)                  # flared alae
            sc.ellipsoid(hp(s * 1.5 * g, 0.2, -0.25), (0.22, 0.38, 0.58), sk, sharp=0.8, k=0.2)   # ears
        # lips on the projecting midface: find its front, then lay them on it
        q = sc.surface(hp(0, -4.0, -0.98), ey, reach=6.0)
        y0 = np.dot(q - H, ey) if q is not None else -1.9
        lw, lt = (0.36, 0.075) if female else (0.34, 0.08)
        sc.capsule(hp(-lw, y0 + 0.04, -0.92), hp(lw, y0 + 0.04, -0.92), lt, lt * 0.6, lips, sharp=0.9, k=0.14)
        sc.capsule(hp(-lw * 0.75, y0 + 0.12, -1.1), hp(lw * 0.75, y0 + 0.12, -1.1), lt * 1.1, lt * 0.8, lips,
                   sharp=0.9, k=0.14)
        sc.capsule(hp(-lw * 0.95, y0 - 0.06, -1.015), hp(lw * 0.95, y0 - 0.06, -1.015), 0.05, None, None, op="s",
                   k=0.04)
        for s in (-1, 1):
            for x in (0.0, 0.25, 0.5, 0.8):
                p = sc.surface(hp(s * lw * x, -4.0, -1.015), ey)
                if p is not None:
                    sc.point(p, shade(lips, 0.55), 1.0)
        # deep-set eyes under the ridge
        for s in (-1, 1):
            sc.sphere(hp(s * 0.54, -1.5, 0.0), 0.26, None, op="s", k=0.12)
        for s in (-1, 1):
            def at(dx, dz, colour):
                p = sc.surface(hp(s * 0.54 + dx, -4.0, dz), ey)
                if p is not None:
                    sc.point(p, colour, 1.0)
            for dx, dz in ((0, 0), (0.06, 0), (-0.06, 0), (0, 0.05), (0, -0.05)):
                at(dx, dz, f.eye)
            for dx in (-0.21, -0.15, 0.15, 0.21):
                at(dx, 0.0, "#e2d8c6")
            for dx in (-0.12, 0.0, 0.12):
                for dz in (-0.14, 0.14):
                    at(dx, dz, sk)
    return ey


def ridge_brows(f, colour, ey):
    """Brow hair along the top of the ridge."""
    sc, hp = f.sc, f.hp
    with sc.dense(2.0), sc.detail(0.08):
        for s in (-1, 1):
            pts = []
            for x, z in ((0.18, 0.6), (0.5, 0.66), (0.85, 0.62), (1.12, 0.52)):
                p = sc.surface(hp(s * x, -4.0, z), ey)
                if p is not None:
                    pts.append(p - ey * 0.02)
            if len(pts) > 1:
                sc.chain(pts, [0.08, 0.08, 0.07, 0.05][:len(pts)], colour, k=0.05, sharp=0.97)


def scalp(f, colour, noise=(0.045, 9.0, 1)):
    """Hair over the whole long vault and the bun, the face left open below the hairline."""
    sc, hp, H = f.sc, f.hp, f.J["head"]
    sc.material("satin", colour)
    n = unit(f.hp(0, -0.8, -0.55) - H)
    with sc.detail(0.15):
        sc.ellipsoid(hp(0, 0.42, 0.08), (1.64, 2.02, 1.64), colour, sharp=0.97, k=0.15, noise=noise,
                     clip=(n, hp(0, -1.0, 0.78)), clip2=((0, 0, -1), hp(0, 0, -1.05)), clipk=0.15)
        sc.ellipsoid(hp(0, 1.95, -0.3), (1.2, 0.85, 0.98), colour, sharp=0.97, k=0.3, noise=noise)
        for x, x1 in ((-0.55, -0.8), (-0.1, -0.2), (0.35, 0.6), (0.75, 1.05)):  # locks swept back off the brow
            sc.chain([hp(x, -1.05, 1.0), hp(x * 1.1, -0.55, 1.4), hp(x1, 0.4, 1.45)], [0.26, 0.26, 0.18], colour,
                     k=0.18, sharp=0.97, noise=noise)


def hang_on_back(sc, x, zs, out=0.45, start_y=9.0):
    """Points down the back at height zs, probed onto the back surface and pushed out by `out`."""
    pts = []
    for z in zs:
        q = sc.surface((x, start_y, z), (0, -1, 0), reach=12.0)
        if q is not None:
            pts.append(q + np.array([0, out, 0]))
    return pts


# ---------------------------------------------------------------- kit
def flint_point(sc, at, d, FLINT, SINEW, length=3.4, width=1.05):
    """Leaf-shaped knapped point hafted onto a shaft ending at `at` along d, bound with sinew."""
    w = unit(np.cross(d, (0, 0, 1)))
    if np.linalg.norm(np.cross(d, (0, 0, 1))) < 0.2:
        w = unit(np.cross(d, (1, 0, 0)))
    c = at + d * (length * 0.42)
    sc.ellipsoid(c, (width, length * 0.5, 0.3), FLINT, axes=(w, d), k=0.08, sharp=0.97, noise=(0.05, 6.0, 0))
    sc.ellipsoid(c + d * length * 0.3, (width * 0.55, length * 0.3, 0.22), FLINT, axes=(w, d), k=0.15, sharp=0.97)
    sc.capsule(at - d * 0.9, at + d * 0.35, 0.42, 0.36, SINEW, k=0.08, sharp=0.95, noise=(0.04, 9.0, 2))
    return c + d * length * 0.6


def hand_axe(sc, g, axd, wd, FLINT, CORTEX, length=4.6, width=2.4):
    """Teardrop biface: its butt in the fist at g, point along axd, broad faces across wd."""
    th = unit(np.cross(axd, wd))
    c = g + axd * (length * 0.32)
    sc.ellipsoid(c, (length * 0.5, width * 0.5, 0.42), FLINT, axes=(axd, wd), k=0.08, sharp=0.97,
                 noise=(0.05, 6.0, 0))
    sc.ellipsoid(c + axd * length * 0.28, (length * 0.3, width * 0.3, 0.3), FLINT, axes=(axd, wd), k=0.2, sharp=0.97)
    sc.ellipsoid(g - axd * 0.15, (0.85, 0.95, 0.5), CORTEX, axes=(axd, wd), k=0.12, sharp=0.97)  # chalky butt
    for s in (-1, 1):  # a ridge of flake scars down each face
        sc.capsule(c - axd * 0.8 + th * s * 0.3, c + axd * 1.6 + th * s * 0.18, 0.12, 0.06, FLINT, k=0.1)


def fire_horn(sc, top, hang, HORN, CAP, SINEW):
    """A curved horn carried on a cord, its mouth capped with hide over the embers."""
    hang = unit(hang)
    side = unit(np.cross(hang, (0, 1, 0))) if abs(hang[1]) < 0.9 else np.array([1.0, 0, 0])
    pts = [top, top + hang * 1.1 + side * 0.15, top + hang * 2.2 + side * 0.55, top + hang * 2.9 + side * 1.2]
    sc.chain(pts, [0.6, 0.52, 0.36, 0.16], HORN, k=0.12, sharp=0.95, noise=(0.03, 8.0, 2))
    sc.ellipsoid(top - hang * 0.12, (0.7, 0.7, 0.28), CAP, axes=(side, unit(np.cross(hang, side))), k=0.1)
    sc.torus(top + hang * 0.15, hang, 0.62, 0.09, colour=SINEW, k=0.05)
    return pts


def pouch(sc, c, out, CLR, TIE):
    out = unit(out)
    side = unit(np.cross((0, 0, 1), out))
    sc.ellipsoid(c, (0.85, 0.55, 0.95), CLR, axes=(side, out), k=0.25, noise=(0.03, 6.0, 0))
    sc.ellipsoid(c + out * 0.25 + np.array([0, 0, 0.55]), (0.9, 0.55, 0.3), CLR, axes=(side, out), k=0.15)  # flap
    sc.torus(c + np.array([0, 0, 0.45]), (0, 0, 1), 0.78, 0.07, Rv=0.5, colour=TIE, k=0.05)


def stitches(sc, pts, n_out, colour, every=0.45, half=0.16):
    """Sewn seam: small cross-stitches along a probed line on the garment."""
    with sc.detail(0.05):
        for a, b in zip(pts, pts[1:]):
            L_ = np.linalg.norm(b - a)
            u = (b - a) / max(L_, 1e-9)
            across = unit(np.cross(u, n_out))
            for t in np.arange(0.1, L_, every):
                p = a + u * t
                sc.capsule(p - across * half, p + across * half, 0.055, None, colour, k=0.02, sharp=1.0)


def prints(sc, pts, MUD, kind="hoof"):
    """Tracks pressed into the ground: carved, their floors painted darker."""
    with sc.part("base"):
        for (x, y, a) in pts:
            dirn = np.array([np.cos(a), np.sin(a), 0])
            side = np.array([-dirn[1], dirn[0], 0])
            g = sc.surface((x, y, 6.0), (0, 0, -1), reach=5.0)
            c = np.array([x, y, (g[2] if g is not None else 3.1) + 0.1])
            cuts = [c + side * 0.26, c - side * 0.26] if kind == "hoof" else [c]
            for q in cuts:
                sc.ellipsoid(q, (0.32, 0.66, 0.32), None, axes=(side, dirn), op="s", k=0.06)
            for q in cuts:
                for o in (-0.4, -0.2, 0.0, 0.2, 0.4):
                    p = sc.surface(q + dirn * o + (0, 0, 1.5), (0, 0, -1), reach=3.0)
                    if p is not None:
                        sc.point(p, MUD, 1.0)


# ---------------------------------------------------------------- the hunter
def neanderthal_m(sc):
    SKIN, HAIR, LIPS, EYE = "#b47e5c", "#4a2e1c", "#8c5a46", "#3a2a1c"
    HIDE, HIDE_DK, FUR, SINEW = "#8a6644", "#5c4129", "#6c5440", "#d2c29a"
    FLINT, CORTEX, WOOD, HORN = "#4c4744", "#cdbf9e", "#6b4b2b", "#c4ad84"
    TOOTH, OCHRE, CAP = "#e6dcc2", "#a3402a", "#6e5034"
    sc.material("leather", HIDE, HIDE_DK, CAP); sc.material("satin", WOOD, HORN, TOOTH)
    sc.material("gloss", FLINT); sc.material("matte", OCHRE, FUR)
    base(sc, ground="#6b604c", rocks=[(-7.8, -4.8, 2.0, 1.6, 1.0), (7.6, 5.6, 1.6, 1.3, 0.8), (8.6, -2.4, 1.0, 0.9, 0.5)],
         tufts=[(-6.0, 5.5, 6, 1.4), (5.0, -7.5, 5, 1.2), (-2.0, -9.0, 5, 1.1)], grass="#7a7a44")
    f = Figure(sc, SKIN, build="heavy", lean=0.14, twist=-0.42, drop=1.6, head_turn=0.5, head_tilt=-0.06,
               nose=1.2, lips=LIPS, eye=EYE)
    # braced lunge: left foot forward, right leg driving from behind
    f.leg(L, (2.5, -3.3, 9.5), (2.8, -3.8, 4.1), foot=(0.3, -1, 0))
    f.leg(R, (-2.7, 1.5, 8.9), (-3.2, 4.2, 4.2), foot=(-0.5, -1, 0))
    f.trousers(HIDE_DK, thick=0.24)
    for s in (R, L):  # hide foot wraps bound up the shin with thongs
        kn, an = f.J["knee" + s], f.J["ankle" + s]
        f.foot(s, HIDE_DK, 1.22)
        sc.capsule(an - (0, 0, 0.15), an + (kn - an) * 0.3, 0.78, 0.86, HIDE, k=0.2, sharp=0.9)
        for t in (0.1, 0.22, 0.34, 0.5, 0.66):
            sc.torus(an + (kn - an) * t, kn - an, 0.93 - 0.05 * t, 0.085, colour=SINEW, k=0.04)
    f.torso()
    sc.ellipsoid(f.t(0, 0.3, 21.3), (2.85, 1.72, 2.35), SKIN, sharp=0.8, k=0.8)  # barrel ribcage
    # hide kilt with a sewn side seam, a rawhide belt
    skirt(sc, f, 17.6, 13.0, 2.45, 3.35, HIDE, folds=5, famp=0.22, shell=0.22, k=0.35, noise=(0.03, 6, 0))
    c = f.belt(17.5, HIDE_DK, None, thick=0.36, rw=2.75, ry=1.95)
    seam = [sc.surface(f.t(-3.6, -0.3, z), unit(f.t(0, -0.3, z) - f.t(-3.6, -0.3, z))) for z in (16.9, 15.4, 13.9)]
    seam = [p for p in seam if p is not None]
    if len(seam) > 1:
        stitches(sc, seam, unit(f.t(-1, 0, 15) - f.t(0, 0, 15)), SINEW)
    # fur cape on the shoulders, a toggle of bone at the throat
    sc.texture((0.04, 9.0, 1), FUR)  # fur: fine lengthwise grain
    cape(sc, f, FUR, z0=12.4, r0=4.5, collar=True)
    mantle(sc, f, FUR, thick=0.42)  # thick enough over the shoulders that the deltoids stay under it
    # bear-tooth necklace across the chest
    fwd_in = unit(f.t(0, 0, 21) - f.t(0, -1, 21))
    with sc.detail(0.08):
        cord = []
        for i, x in enumerate((-1.25, -0.65, 0.0, 0.65, 1.25)):
            q = sc.surface(f.t(x, -6, 23.25 - 0.45 * (1 - (x / 1.25) ** 2)), fwd_in, reach=9.0)
            if q is None:
                continue
            cord.append(q - fwd_in * 0.06)
            tip = q - fwd_in * 0.3 + np.array([0, 0, -0.6 if i != 2 else -0.8])
            mid = (q + tip) / 2 - fwd_in * 0.1
            sc.chain([q - fwd_in * 0.08, mid, tip], [0.2, 0.16, 0.06], TOOTH, k=0.05, sharp=1.0)  # curved canine
        if len(cord) > 1:
            ends = [sc.surface(f.t(sx * 1.6, -6, 23.9), fwd_in, reach=9.0) for sx in (-1, 1)]
            path = ([ends[0] - fwd_in * 0.05] if ends[0] is not None else []) + cord + \
                   ([ends[1] - fwd_in * 0.05] if ends[1] is not None else [])
            sc.chain(path, [0.09] * len(path), SINEW, k=0.04, sharp=1.0)
    # pouch on the left hip, fire horn on the right, hanging from the belt
    pq = sc.surface(f.t(2.9, -1.0, 16.4), unit(f.t(0, 0, 16.4) - f.t(2.9, -1.0, 16.4)))
    if pq is not None:
        pouch(sc, pq + unit(f.t(1, -0.5, 16) - f.t(0, 0, 16)) * 0.45, f.t(1, -0.5, 16) - f.t(0, 0, 16), HIDE_DK,
              SINEW)
    hq = sc.surface(f.t(-2.6, 1.3, 16.8), unit(f.t(0, 0, 16.8) - f.t(-2.6, 1.3, 16.8)))
    if hq is not None:
        out = unit(f.t(-1, 0.5, 16.8) - f.t(0, 0, 16.8))
        sc.capsule(hq - out * 0.1, hq + out * 0.45 - np.array([0, 0, 0.6]), 0.1, None, SINEW, k=0.05)
        fire_horn(sc, hq + out * 0.55 - np.array([0, 0, 0.9]), (0.15, 0.6, -1.0), HORN, CAP, SINEW)
    # the thrusting spear: rear hand on the right hip, lead hand forward, the flint point up and out
    d = unit((0.26, -0.84, 0.44))
    gR = np.array([-4.0, 0.6, 15.6])
    gL = gR + d * 5.4
    grip_shaft(f, R, gR, d, pole=(-0.8, 1.0, -0.2), thumb=1.0)
    grip_shaft(f, L, gL, d, pole=(0.5, 0.2, -1.0), thumb=1.0)
    butt, end = gR - d * 4.4, gR + d * 16.5
    sc.capsule(butt, end, 0.3, 0.27, WOOD, k=0.05, noise=(0.025, 7, 1))
    flint_point(sc, end, d, FLINT, SINEW, length=3.6, width=1.15)
    sc.capsule(gR - d * 0.7, gR + d * 0.9, 0.36, None, HIDE_DK, k=0.05, noise=(0.03, 9, 2))  # grip binding
    for s in (R, L):
        f.wraps(s, HIDE, upto=0.35)
    # head: long, low, heavy-browed; shaggy hair to the shoulders and a short beard that keeps the chin's slope
    ey = neander_head(f, lips=LIPS)
    ridge_brows(f, HAIR, ey)
    scalp(f, HAIR)
    hp = f.hp
    with sc.detail(0.15):
        strands = (0.05, 9.0, 1)
        sc.chain([hp(0, 1.7, -0.2), hp(0, 2.15, -1.4), hp(0, 2.2, -2.6)], [1.25, 1.1, 0.75], HAIR, k=0.35,
                 noise=strands, sharp=0.97)
        for s in (-1, 1):
            sc.chain([hp(s * 1.25, 0.8, 0.0), hp(s * 1.5, 1.05, -1.4), hp(s * 1.55, 1.25, -2.45)], [0.6, 0.55, 0.3],
                     HAIR, k=0.3, noise=strands, sharp=0.97)
        with sc.dense(1.4):
            for s in (-1, 1):  # beard along the jaw, chin kept set back
                sc.capsule(hp(s * 1.3, 0.05, -0.8), hp(s * 0.7, -1.05, -1.55), 0.34, 0.4, HAIR, k=0.3,
                           noise=strands, sharp=0.97)
            sc.ellipsoid(hp(0, -1.0, -1.75), (0.78, 0.55, 0.58), HAIR, k=0.3, noise=strands, sharp=0.97)
            q = sc.surface(hp(0, -4.0, -0.82), ey)
            y0 = np.dot(q - f.J["head"], ey) if q is not None else -1.95
            for s in (-1, 1):  # moustache
                sc.capsule(hp(0, y0 + 0.06, -0.8), hp(s * 0.5, y0 + 0.28, -1.05), 0.12, 0.09, HAIR, k=0.12,
                           sharp=0.975)
    # ochre: three finger-drawn stripes down the left breast, two bars on each cheek, rings round the arms
    with sc.tag("bodypaint"):
        for i, x in enumerate((-0.7, -1.8)):
            sc.daub([f.t(x - 0.1, -6, 21.9 - 0.1 * i), f.t(x + 0.15, -6, 19.4 - 0.2 * i)], fwd_in, OCHRE, width=0.28)
        for s in (-1, 1):
            sc.daub([f.hp(s * 0.6, -4, -0.42), f.hp(s * 1.05, -4, -0.52)], ey, OCHRE, width=0.16)
        for s in (R,):  # a ring round the spear arm (the lead arm crosses the chest)
            sh, el = f.J["shoulder" + s], f.J["elbow" + s]
            p = sh + (el - sh) * 0.62
            a = unit(el - sh)
            u = unit(np.cross(a, (0, 0, 1)))
            v = np.cross(a, u)
            ring = [p + (u * np.cos(t) + v * np.sin(t)) * 3.0 for t in np.linspace(0, 2 * np.pi, 13)]
            for q0 in ring:
                if np.dot(q0 - p, (sgn(s), 0, 0)) < -0.5:
                    continue  # the outer side only
                sc.daub([q0, q0 + a * 0.3], p - q0, OCHRE, width=0.3, reach=4.0)
    return f


# ---------------------------------------------------------------- the tracker
def neanderthal_f(sc):
    SKIN, HAIR, LIPS, EYE = "#c4906a", "#2e1e14", "#ad7860", "#4a3a26"
    HIDE, HIDE_DK, FUR, SINEW = "#9c7650", "#5e442c", "#8a7458", "#d4c49c"
    FLINT, CORTEX, WOOD, CHAR = "#55504a", "#d0c3a2", "#7a5a36", "#2a2018"
    SHELL, OCHRE, HORN, CAP = "#ece0c6", "#b04a2e", "#c8b088", "#6a4c30"
    MUD = "#2e271c"
    sc.material("leather", HIDE, HIDE_DK, CAP); sc.material("satin", WOOD, HORN, SHELL)
    sc.material("gloss", FLINT); sc.material("matte", OCHRE, FUR, CHAR)
    base(sc, ground="#6e6450", rocks=[(8.0, 4.5, 1.8, 1.5, 0.9), (-8.0, 4.0, 1.4, 1.2, 0.7)],
         tufts=[(-7.5, -2.5, 6, 1.3), (6.5, 7.2, 5, 1.2), (0.5, 9.0, 5, 1.1)], grass="#7a7a44")
    prints(sc, [(-2.2, -7.4, 0.15), (-0.4, -7.0, 0.1), (1.4, -7.2, -0.05), (3.1, -6.6, 0.05)], MUD)
    f = Figure(sc, SKIN, build="muscular", female=True, lean=0.4, twist=0.25, drop=6.8, head_turn=-0.6,
               head_tilt=-0.12, nose=1.1, lips=LIPS, eye=EYE)
    # down on the left knee, right knee up
    f.leg(R, (-2.2, -5.2, 9.5), (-2.3, -4.8, 4.1), foot=(-0.15, -1, 0))
    f.leg(L, (2.0, -1.3, 3.95), (2.3, 4.0, 3.95), foot=(0.05, 1, 0))
    f.trousers(HIDE_DK, thick=0.22)
    for s in (R, L):
        kn, an = f.J["knee" + s], f.J["ankle" + s]
        f.foot(s, HIDE_DK, 1.2)
        for t in (0.12, 0.26, 0.4):
            sc.torus(an + (kn - an) * t, kn - an, 0.88, 0.08, colour=SINEW, k=0.04)
    f.torso(colour=HIDE, chest=False)
    sc.ellipsoid(f.t(0, -0.5, 21.75), (1.7 * f.w, 1.2, 0.95), HIDE, sharp=0.8, k=0.9)  # modest, under the tunic
    sc.ellipsoid(f.t(0, 0.3, 21.3), (2.55, 1.6, 2.25), HIDE, sharp=0.8, k=0.8)  # deep ribcage
    f.shirt(HIDE, thick=0.22, noise=(0.03, 5, 0))
    skirt(sc, f, 17.6, 13.2, 2.25, 3.1, HIDE, folds=6, famp=0.22, shell=0.2, k=0.35, noise=(0.03, 6, 0))
    nm = 0.72 * 1.25 * 0.9
    sc.capsule(f.t(0, 0.3, 24.6), f.hp(0, 0.25, -1.35), nm * 1.03, nm * 0.95, SKIN, sharp=0.8, k=0.3)  # bare neck
    hood_down(sc, f, FUR)
    c = f.belt(17.5, HIDE_DK, None, thick=0.34, rw=2.55, ry=1.85)
    # sewn seams: down the front of the tunic and along the skirt's side
    fwd_in = unit(f.t(0, 0, 20) - f.t(0, -1, 20))
    seam = [sc.surface(f.t(0.75, -6, z), fwd_in, reach=9.0) for z in (23.0, 21.8, 20.6, 19.4, 18.2)]
    seam = [p for p in seam if p is not None]
    if len(seam) > 1:
        stitches(sc, seam, -fwd_in, SINEW)
    # shell necklace
    with sc.detail(0.08):
        for x in (-1.2, -0.6, 0.0, 0.6, 1.2):
            q = sc.surface(f.t(x, -6, 23.3 - 0.4 * (1 - (x / 1.2) ** 2)), fwd_in, reach=9.0)
            if q is None:
                continue
            u = unit(np.cross(fwd_in, (0, 0, 1)))
            sc.ellipsoid(q - fwd_in * 0.08, (0.32, 0.38, 0.14), SHELL, axes=(u, (0, 0, 1)), k=0.05, sharp=1.0)
            for o in (-0.12, 0.12):
                sc.capsule(q - fwd_in * 0.2 + u * o + (0, 0, 0.25), q - fwd_in * 0.2 + u * o * 1.6 - (0, 0, 0.25),
                           0.04, None, shade(SHELL, 0.7), k=0.02, sharp=1.0)
    # pouch at the front left; fire horn on a cord over the right shoulder, at the left hip behind
    pq = sc.surface(f.t(1.9, -4.0, 16.6), fwd_in, reach=6.0)
    if pq is not None:
        pouch(sc, pq - fwd_in * 0.45 + (0, 0, -0.6), -fwd_in, HIDE_DK, SINEW)
    sc.torus(f.t(0, 0.2, 20.4), unit(f.t(0.55, 0.05, 21.24) - f.t(0, 0, 20.4)), 2.75, 0.15, Rv=1.95,
             colour=HIDE_DK, k=0.1)
    hq = sc.surface(f.t(2.6, 1.6, 17.2), unit(f.t(0, 0, 17.2) - f.t(2.6, 1.6, 17.2)))
    if hq is not None:
        fire_horn(sc, hq + unit(f.t(1, 0.6, 17) - f.t(0, 0, 17)) * 0.55, (0.2, 0.35, -1.0), HORN, CAP, SINEW)
    # right fist over the raised knee, a flint hand-axe point forward and down
    wr = np.array([-2.6, -6.0, 11.6])
    fw = unit((0.08, -0.85, -0.5))
    palm = unit((1.0, 0.0, 0.05))
    fist_at(f, R, wr, fw, palm, pole=(-1.0, 0.6, -0.2))
    g, s_ = f.J["gripR"], f.J["gripaxisR"]
    axd = s_ if np.dot(s_, (0, -0.6, -0.8)) > 0 else -s_
    hand_axe(sc, g, unit(axd), fw, FLINT, CORTEX, length=5.4, width=2.8)
    # left hand high on a fire-hardened spear planted beside her
    B = np.array([4.7, -3.9, 3.1])
    top = np.array([4.25, -4.9, 31.0])
    d = unit(top - B)
    G = B + d * ((20.2 - B[2]) / d[2])
    grip_shaft(f, L, G, d, pole=(1.0, 0.6, -0.6), thumb=1.0)
    sc.capsule(B, top, 0.28, 0.24, WOOD, k=0.05, noise=(0.025, 7, 1))
    sc.capsule(top - d * 0.2, top + d * 2.4, 0.26, 0.05, CHAR, k=0.08, sharp=0.9)   # charred, sharpened tip
    sc.capsule(G - d * 0.8, G + d * 0.8, 0.33, None, HIDE_DK, k=0.05, noise=(0.03, 9, 2))
    for s in (R, L):
        f.sleeve(s, HIDE, thick=0.28, to=0.45)
        f.wraps(s, HIDE_DK, upto=0.3)
    # head: hair gathered back into a thick bound tail laid down her hunched back
    ey = neander_head(f, female=True, lips=LIPS)
    ridge_brows(f, HAIR, ey)
    scalp(f, HAIR)
    hp = f.hp
    with sc.detail(0.15):
        strands = (0.05, 9.0, 1)
        back = hang_on_back(sc, 0.0, (19.6, 18.2, 16.8, 15.6), out=0.5)
        tail = [hp(0, 1.9, -0.4), hp(0, 2.3, -1.3)] + back
        sc.chain(tail, [0.85, 0.8] + list(np.linspace(0.72, 0.38, len(back))), HAIR, k=0.3, noise=strands,
                 sharp=0.97)
        for t in (0.25, 0.55):
            i = int(t * (len(tail) - 1))
            p = tail[i] + (tail[i + 1] - tail[i]) * 0.5
            sc.torus(p, tail[i + 1] - tail[i], 0.72 - 0.15 * t, 0.12, colour=HIDE_DK, k=0.05)
        for s in (-1, 1):  # loose locks before the ears
            sc.chain([hp(s * 1.3, -0.1, 0.4), hp(s * 1.6, 0.05, -0.9), hp(s * 1.6, 0.4, -2.3)], [0.45, 0.42, 0.22],
                     HAIR, k=0.25, noise=strands, sharp=0.97)
    # ochre dots under each eye and a stroke down the chin
    with sc.tag("bodypaint"):
        for s in (-1, 1):
            for i, x in enumerate((0.35, 0.62, 0.9)):
                p = sc.surface(hp(s * x, -4.0, -0.38 - 0.06 * i), ey)
                if p is not None:
                    for o in ((0, 0), (0.05, 0), (-0.05, 0), (0, 0.05), (0, -0.05)):
                        q = sc.surface(hp(s * x + o[0], -4.0, -0.38 - 0.06 * i + o[1]), ey)
                        if q is not None:
                            sc.point(q, OCHRE, 1.0)
    return f


NEANDERTHALS = {"neanderthal_m": neanderthal_m, "neanderthal_f": neanderthal_f}
