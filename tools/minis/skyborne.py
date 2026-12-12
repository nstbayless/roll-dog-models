"""Skyborne monsters and a wagon: wyvern, griffin, harpy (perched, nothing floats) and an uncrewed farm wagon.

- wyvern: two-legged drake crouched on a boulder to launch, wing-arms mantled, barbed stinger arched over its back.
- griffin: eagle fore, lion aft; one taloned foreleg on a ruined column drum, the other raised, wings up, screaming.
- harpy: crouched on a dead stump, talons hooked over the edge, wing-arms flung wide, shrieking, wild mane.
- wagon: four-wheeled farm wagon, canvas tilt over the back, barrels and sacks up front, shafts down; no base
  (like the catapult), ground at z = 0.
All face -Y; base tops at z = 3. See GUIDE.md.
"""
import numpy as np

from body import Figure, base, R, L
from monsters import Frame, tail
from scene import unit, shade, perp_frame
from characters2 import std_material, socket_eye, _beast_fig
from beasts import hit, bez, limb, claw, toes, jaws_head, spines
from saints import feather_wing
from vehicles import ground_cut, _mk, X

MOUTH = "#3e1218"


# ---------------------------------------------------------------- shared helpers
def tri(sc, a, b, c, colour, th=0.18, k=0.05, sharp=0.9):
    """A flat triangular membrane a-b-c of half-thickness th: a thin box clipped along two edges."""
    a, b, c = (np.asarray(p, float) for p in (a, b, c))
    e = b - a
    Ln = np.linalg.norm(e)
    u = e / Ln
    n = unit(np.cross(e, c - a))
    v = np.cross(n, u)
    cu, cv = float(np.dot(c - a, u)), float(np.dot(c - a, v))
    u0, u1 = min(0.0, cu), max(Ln, cu)
    ctr = a + u * (u0 + u1) / 2 + v * cv / 2
    sc.box(ctr, ((u1 - u0) / 2 + 0.05, cv / 2 + 0.05, th), 0.05, colour, axes=(u, v), k=k, sharp=sharp,
           clip=(unit(np.cross(n, c - a)), a), clip2=(unit(np.cross(c - b, n)), b), clipk=0.03)


def bat_wing(sc, sh, el, wr, tips, attach, mem, bone, r=0.8, claw_col=None, scallop=0.14):
    """Membrane wing on an arm: shoulder-elbow-wrist bones, fingers from the wrist to each tip, membrane panels
    fanned between them (scalloped between fingertips) and back to `attach` on the flank. A clawed thumb at the
    wrist. Returns the thumb claw tip."""
    sh, el, wr = (np.asarray(p, float) for p in (sh, el, wr))
    tips = [np.asarray(t, float) for t in tips]
    attach = np.asarray(attach, float)
    sc.chain([sh, el, wr], [r * 1.25, r * 0.9, r * 0.65], bone, k=0.25, sharp=0.95)
    sc.sphere(wr, r * 0.75, bone, k=0.15)
    for t in tips:  # fingers: a knuckle part-way so they read as jointed bones
        kn = wr + (t - wr) * 0.45
        sc.chain([wr, kn, t], [r * 0.42, r * 0.3, 0.14], bone, k=0.08, sharp=0.95)
    for t1, t2 in zip(tips[:-1], tips[1:]):
        m = (t1 + t2) / 2
        m = m + (wr - m) * scallop  # the trailing edge sags in between the fingertips
        tri(sc, wr, t1, m, mem)
        tri(sc, wr, m, t2, mem)
    m = (tips[-1] + attach) / 2
    m = m + (wr - m) * scallop * 0.6
    tri(sc, wr, tips[-1], m, mem)
    tri(sc, wr, m, attach, mem)
    tri(sc, wr, attach, el, mem)
    tri(sc, el, attach, sh, mem)
    d = unit(wr - el)
    thumb = wr + d * r * 0.6
    up = unit(np.cross(d, tips[0] - wr))
    ccol = claw_col or bone
    for i, off in enumerate((-0.35, 0.35)):  # two hooked digits at the wrist
        dd = unit(d + up * off + np.array([0, -0.3, 0.2]))
        claw(sc, thumb, dd, 1.6 - 0.4 * i, r * 0.32, ccol, curl=0.55)
    return thumb


def plumage(sc, a, b, n_along, angles, colours, size, sweep, reach=14.0, lift=0.07, aspect=0.62, seed=0):
    """Shingled feathers over whatever surrounds the segment a-b: probe in from all round, lay a flat feather on
    the surface pointing along `sweep` (toward the tail), each overlapping the next row."""
    a, b, sweep = np.asarray(a, float), np.asarray(b, float), unit(sweep)
    ax = unit(b - a)
    u, v = perp_frame(ax)
    rng = np.random.default_rng(seed)
    for i, t in enumerate(np.linspace(0, 1, n_along)):
        p = a + (b - a) * t
        for j, ang in enumerate(angles):
            ang = ang + (0.5 * (angles[1] - angles[0]) if i % 2 and len(angles) > 1 else 0)
            rad = u * np.cos(ang) + v * np.sin(ang)
            q = sc.surface(p + rad * reach, -rad, reach=reach + 2)
            if q is None:
                continue
            d = unit(sweep - rad * np.dot(sweep, rad))
            sz = size * rng.uniform(0.85, 1.15)
            sc.ellipsoid(q + rad * lift + d * sz * 0.45, (sz, sz * aspect, 0.13), colours[(i + j) % len(colours)],
                         axes=(d, np.cross(rad, d)), k=0.08, sharp=0.9)


def feather_tuft(sc, root, dirs, length, width, colours, thick=0.14):
    """Loose long feathers from one root (tails, crests, hackles)."""
    root = np.asarray(root, float)
    for i, d in enumerate(dirs):
        d = unit(d)
        side = unit(np.cross(d, (0, 0, 1)) if abs(d[2]) < 0.95 else np.cross(d, (1, 0, 0)))
        ln = length[i] if hasattr(length, "__len__") else length
        sc.ellipsoid(root + d * ln * 0.5, (ln * 0.5, width, thick), colours[i % len(colours)],
                     axes=(d, side), k=0.12, sharp=0.9)


