"""Bards: one musician per army, in that army's uniform and palette, with a heroically oversized instrument.
  lg_bard   Legion piper: tartan bag under the left arm, three drones over the shoulder, chanter in both hands
  sq_bard   Squad keytar player: armoured keytar with a glowing keybed, slung on a strap
  rd_bard   raider guitarist: black electric guitar painted with flames, skull ornaments, spiked headstock, an
            amp strapped to his back
  ma_bard   marine with a curved brass war horn wrapped in camo tape, bell raised to the sky
  ma_bard_b marine sat on an ammo crate making music live: lap synth, boombox, step sequencer, and a cabled
            handheld console running a chip-music tracker
  ct_bard   cultist with a bone lyre: horn arms, a skull sound box, a bone yoke and gut strings
  fmr_bard  fern soldier playing a bone flute held sideways to the helm's mouth, leaves curling off its end
Built from each army's own body and kit helpers (see specialists.py for the pattern)."""
import numpy as np

from body import Figure, base, base_part, sgn, R, L
from scene import unit, perp_frame, shade
from squad import (P, soldier as sq_soldier, kit as sq_kit, helmet as sq_helmet, gear as sq_gear, place_hand,
                   STAND, WIDE)
import legion as lg
import raiders as rd
import marines as mr
import cultists as ct
import fae

BONE, BONE_DK, SOCKET = "#ddd2b8", "#b5a786", "#1c1412"


def rot(f, v):
    """Turn a torso-frame direction by the figure's twist."""
    c, s_ = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])


def ortho(a, b):
    """b made perpendicular to a, unit length."""
    a = unit(a)
    return unit(np.asarray(b, float) - a * np.dot(b, a))


def grip(f, side, g, d, hint, pole=None, style="grip"):
    """Close a hand round a shaft along d at g, palm facing roughly hint."""
    rd.hold_shaft(f, side, g, d, hint, pole=pole, style=style)


def bez(p0, p1, p2, p3, t):
    s = 1 - t
    return s ** 3 * p0 + 3 * s * s * t * p1 + 3 * s * t * t * p2 + t ** 3 * p3


def skull(sc, c, fwd, up, s=1.0, bone=BONE, dark=SOCKET, third_eye=None):
    """A small skull: cranium, face, jaw, carved eye sockets painted dark, teeth line."""
    c = np.asarray(c, float)
    fwd = unit(fwd)
    up = ortho(fwd, up)
    side = np.cross(fwd, up)
    sc.ellipsoid(c + up * 0.15 * s, (0.9 * s, 1.0 * s, 0.88 * s), bone, axes=(side, fwd), k=0.1 * s, sharp=0.95)
    sc.ellipsoid(c - up * 0.5 * s + fwd * 0.3 * s, (0.62 * s, 0.6 * s, 0.45 * s), bone, axes=(side, fwd),
                 k=0.15 * s, sharp=0.95)
    sc.box(c - up * 0.92 * s + fwd * 0.32 * s, (0.48 * s, 0.4 * s, 0.22 * s), 0.12 * s, bone, axes=(side, fwd),
           k=0.1 * s, sharp=0.95)
    for x in (-1, 1):
        sc.sphere(c + fwd * 0.98 * s + side * x * 0.36 * s, 0.27 * s, None, op="s", k=0.05 * s)
    sc.sphere(c + fwd * 0.92 * s - up * 0.42 * s, 0.14 * s, None, op="s", k=0.03 * s)  # nose hole
    for x in (-1, 1):  # paint the socket floors
        for dx, dz in ((0, 0), (0.1, 0.08), (-0.1, 0.08), (0.08, -0.08), (-0.08, -0.08)):
            q = sc.surface(c + fwd * 3 * s + side * (x * 0.36 + dx) * s + up * dz * s, -fwd, reach=4 * s)
            if q is not None:
                sc.point(q, dark)
    q = sc.surface(c + fwd * 3 * s - up * 0.42 * s, -fwd, reach=4 * s)
    if q is not None:
        sc.point(q, dark)
    for x in np.linspace(-0.3, 0.3, 5):  # teeth gap line
        q = sc.surface(c + fwd * 3 * s + side * x * s - up * 0.82 * s, -fwd, reach=4 * s)
        if q is not None:
            sc.point(q, dark)
    if third_eye:
        q = sc.surface(c + fwd * 3 * s + up * 0.55 * s, -fwd, reach=4 * s)
        if q is not None:
            sc.ellipsoid(q, (0.14 * s, 0.1 * s, 0.24 * s), third_eye, axes=(side, fwd), k=0.02, mat="glow")


# ---------------------------------------------------------------- raiders: flame-painted electric guitar
FLAMES = ("#ffd23a", "#ff8a1a", "#d8361a")


def paint_flames(sc, base, along, across, fn, tongues, seed=0):
    """Painted flame tongues on a flat face: each rises from base along `along`, wiggling across, narrowing,
    yellow at the root to red at the tip. Probed onto the surface from the front (fn points out of the face)."""
    rng = np.random.default_rng(seed)
    with sc.detail(0.08):
        for x0, ln, w0 in tongues:
            ph = rng.uniform(0, 6)
            for t in np.arange(0, 1.0, 0.035):
                ctr = base + across * (x0 + 0.45 * np.sin(t * 4.5 + ph) * t) + along * (t * ln)
                w = w0 * (1 - t) ** 0.7 + 0.06
                col = FLAMES[0] if t < 0.3 else FLAMES[1] if t < 0.65 else FLAMES[2]
                for o in np.arange(-w, w + 1e-6, 0.11):
                    q = sc.surface(ctr + across * o + fn * 2.0, -fn, reach=3.0)
                    if q is not None:
                        sc.point(q, FLAMES[1] if abs(o) > w - 0.12 and col == FLAMES[0] else col)


def electric_guitar(sc, Bc, n, fn):
    """Guitar laid out from the body centre Bc: neck along n, face toward fn. Returns (neck point fn(t),
    strum point, tail jack, horn tip) for the hands and strap."""
    K = rd.K
    BODY, NECK, FRET = "#141214", "#3a2418", "#c9ccd1"
    n = unit(n); fn = ortho(n, fn); w = np.cross(fn, n)  # w: across the body
    sc.material("gloss", BODY)
    sc.material("satin", NECK)
    sc.material("glow", *FLAMES)
    ax = (w, n)
    # spiky body: two bouts, two forward horns and a tail spike
    sc.ellipsoid(Bc - n * 0.7, (2.6, 2.4, 0.55), BODY, axes=ax, k=0.1, sharp=0.97)
    sc.ellipsoid(Bc + n * 1.3 + w * 0.2, (1.9, 1.9, 0.55), BODY, axes=ax, k=0.4, sharp=0.97)
    for s_, ln in ((1, 3.4), (-1, 2.4)):
        a_ = Bc + n * 1.2 + w * s_ * 1.3
        sc.chain([a_, a_ + n * ln * 0.55 + w * s_ * 0.5, a_ + n * ln + w * s_ * 0.2], [0.55, 0.38, 0.1], BODY,
                 k=0.25, sharp=0.97)
    sc.chain([Bc - n * 2.4 - w * 1.2, Bc - n * 3.8 - w * 1.9], [0.5, 0.1], BODY, k=0.3, sharp=0.97)
    sc.chain([Bc - n * 2.4 + w * 1.4, Bc - n * 3.6 + w * 2.4], [0.45, 0.1], BODY, k=0.3, sharp=0.97)
    sc.torus(Bc - n * 0.4, fn, 2.55, 0.12, Rv=2.35, u=w, colour=K["CHROME"], k=0.06)  # chrome binding
    face = Bc + fn * 0.55
    # flames licking up from the lower bout over the face
    paint_flames(sc, Bc - n * 2.6, n, w, fn, ((-1.3, 3.2, 0.42), (-0.5, 4.2, 0.5), (0.4, 3.8, 0.48),
                                             (1.2, 3.0, 0.4), (1.9, 2.2, 0.32)), seed=3)
    # pickups, bridge and knobs
    for t in (-0.2, 1.0):
        sc.box(face + n * t, (0.75, 0.32, 0.12), 0.08, K["CHROME"], axes=ax, k=0.04, sharp=1.0)
    sc.box(face - n * 1.25, (0.7, 0.2, 0.12), 0.06, K["CHROME"], axes=ax, k=0.04, sharp=1.0)
    for i in range(3):
        sc.cylinder(face - n * (1.6 + 0.55 * i) - w * 1.35, fn, 0.22, 0.12, 0.05, K["CHROME"], k=0.03)
    # neck and fretboard
    n0, n1 = Bc + n * 2.4, Bc + n * 11.4
    sc.box((n0 + n1) / 2, (0.48, 4.5, 0.28), 0.12, NECK, axes=ax, k=0.15, sharp=0.97, noise=(0.02, 8, 1))
    for i in range(10):
        p = n0 + n * (0.6 + 0.85 * i) + fn * 0.25
        sc.box(p, (0.44, 0.04, 0.05), 0.02, FRET, axes=ax, k=0.02, sharp=1.0)
        if i in (2, 4, 6, 8):
            sc.sphere(p + n * 0.42 + fn * 0.02, 0.11, BONE, k=0.02, sharp=1.0)
    for x in (-0.22, 0.22):  # strings, bridge to nut, on top of the frets
        sc.capsule(face - n * 1.25 + fn * 0.12 + w * x, n1 + fn * 0.33 + w * x, 0.1, None, "#6a6c70", k=0.02)
    # spiked headstock with a skull on the end
    hs = n1 + n * 1.2
    sc.box(hs, (0.85, 1.3, 0.22), 0.15, BODY, axes=(w, unit(n + w * 0.15)), k=0.15, sharp=0.97)
    for s_ in (-1, 1):
        for t in (-0.8, 0.0, 0.8):
            p = hs + n * t + w * s_ * 0.75
            sc.capsule(p, p + unit(w * s_ + n * 0.35) * 1.3, 0.2, 0.03, K["CHROME"], k=0.04, sharp=1.0)
    skull(sc, hs + n * 1.5, fn, n, 0.62)
    # skull ornaments on the horns and the tail
    skull(sc, Bc + n * 2.3 + w * 1.85 + fn * 0.35, fn, n, 0.45)
    skull(sc, Bc - n * 2.9 + fn * 0.2, fn, n, 0.5)
    jack = Bc - n * 1.8 - w * 2.2
    sc.cylinder(jack, w, 0.25, 0.25, 0.05, K["CHROME"], k=0.04)
    return (lambda t: n0 + (n1 - n0) * t), face + n * 0.3 + fn * 0.55, jack, Bc + n * 4.2 + w * 1.4


