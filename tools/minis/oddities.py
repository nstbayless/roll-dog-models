"""Oddities and aberrations: mimic, walking hand, flapping book, centipede, floating sword, eyestalk tentacle,
the skyward leg, toothed pit, will-o'-wisp, winged eyeball, cube slime. See GUIDE.md.

Floating things stand on something that is part of themselves (a trail of light, a nerve, a swirl of magic)
rather than a plain rod, so the piece stays one solid print.
"""
import numpy as np

from body import base, flight_stand
from monsters import Frame, wing
from scene import unit, shade, perp_frame
from characters2 import std_material, sword, socket_eye, _beast_fig, BONE, GOLD, IRON
from beasts import hit, bez, limb, claw, tentacle, TEETH, MOUTH

BLOOD, BLOOD_DK, DROOL = "#8e0f14", "#5a0a0e", "#d4ebe4"


# ---------------------------------------------------------------- helpers
def catmull(P, n):
    """n points along a Catmull-Rom spline through every control point (unlike bez, it passes through them)."""
    P = np.asarray(P, float)
    P = np.vstack([P[0] * 2 - P[1], P, P[-1] * 2 - P[-2]])
    out = []
    for u in np.linspace(0, len(P) - 3, n):
        i = min(int(u), len(P) - 4)
        t = u - i
        p0, p1, p2, p3 = P[i:i + 4]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return np.array(out)


def splat(sc, c, d, r, colour, seed=0, density=0.12, mat="gloss"):
    """Paint an irregular stain of radius r on whatever surface lies along -d from around c (blood, slime)."""
    c, d = np.asarray(c, float), unit(d)
    u, v = perp_frame(d)
    rng = np.random.default_rng(seed)
    lobes = rng.uniform(0.55, 1.0, 7)
    with sc.detail(density):
        for x in np.arange(-r, r + 1e-6, density):
            for y in np.arange(-r, r + 1e-6, density):
                a = np.arctan2(y, x) % (2 * np.pi)
                if np.hypot(x, y) > r * lobes[int(a / (2 * np.pi) * 7) % 7]:
                    continue
                q = sc.surface(c + u * x + v * y + d * 2.0, -d, reach=5.0)
                if q is not None:
                    sc.point(q, colour, 1.0, mat=mat)


def tooth(sc, b, d, length, r, colour=TEETH):
    b, d = np.asarray(b, float), unit(d)
    sc.capsule(b, b + d * length, r, max(0.06, r * 0.22), colour, k=0.03, sharp=1.0, mat="gloss")


def eyeball(sc, c, r, look, iris, pupil="#0c0a0a", white="#efe8dc", veins="#b83a3a", glow=False, slit=False):
    """Protruding eyeball: white sphere, iris and pupil discs facing `look`, a few painted veins."""
    c, look = np.asarray(c, float), unit(look)
    sc.sphere(c, r, white, k=0.1, sharp=0.9, mat="gloss")
    u, v = perp_frame(look)
    sc.ellipsoid(c + look * r * 0.9, (r * 0.55, r * 0.55, r * 0.16), iris, axes=(u, v), k=0.05, sharp=1.0,
                 mat="glow" if glow else "gloss")
    pr = (r * 0.12, r * 0.42) if slit else (r * 0.26, r * 0.26)
    sc.ellipsoid(c + look * r * 1.02, (pr[0], pr[1], r * 0.1), pupil, axes=(u, v), k=0.03, sharp=1.0, mat="gloss")
    rng = np.random.default_rng(int(abs(c[0] * 31 + c[2] * 7)))
    with sc.detail(r * 0.05):
        for _ in range(7):  # veins creeping towards the iris
            a = rng.uniform(0, 2 * np.pi)
            for t in np.linspace(0, 1, 12):
                ang = 1.7 - 0.9 * t
                w = np.cos(a + 0.4 * t) * u + np.sin(a + 0.4 * t) * v
                q = c + r * 1.005 * (np.cos(ang) * look + np.sin(ang) * w)
                sc.point(q, veins, 0.6)
    return c + look * r