def bird_foot(sc, c, fwd, skin, talon, n=3, spread=0.45, length=1.5, r=0.32, back=True, curl=0.6, lift=0.0):
    """Scaly bird foot at c: n forward toes and a hind toe, each with a long hooked talon."""
    c, fwd = np.asarray(c, float), unit(fwd)
    side = unit(np.cross(fwd, (0, 0, 1)))
    upv = np.cross(side, fwd)
    sc.sphere(c, r * 1.3, skin, k=0.15)
    dirs = [unit(fwd * np.cos(a) + side * np.sin(a) + upv * lift) for a in np.linspace(-spread, spread, n)]
    if back:
        dirs.append(unit(-fwd + upv * 0.15))
    for i, d in enumerate(dirs):
        ln = length * (0.6 if i == n else 1.0)
        kn = c + d * ln * 0.55 + upv * 0.1 * ln
        tp = c + d * ln
        sc.chain([c, kn, tp], [r, r * 0.85, r * 0.7], skin, k=0.12, noise=(0.03, 10, 2))
        sc.chain([tp, tp + d * ln * 0.35 + upv * 0.05, tp + d * ln * 0.55 - upv * ln * 0.45 * curl],
                 [r * 0.6, r * 0.42, 0.1], talon, k=0.04, sharp=1.0, mat="gloss")


# ---------------------------------------------------------------- wyvern
def wyvern(sc):
    """Wyvern crouched on a boulder about to launch: talons hooked over the lip, wing-arms mantled high and wide,
    lean head low and hissing, barbed stinger arched over its back, venom beading at the tip."""
    SCALE, SCALE_DK, BELLY, MEM, BONE, CLAW, STING, EYE, VENOM = (
        "#4e5a3c", "#2f3826", "#a99c6c", "#6a3e30", "#5a5a40", "#d8ccb0", "#2a2220", "#d8d050", "#8ad040")
    std_material(sc)
    sc.material("satin", SCALE, SCALE_DK, BELLY, BONE, STING); sc.material("matte", MEM)
    sc.material("gloss", EYE); sc.material("glow", VENOM)
    sc.texture((0.05, 7.0, 0), SCALE, SCALE_DK)
    base(sc, ground="#5c564a", radius=16, rock="#726b60",
         rocks=[(-12, -4, 2.0, 1.6, 1.0), (11, -10, 1.5, 1.2, 0.6), (-6, 12, 1.4, 1.1, 0.6)],
         tufts=[(-11, 4, 5, 1.2), (9, -12, 4, 1.0)], grass="#6a6a3a")
    ROCK = "#726b60"
    # the launching boulder, its top split flat (figure: it shapes the silhouette)
    sc.ellipsoid((0.5, 1.8, 3.0), (8.2, 7.6, 6.6), ROCK, k=0.4, noise=(0.18, 1.6, 0), sharp=0.7,
                 clip=((0, 0, 1), (0, 0, 8.2)), clipk=0.3)
    sc.ellipsoid((5.5, 7.5, 3.0), (4.0, 3.2, 3.4), shade(ROCK, 0.9), k=0.5, noise=(0.15, 2.0, 0), sharp=0.7)
    sc.capsule((-3.5, -1.5, 8.3), (-1.2, 1.6, 8.25), 0.08, None, None, op="s", k=0.03)  # a crack across the top
    # body pitched up at the front, weight back on the haunches
    C, M, H = np.array([0, -3.0, 16.6]), np.array([0, 0.2, 15.0]), np.array([0, 3.4, 13.6])
    sc.ellipsoid(C, (3.0, 3.1, 3.3), SCALE, k=0.8, axes=((1, 0, 0), unit((0, 1, -0.35))))
    sc.ellipsoid(M, (2.8, 3.6, 2.9), SCALE, k=0.9, axes=((1, 0, 0), unit((0, 1, -0.35))))
    sc.ellipsoid(H, (2.9, 3.2, 2.9), SCALE, k=0.8)
    for y in np.arange(-5.0, 5.0, 1.0):  # belly plates
        q = hit(sc, (0, y, 9.4), (0, 0.25, 1))  # from just above the boulder top
        if q is not None and 9.8 < q[2] < C[2]:
            sc.ellipsoid(q + (0, 0, 0.1), (1.9, 0.55, 0.28), BELLY, k=0.4, sharp=0.9,
                         axes=((1, 0, 0), unit((0, 1, -0.4))))
    # legs: crouched, toes hooked over the front lip of the boulder
    for x, fy, fx in ((-1, -2.2, 2.7), (1, -1.2, 3.0)):
        hp_ = H + (x * 2.4, -0.2, -0.6)
        kn = np.array([x * 3.9, -0.9, 12.0])
        hk = np.array([x * 3.4, 1.8, 9.9])
        fc = np.array([x * fx, fy, 8.75])
        sc.ellipsoid(H + (x * 2.2, -0.6, -1.0), (1.8, 2.8, 2.6), SCALE, k=0.7, axes=((1, 0, 0), unit((0, -1, -0.5))))
        limb(sc, [hp_, kn, hk, fc], [2.0, 1.4, 0.95, 0.75], SCALE, k=0.4)
        sc.ellipsoid(fc, (0.9, 1.1, 0.5), SCALE, k=0.3)
        toes(sc, fc + (0, -0.3, -0.1), (x * 0.15, -1, 0), 3, 0.42, 1.5, 0.34, SCALE, CLAW, claw_len=1.0)
        sc.capsule(fc, fc + (x * 0.2, 1.4, -0.2), 0.3, 0.22, SCALE, k=0.1)  # hind toe
        claw(sc, fc + (x * 0.25, 1.6, -0.25), (0, 1, -0.3), 0.8, 0.18, CLAW)
    # neck snaking forward and down, the head low and hissing
    neck = bez([C + (0, -2.0, 1.4), (0, -7.6, 20.6), (-0.6, -10.5, 18.2), (-1.0, -12.6, 15.8)], 7)
    limb(sc, neck, [2.2, 1.95, 1.7, 1.5, 1.35, 1.25, 1.15], SCALE, k=0.5)
    for p in neck[1:-1]:  # throat plates
        q = hit(sc, p + (0, -1.2, -6), (0, 0.2, 1))
        if q is not None:
            sc.ellipsoid(q + (0, 0, 0.08), (1.0, 0.45, 0.25), BELLY, k=0.35, sharp=0.9)
    hd = unit((0.18, -1, -0.32))
    F = Frame(neck[-1] + hd * 1.6 + (0, 0, 0.2), hd, (0, 0, 1), 1.55)
    with sc.dense(1.6):
        jaws_head(sc, F, SCALE, length=2.9, width=0.78, height=0.72, gape=0.78, n_teeth=8, eye=EYE, eye_mat="gloss",
                  tooth_len=0.32, mouth=MOUTH)
        for x in (-1, 1):  # swept-back horn pair and a fan of cheek spines: lean, not the dragon's crown
            sc.chain([F(x * 0.45, -0.1, 0.65), F(x * 0.7, -1.2, 0.95), F(x * 0.8, -2.4, 0.85)],
                     [0.2 * F.s, 0.12 * F.s, 0.04 * F.s], CLAW, k=0.06, sharp=0.97, mat="satin")
            for i, (y, z) in enumerate(((0.0, -0.1), (-0.3, -0.45), (-0.5, 0.25))):
                sc.capsule(F(x * 0.75, y, z), F(x * (1.35 - 0.1 * i), y - 0.9, z + 0.1), 0.09 * F.s, 0.02 * F.s,
                           BONE, k=0.05)
            q = sc.surface(F(x * 0.78, 0.55, 0.38) + F.d(x, 0.7, 0.25) * 3, -F.d(x, 0.7, 0.25))
            if q is not None:  # catchlight
                sc.point(q + F.d(0, 0.3, 0.6) * 0.06, "#fbf6e0", 1.0, mat="gloss")
        sc.chain([F(0, 0.5, -0.45), F(0, 1.4, -0.9), F(0.25, 2.1, -1.5)], [0.16, 0.13, 0.1], "#8a2a3a", k=0.06,
                 mat="gloss")  # tongue lolling from the gape
    # wing-arms: the left raised high, the right flung out wide and lower
    for x in (-1, 1):
        sh = C + (x * 2.3, 0.4, 1.9)
        if x > 0:
            el, wr = (6.8, 0.2, 23.4), (10.2, -3.0, 28.4)
            tips = [(18.4, -0.6, 33.0), (19.0, 4.6, 27.2), (15.6, 8.2, 21.0), (10.6, 9.4, 16.6)]
        else:
            el, wr = (-7.6, -1.2, 21.4), (-12.6, -4.6, 23.2)
            tips = [(-21.8, -3.6, 26.0), (-22.0, 1.8, 20.8), (-18.4, 6.2, 16.4), (-12.2, 8.0, 13.8)]
        bat_wing(sc, sh, el, wr, tips, H + (x * 1.6, 0.6, 1.0), MEM, SCALE_DK, r=0.85, claw_col=CLAW)
    # tail: down the back of the boulder, round the left side and up into a scorpion arch
    tl = bez([H + (0, 2.6, 0.2), (0.4, 11.0, 10.4), (1.0, 13.5, 3.8), (8.0, 13.2, 3.6), (14.5, 4.5, 3.6),
              (13.2, -3.0, 6.0), (11.6, -6.0, 13.0), (9.0, -3.6, 16.6)], 18)
    tl[:, 2] = np.maximum(tl[:, 2], 3.8)
    rad = np.interp(np.arange(18), [0, 4, 10, 17], [2.3, 1.5, 0.9, 0.55])
    limb(sc, tl, rad, SCALE, k=0.4)
    path = list(neck[::-1]) + [C + (0, 0, 2.5), M + (0, 0, 2.4), H + (0, 0, 2.4)] + list(tl[:6])
    spines(sc, path, CLAW, lambda i: 0.9 if i < 7 else 0.7, 0.32)
    end, dd = tl[-1], unit(tl[-1] - tl[-2])
    side = unit(np.cross(dd, (1, 0, 0)))
    bulb = end + dd * 0.9
    sc.ellipsoid(bulb, (1.0, 1.4, 1.0), STING, axes=(side, dd), k=0.3)  # venom gland
    up_ = unit(np.cross(side, dd))
    sting = [bulb + dd * 1.0, bulb + dd * 2.2 + up_ * 0.2, bulb + dd * 3.0 - up_ * 0.6, bulb + dd * 3.2 - up_ * 1.5]
    sc.chain(sting, [0.55, 0.38, 0.22, 0.1], STING, k=0.08, sharp=1.0, mat="gloss")
    for t, s_ in ((0.45, 1), (0.6, -1), (0.75, 1)):  # barbs raked back along the sting
        p = sting[1] + (sting[2] - sting[1]) * t
        sc.capsule(p, p + side * s_ * 0.7 - dd * 0.5 + up_ * 0.15, 0.14, 0.05, STING, k=0.03, sharp=1.0, mat="gloss")
    sc.sphere(sting[-1] - up_ * 0.15, 0.2, VENOM, k=0.05, mat="glow")
    return _beast_fig({"head": F(0, 0.8, 0)})