def amp_pack(sc, f):
    """A battered speaker cabinet strapped on the back, chrome corners, spikes and a skull on top."""
    K = rd.K
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    b = f.t(0, 3.7, 20.6)
    sc.box(b, (2.1, 1.25, 2.5), 0.3, "#24201e", axes=(X, Y), k=0.2, noise=(0.03, 5, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            sc.sphere(b + X * sx * 2.0 + Y * 1.15 + (0, 0, sz * 2.4), 0.35, K["CHROME"], k=0.05)
    sp = b + Y * 1.25 + (0, 0, -0.35)
    sc.cylinder(sp, Y, 1.55, 0.08, 0.05, K["SCRAP_DK"], k=0.04)
    sc.torus(sp + Y * 0.05, Y, 1.6, 0.13, colour=K["CHROME"], k=0.03)
    sc.sphere(sp + Y * 0.0, 0.55, K["RUBBER"], k=0.05)
    for x in (-1.2, -0.6, 0.0, 0.6, 1.2):
        sc.cylinder(b + Y * 1.3 + X * x + (0, 0, 1.9), Y, 0.18, 0.1, 0.04, K["CHROME"], k=0.02)  # knobs
    for x in (-1.4, -0.5, 0.5, 1.4):
        p = b + X * x + (0, 0, 2.5)
        sc.capsule(p, p + (0, 0, 1.0) + Y * 0.2, 0.2, 0.03, K["CHROME"], k=0.04, sharp=1.0)
    skull(sc, b + X * 0.05 + (0, 0, 3.0) + Y * 0.1, -Y + (0, 0, 0.3), (0, 0, 1), 0.55)
    for sd in (R, L):  # shoulder straps
        sh = f.J["shoulder" + sd]
        sc.chain([sh + rot(f, (-sgn(sd) * 0.9, -1.0, 0.6)), sh + rot(f, (-sgn(sd) * 0.9, 0.6, 1.0)),
                  b + X * sgn(sd) * 1.2 - Y * 1.1 + (0, 0, 1.6)], [0.2] * 3, K["LEATHER_DK"], k=0.05)
        sc.chain([f.t(sgn(sd) * 2.0, -0.6, 18.0), b + X * sgn(sd) * 1.4 - Y * 1.1 + (0, 0, -1.9)], [0.2] * 2,
                 K["LEATHER_DK"], k=0.05)
    return b


def rd_bard(sc):
    """Raider guitarist mid-solo, leaning back with the neck flung up, screaming: a black guitar painted with
    flames, skulls on the horns, tail and spiked headstock, and an amp strapped to his back."""
    K = rd.K
    SKIN = "#b37650"
    f = rd.raider(sc, 11, SKIN, legs=WIDE, build="muscular", lean=-0.1, twist=0.2, head_tilt=-0.2, head_turn=-0.15)
    f.trousers(K["LEATHER_DK"], thick=0.26)
    f.boots(K["LEATHER"], height=0.5, cuff=K["SCRAP"])
    f.torso()
    rd.scrap_plate(sc, f, colour=K["SCRAP"])
    f.belt(17.3, K["LEATHER_DK"], K["CHROME"], thick=0.45)
    n = rot(f, (1.0, -0.3, 0.85))
    fn = rot(f, (-0.15, -1, 0.2))
    Bc = f.t(-0.6, -3.1, 18.4)
    nfn = ortho(n, fn)
    neck_at = lambda t: Bc + unit(n) * (2.4 + 9.0 * t)  # noqa: E731
    gl = neck_at(0.62)
    grip(f, L, gl, n, nfn, pole=(1, 0.2, -1))
    strum = Bc + unit(n) * 0.3 + nfn * 1.05
    nw = np.cross(nfn, unit(n))
    place_hand(f, R, strum, unit(-unit(n) * 0.6 + nw * 0.4 + (0, 0, -0.3)), -nfn, "fist", pole=(-1, 0.6, -0.4))
    rd.tyre_pauldron(sc, f, R)
    rd.tyre_pauldron(sc, f, L)
    rd.wraps(sc, f, R, K["LEATHER"])
    rd.wraps(sc, f, L, K["LEATHER"])
    neck, strum_pt, jack, horn = electric_guitar(sc, Bc, n, fn)
    g = f.J["gripR"]  # a plectrum in the strumming fist
    sc.ellipsoid(g + nfn * -0.1 + unit(f.J["gripaxisR"]) * 0.0 - nfn * 0.55, (0.32, 0.3, 0.07), "#d8361a",
                 axes=(nw, unit(n)), k=0.03)
    # strap over the left shoulder down to the tail and up to the horn
    sc.torus(f.t(0, 0.2, 21.0), unit(rot(f, (-0.6, 0.02, 0.8))), 2.95, 0.22, Rv=1.95, colour=K["LEATHER"], k=0.06)
    sc.chain([horn, f.J["shoulderL"] + rot(f, (-0.6, -1.1, 0.2))], [0.2, 0.2], K["LEATHER"], k=0.05)
    sc.chain([Bc - unit(n) * 2.6 - nw * 0.9, f.t(-2.6, -1.0, 17.6)], [0.2, 0.2], K["LEATHER"], k=0.05)
    amp = amp_pack(sc, f)
    cable = [jack, jack + (-0.6, 0.2, -1.6), f.t(-3.2, 0.8, 15.8), f.t(-2.4, 2.8, 16.6),
             amp + rot(f, (-1.6, -0.6, -2.4))]
    sc.chain(cable, [0.13] * len(cable), K["RUBBER"], k=0.08)
    f.head()
    f.brows("#1a1210", 1.3)
    rd.war_paint(sc, f)
    sc.ellipsoid(f.hp(0, -1.55, -1.0), (0.45, 0.32, 0.42), "#3a1210", k=0.05)  # screaming
    rd.mohawk(sc, f, "#e8c020", 1.35)
    rd.goggles(sc, f, on_eyes=False)
    return f


# ---------------------------------------------------------------- legion: bagpipes
def tartan_bands(sc, c, r, axes, sett=1.35, colours=("#1e1610", "#d8c36a")):
    """A tartan sett on an ellipsoid bag built as geometry: two families of thin elliptical rings lying in the
    bag's surface (each the bag's own cross-section at that offset), dark bands with a thin gold line between."""
    u, v = (unit(a) for a in axes)
    wv = np.cross(u, v)
    ax3 = (u, v, wv)
    for fam, (i, j, kk) in enumerate(((0, 1, 2), (2, 0, 1))):  # rings normal to u, then normal to wv
        nrm, a1, a2 = ax3[i], ax3[j], ax3[kk]
        for m in range(-3, 4):
            lines = ((m * sett, colours[0], 0.15),) + (((m + 0.5) * sett, colours[1], 0.1),) * (m % 2 == 0)
            for off, col, rad in lines:
                q = off / r[i]
                if abs(q) > 0.9:
                    continue
                sc_ = np.sqrt(1 - q * q)
                sc.torus(c + nrm * off, nrm, r[j] * sc_, rad, Rv=r[kk] * sc_, u=a1, colour=col, k=0.04)


def lg_bard(sc):
    """Legion piper on the march: tartan bag squeezed under the left arm, three drones over the shoulder,
    cheeks on the blowpipe, both hands on the chanter."""
    C = lg.C
    f = lg.soldier(sc, 14, legs=STAND, head_turn=0.12, head_tilt=0.05, skin=1, lean=-0.03)
    lg.dress_body(sc, f, cross_strap=False)
    BAG = "#8c2a22"
    WD = "#3a2416"
    # chanter down the front, both hands on it (left above right)
    c0, c1 = f.t(0.65, -3.0, 21.6), f.t(0.1, -3.4, 15.6)
    ca = unit(c1 - c0)
    grip(f, L, c0 + (c1 - c0) * 0.25, ca, (0, 1, 0.2), pole=(1, 0.4, -0.6))
    grip(f, R, c0 + (c1 - c0) * 0.58, ca, (0, 1, 0.2), pole=(-1, 0.4, -0.6))
    lg.dress_arms(sc, f)
    B = f.t(2.55, -1.75, 20.7)
    bagr = (2.0, 2.3, 1.7)
    bag_ax = (rot(f, (0.85, -0.5, -0.2)), rot(f, (0.5, 0.85, 0.0)))
    sc.ellipsoid(B, bagr, BAG, axes=bag_ax, k=0.4)
    tartan_bands(sc, B, bagr, bag_ax)
    for i in range(9):  # fringe along the bag's lower edge
        p = B + rot(f, (-1.6 + 0.4 * i, -1.2 + 0.12 * i, -1.2))
        sc.capsule(p, p + (0, -0.1, -0.9), 0.12, 0.08, "#d8c36a", k=0.04)
    # chanter: blackwood with brass/bone rings, a flared sole
    sc.capsule(c0 - ca * 0.4, c1, 0.36, 0.48, WD, k=0.05, sharp=0.97)
    sc.cylinder(c0 - ca * 0.2, ca, 0.5, 0.25, 0.08, C["BRASS"], k=0.04)
    sc.cylinder(c1 + ca * 0.3, ca, 0.72, 0.25, 0.1, BONE, k=0.06)
    for t in (0.42, 0.78, 0.9):  # finger holes peeking between the hands
        q = sc.surface(c0 + (c1 - c0) * t + rot(f, (0, -3, 0)), rot(f, (0, 1, 0)))
        if q is not None:
            sc.sphere(q, 0.13, None, op="s", k=0.02)
    sc.capsule(c0 - ca * 0.3, B + rot(f, (-1.2, -0.8, -0.6)), 0.4, None, WD, k=0.1)  # stock into the bag
    # blowpipe from the lips to the top of the bag
    mouth = f.hp(0, -1.85, -1.05)
    bp_end = B + rot(f, (-0.9, -0.4, 1.4))
    sc.capsule(mouth + unit(mouth - bp_end) * -0.1, bp_end, 0.24, 0.34, WD, k=0.06)
    sc.cylinder(mouth + unit(bp_end - mouth) * 0.6, unit(bp_end - mouth), 0.32, 0.12, 0.05, C["BRASS"], k=0.03)
    sc.ellipsoid(mouth + (0, 0, 0), (0.3, 0.18, 0.2), "#7a3a2a", k=0.05)  # lips puffed round the pipe
    # three drones from the bag's top, over the left shoulder, splayed (bass drone tallest)
    tops = []
    for i, (dx, ln) in enumerate(((-0.6, 9.5), (0.4, 7.2), (1.3, 7.0))):
        root = B + rot(f, (dx * 0.6, -0.35, 1.4))  # splayed up in front of the shoulder, clear of the pauldron
        dirn = unit(rot(f, (0.28 + dx * 0.2, -0.1, 1.0)))
        top = root + dirn * ln
        sc.capsule(root, top, 0.38, 0.3, WD, k=0.06, sharp=0.97)
        for t in (0.35, 0.7):
            sc.cylinder(root + dirn * ln * t, dirn, 0.48, 0.18, 0.06, BONE, k=0.04)
        sc.cylinder(top + dirn * 0.2, dirn, 0.42, 0.35, 0.1, C["BRASS"], k=0.04)
        sc.cylinder(top + dirn * 0.7, dirn, 0.55, 0.18, 0.08, BONE, k=0.04)  # flared bell top
        tops.append((root, dirn, ln))
    # silk cord with tassels tying the drones together
    cord = [r_ + d_ * l_ * 0.55 for r_, d_, l_ in tops]
    sc.chain([cord[0], (cord[0] + cord[1]) / 2 + (0, 0, -0.8), cord[1], (cord[1] + cord[2]) / 2 + (0, 0, -0.6),
              cord[2]], [0.13] * 5, C["RED"], k=0.06)
    for p in (cord[0], cord[2]):
        sc.capsule(p, p + (0, 0, -1.5), 0.16, 0.3, "#d8c36a", k=0.08)
    # a pipe banner hanging from the bass drone, with the legion's warded sigil
    r_, d_, l_ = tops[0]
    hb = r_ + d_ * l_ * 0.8
    sc.box(hb + rot(f, (0, 0.2, -1.4)), (1.2, 0.08, 1.35), 0.1, C["RED"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))),
           k=0.2)
    q = sc.surface(hb + rot(f, (0, -3, -1.4)), rot(f, (0, 1, 0)))
    if q is not None:
        sc.sphere(q, 0.35, C["ARCANE"], k=0.03, mat="glow")
    lg.cap(sc, f)
    lg.canteen(sc, f)
    return f