def glow_trail(sc, a, b, r0, r1, colour, turns=1.5, radius=1.2, n=16, seed=0):
    """Wavering ribbon of light from a down to b: the 'stand' of floating magic things."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = unit(b - a)
    u, v = perp_frame(ax)
    pts = []
    for t in np.linspace(0, 1, n):
        rr = radius * np.sin(np.pi * t) ** 0.8
        ang = 2 * np.pi * turns * t + seed
        pts.append(a + (b - a) * t + rr * (np.cos(ang) * u + np.sin(ang) * v))
    sc.chain(pts, np.linspace(r0, r1, n), colour, k=0.2, mat="glow", sharp=0.4)
    return pts


# ---------------------------------------------------------------- mimic
def mimic(sc):
    """A treasure chest up on four jointed legs, tipped to one side, lid ajar on teeth, tongue and drool."""
    WOOD_, WOOD_LT, IRON_, LEG, LEG_DK, GUM, TONGUE, CLAW = ("#6e4626", "#8a5c34", "#4a4c50", "#6a4650", "#3e2830",
                                                            "#b0505a", "#c25a6a", "#1e1414")
    std_material(sc); sc.material("satin", WOOD_, WOOD_LT, LEG); sc.material("metal", IRON_, GOLD)
    sc.material("gloss", GUM, TONGUE, MOUTH, DROOL, BLOOD)
    sc.texture((0.05, 5.0, 1), WOOD_)
    base(sc, ground="#5a5048", rock="#6a645c", rocks=[(7, 5, 1.4, 1.1, 0.6)], tufts=[(-7, 5, 4, 1.0)])
    for (x, y) in ((-5.5, 5.5), (5.8, 3.0)):  # a few spilled coins
        sc.cylinder((x, y, 3.15), (0.2, 0, 1), 0.65, 0.12, 0.08, GOLD, k=0.05)
    hx, hy, hz = 3.7, 2.6, 2.2
    C = np.array([0.0, 0.2, 9.6])
    F = Frame(C, (0.28, -1, 0), (0.24, 0, 1))  # tipped onto its left legs, turned a little to the viewer's right
    ax = (F.r, F.f)
    sc.box(F(0, 0, 0), (hx, hy, hz), 0.35, WOOD_, axes=ax, k=0.1)
    for z in (-0.75, 0.75):  # plank seams
        for (cy, half) in ((hy, (hx + 0.2, 0.07, 0.06)), (-hy, (hx + 0.2, 0.07, 0.06))):
            sc.box(F(0, cy, z), half, 0.03, None, axes=ax, op="s", k=0.03)
        for cx in (hx, -hx):
            sc.box(F(cx, 0, z), (0.07, hy + 0.2, 0.06), 0.03, None, axes=ax, op="s", k=0.03)
    sc.box(F(0, 0, 0.65), (hx - 0.45, hy - 0.45, hz), 0.25, None, axes=ax, op="s", k=0.1)  # the hollow
    sc.ellipsoid(F(0, 0, -0.6), (hx - 0.4, hy - 0.4, 1.2), MOUTH, axes=ax, k=0.4)  # gullet
    for x in (-(hx - 0.9), hx - 0.9):  # iron bands, front and back
        for y in (hy + 0.04, -hy - 0.04):
            sc.box(F(x, y, 0), (0.32, 0.12, hz + 0.06), 0.06, IRON_, axes=ax, k=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            sc.box(F(sx * (hx - 0.1), sy * (hy - 0.1), -hz + 0.25), (0.5, 0.5, 0.5), 0.1, IRON_, axes=ax, k=0.05)
    gum_f = (F(-hx + 0.55, hy - 0.5, hz - 0.15), F(hx - 0.55, hy - 0.5, hz - 0.15))
    sc.capsule(*gum_f, 0.42, None, GUM, k=0.15)
    for sx in (-1, 1):
        sc.capsule(F(sx * (hx - 0.5), hy - 0.55, hz - 0.15), F(sx * (hx - 0.5), -hy + 0.6, hz - 0.15), 0.38, None,
                   GUM, k=0.15)
    lower = []
    for i, x in enumerate(np.linspace(-hx + 0.8, hx - 0.8, 9)):
        b = F(x, hy - 0.45, hz + 0.1)
        L = 1.05 + 0.35 * np.cos(i * 1.7)
        tooth(sc, b, F.d(0, -0.18, 1), L, 0.24)
        lower.append(b + F.d(0, -0.18, 1) * L)
    for sx in (-1, 1):
        for y in np.linspace(hy - 1.3, -hy + 1.1, 4):
            tooth(sc, F(sx * (hx - 0.5), y, hz + 0.05), F.d(-sx * 0.25, 0, 1), 0.8, 0.2)
    # lid: hinged at the back edge, thrown open about 40 degrees
    a = 0.72
    H = F(0, -hy, hz)
    lf = F.f * np.cos(a) + F.u * np.sin(a)
    lu = -F.f * np.sin(a) + F.u * np.cos(a)
    lc = H + lf * hy
    sc.box(lc + lu * 0.4, (hx, hy, 0.4), 0.3, WOOD_, axes=(F.r, lf), k=0.1)
    sc.ellipsoid(lc + lu * 0.6, (hx, hy, 1.15), WOOD_LT, axes=(F.r, lf), k=0.2, clip=(-lu, lc + lu * 0.6))
    for x in (-(hx - 0.9), hx - 0.9):
        sc.torus(lc + lu * 0.6 + F.r * x, F.r, hy + 0.08, 0.16, Rv=1.2, u=lf, colour=IRON_, k=0.05,
                 clip=(-lu, lc + lu * 0.55))
    sc.box(H + lf * 2 * hy + lu * 0.2, (0.45, 0.25, 0.55), 0.1, GOLD, axes=(F.r, lf), k=0.05)  # hasp
    sc.ellipsoid(lc - lu * 0.05, (hx - 0.35, hy - 0.35, 0.3), MOUTH, axes=(F.r, lf), k=0.15)  # flesh under the lid
    E = H + lf * (2 * hy - 0.5) - lu * 0.1
    sc.capsule(E - F.r * (hx - 0.6), E + F.r * (hx - 0.6), 0.38, None, GUM, k=0.15)
    upper = []
    for i, x in enumerate(np.linspace(-hx + 0.9, hx - 0.9, 8)):
        b = E + F.r * x - lu * 0.25
        L = 1.2 + 0.4 * np.sin(i * 2.3)
        tooth(sc, b, -lu + lf * 0.15, L, 0.25)
        upper.append(b + unit(-lu + lf * 0.15) * L)
    # tongue lolling out over the front rim and down the side
    T = [F(-0.3, -0.5, 0.0), F(-0.2, hy - 0.6, hz + 0.8), F(0.3, hy + 0.7, hz + 0.3), F(0.8, hy + 1.3, -0.6),
         F(0.9, hy + 1.2, -hz + 0.2)]
    sc.chain(T, [0.95, 0.85, 0.75, 0.6, 0.45], TONGUE, k=0.3)
    sc.capsule(F(-0.2, hy - 0.4, hz + 1.25), F(0.75, hy + 1.6, -0.5), 0.1, None, None, op="s", k=0.05)  # groove
    # drool: strings from the upper teeth to the lower ones, and a drip off the tongue
    for (i, j) in ((1, 2), (5, 6)):
        p, q = upper[i], lower[j]
        sc.chain([p, (p + q) / 2 + F.d(0, 0.35, -0.2) * 0.5, q], [0.14, 0.17, 0.14], DROOL, k=0.08, mat="gloss")
    tip = T[-1]
    sc.chain([tip, tip + (0, 0, -0.9), tip + (0, 0.05, -1.5)], [0.3, 0.17, 0.25], DROOL, k=0.15, mat="gloss")
    # legs: jointed, pale-clawed, splayed out from under the corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            hip = F(sx * (hx - 0.9), sy * (hy - 0.9), -hz + 0.1)
            o = unit(np.array([*(hip - C)[:2], 0]))
            foot = hip * 0 + np.array([*(hip[:2] + o[:2] * 3.6), 3.35])
            knee = hip + o * 2.6 + np.array([0, 0, 1.4])
            limb(sc, [hip, knee, (knee + foot) / 2 + o * 0.25, foot], [0.85, 0.65, 0.5, 0.38], LEG, k=0.3,
                 noise=(0.04, 4, 1))
            sc.sphere(knee, 0.75, LEG_DK, k=0.3)
            for da in (-0.5, 0.0, 0.5):
                d = unit(o * np.cos(da) + np.cross((0, 0, 1), o) * np.sin(da))
                claw(sc, foot + d * 0.25, d, 1.1, 0.22, CLAW, curl=0.5)
    splat(sc, F(-1.2, hy + 2, -0.7), F.f, 0.9, BLOOD, seed=1)  # stains down the front
    splat(sc, F(1.6, hy + 2, 0.9), F.f, 0.5, BLOOD_DK, seed=2)
    for p in lower[3:6] + upper[2:4]:
        sc.sphere(p, 0.12, BLOOD, k=0.05)
    splat(sc, np.array([1.5, -5.5, 3.5]), (0, 0, 1), 1.3, BLOOD_DK, seed=3)
    return _beast_fig({"head": C})


# ---------------------------------------------------------------- severed hand
def severed_hand(sc):
    """A giant severed hand creeping along on its fingertips, the wrist stump raw and raised behind it, still
    bleeding. Rolled a little onto its pinky side; the middle finger hooks over the base's edge and the ring finger
    reaches out past it; the short thick thumb is opposed, set low by the wrist and splayed out at 45 degrees."""
    SKIN, SKIN_DK, NAIL, FLESH, VEIN = "#c9a690", "#9e7c6a", "#d8c0b0", "#8a1e24", "#a8939c"
    BRUISE, BRUISE_DK = "#a8868c", "#83646f"
    std_material(sc); sc.material("gloss", FLESH, NAIL, BLOOD, BLOOD_DK); sc.material("metal", GOLD)
    sc.texture((0.03, 6.0, 0), SKIN)
    base(sc, ground="#4e463e", rock="#625a52", rocks=[(-7.5, -3, 1.5, 1.2, 0.6)], tufts=[(7, 5, 4, 1.0)])
    P = np.array([0.2, -4.4, 7.6])  # centre of the back of the hand
    pa = (unit((1, 0, 0.12)), unit((0, 1, 0.35)))  # rolled towards the pinky (-x), rising towards the wrist
    sc.ellipsoid(P, (3.7, 3.4, 1.25), SKIN, axes=pa, k=0.6)  # broad back of the hand / palm
    W = P + np.array([0.0, 5.0, 3.0])
    sc.capsule(P + (0, 2.4, 0.8), W, 2.3, 2.0, SKIN, k=0.8)
    wd = unit(W - P)
    u, v = perp_frame(wd)
    if v[2] > 0:
        v = -v
    sc.ellipsoid(W, (2.1, 1.85, 0.35), FLESH, axes=(u, v), k=0.2, noise=(0.1, 2.5, 0))  # the raw end
    for o in (-0.75, 0.75):
        b = W + u * o - v * 0.2
        sc.capsule(b - wd * 0.3, b + wd * 1.0, 0.42, 0.38, BONE, k=0.1)
        sc.sphere(b + wd * 1.05, 0.48, BONE, k=0.1, noise=(0.06, 5, 0))
    rng = np.random.default_rng(5)
    for a in np.linspace(0, 2 * np.pi, 9, endpoint=False):  # ragged skin around the cut
        q = W + (np.cos(a) * u * 2.05 + np.sin(a) * v * 1.8) - wd * 0.1
        sc.ellipsoid(q + wd * rng.uniform(0.1, 0.4), (0.55, 0.2, 0.45), SKIN_DK,
                     axes=(unit(np.cos(a) * u + np.sin(a) * v), wd), k=0.2)
    # blood: the cut face slick with it, runs down the wrist, one thick strand dripping to a pool on the ground
    splat(sc, W + v * 1.3 + wd * 2.5, wd, 0.9, BLOOD, seed=3, density=0.1)  # welling at the low edge of the cut
    for a in np.linspace(0.35 * np.pi, 0.65 * np.pi, 3).tolist() + [0.15 * np.pi, 0.85 * np.pi]:
        r0 = W + (np.cos(a) * u * 2.0 + np.sin(a) * v * 1.8) - wd * 0.2
        pts = [r0]
        for k_ in range(1, 7):
            pk = r0 + np.array([0, 0, -0.42 * k_]) - wd * 0.22 * k_
            ax = W - wd * (0.22 * k_ + 0.2)
            out = unit((pk - ax) * (1, 1, 0.4))
            q = sc.surface(pk + out * 3, -out, reach=5)
            if q is None or q[2] < 4:
                break
            pts.append(q + out * 0.05)
        if len(pts) > 2:
            n_ = len(pts)
            sc.chain(pts, np.linspace(0.26, 0.17, n_), BLOOD, k=0.1, sharp=0.95, mat="gloss")
            sc.sphere(pts[-1] + (0, 0, -0.1), 0.3, BLOOD, k=0.1, sharp=0.95, mat="gloss")  # a bead at the end
    lo = W + v * 1.85 - wd * 0.1  # the lowest point of the cut
    strand = catmull([lo, lo + (0.15, 0.2, -1.2), lo + (-0.05, 0.35, -2.8), lo + (0.2, 0.45, -4.6),
                      np.array([lo[0] + 0.3, lo[1] + 0.55, 3.2])], 12)
    sc.chain(strand, [0.34, 0.24, 0.17, 0.2, 0.15, 0.13, 0.17, 0.14, 0.13, 0.16, 0.22, 0.42], BLOOD, k=0.12,
             sharp=0.95, mat="gloss")  # a thin, beaded string of blood
    sc.sphere(lo + (0.1, 0.1, -0.5), 0.36, BLOOD, k=0.12, sharp=0.95, mat="gloss")
    sc.ellipsoid((lo[0] + 0.4, lo[1] + 0.7, 3.05), (2.0, 1.6, 0.18), BLOOD, k=0.3, sharp=0.95, mat="gloss",
                 noise=(0.05, 2.0, 0))  # the pool it's feeding
    # fingers, pinky (-x) to index (+x, beside the thumb): clearly different lengths, middle longest
    def bend(A, T, b, c, pole):
        """Middle joint of a two-segment finger from A to T (T pulled in if out of reach)."""
        d = np.linalg.norm(T - A)
        if d > b + c - 0.02:
            T = A + unit(T - A) * (b + c - 0.02); d = b + c - 0.02
        a_ = (b * b - c * c + d * d) / (2 * d)
        dr = unit(T - A)
        pp = unit(np.asarray(pole, float) - dr * np.dot(pole, dr))
        return A + dr * a_ + pp * np.sqrt(max(b * b - a_ * a_, 0.0)), T
    fingers = (("pinky", -2.45, 3.9, 0.72), ("ring", -0.82, 5.1, 0.86), ("middle", 0.82, 5.8, 0.92),
               ("index", 2.4, 5.2, 0.88))
    Ks = []
    for name, x, Lf, r in fingers:
        K = np.array([x, -7.2 - 0.33 * (Lf - 3.9), 3.5 + 0.62 * Lf])  # knuckle row arcs forward at the middle
        Ks.append(K)
        a, b, c = 0.45 * Lf, 0.3 * Lf, 0.25 * Lf
        if name == "ring":  # lifted, reaching out into the air past the edge of the base
            J1 = K + unit((0, -1, 0.15)) * a
            J2 = J1 + unit((-0.05, -1, -0.25)) * b
            T = J2 + unit((-0.05, -1, -0.6)) * c
        elif name == "middle":  # hooked over the lip of the base
            J1 = K + unit((0, -0.94, -0.34)) * a
            J2, T = bend(J1, np.array([1.0, -10.95, 2.7]), b, c, (0, -1, 0.3))
        else:  # planted on the fingertip
            J1 = K + unit((x * 0.03, -0.98, -0.17)) * a
            J2, T = bend(J1, np.array([x * 1.15, J1[1] - 0.6, 3.0 + r * 0.66]), b, c, (0, -0.4, 1))
        limb(sc, [K, J1, J2, T], [r, r * 0.9, r * 0.8, r * 0.66], SKIN, k=0.3)
        sc.sphere(K + (0, 0.2, 0.45), r * 0.85, SKIN, k=0.3)  # big knuckle on the back of the hand
        for J, rr in ((J1, r * 0.82), (J2, r * 0.72)):
            sc.sphere(J, rr * 1.05, SKIN, k=0.25)  # finger joints
            out = unit(J - (K if J is J1 else J1) + unit(T - J))
            nz = unit(np.cross(np.cross(out, (0, 0, 1)), out)) if abs(out[2]) < 0.95 else np.array([0, -1.0, 0])
            if nz[2] < 0:
                nz = -nz
            for dz in (-0.12, 0.12):  # wrinkles over the joint
                sc.torus(J + nz * (rr * 0.55) + out * dz, out, rr * 0.6, 0.05, colour=SKIN_DK, k=0.1)
        ld = unit(T - J2)
        side = unit(np.cross(ld, (0, 0, 1))) if abs(ld[2]) < 0.95 else np.array([1.0, 0, 0])
        nu = unit(np.cross(side, ld))  # the back of the finger
        if name == "middle":  # hooked down: the back of the fingertip faces out, away from the base
            nu = unit(np.array([0, -1.0, 0.2]) - ld * np.dot((0, -1.0, 0.2), ld))
        elif nu[2] < 0:
            nu = -nu
        sc.ellipsoid(T - ld * 0.3 + nu * r * 0.45, (r * 0.55, r * 0.7, 0.15), NAIL, axes=(side, ld), k=0.08,
                     mat="gloss")
        sc.capsule(P + (x * 0.45, 2.4, 1.1), K + (0, 0.5, 0.6), 0.2, 0.24, SKIN, k=0.4)  # tendon
        if name == "pinky":  # the pinky's knuckle sits low on the rolled edge: flesh it into the side of the hand
            sc.ellipsoid((P + (-2.9, -1.2, -0.2) + K) / 2, (1.15, 2.4, 1.0), SKIN, axes=(pa[0], unit(K - P)), k=0.7)
            sc.capsule(P + (-2.6, 0.5, 0.0), K + (0.1, 0.6, 0.1), 0.85, 0.8, SKIN, k=0.6)
        if name == "ring":  # a gold signet ring on the ring finger's first segment
            rc = K + (J1 - K) * 0.55
            sc.torus(rc, unit(J1 - K), r * 1.0, 0.26, colour=GOLD, k=0.04, sharp=0.95)
            sc.ellipsoid(rc + (0, 0, r + 0.2), (0.55, 0.48, 0.2), GOLD, k=0.06, sharp=0.95)  # its signet face
            sc.sphere(rc + (0, 0, r + 0.38), 0.26, "#8e0f14", k=0.03, sharp=1.0, mat="gloss")  # a red stone
    sc.chain(Ks, [0.75] * 4, SKIN, k=0.5)  # the knuckle ridge joining them to the hand
    # the thumb: short, thick and opposed, set low on the index side near the wrist, splayed 45 degrees out
    root = P + np.array([3.0, 2.0, -0.7])
    sc.ellipsoid(P + (2.5, 1.6, -0.4), (1.6, 2.3, 1.35), SKIN, axes=pa, k=0.7)  # the ball of the thumb
    tj = root + np.array([1.45, -1.45, -0.5])
    tt = np.array([tj[0] + 1.15, tj[1] - 1.15, 4.9])  # splayed and held clear of the ground
    limb(sc, [root, tj, tt], [1.3, 1.15, 0.92], SKIN, k=0.45)
    sc.sphere(tj, 1.2, SKIN, k=0.35)  # the thumb's knuckle
    td = unit(tt - tj)
    tside = unit(np.cross(td, (0, 0, 1)))
    if tside[0] < 0:
        tside = -tside
    for dz in (-0.13, 0.13):
        sc.torus(tj + tside * 0.4 + td * dz, td, 0.75, 0.05, colour=SKIN_DK, k=0.1)
    tn = unit(tside * 0.8 + np.array([0, 0, 0.6]))  # the nail faces out and up: the thumb is turned
    tn = unit(tn - td * np.dot(tn, td))
    sc.ellipsoid(tt - td * 0.35 + tn * 0.62, (0.68, 0.8, 0.17), NAIL, axes=(unit(np.cross(tn, td)), td), k=0.08,
                 mat="gloss")
    with sc.detail(0.06):  # veins over the back of the hand and wrist
        for x0, x1 in ((-1.6, -0.4), (0.4, 1.8), (1.2, 2.6)):
            for t in np.linspace(0, 1, 30):
                q = hit(sc, P + np.array([x0 + (x1 - x0) * t, 4.5 - 6.0 * t, 6.0]), (0, 0, -1))
                if q is not None:
                    sc.point(q, VEIN, 0.6)
    # dried blood smeared back over the top of the wrist from the cut
    for i, (x, y, r_) in enumerate(((-0.6, 1.6, 1.5), (0.8, 1.0, 1.1), (0.1, 3.0, 1.6), (-1.2, -0.4, 0.8),
                                    (1.4, 2.6, 0.9), (0.0, 2.2, 1.7), (-0.9, 3.2, 1.2), (0.9, 3.4, 1.2),
                                    (0.3, 0.2, 1.0))):  # heaviest over the top of the wrist
        q = hit(sc, W + (x, y - 3.0, 8.0), (0, 0, -1))
        if q is not None:
            splat(sc, q, unit(q - (W - wd * 3.0)), r_, BLOOD_DK if i % 2 else BLOOD, seed=30 + i, density=0.06)
    # faint bruising over the knuckles and the side of the hand
    for i, (pt, r_) in enumerate(((Ks[1] + (0.3, 1.2, 0), 1.0), (Ks[0] + (0.2, 1.6, 0), 0.8), (P + (1.6, 0.8, 0), 0.9))):
        q = hit(sc, pt + (0, 0, 8.0), (0, 0, -1))
        if q is not None:
            splat(sc, q, (0, 0, 1), r_, BRUISE, seed=40 + i, density=0.1, mat=None)
            splat(sc, q, (0, 0, 1), r_ * 0.5, BRUISE_DK, seed=50 + i, density=0.1, mat=None)
    splat(sc, np.array([0, 3.6, 3.5]), (0, 0, 1), 2.2, BLOOD_DK, seed=4)  # where it was cut off and started walking
    splat(sc, np.array([0.5, 6.4, 3.5]), (0, 0, 1), 1.1, BLOOD_DK, seed=6)
    splat(sc, np.array([-0.4, -3.0, 3.5]), (0, 0, 1), 0.7, BLOOD_DK, seed=8)
    return _beast_fig({"head": P + (0, 0, 2)})


# ---------------------------------------------------------------- flapping book
def flying_book(sc):
    """An old grimoire flapping its pages like wings, held up on a twist of its own magic."""
    COVER, COVER_DK, PAGE, PAGE_DK, INK, MAGIC, CORE, RIBBON = ("#6a1a24", "#3e0e16", "#efe4c6", "#cbbd98",
                                                                "#2a2018", "#9a7aff", "#e8dcff", "#c8a030")
    std_material(sc); sc.material("leather", COVER, COVER_DK); sc.material("metal", GOLD)
    sc.material("glow", MAGIC, CORE)
    base(sc, ground="#4a4650", rock="#5a5660", rocks=[(-6.5, 4.5, 1.3, 1.0, 0.5)])
    B = np.array([0.0, 0.0, 16.5])
    Y = np.array([0.0, 1.0, 0.0])
    sc.capsule(B - Y * 4.2 + (0, 0, -0.25), B + Y * 4.2 + (0, 0, -0.25), 0.55, None, COVER_DK, k=0.2)  # spine
    for z in (-3.0, 3.0):
        sc.torus(B + Y * z + (0, 0, -0.25), Y, 0.6, 0.12, colour=GOLD, k=0.05)
    for s in (-1, 1):
        a = 0.42  # covers lifted a little above flat, like spread wings
        w = np.array([s * np.cos(a), 0, np.sin(a)])
        n = np.cross(Y, w) * s
        sc.box(B + w * 3.3 + n * -0.05, (3.3, 4.4, 0.24), 0.12, COVER, axes=(w, Y), k=0.1)
        for yy in (-1, 1):  # gilt corners
            sc.box(B + w * 6.1 + Y * yy * 3.7 - n * 0.28, (0.6, 0.6, 0.08), 0.05, GOLD, axes=(w, Y), k=0.04)
        sc.sphere(B + w * 3.4 - n * 0.3, 0.6, CORE, k=0.1, mat="glow")  # a rune boss on each cover
        for j, pa in enumerate(np.linspace(a + 0.22, 1.25, 5)):  # pages fanning up: the flap
            wp = np.array([s * np.cos(pa), 0, np.sin(pa)])
            npg = np.cross(Y, wp) * s
            L1 = 3.0 - 0.12 * j
            c1 = B + wp * L1 * 0.5 + (0, 0, 0.25)
            sc.box(c1, (L1 * 0.5, 4.0 - 0.1 * j, 0.11), 0.05, PAGE if j % 2 == 0 else PAGE_DK, axes=(wp, Y), k=0.06)
            wq = np.array([s * np.cos(pa - 0.35 - 0.05 * j), 0, np.sin(pa - 0.35 - 0.05 * j)])  # tips curl outward
            e = B + wp * L1 + (0, 0, 0.25)
            sc.box(e + wq * 1.2, (1.2, 4.0 - 0.1 * j, 0.11), 0.05, PAGE if j % 2 == 0 else PAGE_DK, axes=(wq, Y),
                   k=0.06)
            if j == 0:
                with sc.detail(0.06):  # lines of text on the open pages
                    for row in np.linspace(-3.2, 3.2, 9):
                        for t in np.linspace(0.6, 2.7, 16):
                            if (t * 7 + row * 3) % 1.4 < 1.0:
                                q = sc.surface(B + wp * t + Y * row + npg * -1.5 + (0, 0, 0.25), npg, reach=3)
                                if q is not None:
                                    sc.point(q, INK, 0.8)
    for x in (-0.25, 0.25):  # ribbon bookmarks trailing like a tail
        sc.chain([B + (x, 4.0, -0.3), B + (x * 2, 5.6, -1.3), B + (x * 3, 6.2, -3.0)], [0.2, 0.18, 0.16], RIBBON, k=0.08)
    glow_trail(sc, (0.0, 0.5, 3.1), B + (0, 0, -0.6), 0.75, 0.32, MAGIC, turns=1.75, radius=1.7)
    glow_trail(sc, (0.6, -0.5, 3.1), B + (0, -1, -0.6), 0.45, 0.25, CORE, turns=1.25, radius=1.3, seed=2.0)
    for (p, r) in (((1.8, -1.2, 9.0), 0.35), ((-1.4, 1.6, 12.0), 0.3), ((1.0, 1.9, 6.4), 0.28)):  # motes on the trail
        q = sc.surface(np.array(p) + (3, 0, 0), (-1, 0, 0), reach=6)
        if q is not None:
            sc.sphere(q, r * 1.3, CORE, k=0.2, mat="glow")
    sc.torus((0, 0, 3.15), (0, 0, 1), 3.6, 0.14, colour=MAGIC, k=0.1, mat="glow")  # a summoning ring on the ground
    return _beast_fig({"head": B})


# ---------------------------------------------------------------- centipede
def centipede(sc):
    """Giant armoured centipede, coiled on the ground and rearing up with huge pincers."""
    PLATE, PLATE_DK, BELLY, LEG, LEG_TIP, EYE, FANG = ("#5c2416", "#2c100a", "#b06a3a", "#c8742a", "#1e0e08",
                                                       "#ff4a2a", "#1a0c08")
    std_material(sc); sc.material("gloss", PLATE, PLATE_DK, LEG, LEG_TIP, FANG); sc.material("glow", EYE)
    base(sc, ground="#4e4234", rock="#665a4a", rocks=[(7.5, -5.5, 1.6, 1.3, 0.7)])
    ctrl = [(4.5, 7.5, 3.9), (8.2, 3.0, 4.0), (7.6, -3.5, 4.1), (2.5, -7.0, 4.2), (-4.5, -6.0, 4.2), (-7.6, -0.5, 4.3),
            (-5.5, 5.0, 4.5), (-1.5, 4.8, 6.5), (0.5, 2.0, 10.5), (0.0, -1.2, 14.5), (-0.4, -3.5, 16.6)]
    pts = catmull(ctrl, 26)
    n = len(pts)
    up = np.array([0, 0, 1.0])
    for i, p in enumerate(pts):
        t = i / (n - 1)
        tg = unit(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        side = unit(np.cross(tg, up)) if abs(tg[2]) < 0.97 else np.array([1.0, 0, 0])
        nrm = unit(np.cross(side, tg))
        r = 0.85 + 0.75 * np.sin(np.pi * min(1, t * 1.15)) ** 0.6
        seg = np.linalg.norm(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]) / 2
        sc.ellipsoid(p, (r * 1.35, seg * 0.62 + 0.15, r * 0.8), BELLY, axes=(side, tg), k=0.35)
        sc.ellipsoid(p + nrm * r * 0.35, (r * 1.5, seg * 0.6 + 0.2, r * 0.6), PLATE if i % 2 else PLATE_DK,
                     axes=(side, tg), k=0.25, sharp=0.95)
        if i % 2 == 0 and 0 < i < n - 2:  # dorsal spikes
            sc.capsule(p + nrm * r * 0.7, p + nrm * r * 1.65 - tg * 0.5, 0.3, 0.06, PLATE_DK, k=0.08, sharp=1.0)
        if i == 0:  # forked tail spurs
            for s in (-1, 1):
                sc.chain([p, p - tg * 1.4 + side * s * 0.7, p - tg * 2.4 + side * s * 1.0 + up * 0.6],
                         [0.4, 0.25, 0.08], LEG_TIP, k=0.1, mat="gloss")
            continue
        if i >= n - 2:
            continue
        for s in (-1, 1):  # one pair of legs per segment
            hip = p + side * s * r * 1.15 - nrm * r * 0.2
            if p[2] < 5.5:  # planted
                ft = hip + side * s * 2.6 - tg * 0.5
                ft[2] = 3.3
                knee = (hip + ft) / 2 + side * s * 0.3 + up * 1.4
            else:  # reared: legs reaching out
                knee = hip + side * s * 1.5 + tg * 0.4 + up * 0.3
                ft = knee + side * s * 0.6 + tg * 1.0 - up * 0.9
            sc.chain([hip, knee, ft], [0.32, 0.25, 0.17], LEG, k=0.1)
            sc.capsule(ft, ft + unit(ft - knee) * 0.5, 0.17, 0.07, LEG_TIP, k=0.04, sharp=1.0)
    hp = pts[-1]
    F = Frame(hp + (0, -0.6, 0.0), (0, -1, -0.35), (0, -0.2, 1), 1.4)
    sc.ellipsoid(F(0, 0, 0), (1.5, 1.5, 0.75), PLATE_DK, axes=(F.r, F.f), k=0.4)
    sc.ellipsoid(F(0, 0.2, 0.3), (1.35, 1.3, 0.45), PLATE, axes=(F.r, F.f), k=0.2, sharp=0.95)
    for s in (-1, 1):
        sc.chain([F(s * 0.9, 0.4, -0.35), F(s * 1.9, 1.3, -0.5), F(s * 1.45, 2.6, -0.6), F(s * 0.35, 3.1, -0.75)],
                 [0.42 * 1.4, 0.34 * 1.4, 0.22 * 1.4, 0.06], FANG, k=0.1, sharp=1.0, mat="gloss")  # forcipules
        for j, t in enumerate((0.35, 0.65)):  # inner teeth on the pincers
            b = F(s * (1.7 - 0.6 * t), 1.0 + 1.5 * t, -0.55)
            tooth(sc, b, F.d(-s, 0.3, 0), 0.5, 0.13, "#d8c8a0")
        sc.chain([F(s * 0.5, 1.2, 0.35), F(s * 1.6, 2.5, 1.8), F(s * 2.6, 2.0, 3.6), F(s * 3.6, 0.6, 4.6)],
                 [0.2, 0.16, 0.12, 0.1], LEG, k=0.08)  # antennae
        for (x, y, z) in ((0.55, 0.9, 0.55), (0.8, 0.6, 0.5), (0.4, 1.15, 0.45), (0.95, 0.85, 0.35)):
            sc.sphere(F(s * x, y, z), 0.13 * 1.4, EYE, k=0.05, mat="glow")
    sc.chain([F(0.2, 0.9, -0.45), F(0.25, 1.3, -1.4), F(0.15, 1.4, -2.2)], [0.2, 0.15, 0.22], DROOL, k=0.06,
             mat="gloss")
    return _beast_fig({"head": F(0, 0, 0)})


# ---------------------------------------------------------------- floating sword
def magic_sword(sc):
    """A rune-lit sword hanging point-down in the air, wound about with a spiral of its own light."""
    BLADE, HILT, GRIP, GEM, RUNE, MAGIC = "#d8e4f0", "#d4a72c", "#1e2a5a", "#5ad8ff", "#8af0ff", "#7ad0ff"
    std_material(sc); sc.material("metal", BLADE, HILT); sc.material("glow", GEM, RUNE, MAGIC)
    base(sc, ground="#3e4450", rock="#566070", rocks=[(-6.5, 5, 1.4, 1.1, 0.6), (6.8, -4.5, 1.0, 0.8, 0.4)])
    g = np.array([0.0, 0.0, 22.0])
    d = np.array([0.0, 0.0, -1.0])
    sword(sc, g, d, length=13.5, width=0.75, blade=BLADE, hilt=HILT, grip=GRIP, guard=2.2, face=(1, 0, 0), thick=0.15)
    # a hilt to match the blade (sword()'s own hilt is sized for a hand-held prop): long wrapped grip, broad
    # swept guard with a stone set in each face, heavy pommel with a stone on top
    sc.capsule(g + d * 0.5, g - d * 3.4, 0.44, 0.4, GRIP, k=0.05, sharp=0.97)
    for t in np.linspace(0.3, 2.7, 4):  # gold wire bands round the grip
        sc.torus(g - d * t, d, 0.45, 0.06, colour=HILT, k=0.02, sharp=1.0)
    sc.box(g + d * 0.75, (2.0, 0.42, 0.34), 0.14, HILT, axes=((1, 0, 0), d), k=0.08, sharp=1.0)  # cross-guard
    sc.ellipsoid(g + d * 1.05, (0.9, 0.5, 0.55), HILT, axes=((1, 0, 0), d), k=0.1)  # langet over the blade root
    for s in (-1, 1):  # swept quillons curling up, ending in knobs
        q = [g + d * 0.75 + (s * 1.8, 0, 0), g + d * 0.45 + (s * 2.7, 0, 0), g - d * 0.3 + (s * 3.2, 0, 0)]
        sc.chain(q, [0.32, 0.27, 0.22], HILT, k=0.08)
        sc.sphere(q[-1] - d * 0.15, 0.36, HILT, k=0.06)
    for y in (-1, 1):
        sc.sphere(g + d * 0.85 + (0, y * 0.38, 0), 0.34, GEM, k=0.05, mat="glow")  # stones in the guard
    sc.sphere(g - d * 3.9, 0.82, HILT, k=0.12)  # pommel
    sc.torus(g - d * 3.55, d, 0.6, 0.14, colour=HILT, k=0.06)
    sc.octa(g - d * 4.75, 0.55, 1.5, GEM, k=0.05, mat="glow")  # pommel stone
    with sc.detail(0.05):  # runes down the fuller, both faces
        for y in (-1, 1):
            for z in np.arange(g[2] - 2.0, g[2] - 11.5, -0.75):
                for o in ((0, 0), (0.12, 0.18), (-0.12, 0.18), (0, 0.36), (0.12, -0.15)):
                    q = sc.surface(np.array([o[0], y * 2.0, z + o[1]]), (0, -y, 0), reach=3)
                    if q is not None:
                        sc.point(q, RUNE, 1.0, mat="glow")
    tip = g + d * 14.35
    pts = []
    for t in np.linspace(0, 1, 34):  # spiral from a quillon tip down around the blade into the ground
        ang = 2 * np.pi * 2.6 * t
        rr = 3.2 * (1 - t) + 1.2 * t + 1.6 * max(0, t - 0.8) / 0.2
        z = g[2] + 0.3 - (g[2] + 0.3 - 3.3) * t
        pts.append(np.array([rr * np.cos(ang), rr * np.sin(ang), z]))
    sc.chain(pts, np.linspace(0.22, 0.4, len(pts)), MAGIC, k=0.15, mat="glow", sharp=0.4)
    sc.capsule(tip, (0, 0, 3.0), 0.35, 0.6, MAGIC, k=0.3, mat="glow", sharp=0.3)  # light pooling under the point
    sc.torus((0, 0, 3.15), (0, 0, 1), 2.6, 0.18, colour=MAGIC, k=0.15, mat="glow")
    with sc.detail(0.08):  # a rune ring scorched into the ground
        for a in np.linspace(0, 2 * np.pi, 60, endpoint=False):
            q = hit(sc, np.array([4.2 * np.cos(a), 4.2 * np.sin(a), 8.0]), (0, 0, -1))
            if q is not None and int(a * 9.5) % 3:
                sc.point(q, RUNE, 1.0, mat="glow")
    return _beast_fig({"head": g})


def magic_rifle(sc):
    """The sword's companion piece: a rune-lit battle rifle hanging in the air at a tilt, bayonet fixed, with a
    coil of its own light wound along it and spilling down to a rune ring on the ground."""
    METAL, HILT, GRIP, GEM, RUNE, MAGIC = "#d8e4f0", "#d4a72c", "#1e2a5a", "#5ad8ff", "#8af0ff", "#7ad0ff"
    std_material(sc); sc.material("metal", METAL, HILT); sc.material("glow", GEM, RUNE, MAGIC)
    base(sc, ground="#3e4450", rock="#566070", rocks=[(6.5, 5, 1.3, 1.0, 0.6), (-6.8, -4.5, 1.0, 0.8, 0.4)])
    C = np.array([0.4, 0.0, 15.0])
    d = unit((0.87, 0.0, 0.5))
    u = unit((-0.5, 0.0, 0.87))
    v = np.cross(d, u)  # toward the viewer (-Y)
    ax = (v, d)
    sc.box(C, (0.42, 2.2, 0.62), 0.18, METAL, axes=ax, k=0.06, sharp=1.0)                            # receiver
    sc.box(C + u * 0.66, (0.3, 2.0, 0.06), 0.04, HILT, axes=ax, k=0.03, sharp=1.0)                    # gilt spine
    sd = unit(d + u * 0.14)
    sc.box(C - d * 4.2 - u * 0.5, (0.38, 2.0, 0.72), 0.3, GRIP, axes=(v, sd), k=0.15, sharp=0.95)    # stock
    sc.box(C - d * 6.2 - u * 0.75, (0.42, 0.14, 0.8), 0.08, HILT, axes=(v, sd), k=0.04, sharp=1.0)  # butt plate
    sc.capsule(C - u * 0.5 + d * 0.3, C - u * 2.0 - d * 0.4, 0.34, 0.3, GRIP, k=0.08)                # pistol grip
    sc.torus(C - u * 0.85 + d * 0.9, v, 0.42, 0.08, colour=HILT, k=0.02, sharp=1.0)                   # trigger guard
    sc.box(C + d * 1.4 - u * 1.55, (0.3, 0.48, 1.0), 0.12, METAL, axes=(v, unit(d + u * 0.3)), k=0.05, sharp=1.0)  # mag
    sc.capsule(C + d * 2.1, C + d * 5.4, 0.5, 0.44, GRIP, k=0.1, sharp=0.95)                          # handguard
    for t in (2.3, 3.85, 5.3):
        sc.torus(C + d * t, d, 0.5, 0.1, colour=HILT, k=0.03, sharp=1.0)
    sc.capsule(C + d * 2.0, C + d * 7.3, 0.22, None, METAL, k=0.03, sharp=1.0)                       # barrel
    sc.cylinder(C + d * 7.35, d, 0.34, 0.3, 0.08, HILT, k=0.03)                                       # gilt muzzle
    sword(sc, C + d * 7.6 - u * 0.4, d, length=3.8, width=0.6, blade=METAL, hilt=HILT, grip=HILT, guard=0.45,
          face=u, thick=0.12)                                                                         # bayonet
    sc.capsule(C + u * 1.25 - d * 0.9, C + u * 1.25 + d * 1.7, 0.34, 0.3, METAL, k=0.05, sharp=1.0)  # scope
    for t in (-0.3, 1.1):
        sc.box(C + u * 0.85 + d * t, (0.2, 0.18, 0.3), 0.05, HILT, axes=ax, k=0.03, sharp=1.0)
    sc.sphere(C + u * 1.25 + d * 1.95, 0.27, GEM, k=0.03, mat="glow")
    sc.sphere(C + u * 1.25 - d * 1.15, 0.24, GEM, k=0.03, mat="glow")
    sc.capsule(C + d * 0.6 + u * 0.3, C + d * 0.4 + u * 0.3 + v * 0.95, 0.1, None, METAL, k=0.02)  # bolt handle
    sc.sphere(C + d * 0.4 + u * 0.3 + v * 1.0, 0.2, GEM, k=0.02, mat="glow")
    q = sc.surface(C - d * 4.3 - u * 0.4 + v * 3, -v, reach=4)
    if q is not None:  # stone set in the stock, like the sword's pommel
        sc.octa(q + v * 0.05, 0.4, 1.3, GEM, k=0.04, mat="glow")
    with sc.detail(0.05):  # runes along the receiver and handguard, both faces
        for side in (-1, 1):
            for t in np.concatenate([np.arange(-1.6, 1.7, 0.6), np.arange(2.6, 5.1, 0.6)]):
                for o in ((0, 0), (0.15, 0.12), (-0.15, 0.12), (0, 0.27), (0.12, -0.12)):
                    q = sc.surface(C + d * (t + o[0]) + u * o[1] + v * side * 3, -v * side, reach=3)
                    if q is not None:
                        sc.point(q, RUNE, 1.0, mat="glow")
    pts = []
    for t in np.linspace(0, 1, 30):  # coil of light wound back along the gun, from muzzle to stock
        ang = 2 * np.pi * 2.8 * t
        pts.append(C + d * (7.0 - 11.0 * t) + (u * np.cos(ang) + v * np.sin(ang)) * (1.2 + 0.15 * np.sin(np.pi * t)))
    end = pts[-1]
    g0 = np.array([-2.2, 0.6, 3.0])
    for t in np.linspace(0, 1, 14)[1:]:  # ...then spilling down to the ground
        w = np.sin(np.pi * t) * 1.1
        pts.append(end + (g0 - end) * t + np.array([w * np.cos(5 * t), w * np.sin(5 * t), 0]))
    sc.chain(pts, np.linspace(0.17, 0.38, len(pts)), MAGIC, k=0.15, mat="glow", sharp=0.4)
    sc.capsule(g0 + (0, 0, 0.8), g0, 0.4, 0.65, MAGIC, k=0.3, mat="glow", sharp=0.3)  # light pooling below
    sc.torus(g0 + (0, 0, 0.15), (0, 0, 1), 2.2, 0.18, colour=MAGIC, k=0.15, mat="glow")
    with sc.detail(0.08):  # rune ring scorched into the ground
        for a in np.linspace(0, 2 * np.pi, 60, endpoint=False):
            q = hit(sc, g0 + np.array([4.0 * np.cos(a), 4.0 * np.sin(a), 5.0]), (0, 0, -1))
            if q is not None and int(a * 9.5) % 3:
                sc.point(q, RUNE, 1.0, mat="glow")
    return _beast_fig({"head": C})


# ---------------------------------------------------------------- eyestalk tentacle
def eye_tentacle(sc):
    """A single tentacle bursting up through cracked ground, crowned with one big searching eye."""
    SKIN, SKIN_DK, SUCK, IRIS = "#5a6a3a", "#3a4626", "#c8b890", "#e8a020"
    std_material(sc); sc.material("gloss", SKIN, SKIN_DK, IRIS)
    base(sc, ground="#45403a", rock="#5c564e", rocks=[(-6.5, -5, 1.4, 1.1, 0.5)])
    for a in np.linspace(0, 2 * np.pi, 7, endpoint=False):  # heaved-up ground slabs around the hole
        d = np.array([np.cos(a), np.sin(a), 0])
        sc.box(d * 3.6 + (0, 0, 3.4), (1.6, 1.0, 0.45), 0.2, "#5e584e", axes=(np.cross((0, 0, 1), d), unit(d + (0, 0, 0.6))),
               k=0.15, noise=(0.08, 3, 0))
    sc.cylinder((0, 0, 3.2), (0, 0, 1), 2.4, 0.3, 0.2, "#141010", k=0.2)
    ctrl = [(0, 0, 2.8), (0.5, 0, 9.0), (-3.5, -1.0, 13.0), (-2.5, -2.0, 19.0), (1.0, -1.5, 22.0), (1.6, -2.4, 24.0)]
    pts = tentacle(sc, ctrl, 2.1, 0.75, SKIN, SUCK, n=18, water=3.0)
    with sc.detail(0.15):  # mottled bands
        for i, p in enumerate(pts[1:-1]):
            if i % 3 == 0:
                q = sc.surface(p + (0, -5, 0), (0, 1, 0), reach=6)
                if q is not None:
                    splat(sc, q + (0, -0.2, 0), (0, -1, 0), 0.6, SKIN_DK, seed=i, density=0.15, mat=None)
    top = pts[-1]
    E = top + np.array([0.0, -1.4, 1.5])
    sc.capsule(top, E, 0.8, 1.2, SKIN, k=0.6)
    look = unit((0.15, -1, 0.2))
    eyeball(sc, E, 2.0, look, IRIS, slit=True)
    up = unit(np.array([0, 0, 1.0]) - look * look[2])
    # a fleshy hood that wraps the back of the eye and grows out of the stalk; its front opens in an almond
    # between two heavy lids (each lid is the hood shell cut by one tilted plane, so both run on round the back)
    Ec, RH = E - look * 0.15, 2.4
    for s, off in ((1, 0.4), (-1, -0.8)):
        n = unit(-s * up + look * 0.65)
        sc.sphere(Ec, RH, SKIN_DK, k=0.35, shell=0.26, clip=(n, E + up * off), clipk=0.08)
        dd = np.dot(E + up * off - Ec, n)  # the lid's edge: where the cutting plane meets the hood
        sc.torus(Ec + n * dd, n, np.sqrt(RH ** 2 - dd ** 2) - 0.12, 0.24, colour=SKIN_DK, k=0.25,
                 clip=(-look, Ec - look * 0.3))  # a rolled rim along the front of the lid
    for (p, r) in (((-1.8, 1.8, 3.0), 0.8), ((1.6, 2.4, 3.0), 0.6)):  # little ones squirming out too
        sc.chain([p, np.array(p) + (0.4, 0.3, 1.2), np.array(p) + (-0.1, 0.8, 2.0)], [r, r * 0.6, 0.2], SKIN, k=0.3)
    return _beast_fig({"head": E})


# ---------------------------------------------------------------- the leg from above
def skyward_leg(sc):
    """A huge clawed leg planted on the ground and rising up and up, too tall to show its owner."""
    HIDE, HIDE_DK, CLAW_, GROWTH = "#4a4448", "#2a2428", "#e8dcc4", "#7a6a5a"
    std_material(sc); sc.material("satin", HIDE, HIDE_DK); sc.material("gloss", CLAW_)
    sc.texture((0.1, 2.8, 0), HIDE)
    base(sc, ground="#3e3a36", rock="#56504a", rocks=[(7.5, 4.5, 1.8, 1.4, 0.7), (-7.0, -5.0, 1.0, 0.8, 0.4)])
    foot = np.array([0.0, 0.0, 4.4])
    sc.ellipsoid(foot, (3.6, 3.4, 1.7), HIDE, k=0.6)
    for a in (-1.0, -0.35, 0.35, 1.0):  # four splayed talons, digging in
        d = np.array([np.sin(a), -np.cos(a), 0])
        k1 = foot + d * 2.4 + (0, 0, 0.6)
        k2 = foot + d * 5.0 + (0, 0, 0.5)
        sc.chain([foot + d * 1.0, k1, k2], [1.3, 1.0, 0.8], HIDE, k=0.4)
        sc.sphere(k1 + (0, 0, 0.3), 0.95, HIDE_DK, k=0.4)
        sc.chain([k2, k2 + d * 1.5 + (0, 0, -0.2), k2 + d * 2.4 + (0, 0, -1.4)], [0.75, 0.45, 0.1], CLAW_, k=0.1,
                 sharp=1.0, mat="gloss")
    d = np.array([0, 1, 0])
    sc.chain([foot + d * 1.4, foot + d * 3.6 + (0, 0, 0.6), foot + d * 4.6 + (0, 0, -0.6)], [0.9, 0.5, 0.1], CLAW_,
             k=0.2, mat="gloss")  # dew claw behind
    path = catmull([(0, 0, 5.0), (0.6, 1.0, 14.0), (2.2, 0.2, 21.0), (1.4, -1.8, 30.0), (-0.8, -1.0, 40.0),
                    (-1.6, 0.8, 52.0)], 24)
    radii = np.linspace(2.7, 0.2, len(path)) ** 1.0
    sc.chain(path, radii, HIDE, k=0.6)
    for j in (6, 14):  # joints
        sc.sphere(path[j] + (0, -0.3, 0), radii[j] * 1.25, HIDE_DK, k=0.6)
    rng = np.random.default_rng(9)
    for i in range(2, len(path) - 4, 2):  # backward spurs and barnacle growths
        t = unit(path[i + 1] - path[i - 1])
        sd = unit(np.cross(t, (1, 0, 0)))
        a = rng.uniform(0, 2 * np.pi)
        o = unit(np.cos(a) * sd + np.sin(a) * np.cross(t, sd))
        b = path[i] + o * radii[i] * 0.8
        if i % 4 == 0:
            sc.capsule(b, b + o * radii[i] * 0.9 - t * radii[i] * 0.8, radii[i] * 0.3, 0.06, CLAW_, k=0.1, sharp=1.0)
        else:
            sc.sphere(b, radii[i] * 0.3, GROWTH, k=0.3, noise=(0.05, 6, 0))
    for p in ((3.8, -3.0, 3.2), (-3.5, 2.8, 3.2), (2.0, 4.0, 3.2)):  # cracked, crushed ground
        sc.box(p, (1.2, 0.8, 0.35), 0.15, "#5a544c", axes=(unit((p[0], p[1], 0.8)), unit((-p[1], p[0], 0))), k=0.1)
    return _beast_fig({"head": path[8]})


# ---------------------------------------------------------------- toothed pit
def maw_pit(sc):
    """A hole in the ground ringed with teeth, a long spindly tongue tasting the air."""
    GUM, GUM_DK, TONGUE = "#9e3a44", "#5e1a24", "#c0586a"
    std_material(sc); sc.material("gloss", GUM, GUM_DK, TONGUE, MOUTH)
    base(sc, ground="#4a4036", rock="#625648", rocks=[(-7.5, 5.0, 1.4, 1.1, 0.5), (7.5, -4.5, 1.1, 0.9, 0.4)],
         tufts=[(7, 6, 4, 1.0)])
    with sc.part("base"):  # the raised ground fills the base
        sc.torus((0, 0, 3.6), (0, 0, 1), 5.6, 1.4, Rv=5.6, colour="#544a3e", k=0.6, noise=(0.15, 1.8, 0))
    sc.torus((0, 0, 4.3), (0, 0, 1), 4.2, 1.0, colour=GUM, k=0.5, noise=(0.06, 3, 0))  # gums
    sc.cylinder((0, 0, 4.6), (0, 0, 1), 3.4, 3.0, 0.6, None, op="s", k=0.4)  # the throat
    with sc.part("base"):
        sc.cylinder((0, 0, 1.9), (0, 0, 1), 3.4, 0.25, 0.2, MOUTH, k=0.6)  # its dark floor
    rng = np.random.default_rng(3)
    for ring, (R, n, L, rr, tilt) in enumerate(((4.1, 16, 1.6, 0.32, 0.5), (3.6, 13, 1.1, 0.26, 0.9))):
        for a in np.linspace(0, 2 * np.pi, n, endpoint=False) + ring * 0.2:
            d = np.array([np.cos(a), np.sin(a), 0])
            b = d * R + (0, 0, 4.9 - ring * 0.6)
            tooth(sc, b, -d * tilt + np.array([0, 0, 1.0]), L * rng.uniform(0.75, 1.2), rr)
    T = catmull([(0.3, 0.2, 2.5), (0.6, -0.3, 8.0), (-1.4, -1.2, 13.0), (-0.4, -3.4, 16.5), (1.6, -3.6, 18.0),
                 (2.2, -2.2, 17.2)], 22)
    sc.chain(T, np.linspace(0.8, 0.22, len(T)), TONGUE, k=0.15)
    e = T[-1]
    dd = unit(T[-1] - T[-2])
    for s in (-1, 1):  # forked, barbed tip
        sd = unit(np.cross(dd, (0, 0, 1))) * s
        sc.chain([e, e + dd * 0.6 + sd * 0.4, e + dd * 1.0 + sd * 0.8 + (0, 0, 0.2)], [0.22, 0.16, 0.06], TONGUE, k=0.05)
    for i in range(4, len(T) - 3, 3):
        sd = unit(np.cross(unit(T[i + 1] - T[i]), (0, 0, 1)))
        sc.capsule(T[i], T[i] + sd * 0.65 - unit(T[i + 1] - T[i]) * 0.35, 0.12, 0.05, "#e0d0c0", k=0.03)  # barbs
    sc.chain([T[10], T[10] + (0, 0, -0.8), T[10] + (0, 0.05, -1.2)], [0.16, 0.12, 0.2], DROOL, k=0.06, mat="gloss")
    splat(sc, np.array([5.5, 3.0, 5.0]), (0, 0, 1), 0.7, BLOOD_DK, seed=7)
    sc.capsule((5.8, -3.8, 4.0), (8.0, -1.8, 3.4), 0.32, 0.3, BONE, k=0.2)  # a gnawed bone
    sc.sphere((8.0, -1.8, 3.4), 0.45, BONE, k=0.2)
    return _beast_fig({"head": T[-1]})


# ---------------------------------------------------------------- will-o'-wisp
def will_o_wisp(sc):
    """A drifting ball of pale light, trailing wisps; at its edges, the barest suggestion of wings."""
    CORE, MID, OUTER, FAINT = "#f4fff8", "#b8ffe8", "#6ae8d0", "#3aa8a0"
    std_material(sc); sc.material("glow", CORE, MID, OUTER, FAINT)
    base(sc, ground="#2e3a34", grass="#3e5a3a", rock="#4a5650", rocks=[(6.8, -4.5, 1.4, 1.1, 0.5)],
         tufts=[(-7, 4, 6, 1.6), (5, 6, 5, 1.4), (-4, -7, 4, 1.2)])
    O = np.array([0.0, 0.0, 15.5])
    sc.sphere(O, 2.6, OUTER, k=0.4, sharp=0.2, noise=(0.15, 1.2, 0))
    sc.sphere(O + (0, -0.6, 0.2), 1.9, MID, k=0.5, sharp=0.2)
    sc.sphere(O + (0, -1.0, 0.3), 1.2, CORE, k=0.5, sharp=0.2)
    WINGC = "#c8fff4"
    sc.material("clear", WINGC)
    for s in (-1, 1):  # the faintest impression of wings: translucent moth-like panes
        for (ang, L, Wd, z) in ((0.55, 4.6, 1.9, 0.6), (-0.35, 3.4, 1.5, -0.4)):
            d = unit(np.array([s * np.cos(ang), 0.55, np.sin(ang)]))
            c = O + np.array([s * 1.6, 0.8, z]) + d * L * 0.5
            sc.ellipsoid(c, (L * 0.55, Wd, 0.12), WINGC, axes=(d, unit(np.cross(d, (s * 0.3, 1, 0)))), k=0.3,
                         sharp=0.3)
    for a in np.linspace(0, 2 * np.pi, 9, endpoint=False):  # a soft fuzz of light around the orb
        d = np.array([np.cos(a), 0.4 * np.sin(2 * a), np.sin(a)])
        sc.sphere(O + unit(d) * 2.4, 0.55, MID, k=0.8, sharp=0.2)
    pts = []
    for t in np.linspace(0, 1, 10):  # a stubby wisp of a tail, curling off behind
        ang = 2.4 * t
        pts.append(O + np.array([0.9 * np.sin(ang) * t, 1.4 + 1.9 * t, -1.2 - 1.6 * t]))
    sc.chain(pts, np.linspace(0.95, 0.2, len(pts)), OUTER, k=0.3, mat="glow", sharp=0.2)
    sc.sphere(pts[5], 0.3, CORE, k=0.3, sharp=0.2)  # a spark caught in it
    flight_stand(sc, O + (0, 0.4, -0.8))
    return _beast_fig({"head": O})


# ---------------------------------------------------------------- winged eyeball
def winged_eye(sc):
    """A floating eyeball the size of a head, flapping stubby wings, a grin of needle teeth underneath.
    Its optic nerve trails down to the ground and holds it up."""
    FLESH, FLESH_DK, IRIS, WING_, VEIN_ = "#e2cfc0", "#9a5e5a", "#c9a227", "#7a3a44", "#b0283a"
    NERVE = "#a84a52"
    std_material(sc); sc.material("gloss", FLESH, MOUTH, VEIN_, BLOOD, NERVE)
    base(sc, ground="#3e3640", rock="#5a5060", rocks=[(-7, 4.5, 1.4, 1.1, 0.5), (6.5, -5, 1.0, 0.8, 0.4)])
    O = np.array([0.0, 0.0, 16.5])
    RB = 4.4
    sc.sphere(O, RB, FLESH, k=0.3)  # the whole body is the eye's white: veined all over the back
    E = O + np.array([0, -1.2, 0.9])
    eyeball(sc, E, 3.5, (0, -1, 0.15), IRIS, slit=True, white="#e8dccb")  # bloodshot yellow eye, slit pupil
    for s in (-1, 1):  # fleshy lids
        sc.torus(E + (0, 0.15, 0) + np.array([0, 0, s * 0.25]), unit((0, -1, 0.15)), 3.3, 0.55, colour=FLESH_DK, k=0.4,
                 clip=((0, 0, -s), E + (0, 0, s * 1.3)))
    # a heavy upper lid slanting down over the top of the iris: a hooded, hateful glare, not a wide stare
    sc.sphere(E, 3.85, FLESH, shell=0.3, k=0.45, clip=(unit((0.25, 0.35, -1)), E + (0, 0, 2.2)),
              clip2=((0, 1, 0), E + (0, -1.6, 0)), clipk=0.1)  # only the brow over the eye, not a cap
    sc.torus(E + (0, -0.1, 0), unit((0, -1, 0.15)), 3.55, 0.3, colour="#c0485a", k=0.2,
             clip=((0, 0, 1), E + (0, 0, -0.4)))  # raw red rim along the lower lid

    def S(phi, el, r=RB):  # a point on the body sphere: phi round from the front, el up from the equator
        return O + r * np.array([np.sin(phi) * np.cos(el), -np.cos(phi) * np.cos(el), np.sin(el)])
    # the mouth under the eye: a wide grin whose corners curl up, cut as a slot that follows the sphere, so the
    # teeth (set into its lips along the same curve) follow it too
    elv = lambda ph: -0.6 - 0.3 * ph * ph  # noqa: E731  a downturned snarl, corners dragging down
    gap = lambda ph: 0.15 * (1 - (ph / 0.86) ** 2) + 0.03  # noqa: E731  half-opening, radians
    PH = 0.82
    for ph in np.linspace(-PH, PH, 17):
        c = S(ph, elv(ph))
        n = unit(c - O)
        t_ = unit(S(ph + 0.01, elv(ph + 0.01)) - S(ph - 0.01, elv(ph - 0.01)))
        sc.ellipsoid(c, (0.38, 1.15, gap(ph) * RB), None, axes=(t_, n), op="s", k=0.12)
    sc.sphere(O, RB - 0.85, MOUTH, k=0.1)  # dark gullet behind the slot
    for i, ph in enumerate(np.linspace(-PH * 0.94, PH * 0.94, 13)):
        h = gap(ph)
        for side, (lr, r_, sh) in ((1, (1.25, 0.16, 0.0)), (-1, (1.05, 0.14, 0.06))):
            p = ph + sh
            if abs(p) > PH * 0.95:
                continue
            c = S(p, elv(p) + side * h * 0.95, RB - 0.25)
            mid = S(p, elv(p), RB - 0.1)
            tooth(sc, c, unit(mid - c) + unit(c - O) * 0.15, h * RB * lr, r_ * (0.8 + 0.4 * (h / 0.18)))
    with sc.detail(0.06):  # red veins spreading over the back from where the optic nerve goes in
        rng = np.random.default_rng(21)
        root = unit(np.array([0, 3.4, -1.0]))

        def vein(d, t, r, steps):
            pts = []
            for _ in range(steps):
                pts.append(O + d * (RB + 0.02))
                t = unit(t - d * np.dot(t, d) + rng.normal(size=3) * 0.35)
                d = unit(d + t * 0.55 / RB)
                if np.dot(d, (0, -1, 0.15)) > 0.45:  # stop at the eye
                    break
            if len(pts) > 2:
                sc.chain(pts, np.linspace(r, r * 0.45, len(pts)), VEIN_, k=0.06, sharp=0.95)
            return pts
        u0, v0 = perp_frame(root)
        for a in np.linspace(0, 2 * np.pi, 11, endpoint=False):
            t0 = np.cos(a) * u0 + np.sin(a) * v0
            d0 = unit(root + t0 * 0.25)
            pts = vein(d0, t0, 0.13, 16)
            for j in (4, 8, 12):  # side branches
                if j < len(pts) - 1:
                    dj = unit(pts[j] - O)
                    tj = unit(pts[j + 1] - pts[j])
                    vein(dj, unit(tj + np.cross(dj, tj) * rng.choice((-1, 1)) * 1.2), 0.08, 7)
    for s in (-1, 1):  # stubby bat wings
        root = O + np.array([s * 3.6, 1.0, 1.2])
        wing(sc, root, (s, 0.25, 0.35), (0, 0.25, 1), (0, 1, -0.25), 6.5, WING_, FLESH_DK, folded=0.05)
    nerve = catmull([O + (0, 3.4, -1.0), O + (1.2, 5.6, -3.0), O + (0.2, 6.6, -5.6), O + (-0.6, 6.0, -7.4)], 12)
    nr = np.linspace(1.4, 0.35, len(nerve))
    sc.chain(nerve, nr, NERVE, k=0.35)  # optic nerve trailing behind like a tail
    with sc.detail(0.06):  # the big veins on the back run on down the nerve, so the two read as one
        for a in np.linspace(0, 2 * np.pi, 7, endpoint=False):
            pts = []
            for i in range(len(nerve) - 3):
                tn = unit(nerve[i + 1] - nerve[i])
                un, vn = perp_frame(tn)
                pts.append(nerve[i] + (np.cos(a + 0.12 * i) * un + np.sin(a + 0.12 * i) * vn) * (nr[i] * 0.97))
            pts.insert(0, O + unit(pts[0] - O) * (RB + 0.02))
            sc.chain(pts, np.linspace(0.2, 0.09, len(pts)), VEIN_, k=0.08, sharp=0.95)
    sc.torus(nerve[0] + unit(nerve[0] - O) * -0.2, unit(nerve[1] - nerve[0]), 1.45, 0.4, colour=VEIN_, k=0.4)
    # blood weeping from under the lower lid and from the teeth: runs over the eye-white, beads, drips
    drops = [(-0.6, -0.12), (0.64, -0.1), (-0.35, -0.9), (0.15, -0.88), (0.5, -0.95)]
    for j, (ph, el) in enumerate(drops):
        pts = [S(ph, el, RB + 0.12)]
        for k_ in range(1, 9):
            e2 = el - 0.11 * k_
            if e2 < -1.15:
                break
            pts.append(S(ph * (1 - 0.03 * k_), e2, RB + 0.08 if el > -0.5 else RB + 0.05))
        if el > -0.5 and len(pts) > 2:  # tears of blood: they would sink into the mouth slot, so stop above it
            pts = [p_ for p_ in pts if np.arcsin((p_ - O)[2] / np.linalg.norm(p_ - O)) > elv(ph) + 0.25]
        if len(pts) >= 2:
            sc.chain(pts, np.linspace(0.24, 0.17, len(pts)), BLOOD, k=0.1, sharp=0.95, mat="gloss")
            sc.sphere(pts[-1] + (0, 0, -0.08), 0.27, BLOOD, k=0.1, sharp=0.95, mat="gloss")
        if el < -0.5 and j % 2 == 0:  # long drips falling from the chin
            p0 = pts[-1]
            sc.chain([p0, p0 + (0, -0.05, -0.9), p0 + (0, -0.05, -1.7)], [0.2, 0.13, 0.12], BLOOD, k=0.1, sharp=0.95,
                     mat="gloss")
            sc.sphere(p0 + (0, -0.05, -1.95), 0.26, BLOOD, k=0.1, sharp=0.95, mat="gloss")

    flight_stand(sc, O + (0, 0.5, -2.5))
    return _beast_fig({"head": O})


# ---------------------------------------------------------------- cube slime
def cube_slime(sc):
    """A giant cube of slime slumping a little under its own weight, its last few meals stuck in its sides."""
    GOO, GOO_LT, GOO_DK = "#6ec8b0", "#b8f0e0", "#3a8a78"
    std_material(sc); sc.material("gloss", GOO, GOO_LT, GOO_DK, BONE, "#8a8e94", "#4a3020")
    base(sc, ground="#4a4a44", rock="#5e5e56", rocks=[(7.5, -5, 1.4, 1.1, 0.5)])
    sc.box((0, 0, 9.6), (6.0, 5.6, 6.0), 1.6, GOO, k=0.5, noise=(0.12, 1.0, 0))
    sc.ellipsoid((0, 0, 3.6), (7.4, 7.0, 0.9), GOO_DK, k=0.8, noise=(0.15, 1.3, 0))  # the spreading foot
    for (p, r) in (((-4.5, -6.2, 3.3), 1.0), ((5.5, -5.8, 3.3), 0.8), ((6.6, 3.0, 3.3), 0.9)):  # puddles
        sc.ellipsoid(p, (r * 1.6, r * 1.3, 0.35), GOO_DK, k=0.6)
    for (x, y, z, r) in ((-3.5, -5.7, 13.0, 0.6), (2.5, -5.8, 8.0, 0.5), (4.0, -5.7, 13.8, 0.35), (-1.0, -5.9, 6.2, 0.4),
                         (6.1, 1.5, 11.0, 0.45), (-6.1, -1.0, 9.0, 0.5), (1.2, -2.0, 15.7, 0.55)):  # bubbles
        sc.sphere((x, y, z), r, GOO_LT, k=0.2, sharp=1.0)
    with sc.dense(1.3):  # a skull half out of the front face
        sc.sphere((-2.4, -5.7, 10.2), 1.35, BONE, k=0.2)
        sc.ellipsoid((-2.4, -6.4, 9.2), (0.9, 0.7, 0.6), BONE, k=0.3)
        for s in (-1, 1):
            sc.sphere((-2.4 + s * 0.5, -6.9, 10.3), 0.38, "#201814", k=0.1)
    sc.capsule((2.6, -5.0, 11.5), (4.6, -7.4, 13.5), 0.17, 0.17, "#4a3020", k=0.05)  # a sword hilt sticking out
    sc.box((4.4, -7.2, 13.3) + np.array([-0.4, 0.5, -0.45]), (0.9, 0.14, 0.14), 0.05, "#8a8e94",
           axes=(unit((0.7, 0.7, 0)), (0, 0, 1)), k=0.05)
    sc.sphere((4.7, -7.5, 13.6), 0.3, "#8a8e94", k=0.05)
    sc.capsule((-6.0, 2.0, 6.0), (-7.4, 3.0, 5.0), 0.45, 0.4, BONE, k=0.1)  # a thighbone
    sc.sphere((-7.5, 3.1, 5.0), 0.6, BONE, k=0.1)
    sc.box((3.0, 5.3, 6.0), (1.0, 0.9, 1.5), 0.4, "#5a3a20", axes=((1, 0, 0), unit((0, 0.4, 1))), k=0.3)  # a boot
    for (x, y) in ((-3.0, -6.0), (2.0, -6.2), (5.5, -4.5), (-5.8, 3.5)):  # drips running down
        sc.chain([(x, y, 6.5), (x * 1.04, y * 1.04, 4.6), (x * 1.06, y * 1.06, 3.8)], [0.4, 0.5, 0.65], GOO, k=0.4)
    return _beast_fig({"head": np.array([0, -2, 12.0])})


ODDITIES = {"mimic": mimic, "severed_hand": severed_hand, "flying_book": flying_book, "centipede": centipede,
            "magic_sword": magic_sword, "magic_rifle": magic_rifle, "eye_tentacle": eye_tentacle, "skyward_leg": skyward_leg, "maw_pit": maw_pit,
            "will_o_wisp": will_o_wisp, "winged_eye": winged_eye, "cube_slime": cube_slime}