# ---------------------------------------------------------------- griffin
def eagle_head(sc, F, feath, beak, eye, gape=0.5, crest=None, cere=None):
    """Eagle head in frame F: heavy brow, deep-set glossy eye with a catchlight, hooked beak open by `gape`."""
    s = F.s
    crest = crest or feath
    sc.ellipsoid(F(0, 0, 0.05), (0.92 * s, 1.15 * s, 0.9 * s), feath, axes=(F.r, F.f), k=0.3 * s)
    sc.ellipsoid(F(0, 0.55, -0.25), (0.7 * s, 0.7 * s, 0.6 * s), feath, axes=(F.r, F.f), k=0.3 * s)  # cheeks
    sc.ellipsoid(F(0, 1.0, 0.0), (0.42 * s, 0.32 * s, 0.32 * s), cere or beak, axes=(F.r, F.f), k=0.12 * s)  # cere
    sc.chain([F(0, 0.95, 0.05), F(0, 1.65, 0.02), F(0, 2.2, -0.32), F(0, 2.28, -0.85)],
             [0.42 * s, 0.32 * s, 0.17 * s, 0.05 * s], beak, k=0.12 * s, sharp=0.97, mat="gloss")
    hinge = F(0, 0.75, -0.42)
    jd = unit(F.f * np.cos(gape) - F.u * np.sin(gape))
    sc.chain([hinge, hinge + jd * 0.8 * s, hinge + jd * 1.45 * s], [0.3 * s, 0.22 * s, 0.07 * s], beak, k=0.1 * s,
             sharp=0.97, mat="gloss")
    sc.ellipsoid(F(0, 1.25, -0.45), (0.24 * s, 0.55 * s, 0.22 * s), MOUTH, axes=(F.r, F.f), k=0.08 * s)
    sc.capsule(F(0, 1.0, -0.5), hinge + jd * 1.0 * s + F.u * 0.12 * s, 0.1 * s, 0.07 * s, "#b04a58", k=0.05)  # tongue
    for x in (-1, 1):
        sc.capsule(F(x * 0.38, 0.45, 0.55), F(x * 0.62, 1.0, 0.3), 0.2 * s, 0.13 * s, feath, k=0.12 * s)  # brow
        sc.sphere(F(x * 0.2, 1.25, 0.08), 0.05 * s, None, op="s", k=0.02)  # nostrils
        out = F.d(x, 0.55, 0.1)
        socket_eye(sc, F(x * 0.62, 0.7, 0.14), 0.19 * s, eye, out=out, mat="gloss")
        q = sc.surface(F(x * 0.62, 0.7, 0.14) + out * 3, -out)
        if q is not None:
            sc.point(q - out * 0.02 + F.d(0, 0.2, 1) * 0.05, "#0a0806", 1.0, mat="gloss")  # pupil
            sc.point(q + F.d(0, 0.4, 1) * 0.09, "#fbf8ec", 1.0, mat="gloss")  # catchlight
    for i, a in enumerate(np.linspace(-0.9, 0.9, 7)):  # hackles raised at the back of the head
        r0 = F(np.sin(a) * 0.6, -0.5, 0.55 - 0.3 * abs(a))
        d = F.d(np.sin(a) * 0.5, -1, 0.55 - 0.2 * abs(a))
        sc.ellipsoid(r0 + d * 0.6 * s, (0.75 * s, 0.22 * s, 0.07 * s + 0.05), crest, axes=(d, F.r), k=0.1)