# ---------------------------------------------------------------- squad: keytar
def sq_bard(sc):
    """Squad keytar trooper: helmeted, wide stance, armoured keytar slung high, one hand running the glowing
    keybed and the other on the neck's ribbon controller; a speaker horn in place of a muzzle."""
    G, GL, A, AD, LAMP, LENS = P["GUN"], P["GUN_LT"], P["ARMOR"], P["ARMOR_DK"], P["LAMP"], P["LENS"]
    f = sq_soldier(sc, 22, legs=WIDE, lean=-0.05, twist=-0.25, head_tilt=0.12, head_turn=0.25)
    k = unit(rot(f, (1.0, -0.05, 0.6)))   # along the keys, low end at his right hip, neck up to his left, held
    # across the body in the frontal plane so the neck arm reads at full length from the front
    fn = ortho(k, rot(f, (-0.1, -1, 0.6)))  # keys face out and up
    w = np.cross(fn, k)                       # across the keybed
    K0 = f.t(-0.2, -3.4, 19.0)
    keys = K0 - k * 0.7 + fn * 0.5
    place_hand(f, R, keys - k * 1.6 + fn * 0.6 + w * 0.1, unit(w * 0.8 + k * 0.4), -fn, "relaxed",
               pole=(-1, 0.4, -0.6))
    gl = K0 + k * 7.6
    grip(f, L, gl, k, fn, pole=(1, 0.2, -1))
    sq_kit(sc, f)
    sc.material("glow", LAMP, LENS)
    ax = (k, w)
    sc.box(K0, (5.2, 1.9, 0.55), 0.35, AD, axes=ax, k=0.1, sharp=0.97)        # main body
    sc.box(K0 - k * 4.9 - w * 0.2, (0.9, 2.2, 0.65), 0.4, A, axes=ax, k=0.2, sharp=0.97)  # armoured end cap
    sc.box(K0 + w * 1.8, (4.9, 0.25, 0.6), 0.1, A, axes=ax, k=0.1, sharp=0.97)        # rear armour rail
    # keybed: chunky white keys with real gaps, raised black keys, a glow strip under the front edge
    nk = 11
    span = 7.6
    for i in range(nk):
        x = -span / 2 + span * (i + 0.5) / nk
        sc.box(keys + k * x - w * 0.15, (span / nk / 2 - 0.07, 1.15, 0.14), 0.05, P["WHITE"], axes=ax, k=0.02,
               sharp=1.0)
    for i in range(nk - 1):
        if i % 7 in (2, 6):
            continue
        x = -span / 2 + span * (i + 1) / nk
        sc.box(keys + k * x + w * 0.4 + fn * 0.2, (0.17, 0.6, 0.12), 0.04, G, axes=ax, k=0.02, sharp=1.0)
    sc.capsule(keys - w * 1.5 - k * 3.8, keys - w * 1.5 + k * 3.8, 0.15, None, LAMP, k=0.04, mat="glow")
    # control panel: knobs, a little screen
    for i in range(3):
        sc.cylinder(K0 + k * 4.2 + w * (-0.9 + 0.7 * i) + fn * 0.6, fn, 0.24, 0.12, 0.05, GL, k=0.03)
    sc.box(K0 + k * 3.6 + w * 0.6 + fn * 0.55, (0.35, 0.5, 0.05), 0.03, LENS, axes=ax, k=0.02, mat="glow")
    # neck with a glowing ribbon strip, angular fin headstock
    n0, n1 = K0 + k * 5.0, K0 + k * 9.8
    sc.box((n0 + n1) / 2 - w * 0.3, (2.5, 0.5, 0.38), 0.15, AD, axes=ax, k=0.15, sharp=0.97)
    sc.box((n0 + n1) / 2 - w * 0.3 + fn * 0.36, (2.3, 0.14, 0.05), 0.03, LENS, axes=ax, k=0.02, mat="glow")
    fin = n1 + k * 0.8
    sc.box(fin + w * 0.4, (0.9, 1.2, 0.35), 0.2, A, axes=(unit(k - w * 0.5), unit(w + k * 0.5)), k=0.15, sharp=0.97)
    sc.box(fin + w * 0.5 + fn * 0.35, (0.5, 0.12, 0.05), 0.03, P["STRIPE"], axes=(unit(k - w * 0.5), unit(w + k * 0.5)),
           k=0.02)
    # speaker horn on the low end, firing outward
    hc = K0 - k * 5.9
    sc.cylinder(hc, -k, 0.9, 0.45, 0.1, GL, k=0.1)
    sc.torus(hc - k * 0.5, k, 0.95, 0.15, colour=G, k=0.05)
    sc.cylinder(hc - k * 0.52, k, 0.7, 0.05, 0.03, LENS, k=0.02, mat="glow")
    # sling over the right shoulder, to both ends
    sc.torus(f.t(0, 0.2, 21.4), unit(rot(f, (0.6, 0.02, 0.8))), 3.0, 0.18, Rv=2.05, colour=AD, k=0.06)
    sc.chain([K0 - k * 5.2 + w * 1.6, f.t(-2.6, -0.4, 18.6)], [0.18, 0.18], AD, k=0.05)
    sc.chain([n0 + w * 0.4, f.J["shoulderR"] + rot(f, (1.2, -1.2, 0.3))], [0.18, 0.18], AD, k=0.05)
    # cable to the pack
    cab = [hc + w * 0.6, hc + w * 0.6 + (0, 0, -1.6), f.t(-3.0, 1.4, 16.2), f.t(-1.2, 2.6, 19.8)]
    sc.chain(cab, [0.12] * 4, G, k=0.08)
    sq_helmet(sc, f)
    sq_gear(sc, f, "holster")
    return f


# ---------------------------------------------------------------- marines: war horn
def ma_bard(sc):
    """Marine blowing a great curved brass war horn, leaning back with the bell raised to the sky; the horn is
    wrapped in camo tape and carries a small glowing amplifier pod."""
    M = mr.M
    f = mr.marine(sc, 12, mr.BRACED, drop=0.7, lean=-0.1, twist=-0.3, head_tilt=-0.12, head_turn=0.15)
    hc = f.J["head"]
    hf = unit(f.hp(0, -1, 0) - hc)
    hu = unit(f.hp(0, 0, 1) - hc)
    hx = np.cross(hf, hu)  # toward his left
    mouth = f.hp(0, -1.75, -1.05)
    p0 = mouth + hf * 0.25
    p1 = p0 + hf * 3.0 - hu * 2.0 + hx * 0.6
    p2 = p0 + hf * 5.0 - hu * 0.8 + hx * 5.5
    p3 = p0 + hf * 3.5 + hu * 5.0 + hx * 7.5
    ts = np.linspace(0, 1, 16)
    pts = [bez(p0, p1, p2, p3, t) for t in ts]
    rads = [0.28 + 0.95 * t ** 1.6 for t in ts]
    tan = lambda t: unit(bez(p0, p1, p2, p3, min(t + 0.02, 1)) - bez(p0, p1, p2, p3, max(t - 0.02, 0)))  # noqa
    gR, gL = bez(p0, p1, p2, p3, 0.22), bez(p0, p1, p2, p3, 0.5)
    grip(f, R, gR, tan(0.22), (0, 0.2, 1), pole=(-1, 0.3, -1))
    grip(f, L, gL, tan(0.5), (0, 0.2, 1), pole=(1, 0.2, -1))
    mr.finish(sc, f, 12, web_kw=dict(pouches=2, grenades=1))
    BR = M["BRASS"]
    sc.chain(pts, rads, BR, k=0.08, sharp=0.97)
    sc.capsule(mouth - hf * 0.05, p0 + tan(0.0) * 0.5, 0.22, 0.3, M["GUN"], k=0.04)  # mouthpiece
    sc.cylinder(p0 + tan(0.0) * 0.5, tan(0.0), 0.36, 0.12, 0.05, M["GUN_LT"], k=0.03)
    # flared bell with a dark throat
    te = tan(1.0)
    bell = p3 + te * 0.4
    sc.cylinder(bell, te, 1.9, 0.4, 0.15, BR, k=0.35)
    sc.torus(bell + te * 0.4, te, 1.95, 0.25, colour=BR, k=0.08)
    sc.cylinder(bell + te * 0.6, te, 1.55, 0.7, 0.2, None, op="s", k=0.2)
    q = sc.surface(bell + te * 3.0, -te, reach=4)
    if q is not None:
        sc.sphere(q - te * 0.2, 0.9, "#2a2418", k=0.3)
    # camo tape wraps and brass rings along the horn
    for t, col in ((0.18, M["OLIVE"]), (0.42, M["BROWN"]), (0.68, M["OLIVE"])):
        sc.torus(bez(p0, p1, p2, p3, t), tan(t), 0.28 + 0.95 * t ** 1.6 + 0.06, 0.16, colour=col, k=0.05)
    for t in (0.82, 0.9):
        sc.torus(bez(p0, p1, p2, p3, t), tan(t), 0.28 + 0.95 * t ** 1.6 + 0.04, 0.1, colour=M["GUN_LT"], k=0.04)
    # amplifier pod clamped on the outside of the curve
    pc = bez(p0, p1, p2, p3, 0.45)
    out = ortho(tan(0.45), -hu)
    sc.box(pc + out * 0.85, (0.45, 0.6, 0.35), 0.12, M["POLY"], axes=(np.cross(tan(0.45), out), tan(0.45)), k=0.06)
    sc.sphere(pc + out * 1.25, 0.2, M["LENS"], k=0.02, mat="glow")
    return f


# ---------------------------------------------------------------- marines: field synth rig
SYN = dict(CASE="#2c2e2a", KEY="#d8d4c4", KEY_DK="#1c1d1a", PAD="#5a5c56", CRATE="#4a5232", BOX="#3e4430",
           STENCIL="#c8b880", CONSOLE="#3f6f74", BEZEL="#161818", SCREEN="#0c1a10", CELL="#9cff8a",
           CELL_DIM="#3e8a44", CURSOR="#eaffd8", LED_G="#5aff6a", CABLE="#1a1a18", RED="#b8321e", YEL="#d8b020",
           CART="#2e2f33")


def yaw_axes(a):
    return np.array([np.cos(a), np.sin(a), 0.0]), np.array([-np.sin(a), np.cos(a), 0.0])