def griffin(sc):
    """Griffin rearing on a ruin: one eagle foreleg gripping a broken column drum, the other raised, talons open;
    lion haunches bunched, tail lashing, wings raised, head turned to scream at the viewer."""
    FEATH, FEATH_DK, HEAD, FUR, FUR_DK, BEAK, LEG, TALON, EYE = (
        "#5a3e26", "#3a2818", "#a87c46", "#b48c58", "#6a4a2e", "#d4aa3a", "#c8a24a", "#1e1a16", "#e08a1a")
    STONE = "#9a948a"
    std_material(sc)
    sc.material("satin", FEATH, FEATH_DK, HEAD, FUR, FUR_DK, LEG); sc.material("gloss", BEAK, EYE)
    sc.material("matte", STONE)
    sc.texture((0.04, 9.0, 1), FUR, FUR_DK)
    base(sc, ground="#6a6450", radius=16, rock="#8a8478",
         rocks=[(9, -9, 1.6, 1.3, 0.7), (-11, 8, 1.4, 1.1, 0.6)], tufts=[(10, 6, 6, 1.3), (-12, -2, 4, 1.0)],
         grass="#6a7a3a")
    # a broken column drum (figure: it shapes the silhouette) and a fallen fluted block (base)
    dc = np.array([-3.4, -8.6, 5.4])
    sc.cylinder(dc, (0.06, 0, 1), 3.4, 2.6, 0.25, STONE, k=0.1, noise=(0.08, 3, 0))
    for a in np.linspace(0, 2 * np.pi, 14, endpoint=False):  # flutes
        p = dc + np.array([np.cos(a) * 3.45, np.sin(a) * 3.45, 0])
        sc.capsule(p - (0, 0, 2.3), p + (0, 0, 2.3), 0.22, None, None, op="s", k=0.05)
    sc.ellipsoid(dc + (1.6, -1.8, 2.8), (1.6, 1.3, 0.9), None, op="s", k=0.3)  # a broken bite out of the rim
    with sc.part("base"):
        sc.box((8.2, 5.0, 4.0), (2.4, 1.6, 1.3), 0.4, shade(STONE, 0.92), axes=(unit((1, 0.4, 0)), unit((-0.4, 1, 0))), k=0.1, noise=(0.06, 3, 0))
    # body: feathered breast, lion barrel and haunches, pitched up at the front
    C, M, H = np.array([0, -3.6, 13.4]), np.array([0, 0.6, 11.7]), np.array([0, 4.6, 10.6])
    pitch = unit((0, 1, -0.3))
    sc.ellipsoid(M, (2.9, 3.9, 2.9), FUR, k=0.9, axes=((1, 0, 0), pitch))
    sc.ellipsoid(H, (3.0, 3.2, 3.0), FUR, k=0.8)
    sc.ellipsoid(C, (3.1, 3.2, 3.5), FEATH, k=0.8, axes=((1, 0, 0), pitch))
    # hind legs: lion, crouched to spring
    for x in (-1, 1):
        sc.ellipsoid(H + (x * 2.2, 0.2, -0.8), (1.7, 2.7, 3.0), FUR, k=0.7, axes=((1, 0, 0), unit((0, -1, -0.6))))
        hp_ = H + (x * 2.5, 0.2, -1.2)
        kn, hk, pw = np.array([x * 3.3, 1.8, 7.2]), np.array([x * 3.1, 7.8, 5.6]), np.array([x * 3.0, 6.2, 3.8])
        limb(sc, [hp_, kn, hk, pw], [2.0, 1.4, 0.95, 0.85], FUR, k=0.4)
        sc.ellipsoid(pw + (0, -0.4, 0), (1.15, 1.45, 0.7), FUR, k=0.4)
        for tx in (-0.6, -0.2, 0.2, 0.6):
            tp = pw + np.array([tx * 1.5, -1.5 + 0.3 * abs(tx), -0.1])
            sc.sphere(tp, 0.42, FUR, k=0.2)
            claw(sc, tp + (0, -0.35, 0), (0, -1, -0.3), 0.55, 0.15, TALON)
    # forelegs: eagle; the right grips the drum, the left is raised and clawing
    for x in (-1, 1):
        sh = C + (x * 2.4, -0.5, -1.6)
        if x < 0:
            kn, an, ft, fwd, lift = (-3.6, -4.8, 9.6), (-3.7, -7.2, 9.6), (-3.6, -8.6, 8.85), (0.1, -1, 0), 0.0
        else:
            kn, an, ft, fwd, lift = (3.9, -6.2, 11.4), (4.3, -8.4, 13.2), (4.3, -9.4, 14.4), (0.15, -1, 0.7), 0.25
        kn, an, ft = (np.asarray(p, float) for p in (kn, an, ft))
        limb(sc, [sh, kn], [1.7, 1.15], FEATH, k=0.4)
        for i in range(5):  # feathered "trousers" down to the ankle
            t = i / 4
            p = sh + (kn - sh) * t
            sc.ellipsoid(p + unit(an - kn) * 0.6, (0.55, 1.2 - 0.12 * i, 0.12 + 0.05), FEATH if i % 2 else FEATH_DK,
                         axes=((x, 0.2, 0), unit(an - kn)), k=0.2)
        limb(sc, [kn, an, ft], [0.8, 0.6, 0.55], LEG, k=0.25, noise=(0.03, 10, 2))
        bird_foot(sc, ft, fwd, LEG, TALON, n=3, spread=0.5 if x < 0 else 0.75, length=1.6, r=0.36,
                  curl=0.3 if x < 0 else 0.4, lift=lift)  # planted talons stay on top of the stone
    # feathered neck stretched up, the head turned on the viewer
    neck = [C + (0, -1.2, 1.4), np.array([0.1, -6.2, 17.4]), np.array([0.3, -7.0, 19.4])]
    limb(sc, neck, [2.5, 1.9, 1.6], HEAD, k=0.6)
    hd = unit((-0.35, -1, 0.28))
    F = Frame(neck[-1] + hd * 1.0 + (0, 0, 0.5), hd, (0.1, 0.15, 1), 1.45)
    with sc.dense(1.6):
        eagle_head(sc, F, HEAD, BEAK, EYE, gape=0.55, crest=HEAD)
    # shingled feathers: breast and shoulders, then the neck ruff over them
    plumage(sc, C + (0, -2.4, 1.6), M + (0, -1.5, 0.2), 6, np.linspace(-2.6, 2.6, 11), [FEATH, FEATH_DK], 0.85,
            (0, 1, -0.6), seed=1)
    plumage(sc, neck[0], neck[2] + (0, 0.5, -0.8), 5, np.linspace(0, 2 * np.pi, 12, endpoint=False), [HEAD],
            0.75, (0, 0.6, -1), seed=2)
    # wings raised, the left higher; each grows from the shoulders over the breast feathers
    for x, out, up, span in ((-1, (-1, 0.35, 0.55), (0, 0.55, 1), 17.0), (1, (1, 0.3, 0.85), (0, 0.6, 1), 16.0)):
        root = C + (x * 2.0, 1.6, 2.2)
        sc.ellipsoid(root + (x * 0.2, 0, -0.5), (1.4, 1.8, 1.4), FEATH, k=0.5)
        feather_wing(sc, root, out, up, span, FEATH, tip=FEATH_DK)
    # lion tail lashing round, dark tuft
    pts = tail(sc, H + (0, 2.8, 0.6), (0.4, 1, 0.1), 13.0, 0.6, FUR, droop=0.45, curl=-1.6, n=14)
    d = unit(pts[-1] - pts[-2])
    sc.ellipsoid(pts[-1] + d * 0.7, (0.75, 1.3, 0.75), FUR_DK, axes=(np.cross(d, (0, 0, 1)), d), k=0.3,
                 noise=(0.06, 8, 1))
    return _beast_fig({"head": F(0, 0.7, 0)})