def cable(sc, pts, colour=None, r=0.14, plugs=True):
    """A patch cable through pts, a chunky plug at each end."""
    pts = [np.asarray(p, float) for p in pts]
    sc.chain(pts, [r] * len(pts), colour or SYN["CABLE"], k=0.06)
    if plugs:
        for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            d = unit(b - a)
            sc.cylinder(a + d * 0.3, d, r * 1.9, 0.3, 0.08, mr.M["GUN_LT"], k=0.04)


def ammo_crate(sc, c, half):
    """Olive ammunition crate: lid band, latches, rope handles at the ends, stencilled lot marks on the front."""
    c = np.asarray(c, float)
    hx, hy, hz = half
    sc.box(c, half, 0.2, SYN["CRATE"], k=0.05, sharp=0.95)
    sc.box(c + (0, 0, hz - 0.9), (hx + 0.08, hy + 0.08, 0.16), 0.06, shade(SYN["CRATE"], 0.8), k=0.03, sharp=0.97)
    for x in (-hx * 0.55, hx * 0.55):  # latches on the band
        sc.box(c + (x, -hy - 0.12, hz - 0.95), (0.3, 0.1, 0.35), 0.06, mr.M["GUN_LT"], k=0.02, sharp=1.0)
    for s_ in (-1, 1):  # rope handles
        sc.torus(c + (s_ * (hx + 0.05), 0, hz - 1.9), (0, 1, 0), 0.75, 0.17, colour="#8a7a58", k=0.04)
        sc.box(c + (s_ * (hx + 0.05), 0, hz - 1.9), (0.08, 1.1, 0.3), 0.05, mr.M["GUN_LT"], k=0.02)
    fy = c[1] - hy - 0.04
    with sc.detail(0.08), sc.tag("stencil"):  # stencilled lot marks: blocky bars of "text"
        for row, (z, bars) in enumerate(((hz - 2.0, (0.5, 0.25, 0.5, 0.5, 0.25, 0.6)),
                                         (hz - 2.8, (0.8, 0.3, 0.3, 0.8)), (hz - 4.6, (1.4, 0.4, 1.4)))):
            x = -sum(bars) * 0.6
            for w_ in bars:
                sc.box((c[0] + x + w_ / 2, fy, c[2] + z), (w_ / 2, 0.06, 0.22 if row < 2 else 0.3), 0.03,
                       SYN["STENCIL"], k=0.01, sharp=1.0)
                x += w_ + 0.22


def boombox(sc, c, yaw):
    """Rugged military boombox: twin speaker cones, tape deck, VU LEDs, carry handle, telescopic antenna and a
    bumper cage round the front; stencil marks on top. Returns the jack on the front, lower left."""
    M = mr.M
    ex, ey = yaw_axes(yaw)
    z = np.array([0, 0, 1.0])
    fr = -ey
    hx, hy, hz = 3.0, 1.15, 1.85
    c = np.asarray(c, float)
    sc.box(c, (hx, hy, hz), 0.35, SYN["BOX"], axes=(ex, ey), k=0.1, sharp=0.95)
    face = c + fr * hy
    for s_ in (-1, 1):  # speakers: dark dished cone, metal rim, dust cap
        p = face + ex * s_ * 1.75 - z * 0.15
        sc.cylinder(p + fr * 0.05, fr, 1.0, 0.1, 0.05, M["BLACK"], k=0.05, sharp=0.97)
        sc.sphere(p + fr * 1.0, 1.05, None, op="s", k=0.05)
        sc.torus(p + fr * 0.15, fr, 1.02, 0.15, colour=M["GUN_LT"], k=0.03)
        sc.sphere(p + fr * 0.0, 0.32, M["GUN_LT"], k=0.03)
    td = face + z * 0.25  # tape deck between the speakers
    sc.box(td, (0.62, 0.1, 0.75), 0.06, SYN["CASE"], axes=(ex, ey), k=0.03, sharp=0.97)
    sc.box(td + fr * 0.08 + z * 0.1, (0.46, 0.06, 0.3), 0.05, "#2a3a3c", axes=(ex, ey), k=0.02, sharp=1.0)
    for s_ in (-1, 1):
        sc.cylinder(td + fr * 0.12 + z * 0.1 + ex * s_ * 0.24, fr, 0.14, 0.04, 0.02, SYN["KEY"], k=0.01, sharp=1.0)
    for i in range(5):  # VU meter LEDs over the deck
        col = SYN["LED_G"] if i < 3 else M["LENS"]
        sc.sphere(face + ex * (-0.5 + 0.25 * i) + z * 1.3 + fr * 0.05, 0.12, col, k=0.01, sharp=1.0, mat="glow")
    top = c + z * hz
    for i in range(5):  # piano-key transport buttons along the top front edge
        sc.box(top + fr * 0.6 + ex * (-0.9 + 0.45 * i), (0.18, 0.2, 0.12), 0.05, M["GUN_LT"] if i % 2 else SYN["KEY"],
               axes=(ex, ey), k=0.02)
    hl = [c + ex * -2.3 + z * (hz - 0.1), c + ex * -2.1 + z * (hz + 1.2), c + ex * 2.1 + z * (hz + 1.2),
          c + ex * 2.3 + z * (hz - 0.1)]
    sc.chain(hl, [0.24] * 4, M["GUN"], k=0.05)  # carry handle
    with sc.detail(0.08), sc.tag("stencil"):
        for i, w_ in enumerate((0.7, 0.25, 0.25, 0.7, 0.45)):
            sc.box(top + ey * 0.45 + ex * (-1.4 + 0.55 * i) + z * 0.02, (w_ / 2 * 0.7, 0.18, 0.04), 0.02,
                   SYN["STENCIL"], axes=(ex, ey), k=0.01, sharp=1.0)
    a0 = c + ex * 2.55 + ey * 0.65 + z * hz  # antenna, swivel at the back corner
    ad = unit(ex * 0.3 + ey * 0.25 + z)
    sc.sphere(a0, 0.3, M["GUN"], k=0.04)
    sc.capsule(a0, a0 + ad * 3.2, 0.16, 0.14, M["GUN_LT"], k=0.02, sharp=1.0)
    sc.capsule(a0 + ad * 3.2, a0 + ad * 6.4, 0.13, 0.12, M["GUN_LT"], k=0.02, sharp=1.0)
    sc.sphere(a0 + ad * 6.5, 0.22, M["GUN"], k=0.02)
    for s_ in (-1, 1):  # bumper cage: corner posts, top and bottom bars, rubber feet
        sc.capsule(c + ex * s_ * (hx + 0.05) + fr * (hy + 0.1) - z * hz,
                   c + ex * s_ * (hx + 0.05) + fr * (hy + 0.1) + z * hz, 0.2, None, M["GUN"], k=0.04)
        sc.capsule(c + fr * (hy + 0.12) + z * s_ * (hz + 0.02) - ex * hx,
                   c + fr * (hy + 0.12) + z * s_ * (hz + 0.02) + ex * hx, 0.18, None, M["GUN"], k=0.04)
        for t_ in (-1, 1):
            sc.sphere(c + ex * s_ * (hx - 0.3) + ey * t_ * (hy - 0.2) - z * (hz - 0.1), 0.35, M["BLACK"], k=0.05)
    jack = face + ex * -2.45 - z * 1.35
    sc.cylinder(jack, fr, 0.2, 0.12, 0.04, M["GUN_LT"], k=0.02)
    return jack + fr * 0.1


def synth(sc, S, u, n):
    """Lap synth: a mini keybed along the front, trigger pads, two columns of knobs, a little LED display, a row
    of patch jacks along the back with two short patch cables. u runs to the player's left, n is the top.
    Returns (knob the right hand turns, back jacks, left end, right end)."""
    M = mr.M
    u = unit(u)
    n = ortho(u, n)
    v = np.cross(n, u)  # toward the player
    hx, hy, hz = 2.6, 1.4, 0.42
    sc.box(S, (hx, hy, hz), 0.15, SYN["CASE"], axes=(u, v), k=0.05, sharp=0.97)
    for s_ in (-1, 1):  # metal end cheeks
        sc.box(S + u * s_ * (hx + 0.05), (0.14, hy + 0.05, hz + 0.1), 0.06, M["GUN_LT"], axes=(u, v), k=0.03,
               sharp=0.97)
    T = S + n * hz
    kb = T - v * 1.0  # keybed: a white slab, black keys raised on it in octave groups
    sc.box(kb + n * 0.04, (2.3, 0.38, 0.1), 0.04, SYN["KEY"], axes=(u, v), k=0.02, sharp=0.99)
    pitch = 4.6 / 14
    for i in range(14):
        if i % 7 in (2, 6):
            continue
        x = -2.3 + pitch * (i + 1)
        sc.box(kb + u * x + v * 0.12 + n * 0.19, (0.1, 0.24, 0.1), 0.03, SYN["KEY_DK"], axes=(u, v), k=0.01,
               sharp=1.0)
    knobs = {}
    for x in (-2.1, -1.5):
        for y in (-0.35, 0.3, 0.95):
            p = T + u * x + v * y
            sc.cylinder(p + n * 0.15, n, 0.21, 0.15, 0.06, M["GUN_LT"], k=0.02, sharp=0.97)
            sc.box(p + n * 0.31 - v * 0.1, (0.04, 0.1, 0.03), 0.01, SYN["KEY"], axes=(u, v), k=0.01, sharp=1.0)
            knobs[(x, y)] = p + n * 0.3
    for i, x in enumerate((-0.75, -0.15, 0.45)):  # trigger pads, two lit
        for j, y in enumerate((-0.2, 0.42)):
            lit = {(0, 1): M["LENS"], (2, 0): SYN["LED_G"]}.get((i, j))
            sc.box(T + u * x + v * y + n * 0.06, (0.25, 0.25, 0.08), 0.06, lit or SYN["PAD"], axes=(u, v), k=0.02,
                   sharp=0.99, mat="glow" if lit else None)
    sc.box(T + u * 1.6 + v * 0.1 + n * 0.03, (0.65, 0.35, 0.05), 0.04, SYN["SCREEN"], axes=(u, v), k=0.01, sharp=1.0)
    for i in range(4):
        sc.box(T + u * (1.25 + 0.23 * i) + v * 0.1 + n * 0.07, (0.08, 0.06 + 0.05 * (i % 3), 0.03), 0.01,
               SYN["CELL"], axes=(u, v), k=0.005, sharp=1.0, mat="glow")
    jacks = []
    for x in (-0.9, -0.3, 0.3, 0.9, 1.5, 2.1):
        p = T + u * x + v * 1.12
        sc.cylinder(p + n * 0.06, n, 0.15, 0.08, 0.03, M["GUN_LT"], k=0.01)
        jacks.append(p + n * 0.1)
    for (a, b), col in (((0, 2), SYN["YEL"]), ((1, 4), SYN["RED"])):  # patch cables arching over the jacks
        pa, pb = jacks[a], jacks[b]
        cable(sc, [pa, pa + n * 0.6 - v * 0.05, (pa + pb) / 2 + n * 0.95 - v * 0.15, pb + n * 0.6 - v * 0.05, pb],
              col, r=0.11)
    return knobs[(-1.5, 0.3)], jacks, S + u * (hx + 0.15), S - u * (hx + 0.15)


def step_box(sc, c, yaw):
    """Ground-standing step sequencer: eight step keys with LEDs above them, three knobs. Returns its input jack."""
    M = mr.M
    ex, ey = yaw_axes(yaw)
    z = np.array([0, 0, 1.0])
    c = np.asarray(c, float)
    hz = 0.5
    sc.box(c, (1.45, 0.95, hz), 0.15, SYN["CASE"], axes=(ex, ey), k=0.05, sharp=0.97)
    T = c + z * hz
    for i in range(8):
        x = -1.15 + i * 0.33
        sc.box(T + ex * x - ey * 0.45 + z * 0.05, (0.12, 0.17, 0.07), 0.04, SYN["KEY"] if i % 4 else M["GUN_LT"],
               axes=(ex, ey), k=0.01, sharp=1.0)
        lit = i in (0, 3, 5)
        sc.sphere(T + ex * x - ey * 0.05 + z * 0.02, 0.11, M["LENS"] if lit else SYN["KEY_DK"], k=0.01, sharp=1.0,
                  mat="glow" if lit else None)
    for i in range(3):
        sc.cylinder(T + ex * (-0.8 + 0.7 * i) + ey * 0.5 + z * 0.14, z, 0.2, 0.14, 0.05, M["GUN_LT"], k=0.02)
    jk = T + ex * 1.15 + ey * 0.55
    sc.cylinder(jk + z * 0.05, z, 0.16, 0.08, 0.03, M["GUN_LT"], k=0.01)
    return jk + z * 0.1


def handheld(sc, C, a, n):
    """Handheld console running a chip-music tracker: a wide rounded body with grip lobes, the lit tracker grid on
    its screen (row numbers, note columns, the cursor row bright), a d-pad, two buttons, a cartridge in the slot
    on the far edge and a link port on the near end. a: long axis (to the player's left); n: screen normal."""
    M = mr.M
    a = unit(a)
    n = ortho(a, n)
    b = np.cross(n, a)  # toward the player (the screen's bottom edge)
    hx, hy, hz = 1.75, 1.15, 0.34
    sc.material("satin", SYN["CONSOLE"])
    sc.box(C, (hx, hy, hz), 0.28, SYN["CONSOLE"], axes=(a, b), k=0.05, sharp=0.97)
    for s_ in (-1, 1):  # grip lobes
        sc.ellipsoid(C + a * s_ * 1.7 + b * 0.25 - n * 0.08, (0.62, 0.9, 0.36), SYN["CONSOLE"], axes=(a, b), k=0.15,
                     sharp=0.97)
    sc.box(C + n * 0.3, (1.12, 0.9, 0.07), 0.08, SYN["BEZEL"], axes=(a, b), k=0.02, sharp=1.0)
    with sc.detail(0.04), sc.tag("screen"):
        sc.box(C + n * 0.36, (1.0, 0.78, 0.04), 0.03, SYN["SCREEN"], axes=(a, b), k=0.01, sharp=1.0)
        rows = np.linspace(-0.56, 0.56, 5)  # top row (far edge, -b) first
        cols = (-0.74, -0.3, 0.16, 0.62)
        notes = ("1101", "1010", "1111", "1001", "1110")
        for r_, y in enumerate(rows):
            for k_, x in enumerate(cols):
                if r_ == 2:
                    col = SYN["CURSOR"]
                elif k_ == 0:
                    col = SYN["CELL_DIM"]
                else:
                    col = SYN["CELL"] if notes[r_][k_] == "1" else SYN["CELL_DIM"]
                w_ = 0.12 if k_ == 0 else 0.17
                hh = 0.085 if (k_ == 0 or notes[r_][k_] == "1" or r_ == 2) else 0.04
                sc.box(C + n * 0.41 + a * x + b * y, (w_, hh, 0.03), 0.01, col, axes=(a, b), k=0.005, sharp=1.0,
                       mat="glow")
    with sc.dense(1.3):
        dp = C + a * 1.55 + b * 0.15 + n * (hz + 0.02)  # d-pad on the left grip
        for ax_ in ((0.48, 0.16), (0.16, 0.48)):
            sc.box(dp + n * 0.03, (*ax_, 0.12), 0.04, SYN["BEZEL"], axes=(a, b), k=0.02, sharp=1.0)
        for s_ in (-1, 1):  # two buttons on the right grip, set on a slant
            sc.cylinder(C - a * (1.55 + s_ * 0.25) + b * (0.15 + s_ * 0.2) + n * (hz + 0.02), n, 0.2, 0.09, 0.04,
                        SYN["RED"], k=0.02, sharp=1.0)
    cart = C - b * (hy + 0.2) + n * 0.02  # cartridge standing in the slot on the far edge
    sc.box(cart, (0.85, 0.42, 0.2), 0.06, SYN["CART"], axes=(a, b), k=0.03, sharp=0.99)
    sc.box(cart - b * 0.1 + n * 0.2, (0.6, 0.24, 0.03), 0.02, SYN["STENCIL"], axes=(a, b), k=0.01, sharp=1.0)
    port = C - a * (hx + 0.55) + b * 0.1  # link port on the end nearest the synth
    sc.cylinder(port + a * 0.15, a, 0.2, 0.15, 0.04, M["GUN_LT"], k=0.02)
    return port - a * 0.05, b