# ---------------------------------------------------------------- harpy
def harpy(sc):
    """Harpy crouched on a dead stump, talons hooked over its edge, wing-arms flung wide, leaning out to shriek;
    wild matted mane, feathered from the breast down, scaly bird legs."""
    SKIN, FEATH, FEATH_LT, FEATH_DK, LEG, TALON, HAIR, EYE, BARK, BARK_DK = (
        "#c89a7c", "#5e4632", "#8c7458", "#2e2219", "#a8925e", "#1c1814", "#2a1d16", "#c8a018", "#5a4c3e", "#3a3028")
    std_material(sc)
    sc.material("satin", FEATH, FEATH_LT, FEATH_DK, LEG); sc.material("matte", BARK, BARK_DK)
    sc.texture((0.04, 9.0, 1), FEATH, FEATH_LT, FEATH_DK)
    base(sc, ground="#55503e", radius=12.5, rock="#6e685c", rocks=[(8, 6, 1.4, 1.1, 0.6), (-9, -6, 1.1, 0.9, 0.5)],
         tufts=[(-8, 6, 5, 1.2), (7, -8, 4, 1.0)], grass="#5e6a34")
    # dead stump and its roots: the perch shapes the silhouette, so it is figure, not base
    sc.cone(0, 0.8, 2.8, 9.2, 3.9, 2.9, BARK, folds=9, famp=0.35, expo=2.4, squash=1.05, k=0.3,
            noise=(0.06, 5, 1))
    sc.cylinder((0, 0.8, 9.0), (0.05, -0.08, 1), 2.85, 0.25, 0.2, "#8a7458", k=0.15)  # weathered cut top
    sc.torus((0, 0.8, 9.2), (0.05, -0.08, 1), 1.4, 0.06, colour="#6a5a44", k=0.03)  # growth ring
    for a in np.linspace(0.3, 2 * np.pi + 0.3, 5, endpoint=False):
        d = np.array([np.cos(a), np.sin(a), 0])
        sc.chain([np.array([0, 0.8, 4.6]) + d * 2.6, np.array([0, 0.8, 3.2]) + d * 4.4, np.array([0, 0.8, 2.9]) + d * 5.6],
                 [0.9, 0.55, 0.25], BARK_DK, k=0.4, noise=(0.05, 5, 1))
    with sc.part("base"):  # a picked bone at its foot (flat ground dressing)
        sc.capsule((-6.0, -3.5, 3.2), (-3.8, -5.6, 3.3), 0.28, 0.22, "#d8cfbc", k=0.05)  # a picked bone
        sc.sphere((-6.1, -3.4, 3.3), 0.42, "#d8cfbc", k=0.1)
    LIFT = 1.0  # sits high on long bird legs, not squatting on the stump
    f = Figure(sc, SKIN, build="slim", female=True, lean=0.38, drop=LIFT, head_turn=-0.2, head_tilt=-0.42,
               twist=0.18, eye=EYE, lips="#8a4a46")
    # long bird legs folded in a Z: the knees jut forward and out past the breast, the heels kick back, and the
    # scaly shanks run down to talons hooked over the stump's front edge
    for sd, (dk, dh, foot, fdir) in ((R, ((-1.6, -4.7, -0.7), (0.8, 5.5, -3.1), (-1.4, -1.0, 9.6), (-0.15, -1, 0))),
                                     (L, ((1.7, -4.3, -0.6), (-0.7, 5.7, -3.1), (1.6, 0.2, 9.6), (0.3, -1, 0)))):
        hip = f.J["hip" + sd]
        kn = hip + np.array(dk)
        hl = kn + np.array(dh)
        ft = np.asarray(foot, float)
        sc.capsule(hip, kn, 1.4, 1.0, FEATH, k=0.4)
        sc.sphere(kn, 1.02, FEATH, k=0.3)  # a rounded knee that reads in silhouette
        sc.capsule(kn, hl, 0.95, 0.5, FEATH, k=0.3)
        sc.sphere(hl, 0.5, LEG, k=0.15)  # bony heel joint
        sc.chain([hl, ft], [0.44, 0.36], LEG, k=0.15, noise=(0.04, 10, 2))
        feather_tuft(sc, hl + (0, -0.3, 0.6), [(sgn_ * 0.3, 0.3 * sgn_, -1) for sgn_ in (-1, 0, 1)], 1.3, 0.35,
                     [FEATH_LT, FEATH])  # feathered "trouser" fringe at the heel
        bird_foot(sc, ft, fdir, LEG, TALON, n=3, spread=0.5, length=1.4, r=0.3, curl=0.9)
    f.torso(chest=True)
    # breast and belly feathers, shingled up to just over the bust; hip plumage and a fanned tail
    for z in np.arange(14.6, 23.1, 0.6):
        w = 2.8 if z < 21.0 else 2.5
        for x in np.linspace(-w, w, 9 if z < 21.0 else 8):
            x += 0.2 * ((round(z / 0.62)) % 2)
            p0, p1 = f.t(x, -6, z), f.t(x, 0, z)
            d = unit(p1 - p0)
            q = sc.surface(p0, d, reach=8)
            if q is None:
                continue
            n_ = -d
            dn = unit(np.array([0, 0, -1.0]) - n_ * (-n_[2]))
            col = FEATH_LT if z > 21.6 else (FEATH if int(round(z / 0.62 + x)) % 3 else FEATH_DK)
            sz = 0.6 if z > 21.6 else 0.7
            sc.ellipsoid(q + n_ * 0.07 + dn * sz * 0.4, (sz, sz * 0.7, 0.13), col, axes=(dn, np.cross(n_, dn)), k=0.08,
                         sharp=0.9)
    pv = f.J["pelvis"]
    plumage(sc, pv + (0, 0, 1.8), pv + (0, 0, -1.2), 4, np.linspace(0, 2 * np.pi, 13, endpoint=False),
            [FEATH, FEATH_DK, FEATH_LT], 0.9, (0, 0.2, -1), seed=3)
    rump = f.t(0, 1.6, 15.4)
    feather_tuft(sc, rump, [(a * 0.45, 1, -0.75 - 0.15 * abs(a)) for a in np.linspace(-1, 1, 7)],
                 [4.8, 5.4, 5.8, 6.0, 5.8, 5.4, 4.8], 0.55, [FEATH_DK, FEATH, FEATH_DK, FEATH_LT])
    # wing-arms: the right flung up and out, the left swept wide and back
    for sd, out, up, span in ((R, (-1, 0.15, 0.85), (0, 0.45, 1), 13.0), (L, (1, 0.45, 0.4), (0, 0.4, 1), 12.0)):
        root = f.J["shoulder" + sd]
        sc.ellipsoid(root + (0, 0.2, 0), (1.1, 1.0, 0.95), SKIN, k=0.5)  # shoulder cap of skin
        feather_wing(sc, root, out, up, span, FEATH, tip=FEATH_DK)
        o, u_ = unit(out), unit(up)
        u_ = unit(u_ - o * np.dot(u_, o))
        bend = root + o * span * 0.42 + u_ * span * 0.25
        for i, a in enumerate((-0.5, 0.0, 0.5)):  # three hooked fingers at the wing's bend
            d = unit(-u_ * 0.3 + np.array([0, -1, 0]) + o * a * 0.6)
            sc.chain([bend, bend + d * 1.0], [0.3, 0.22], LEG, k=0.1)
            claw(sc, bend + d * 1.0, d, 1.0, 0.18, TALON, curl=0.6)
        sc.ellipsoid(root + o * 1.4 + u_ * 0.6, (1.6, 1.1, 0.9), FEATH_LT, axes=(o, u_), k=0.4)  # shoulder coverts
    # head: shrieking, brows knotted, a wild mane flung back
    with sc.dense(2.0):
        f.head(ears=False)
        hc = f.J["head"]
        fw, hx = unit(f.hp(0, -1, 0) - hc), unit(f.hp(1, 0, 0) - hc)
        sc.ellipsoid(f.hp(0, -1.62, -1.12), (0.46, 0.5, 0.52), None, axes=(hx, fw), op="s", k=0.06)
        sc.ellipsoid(f.hp(0, -1.2, -1.12), (0.42, 0.3, 0.46), MOUTH, axes=(hx, fw), k=0.05)
        for s_ in (-1, 1):  # small hooked fangs at the corners, brows drawn down in fury
            sc.capsule(f.hp(s_ * 0.28, -1.5, -0.72), f.hp(s_ * 0.25, -1.55, -0.98), 0.07, 0.03, "#ece4cf", k=0.02,
                       sharp=1.0, mat="gloss")
            sc.capsule(f.hp(s_ * 0.24, -1.6, 0.38), f.hp(s_ * 0.95, -1.4, 0.64), 0.08, 0.05, HAIR, k=0.05,
                       sharp=0.97)
    f.hair("short", HAIR, 1.0)
    rng = np.random.default_rng(7)
    with sc.detail(0.15):
        for i, x in enumerate(np.linspace(-1.1, 1.1, 6)):  # matted hanks down the back (world-down, not head-down)
            p1 = f.hp(x, 1.2, 0.3)
            p2 = f.hp(x * 1.1, 1.6, -0.9)
            sc.chain([p1, p2, p2 + np.array([x * 0.4, 1.2, -2.2]), p2 + np.array([x * 0.7, 2.4, -4.4 - 0.4 * (i % 2)])],
                     [0.55, 0.5, 0.38, 0.14], HAIR, k=0.3, noise=(0.05, 9, 1), sharp=0.97)
        for i in range(13):  # wild locks flaring back and out
            a = -2.3 + 4.6 * i / 12
            r0 = f.hp(np.sin(a) * 1.3, 0.3 + 0.5 * np.cos(a) ** 2, 0.7 + 0.8 * np.cos(a))
            d = unit(f.hp(np.sin(a) * 1.4, 1.6, 0.2 + 0.6 * np.cos(a)) - hc)
            ln = rng.uniform(3.5, 5.5)
            side = unit(np.cross(d, (0, 0, 1)))
            w = rng.uniform(-0.5, 0.5)
            pts = [r0, r0 + d * ln * 0.35 + side * w, r0 + d * ln * 0.7 - side * w * 0.6 + (0, 0, -0.3),
                   r0 + d * ln + side * w * 0.8 + (0, 0, -0.8)]
            sc.chain(pts, [0.5, 0.42, 0.28, 0.12], HAIR, k=0.25, noise=(0.05, 9, 1), sharp=0.97)
    return f