def ma_bard_b(sc):
    """Marine field musician sat on an ammo crate, playing live: a synth with keys, pads and knobs across his lap,
    right hand turning a knob, head down and bobbing over a handheld console in his left hand that runs a
    chip-music tracker, cabled into the synth. The synth feeds a rugged boombox on the ground at his left and a
    step sequencer by his right boot; headphones on, helmet off on the ground behind, carbine strapped across his back."""
    M = mr.M
    seed = 14
    mr.materials(sc)
    sc.material("glow", SYN["CELL"], SYN["CELL_DIM"], SYN["CURSOR"], SYN["LED_G"])
    sc.material("satin", SYN["CASE"], SYN["BOX"], SYN["BEZEL"], SYN["CART"])

    @base_part
    def gnd(sc):
        base(sc, ground="#5a543a", rock="#6a6656", grass="#4f6a2e", radius=12.0,
             rocks=[(-7.5, 8.5, 1.3, 1.0, 0.4)], tufts=[(1.0, -10.0, 5, 1.2), (-9.5, 3.0, 4, 1.0), (9.0, 5.0, 4, 1.0)])

    gnd(sc)
    f = Figure(sc, mr.SKINS[seed % len(mr.SKINS)], build="muscular", drop=5.4, lean=0.18, twist=0.12,
               head_turn=0.35, head_tilt=0.6)
    f._seed = seed
    legs = (((-2.4, -5.5, 10.4), (-2.8, -6.2, 4.1), (-0.3, -1, 0)), ((2.5, -5.2, 10.6), (3.2, -6.0, 4.1), (0.35, -1, 0)))
    for sd, (kn, an, ft) in zip((R, L), legs):
        f.leg(sd, kn, an, foot=ft)
    f.trousers(M["OLIVE"], thick=0.26)
    f.boots(M["BOOT"], height=0.5, cuff=M["OLIVE"])
    f.torso(chest=False)
    f.shirt(M["OLIVE"], thick=0.22)
    # arms first (the synth across his lap, the console held up in his left hand), then the uniform, then the
    # props: the camo is probed onto the body before any gear can catch it
    S, su, sn = np.array([0.1, -3.9, 12.38]), np.array([np.cos(0.1), np.sin(0.1), 0]), np.array([0, -0.12, 1.0])
    n_ = ortho(su, sn)
    knob = S + n_ * 0.42 - su * 1.5 + np.cross(n_, su) * 0.3 + n_ * 0.3
    place_hand(f, R, knob + np.array([0, 0, 0.12]), unit((0.1, -0.7, -0.6)), (0, 0, -1), "relaxed",
               pole=(-1, 0.5, -0.6))
    C = np.array([3.0, -4.7, 15.2])
    nC = unit((-0.15, -0.62, 0.78))
    aC = ortho(nC, (1, 0, 0))
    bC = np.cross(nC, aC)
    place_hand(f, L, C + aC * 1.5 - nC * 0.1, unit(-aC * 0.8 + bC * 0.3), nC, "relaxed", pole=(1, 0.3, -0.6))
    mr.sleeves(sc, f, rolled=True)
    mr.camo(sc, f, seed)
    mr.armour(sc, f, knees=True, hips=False)
    mr.webbing(sc, f, pouches=2, canteen=False)
    # the carbine strapped across his back, muzzle up over the right shoulder
    up = unit((0, -f.lean, 1.0))
    d = unit(up - rot(f, (1, 0, 0)) * 0.62)
    bk = sc.surface(f.t(0.3, 6.0, 20.6), (0, -1, 0), reach=6)
    if bk is not None:
        u = ortho(d, (0, 1, f.lean))
        P0 = bk + u * 0.75 + d * 0.3
        mr.mr_rifle(sc, P0, d, u)
        for t in (-1.9, 2.6):  # two webbing straps lashing it to the back plate
            q = sc.surface(P0 + d * t + u * 3.0, -u, reach=4)
            if q is not None:
                sc.torus(q - u * 0.45, d, 0.5, 0.13, Rv=0.62, u=u, colour=M["WEB"], k=0.04)
    ammo_crate(sc, (0, 1.0, 6.55), (3.2, 2.2, 3.65))
    knob_, jacks, endL, endR = synth(sc, S, su, sn)
    port, _ = handheld(sc, C, aC, nC)
    cable(sc, [port, port - aC * 0.6 - nC * 0.3, port - aC * 0.8 - nC * 1.3 + bC * 0.4, jacks[5] + np.array([0, 0, 0.7]),
               jacks[5]])
    # boombox at his left, step sequencer at his right boot, both patched from the synth's ends
    jb = boombox(sc, (7.1, -0.4, 4.75), -0.3)
    fr_b = -yaw_axes(-0.3)[1]
    cable(sc, [endL, endL + np.array([0.9, -0.1, -1.2]), np.array([4.2, -3.8, 7.5]), np.array([4.4, -3.2, 3.6]),
               jb + fr_b * 0.9 + np.array([0, 0, 0.05]), jb])
    js = step_box(sc, (-5.4, -4.4, 3.4), 0.4)
    cable(sc, [endR, endR + np.array([-0.9, -0.1, -1.4]), np.array([-4.3, -3.9, 7.5]), js + np.array([0.1, 0.4, 2.0]),
               js])
    # the helmet, off, on the ground behind the crate
    hc = np.array([-3.4, 5.4, 3.0])
    sc.ellipsoid(hc, (2.0, 2.2, 1.85), M["OLIVE"], k=0.15, sharp=0.95, clip=((0, 0, -1), hc + (0, 0, 0.2)), clipk=0.05)
    sc.torus(hc + (0, 0, 0.25), (0, 0, 1), 2.05, 0.2, Rv=2.25, colour=M["OLIVE"], k=0.1)
    sc.torus(hc + (0, 0, 0.95), (0, 0, 1), 1.95, 0.13, Rv=2.15, colour=M["BLACK"], k=0.04)
    rng = np.random.default_rng(seed)
    for i in range(14):
        a_ = rng.uniform(0, 2 * np.pi); e_ = rng.uniform(0.25, 1.2)
        dd = unit((np.cos(a_), np.sin(a_), e_))
        q = sc.surface(hc + dd * 4, -dd, reach=4)
        if q is not None:
            u_, v_ = perp_frame(dd)
            for x in np.arange(-0.3, 0.31, 0.12):
                for y in np.arange(-0.2, 0.21, 0.12):
                    sc.point(q + u_ * x + v_ * y + dd * 0.03, (M["BROWN"], M["BLACK"], M["TAN"])[i % 3], mat="matte")
    # a spare tape on the ground by the boombox
    ct_ = np.array([6.4, -5.4, 3.05])
    tx, ty = yaw_axes(0.5)
    sc.box(ct_, (0.95, 0.6, 0.14), 0.05, SYN["CART"], axes=(tx, ty), k=0.03)
    sc.box(ct_ + (0, 0, 0.12), (0.7, 0.3, 0.04), 0.02, SYN["STENCIL"], axes=(tx, ty), k=0.01, sharp=1.0)
    # bare head, cropped hair, headphones on
    f.head()
    hair = mr.HAIRS[seed % len(mr.HAIRS)]
    f.hair("short", hair)
    f.brows(hair, 1.0)
    hc_ = f.J["head"]
    hx = unit(f.hp(1, 0, 0) - hc_)
    band = [f.hp(-1.75, 0.0, 0.3), f.hp(-1.7, 0.0, 1.3), f.hp(-1.05, 0.0, 2.15), f.hp(0, 0.0, 2.45),
            f.hp(1.05, 0.0, 2.15), f.hp(1.7, 0.0, 1.3), f.hp(1.75, 0.0, 0.3)]
    sc.chain(band, [0.2] * len(band), M["GUN"], k=0.05)
    for s_ in (-1, 1):
        cp = f.hp(s_ * 1.62, 0.05, -0.15)
        sc.cylinder(cp, hx, 0.72, 0.3, 0.12, M["BLACK"], k=0.05, sharp=0.97)
        sc.cylinder(cp + hx * s_ * 0.3, hx, 0.5, 0.06, 0.03, M["GUN_LT"], k=0.02, sharp=1.0)
        sc.capsule(f.hp(s_ * 1.75, 0.0, 0.3), cp + hx * s_ * 0.1, 0.18, None, M["GUN"], k=0.04)
    return f


# ---------------------------------------------------------------- cultists: bone lyre
def ct_bard(sc):
    """Cultist bard striding, a bone lyre cradled in the left arm: curved horn arms, a skull sound box with the
    third eye cut in its brow, a bone yoke with pegs and gut strings, plucked by the right hand."""
    C = ct.C
    f = ct.cultist(sc, 13, mr.STRIDE, drop=0.7, lean=0.06, twist=0.3, head_turn=-0.3, head_tilt=0.18)
    sc.material("satin", BONE, BONE_DK)
    fn = unit(rot(f, (-0.35, -1, 0.05)))
    uL = ortho(fn, rot(f, (-0.12, 0, 1)))
    wL = np.cross(fn, uL)  # toward the lyre's left (the figure's left side, roughly)
    S = f.t(0.2, -4.3, 17.2)  # skull sound box centre: held out in front, so the arms don't cross
    arm_pts = {}
    for s_ in (-1, 1):
        arm_pts[s_] = [S + wL * s_ * 1.1 + uL * 0.9, S + wL * s_ * 2.9 + uL * 3.2, S + wL * s_ * 2.7 + uL * 5.9,
                       S + wL * s_ * 2.2 + uL * 7.5, S + wL * s_ * 3.0 + uL * 8.7]
    yoke_c = S + uL * 7.1
    # left hand cradles the outer horn, right hand plucks the strings
    # wL points to the figure's right, so the left hand takes the -wL horn and the right hand plucks from the
    # +wL side: neither arm reaches across the body
    hl = arm_pts[-1][1] + (arm_pts[-1][2] - arm_pts[-1][1]) * 0.3
    grip(f, L, hl, arm_pts[-1][2] - arm_pts[-1][1], wL + fn * 0.3, pole=(1, 0.3, -1))
    pl = S + uL * 2.8 + wL * 1.6 + fn * 0.9  # plucking from the right-hand side of the strings
    place_hand(f, R, pl, unit(-uL * 0.2 - wL * 0.9), -fn, "relaxed", pole=(-1, 0.4, -0.5))
    ct.finish(sc, f)
    for s_ in (-1, 1):  # horn arms, ridged
        sc.chain(arm_pts[s_], [0.62, 0.52, 0.42, 0.34, 0.16], BONE, k=0.1, sharp=0.95, noise=(0.03, 10, 2))
    sc.capsule(yoke_c - wL * 2.8, yoke_c + wL * 2.8, 0.38, None, BONE_DK, k=0.08, sharp=0.95)  # the yoke, a thighbone
    for s_ in (-1, 1):
        sc.sphere(yoke_c + wL * s_ * 2.95, 0.52, BONE_DK, k=0.1)  # its knuckle ends
    cb = yoke_c + wL * 2.95 + uL * 0.35  # a candle stuck on the outer knuckle, dripping
    sc.cylinder(cb + uL * 0.25, uL, 0.55, 0.12, 0.05, C["BRASS"], k=0.04)
    sc.cylinder(cb + uL * 1.05, uL, 0.36, 0.7, 0.08, C["WAX"], k=0.08)
    sc.capsule(cb + uL * 1.5 + fn * 0.3, cb + uL * 0.7 + fn * 0.36, 0.11, 0.14, C["WAX"], k=0.05)
    ct.candle_flame(sc, cb + uL * 1.78)
    xs = np.linspace(-1.3, 1.3, 6)
    for x in xs:  # tuning pegs (finger bones) and gut strings
        sc.capsule(yoke_c + wL * x + fn * 0.25, yoke_c + wL * x + fn * 0.25 + uL * 0.75, 0.13, 0.1, BONE, k=0.03)
        sc.capsule(S + uL * 1.25 + wL * x * 1.1 + fn * 0.35, yoke_c + wL * x + fn * 0.2, 0.1, None, "#c8a878",
                   k=0.02, sharp=1.0)
    sc.box(S + uL * 1.2 + fn * 0.35, (1.7, 0.18, 0.22), 0.08, C["IRON"], axes=(wL, uL), k=0.05)  # tailpiece
    skull(sc, S, fn, uL, 2.0, third_eye=C["SIGIL"])
    # red cords with finger-bone charms hanging from the yoke
    for x in (-2.4, 2.5):
        a = yoke_c + wL * x
        sc.chain([a, a - uL * 1.0 + fn * 0.2, a - uL * 1.8], [0.1, 0.1, 0.1], "#8a1a1a", k=0.04)
        sc.capsule(a - uL * 1.8, a - uL * 2.6, 0.16, 0.12, BONE, k=0.03)
    return f


# ---------------------------------------------------------------- the misremembered: bone flute
def fmr_bard(sc):
    """Fern-soldier piper, swaying mid-step, a long bone flute held sideways to the mouth of her bark helm,
    a curl of vine and leaves spilling from its end as the tune."""
    f = fae.fern_soldier(sc, 12, mr.STRIDE, drop=0.7, lean=0.04, twist=0.3, head_turn=0.2, head_tilt=0.12)
    hc = f.J["head"]
    hx = unit(f.hp(1, 0, 0) - hc)
    hf = unit(f.hp(0, -1, 0) - hc)
    hu = unit(f.hp(0, 0, 1) - hc)
    m = f.hp(0, -2.4, -1.35)               # embouchure, just in front of the helm's mouth opening
    d = unit(-hx * 1.0 - hf * 0.12 - hu * 0.22)  # flute runs out to her right, dipping a little
    a, b = m - d * 1.6, m + d * 11.0
    gL, gR = m + d * 2.7, m + d * 6.2
    grip(f, L, gL, d, unit(hu * 0.8 - hf * 0.6), pole=(1, -0.2, -1))
    grip(f, R, gR, d, unit(hu * 0.9 + hf * 0.3), pole=(-1, 0.4, -1))
    fae.finish(sc, f, 12)
    # the flute: a long bone, knobbed at both ends, darker towards the mouth from handling
    sc.capsule(a, b, 0.42, 0.46, BONE, k=0.05, sharp=0.97, noise=(0.02, 9, 1))
    sc.ellipsoid(b + d * 0.2, (0.7, 0.6, 0.55), BONE, axes=(d, perp_frame(d)[0]), k=0.15)
    sc.ellipsoid(a - d * 0.1, (0.55, 0.55, 0.5), BONE, axes=(d, perp_frame(d)[0]), k=0.15)
    top = ortho(d, hu)
    for i, t in enumerate((3.9, 4.6, 5.3, 7.3, 8.0, 8.7)):  # finger holes along the top
        q = sc.surface(m + d * t + top * 2.0, -top, reach=3)
        if q is not None:
            sc.sphere(q, 0.15, None, op="s", k=0.02)
            sc.point(q - top * 0.1, fae.BARK)
    q = sc.surface(m + top * 2.0, -top, reach=3)
    if q is not None:
        sc.sphere(q, 0.2, None, op="s", k=0.02)
    for t in (1.0, 4.95, 9.9):  # bound with cedar bands
        sc.torus(m + d * t, d, 0.48, 0.1, colour=fae.CEDAR, k=0.03)
    # the tune: a vine curling out of the far end, putting out leaves
    vine = []
    o1, o2 = perp_frame(d)
    for t in np.linspace(0, 1, 11):
        ang = t * 4.0
        vine.append(b + d * (0.4 + 4.5 * t) + (o1 * np.cos(ang) + o2 * np.sin(ang)) * 1.2 * t + hu * 1.8 * t)
    sc.chain(vine, list(np.linspace(0.24, 0.12, 11)), fae.MOSS, k=0.05)
    for j, p in enumerate(vine[2::2]):
        o = unit((o1 * np.cos(j * 2.1) + o2 * np.sin(j * 2.1)) + hu * 0.3)
        sc.capsule(p, p + o * 0.5, 0.1, 0.08, fae.MOSS, k=0.03)
        sc.ellipsoid(p + o * 0.95, (0.5, 0.14, 0.24), fae.FERN_LT if j % 2 else fae.FERN, axes=(o, d), k=0.04)
    sc.sphere(vine[-1], 0.22, fae.AMBER, k=0.04, mat="glow")
    # a gauze ribbon tied on near the mouth end, trailing down
    r0 = m - d * 0.9
    sc.torus(r0, d, 0.48, 0.12, colour=fae.GAUZE, k=0.03)
    sc.chain([r0 - hu * 0.3, r0 - hu * 1.6 + hf * 0.3, r0 - hu * 2.8 + hf * 0.1 + d * 0.4], [0.2, 0.18, 0.12],
             fae.GAUZE, k=0.08)
    return f


BARDS = {"lg_bard": lg_bard, "sq_bard": sq_bard, "rd_bard": rd_bard, "ma_bard": ma_bard, "ma_bard_b": ma_bard_b, "ct_bard": ct_bard,
         "fmr_bard": fmr_bard}