# ---------------------------------------------------------------- wagon
def wagon(sc):
    """A four-wheeled farm wagon, empty of horse and driver: a canvas tilt on hoops over the back, barrels, sacks
    and a crate up front, the bench empty and the shafts resting on the ground."""
    std_material(sc)
    WOOD, WOOD_DK, IRON, CANVAS, ROPE, SACK, BARREL, HOOP = (
        "#8a6440", "#5a3e26", "#3e3a36", "#d6ccae", "#b8a078", "#a88f66", "#7a5232", "#4a4440")
    sc.material("satin", WOOD, WOOD_DK, BARREL); sc.material("metal", IRON, HOOP)
    sc.material("matte", CANVAS, ROPE, SACK)
    Y = np.array([0, 1.0, 0])

    def wheel(c, r, n):
        c = np.asarray(c, float)
        s = np.sign(c[0])
        sc.cylinder(c, X, r - 0.12, 0.42, 0.12, WOOD_DK, k=0.05)          # felloe
        sc.cylinder(c, X, r, 0.33, 0.08, IRON, k=0.03, sharp=1.0)          # iron tyre
        sc.cylinder(c, X, r - 0.8, 0.9, 0.05, None, op="s", k=0.03)
        sc.cylinder(c + X * s * 0.15, X, 0.85, 0.75, 0.25, WOOD_DK, k=0.05)  # hub
        sc.cylinder(c + X * s * 0.95, X, 0.5, 0.15, 0.06, IRON, k=0.03)    # hub cap
        for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
            d = np.array([0, np.cos(a), np.sin(a)])
            sc.capsule(c + d * 0.6 + X * s * 0.25, c + d * (r - 0.5), 0.22, 0.16, WOOD, k=0.04)  # dished spokes
        for a in np.linspace(0.3, 2 * np.pi + 0.3, 6, endpoint=False):  # felloe joints
            d = np.array([0, np.cos(a), np.sin(a)])
            sc.box(c + d * (r - 0.45) + X * s * 0.43, (0.04, 0.12, 0.3), 0.02, IRON, axes=(X, np.cross(X, d)), k=0.02)

    for x in (-5.3, 5.3):
        wheel((x, 7.4, 4.1), 4.2, 12)
    for x in (-5.0, 5.0):
        wheel((x, -7.0, 3.05), 3.15, 10)
    # running gear: axles, axle beds, bolsters and the reach pole between them
    sc.capsule((-5.8, 7.4, 4.1), (5.8, 7.4, 4.1), 0.42, None, IRON, k=0.03)
    sc.capsule((-5.5, -7.0, 3.05), (5.5, -7.0, 3.05), 0.38, None, IRON, k=0.03)
    sc.box((0, 7.4, 4.85), (4.6, 0.6, 0.75), 0.12, WOOD_DK, k=0.05)
    sc.box((0, -7.0, 3.6), (4.3, 0.55, 0.6), 0.12, WOOD_DK, k=0.05)
    sc.box((0, -7.0, 4.75), (3.7, 0.6, 0.75), 0.12, WOOD, k=0.05)              # front bolster on its kingpin
    sc.cylinder((0, -7.0, 4.15), (0, 0, 1), 0.9, 0.2, 0.05, IRON, k=0.03)       # turntable plate
    sc.box((0, 0.2, 4.55), (0.42, 7.6, 0.4), 0.1, WOOD_DK, k=0.05)              # reach pole
    for sx in (-1, 1):  # hounds bracing the rear axle
        sc.capsule((sx * 3.2, 7.4, 4.6), (sx * 0.3, 2.6, 4.6), 0.28, None, WOOD_DK, k=0.05)
    # the bed: floor, plank sides with seams, stakes, rails, headboard and tailboard
    sc.box((0, 0.5, 5.85), (3.95, 10.2, 0.3), 0.08, WOOD, k=0.05)
    for x in (-3.75, 3.75):
        sc.box((x, 0.5, 7.25), (0.22, 10.2, 1.45), 0.06, WOOD, k=0.04, noise=(0.02, 6, 1))
        for z in (6.75, 7.75):
            sc.capsule((x * 1.06, -9.6, z), (x * 1.06, 10.6, z), 0.07, None, None, op="s", k=0.02)
        for y in (-8.6, -4.0, 0.6, 5.2, 9.8):
            sc.box((x * 1.07, y, 7.0), (0.18, 0.26, 1.75), 0.05, WOOD_DK, k=0.03)
            sc.box((x * 1.1, y, 6.0), (0.12, 0.3, 0.3), 0.04, IRON, k=0.02)    # stake pocket
        sc.box((x * 1.02, 0.5, 8.72), (0.36, 10.35, 0.17), 0.05, WOOD_DK, k=0.03)  # top rail
    sc.box((0, -9.55, 7.7), (3.95, 0.22, 1.85), 0.06, WOOD, k=0.04)          # headboard
    sc.box((0, 10.55, 7.1), (3.95, 0.22, 1.25), 0.06, WOOD, k=0.04)          # tailboard
    for x in (-3.0, 3.0):
        sc.chain([(x, 10.6, 8.3), (x * 1.08, 10.9, 7.6), (x * 1.16, 10.5, 8.5)], [0.1, 0.1, 0.1], IRON, k=0.02)
    # empty bench, its footboard sloping down over the front axle
    sc.box((0, -8.5, 10.0), (3.7, 0.95, 0.2), 0.08, WOOD, k=0.04)
    for x in (-3.3, 3.3):
        sc.box((x, -8.5, 9.1), (0.2, 0.5, 0.8), 0.05, WOOD_DK, k=0.03)
        sc.capsule((x, -8.0, 10.2), (x, -7.6, 11.4), 0.13, None, IRON, k=0.02)  # seat irons
    sc.box((0, -7.75, 11.45), (3.4, 0.15, 0.35), 0.05, WOOD_DK, k=0.03)       # backrest rail
    sc.box((0, -10.4, 6.6), (3.5, 1.1, 0.15), 0.05, WOOD, axes=(X, unit((0, 1, 0.45))), k=0.03)
    for x in (-3.4, 3.4):
        sc.capsule((x, -9.6, 7.0), (x, -11.0, 5.9), 0.12, None, IRON, k=0.02)
    # canvas tilt on bent hoops over the back two thirds, open at the front, laced shut behind
    cc = np.array([0, 4.15, 8.55])
    sc.cylinder(cc, Y, 4.2, 6.35, 0.3, CANVAS, shell=0.17, k=0.1, noise=(0.07, 2.5, 0),
                clip=((0, 0, -1), cc), clip2=((0, -1, 0), (0, -2.15, 0)), clipk=0.05)
    with sc.detail(0.25):  # paint the inside of the tilt canvas too (seen through the open front)
        for y in np.arange(-2.1, 10.4, 0.25):
            for a in np.linspace(0.08, np.pi - 0.08, 50):
                sc.point(cc + np.array([4.04 * np.cos(a), y - cc[1], 4.04 * np.sin(a)]), CANVAS, 0.9)
    for y in (-2.0, 1.4, 4.8, 8.2):
        sc.torus((0, y, 8.55), Y, 4.32, 0.17, colour=WOOD_DK, k=0.04, clip=((0, 0, -1), (0, 0, 8.45)), clipk=0.03)
    for y in (-0.3, 3.1, 6.5, 9.6):  # ropes lashing the tilt down to the stakes
        for x in (-1, 1):
            sc.chain([(x * 4.32, y, 9.3), (x * 4.15, y + 0.35, 8.7)], [0.09, 0.09], ROPE, k=0.03)
    sc.torus((0, 10.55, 10.9), Y, 1.4, 0.16, colour=ROPE, k=0.05)            # drawstring pucker at the back
    sc.capsule((0, 10.6, 9.5), (0, 10.6, 12.4), 0.07, None, ROPE, k=0.02)
    # cargo up front: barrels, sacks, a crate, a coil of rope
    with sc.tag("cargo"):
        for c, ax_, h in (((-2.0, -7.0, 7.75), (0, 0, 1), 1.55), ((1.9, -3.6, 7.35), (1, 0.15, 0), 1.45)):
            c, ax_ = np.asarray(c, float), unit(ax_)
            sc.cylinder(c, ax_, 1.3, h, 0.35, BARREL, k=0.1, noise=(0.02, 8, 1))
            sc.ellipsoid(c, (1.42, 1.42, 1.42) if ax_[2] else (1.0, 1.42, 1.42), BARREL, k=0.5,
                         axes=(ax_, perp_frame(ax_)[0]))  # the bulge
            for t in (-0.82, -0.3, 0.3, 0.82):
                rr = 1.36 if abs(t) < 0.5 else 1.28
                sc.torus(c + ax_ * h * t, ax_, rr, 0.1, colour=HOOP, k=0.03)
        sc.cylinder((-2.0, -7.0, 9.33), (0, 0, 1), 1.1, 0.06, 0.04, WOOD_DK, k=0.03)  # barrel head
        for c, rad in (((1.6, -7.4, 7.05), (1.3, 0.95, 0.9)), ((2.2, -6.0, 7.8), (1.1, 0.85, 0.8)),
                       ((-1.3, -4.6, 6.9), (1.2, 0.9, 0.8))):
            sc.ellipsoid(c, rad, SACK, k=0.3, noise=(0.05, 5, 0))
            sc.torus(np.asarray(c) + (rad[0] * 0.72, 0, 0.1), X, 0.32, 0.1, colour=ROPE, k=0.04)  # tied neck
        sc.box((-2.1, -3.2, 7.3), (1.15, 1.05, 1.15), 0.12, WOOD, k=0.05, axes=(unit((1, 0.2, 0)), unit((-0.2, 1, 0))))
        for z in (6.7, 7.9):
            sc.capsule((-3.25, -3.4, z), (-0.95, -2.95, z), 0.06, None, None, op="s", k=0.02)
        sc.torus((1.4, -1.3, 6.45), (0, 0, 1), 0.9, 0.3, colour=ROPE, k=0.1)       # coiled rope
    # shafts resting on the ground, a crossbar between them
    for x in (-1, 1):
        a, b = np.array([x * 2.5, -7.0, 3.7]), np.array([x * 3.0, -22.5, 0.25])
        sc.capsule(a, b, 0.4, 0.3, WOOD, k=0.05, noise=(0.02, 6, 1))
        sc.torus(a + (b - a) * 0.97, unit(b - a), 0.32, 0.08, colour=IRON, k=0.02)  # iron ferrule
        sc.torus(a + (b - a) * 0.55, unit(b - a), 0.36, 0.08, colour=IRON, k=0.02)  # tug stop
        sc.box((x * 2.5, -7.0, 3.7), (0.3, 0.6, 0.3), 0.05, IRON, k=0.02)          # shaft hinge
    t = (9.8 - 7.0) / 15.5
    sc.capsule((-2.5 - 0.5 * t, -9.8, 3.7 - 3.45 * t), (2.5 + 0.5 * t, -9.8, 3.7 - 3.45 * t), 0.28, None, WOOD_DK, k=0.05)
    # odds and ends: a bucket under the back axle, a lantern on the headboard, the brake lever
    sc.capsule((-1.8, 7.4, 4.5), (-1.8, 7.9, 2.9), 0.06, None, IRON, k=0.02)
    sc.cylinder((-1.8, 7.9, 2.2), (0, 0, 1), 0.75, 0.65, 0.15, WOOD_DK, k=0.05)
    sc.torus((-1.8, 7.9, 2.5), (0, 0, 1), 0.78, 0.07, colour=IRON, k=0.02)
    sc.capsule((3.8, -9.8, 9.2), (4.3, -9.8, 9.8), 0.07, None, IRON, k=0.02)
    sc.box((4.35, -9.8, 9.2), (0.35, 0.35, 0.5), 0.1, IRON, k=0.03)
    sc.sphere((4.35, -9.8, 9.2), 0.28, "#ff9a3a", k=0.03, mat="glow")
    sc.capsule((4.3, 4.0, 5.6), (4.5, 1.2, 10.4), 0.18, 0.14, WOOD_DK, k=0.03)  # brake lever
    sc.box((4.4, 5.6, 5.0), (0.25, 0.9, 0.3), 0.05, WOOD_DK, k=0.03)
    ground_cut(sc)
    return _beast_fig({"head": np.array([0, -8.5, 10.5])})


SKYBORNE = {"wyvern": wyvern, "griffin": griffin, "harpy": harpy, "wagon": _mk(wagon, s=1.5)}
