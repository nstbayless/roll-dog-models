"""Wanderers: a rider on a thematic two-wheeler (or skiff) and a packrat staggering under a towering load, for
the fae, the elven host and the kobolds; each in its army's own look and built from that army's helpers.
  fae_rider       a fern-soldier on a forest's memory of a motorbike: wooden cartwheels on a root frame, antler
                  handlebars, a mossy seat, driven by a humming wasp-nest that puffs amber pollen; wood rifle raised
  fae_packrat     a fern-soldier under a crooked tower of twigs, acorns, a cracked teacup, a bark boot, a tree-ring
                  clock, a giant spoon and a bird's nest with eggs on top; rifle slung
  elf_rider       an elf on a motorbike given the elven treatment (leaf mudguards, filigree, moonstone lamp)
  elf_packrat     an elf under an elegant, absurd heap of bags, scroll cases, a harp and potted saplings
  kobold_rider    a kobold on a rattling ore-cart motorbike with a smoking boiler, candles on the bars, big musket
  kobold_packrat  a kobold under ore sacks, pickaxes, pots, candles, trinkets and a stolen egg
  fae_wounded     a fern-soldier down on one knee on her planted rifle, a split in her bark weeping amber sap
  elf_wounded     an elf down on one knee on her rifle, a bloodied thigh dressing, a broken arrow in the shoulder
  kobold_wounded  a kobold slumped on its musket: rag-bound arm and tail, dented cap, guttering candle
  fae_sergeant    waving the line on, a reed whistle in her teeth, leaf chevrons stuck on upside-down
  fae_kneeling    a fern rifleman firing from one knee
  fae_scout       crouched, spying through a hollow-twig monocular with an acorn-cup eyepiece
  fae_arcanist    gauze robe, a staff of twisted roots cradling a glowing seed, seed-lights over the palm
  fae_chaplain    a book of pressed leaves, a gourd censer puffing spores, a crooked cross of two twigs
  fae_flyer       two hollow logs on her back blowing dandelion fluff and pollen for thrust; flight stand
  elf_flyer       a silver glider pack with leaf wings and moonlight jets; flight stand
  kobold_flyer    two powder kegs with candle fuses and sparking flame for thrust; flight stand
  *_necromancer   fae grave-witch with moth-spirits; kobold candle-skull shaman with a ghost-light jar; raider
                  junk-shaman with a car-battery staff and jumper-cabled skulls; hooded cultist with a skull censer
                  and femur staff; orc grave-caller with a bone totem raising spectral hands from a grave
Shared pieces: wheel_x (spoked wheel turning about X), tower (a crooked lashed pole up the load, every item
touching it), strap (pack strap probed over the shoulder), slung (a long gun hung muzzle-down at the right side)."""
import numpy as np

from body import R, L, sgn, flight_stand
from scene import unit, perp_frame
from squad import place_hand, hold, KNEEL, KNEEL_DROP, STAND
from horde import hold_shaft, skirt
from marines import aim_dir, shouldered
from specialists import wisp
import fae
import elfarmy as ea
import kobolds as kb
from vehicles import lamp
from captives import probe_ring
from bards import skull
import raiders as rd
import cultists as ct
import greenskins as gs
from greenskins import crackle


# ---------------------------------------------------------------- shared
def wheel_x(sc, c, r, w, tyre, rim, spoke, hub, n=8):
    """A spoked wheel standing upright, turning about X."""
    c = np.asarray(c, float)
    X = np.array([1.0, 0, 0])
    sc.cylinder(c, X, r, w / 2, 0.2, tyre, k=0.06)
    sc.cylinder(c, X, r - 0.45, w / 2 + 0.04, 0.1, rim, k=0.05)
    for s_ in (-1, 1):
        o = c + X * s_ * (w / 2 + 0.06)
        for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
            rr = np.array([0, np.cos(a), np.sin(a)])
            sc.capsule(o + rr * r * 0.2, o + rr * (r - 0.5), 0.17, None, spoke, k=0.03)
    sc.cylinder(c, X, r * 0.24, w / 2 + 0.35, 0.08, hub, k=0.04)


def tower(sc, base, L_, side, back, colour, r=0.38, lean=0.9, sway=0.9):
    """A crooked pole lashed up through the load from base: returns at(t) -> (point, up) along it."""
    base = np.asarray(base, float)
    z = np.array([0, 0, 1.0])

    def at(t):
        p = base + z * L_ * t + side * sway * np.sin(np.pi * t) + back * lean * t * t * L_ / 10
        q = base + z * L_ * (t + 0.01) + side * sway * np.sin(np.pi * (t + 0.01)) + back * lean * (t + 0.01) ** 2 * L_ / 10
        return p, unit(q - p)
    pts = [at(t)[0] for t in np.linspace(0, 1, 12)]
    sc.chain(pts, [r] * 12, colour, k=0.06, noise=(0.03, 6, 1))
    return at


def strap(sc, f, x, colour, r=0.26):
    """A pack strap over the shoulder on side x (+1 left, -1 right), every point probed onto the body."""
    pts = []
    for y, zz in ((2.4, 20.5), (1.9, 23.2), (0.6, 24.6), (-1.0, 24.2), (-2.2, 22.4), (-2.4, 20.0), (-2.1, 17.8)):
        c = f.t(x * 1.0, y * 0.25, zz)
        p = f.t(x * 1.75, y, zz)
        d = unit(p - c)
        q = sc.surface(c + d * 6.0, -d, reach=6.0)
        if q is not None:
            pts.append(q + d * r * 0.5)
    if len(pts) > 2:
        sc.chain(pts, [r] * len(pts), colour, k=0.06)
    return pts


def slung_axes(f):
    """Bore point, direction and top for a long gun hung muzzle-down at the right hip."""
    rot = ea.rot
    d = unit(rot(f, (-0.12, 0.15, -1)))
    u = unit(rot(f, (-1, 0, 0)) - d * np.dot(rot(f, (-1, 0, 0)), d))
    return f.t(-3.5, 0.6, 18.6), d, u


# ---------------------------------------------------------------- the fae
SEAT_FAE = (((-2.3, -5.6, 11.5), (-2.5, -4.6, 6.0), (0.1, -1, -0.15)),
            ((2.3, -5.6, 11.5), (2.5, -4.6, 6.0), (-0.1, -1, -0.15)))


def fae_seated(sc, seed, legs, drop, radius=10.5, **kw):
    """fern_soldier with both feet off the ground (riding): boots drawn along the shins, feet along the given
    toes."""
    fae.materials(sc)
    fae.fae_base(sc, seed, radius=radius)
    f = fae.Figure(sc, fae.no_skin(sc, seed), build="slim", female=True, drop=drop, eye=fae.AMBER, nose=0.85,
                   lips="#7a4a3a", **kw)
    fae.gloved(sc, f)
    f._seed = seed
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft, grounded=False)
    f.trousers(fae.LEAF, thick=0.24)
    for sd, (kn, an, ft) in zip((R, L), legs):
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        top = an + (kn - an) * 0.55
        sc.capsule(an - unit(kn - an) * 0.2, top, 0.62, 0.72, fae.BARK, sharp=0.9, k=0.3)
        sc.torus(top, kn - an, 0.74, 0.2, colour=fae.BARK_LT, sharp=1.0, k=0.1)
        fd = unit(np.asarray(ft, float))
        sc.ellipsoid(an + fd * 0.9 + unit(an - kn) * 0.3, (0.7, 1.5, 0.6), fae.BARK,
                     axes=(unit(np.cross(fd, (0, 0, 1))), fd), k=0.3, sharp=0.9)
    f.torso(colour=fae.PINE)
    f.shirt(fae.PINE, thick=0.22)
    f.shirt(fae.CEDAR_DK, thick=0.42, noise=(0.07, 5, 1))
    return f


def fae_rider(sc):
    """A fern-soldier riding the wood's memory of a motorbike: two wooden cartwheels on a frame of grown roots,
    antler handlebars, a seat of moss; where the engine should be, a papery wasp-nest hums and puffs amber pollen
    out behind. Wood rifle raised one-handed at the port, the other glove on an antler."""
    seed = 35
    WASP, WASP_DK = "#a89878", "#7e705a"
    f = fae_seated(sc, seed, SEAT_FAE, drop=4.9, radius=12.0, lean=0.15, twist=-0.1, head_turn=0.2,
                   head_tilt=0.05)
    sc.material("glow", fae.AMBER, "#ffd070")
    sc.material("matte", WASP, WASP_DK)
    z = np.array([0, 0, 1.0])
    rw, fw_ = np.array([0, 7.2, 6.4]), np.array([0, -7.2, 6.4])
    for c in (rw, fw_):
        wheel_x(sc, c, 3.4, 1.0, fae.CEDAR_DK, fae.CEDAR, fae.CEDAR_LT, fae.BARK, n=10)
    head = np.array([0, -5.4, 13.4])
    seat = np.array([0, 0.9, 10.2])
    rng = np.random.default_rng(seed)

    def root(pts, r0, r1):
        sc.chain([np.asarray(p, float) for p in pts], list(np.linspace(r0, r1, len(pts))), fae.BARK, k=0.12,
                 noise=(0.06, 5, 1))
    for x in (-1, 1):  # fork roots straddling the front wheel, stays to the rear hub
        root([head + np.array([x * 0.5, 0, -0.5]), fw_ + np.array([x * 1.0, 1.4, 3.0]), fw_ + np.array([x * 0.95, 0, 0])],
             0.55, 0.4)
        root([seat + np.array([x * 0.6, 1.2, -0.4]), rw + np.array([x * 1.0, -1.6, 2.2]), rw + np.array([x * 0.95, 0, 0])],
             0.5, 0.38)
        root([np.array([x * 0.3, -1.6, 6.6]), rw + np.array([x * 1.0, -1.8, -0.6]), rw + np.array([x * 0.95, 0, 0])],
             0.45, 0.35)
    root([head, np.array([0, -2.6, 12.0]), seat + np.array([0, 0, -0.3])], 0.7, 0.6)  # top tube
    root([head, np.array([0, -4.2, 9.4]), np.array([0, -2.0, 6.8])], 0.6, 0.5)      # down tube
    for x in (-1, 1):  # foot-pegs: rootlets out to the boots
        root([np.array([0, -2.4, 7.0]), np.array([x * 1.6, -3.6, 6.0]), np.array([x * 2.6, -4.3, 5.4])], 0.4, 0.25)
    for i in range(6):  # little roots hanging off the frame
        p = np.array([rng.uniform(-0.3, 0.3), rng.uniform(-4.0, 3.0), rng.uniform(7.0, 11.0)])
        q = sc.surface(p + np.array([0, 0, -4.0]), (0, 0, 1), reach=4.0)
        if q is not None:
            root([q, q + np.array([rng.uniform(-0.6, 0.6), rng.uniform(-0.5, 0.5), -1.2])], 0.18, 0.08)
    sc.ellipsoid(seat + z * 0.3, (1.9, 3.0, 0.85), fae.MOSS, k=0.3, noise=(0.06, 6, 0))   # mossy seat
    for x in (-1, 1):  # antler handlebars
        pts = [head + z * 0.6, head + np.array([x * 1.4, -0.4, 1.4]), head + np.array([x * 3.0, -0.6, 2.2]),
               head + np.array([x * 3.6, -0.2, 3.0])]
        sc.chain(pts, [0.42, 0.36, 0.3, 0.22], fae.ANTLER, k=0.08)
        for j, (p0, dd) in enumerate(((pts[1], (x * 0.2, -0.5, 1)), (pts[2], (x * 0.4, 0.3, 1)))):
            sc.chain([p0, p0 + np.array(dd) * 1.2, p0 + np.array(dd) * 2.0 + np.array([x * 0.3, 0, 0.3])],
                     [0.22, 0.15, 0.06], fae.ANTLER, k=0.05)
    nest = np.array([0, -1.4, 7.4])  # the engine: a papery wasp-nest
    sc.ellipsoid(nest, (1.9, 2.7, 2.1), WASP, k=0.2, noise=(0.03, 6, 0))
    for zz in (-1.0, -0.3, 0.4, 1.1):
        rr = 1.9 * np.sqrt(max(0.05, 1 - (zz / 2.1) ** 2))
        sc.torus(nest + z * zz, (0, 0.15, 1), rr * 1.0, 0.12, Rv=rr * 1.42, colour=WASP_DK, k=0.05)
    sc.sphere(nest + np.array([0, 2.5, -0.4]), 0.55, None, op="s", k=0.05)
    for i, x in enumerate((-1, 1)):  # puffs of amber pollen out behind, like exhaust
        a = nest + np.array([x * 1.2, 1.6, -0.4])
        wisp(sc, a, a + np.array([x * 2.0, 6.5, 3.5]), fae.AMBER, seed=360 + i, curl=0.4, r0=0.32, r1=0.18)
        wisp(sc, a, a + np.array([x * 2.8, 5.0, 1.0]), "#ffd070", seed=370 + i, curl=0.5, r0=0.26, r1=0.14)
    # the rider: left glove on the left antler, right hand raising the wood rifle
    gl = head + np.array([3.0, -0.6, 2.2])
    hold_shaft(f, L, gl, (1, 0, 0.3), (0, 0.3, -1), pole=(1, 0.3, -0.6))
    d = unit((-0.15, -0.55, 0.82))
    u = unit(np.array([0, 1.0, 0.25]) - d * np.dot((0, 1.0, 0.25), d))
    P0 = f.J["shoulderR"] + np.array([-0.9, -4.2, -1.4])
    hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.6))
    G = P0 - unit(u - d * 0.25) * 0.85
    with sc.scaled(fae.HEROIC, pivot=G):
        fae.wood_rifle(sc, P0, d, u)
    fae.finish(sc, f, seed, fruit=False, wind=True)
    return f


def fae_packrat(sc):
    """A fern-soldier staggering forward under a tottering heap of the wood's misremembered treasures, lashed up a
    crooked pole from a wicker basket: a leaf-sack of acorns, twig bundles, a giant cracked teacup on its saucer, a
    bark boot, a tree-ring clock, a stack of bark plates, a wooden spoon, a bird's nest with three eggs and a great
    leaf held up over it all like an umbrella; gloves white-knuckled on the straps, rifle slung at the hip."""
    seed = 33
    CUP, CUP_DK, EGG = "#e6e0d2", "#7a8aa0", "#a8c0cc"
    f = fae.fern_soldier(sc, seed, fae.STRIDE, drop=1.4, lean=0.34, twist=0.15, head_turn=0.25, head_tilt=-0.1)
    sc.material("gloss", CUP, CUP_DK, EGG)
    rot = ea.rot
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    fc = -Y
    z = np.array([0, 0, 1.0])
    bk = f.t(0, 3.4, 20.0)  # wicker basket on the back
    sc.ellipsoid(bk, (2.4, 1.8, 2.9), fae.CEDAR_LT, axes=(X, Y), k=0.2, noise=(0.05, 8, 1))
    for zz in (-1.6, -0.5, 0.6, 1.7):
        sq = np.sqrt(1 - (zz / 3.0) ** 2)
        sc.torus(bk + z * zz, z, 2.3 * sq, 0.12, Rv=1.75 * sq, u=X, colour=fae.CEDAR_DK, k=0.04)
    for sd in (R, L):
        x = sgn(sd)
        place_hand(f, sd, f.t(x * 1.7, -2.5, 21.4), rot(f, (0, -0.2, 1)), rot(f, (0, 1, 0)), "fist",
                   pole=(x, 0.4, -0.8))
    rng = np.random.default_rng(seed)
    at = tower(sc, bk + z * 1.0 + Y * 0.6, 19.0, X * 0.7, Y, fae.BARK_LT, r=0.45, lean=1.1, sway=1.1)

    def twigs(t, n=9, L_=7.0):
        p, up = at(t)
        for i in range(n):
            a = rng.uniform(0, np.pi)
            d = unit(X * np.cos(a) + Y * np.sin(a) * 0.6 + z * rng.uniform(-0.25, 0.25))
            o = p + up * rng.uniform(-0.5, 0.5)
            sc.capsule(o - d * L_ * 0.5, o + d * L_ * 0.5, 0.22, 0.12, (fae.BARK, fae.BARK_LT)[i % 2], k=0.04)
        sc.torus(p, up, 0.9, 0.22, colour=fae.MOSS, k=0.05)  # vine lashing

    def sack(t, off, size, col=fae.LEAF, acorns=False):
        p, up = at(t)
        c = p + off
        sc.ellipsoid(c, size, col, axes=(X, Y), k=0.3, noise=(0.04, 6, 0))
        sc.torus(c + z * size[2] * 0.82, z, size[0] * 0.3, 0.18, colour=fae.MOSS, k=0.04)
        if acorns:
            for i in range(7):
                a = rng.uniform(0, 2 * np.pi)
                ac = c + z * size[2] * 0.95 + (X * np.cos(a) + Y * np.sin(a)) * rng.uniform(0.2, 1.1)
                sc.ellipsoid(ac, (0.55, 0.55, 0.72), fae.CEDAR, k=0.05)
                sc.ellipsoid(ac + z * 0.55, (0.6, 0.6, 0.35), fae.CONE, k=0.05, noise=(0.05, 9, 0))
    sack(0.0, X * 0.3, (3.3, 2.5, 2.4), acorns=False)
    twigs(0.1)
    sack(0.17, -X * 2.0, (2.4, 2.0, 2.0), col=fae.MOSS, acorns=True)
    p, up = at(0.2)  # the giant cracked teacup on its saucer, out to the left
    cc = p + X * 2.6
    sc.cylinder(cc - z * 1.8, z, 3.3, 0.22, 0.12, CUP, k=0.05)
    sc.cylinder(cc, z, 2.5, 1.6, 0.35, CUP, k=0.08)
    sc.cylinder(cc + z * 1.55, z, 2.15, 0.08, 0.05, "#6a4a2a", k=0.03)
    sc.torus(cc + X * 2.7, Y, 0.8, 0.24, colour=CUP, k=0.04)
    sc.torus(cc + z * 0.8, z, 2.52, 0.12, colour=CUP_DK, k=0.02)
    q = sc.surface(cc + fc * 5 + z * 0.4, -fc, reach=6)
    if q is not None:
        sc.chain([q + z * 1.5, q + z * 0.7 + X * 0.25, q - z * 0.2 - X * 0.15, q - z * 1.1 + X * 0.2],
                 [0.08] * 4, "#4a3a2a", k=0.01)
    p, up = at(0.3)  # a bark boot dangling off the right
    bt = p - X * 2.4
    sc.capsule(p - X * 0.3, bt, 0.25, None, fae.MOSS, k=0.04)
    sc.capsule(bt, bt - X * 0.4 - z * 2.4, 1.0, 1.05, fae.BARK, k=0.2)
    sc.ellipsoid(bt - X * 0.4 - z * 3.0 + fc * 1.0, (1.05, 1.9, 0.75), fae.BARK, axes=(X, fc), k=0.2)
    sc.torus(bt + z * 0.2, z, 1.07, 0.2, colour=fae.BARK_LT, k=0.04)
    p, up = at(0.42)  # the tree-ring clock facing the viewer
    ck = p + fc * 1.0
    sc.cylinder(ck, fc, 2.8, 0.4, 0.12, fae.CEDAR_LT, k=0.05)
    for rr in (0.9, 1.6, 2.3):
        sc.torus(ck + fc * 0.42, fc, rr, 0.07, colour=fae.CEDAR, k=0.01)
    sc.cylinder(ck, fc, 2.85, 0.25, 0.05, fae.BARK, k=0.03)
    sc.capsule(ck + fc * 0.5, ck + fc * 0.5 + z * 1.9, 0.12, 0.06, fae.BARK, k=0.02)
    sc.capsule(ck + fc * 0.5, ck + fc * 0.5 + X * 1.2 - z * 0.4, 0.12, 0.06, fae.BARK, k=0.02)
    sack(0.5, X * 2.0 + Y * 0.6, (2.2, 1.9, 1.8), col=fae.LEAF_LT)
    p, up = at(0.58)  # a stack of bark plates
    for i in range(4):
        sc.cylinder(p - X * 1.6 + z * (i * 0.42 - 0.6), z, 1.9 - 0.08 * i, 0.16, 0.08, (fae.BARK_LT, fae.CEDAR)[i % 2],
                    k=0.04)
    twigs(0.68, n=8, L_=6.0)
    p, up = at(0.74)  # the giant wooden spoon stuck out at an angle
    sd_ = unit(X * 0.8 + z * 0.6 - Y * 0.2)
    sc.capsule(p - sd_ * 1.2, p + sd_ * 5.0, 0.34, 0.26, fae.CEDAR, k=0.05)
    sc.ellipsoid(p + sd_ * 6.2, (1.1, 1.6, 0.45), fae.CEDAR, axes=(np.cross(sd_, Y), sd_), k=0.08)
    p, up = at(0.86)  # the bird's nest with three eggs
    sc.torus(p, z, 2.3, 0.85, colour=fae.BARK_LT, k=0.15, noise=(0.08, 8, 1))
    sc.ellipsoid(p - z * 0.4, (2.2, 2.2, 0.8), fae.BARK, k=0.15)
    for i, a in enumerate((0.4, 2.5, 4.4)):
        sc.ellipsoid(p + np.array([np.cos(a), np.sin(a), 0]) * 0.95 + z * 0.35, (0.65, 0.65, 0.85), EGG, k=0.05)
    p, up = at(1.0)  # and a great leaf held over it all like an umbrella
    lc = p + z * 2.4 + X * 0.5
    sc.capsule(p - z * 1.0, lc, 0.22, 0.16, fae.FERN, k=0.04)
    sc.ellipsoid(lc + z * 0.2, (3.6, 2.6, 0.5), fae.FERN, axes=(unit(X + z * 0.2), Y), k=0.15)
    sc.ellipsoid(lc + z * 0.55, (3.3, 2.3, 0.3), fae.FERN_LT, axes=(unit(X + z * 0.2), Y), k=0.1,
                 clip=(-z, lc + z * 0.5))
    for sd in (R, L):  # basket straps
        strap(sc, f, sgn(sd), fae.BARK_LT)
    P0, d, u = slung_axes(f)
    with sc.scaled(fae.HEROIC, pivot=P0):
        fae.wood_rifle(sc, P0, d, u)
    sc.chain([P0 - d * 2.6 * fae.HEROIC + u * 0.3, f.t(-3.0, 0.8, 23.0), f.t(-2.2, 0.0, 24.6)], [0.14] * 3, fae.MOSS,
             k=0.05)
    fae.finish(sc, f, seed, fruit=False, fronds=False, wind=False)
    return f


# ---------------------------------------------------------------- the elves
def elf_rider(sc):
    """An elf outrider on a conventional motorbike given the elven treatment: a silver frame and ivory tank with a
    carved leaf inlaid down its top and the crescent on each flank, silver filigree scrolling along the tank, tall
    slender spoked wheels under leaf-shaped green mudguards with silver midribs, a moonstone headlamp cupped in
    silver leaves, a green leather saddle, a tail swept up into a frond curl, a living-wood vine twined up the
    forks. One hand on the bars, the other holding her repeater raised at the port."""
    from outriders import bike, hands_on_bars, RIDE, RIDE_DROP, TOES
    seed = 37
    E = ea.E
    f = ea.elf(sc, seed, RIDE, drop=RIDE_DROP, lifted=(R, L), toes=TOES, skirt_=False, lean=0.15, twist=-0.2,
               head_turn=0.3, head_tilt=0.02, female=True, radius=15.0)
    Cb = dict(frame=E["SILVER"], tank=E["IVORY"], seat=E["NIGHT"], metal=E["SILVER_DK"], tyre="#1e2028")
    B = bike(sc, Cb, yr=6.6, rr=3.2, yf=-10.8, rf=2.9, head=(0, -6.4, 12.4), bars="flat", spokes=10)
    Fc, Rc, H = B["front"], B["rear"], B["head"]
    ea.leaf_fender(sc, Fc, 2.9, 1.5, E["NIGHT"], vein=E["SILVER"], a0=25, a1=150, tail=0.6)
    ea.leaf_fender(sc, Rc, 3.2, 1.9, E["NIGHT"], vein=E["SILVER"], a0=35, a1=175, tail=1.0)
    for x in (-1, 1):  # mudguard stays onto the fork legs and the swingarm
        sc.capsule(Fc + np.array([x * 0.95, 0, 0.6]), Fc + np.array([x * 0.95, -0.4, 3.4]), 0.2, None, E["SILVER"],
                   k=0.05)
        sc.capsule(Rc + np.array([x * 1.2, 0, 0.5]), Rc + np.array([x * 1.2, -0.6, 3.7]), 0.22, None, E["SILVER"],
                   k=0.05)
    tk = B["tank"]
    pts, nrms = ea.probe(sc, [(0, tk[1] + y, tk[2] + 6) for y in np.linspace(-2.0, 2.2, 10)], [(0, 0, -1)] * 10,
                         lift=-0.02)
    if len(pts) > 3:
        ea.carved_leaf(sc, pts, nrms, 0.7, E["WOOD"], vein=E["SILVER"], th=0.1, k=0.08)
    for x in (-1, 1):
        ea.crescent(sc, tk + np.array([x * 1.5, 0.2, -0.1]), (x, 0, 0), size=0.6, colour=E["GOLD"])
        fp, fn = ea.probe(sc, [(x * 4, tk[1] + y, tk[2] - 0.6) for y in np.linspace(-2.2, 2.4, 9)], [(-x, 0, 0)] * 9)
        if len(fp) > 3:
            ea.filigree(sc, fp, fn, r=0.07, curls=(2, 5), size=0.35)
    sc.capsule(H, B["lamp"] + np.array([0, -0.2, 0]), 0.45, 0.4, E["SILVER"], k=0.1)  # the lamp's bracket
    ea.moon_lamp(sc, B["lamp"] + np.array([0, -0.3, 0]), (0, -1, 0.05), 0.6)
    ea.tail_curl(sc, B["tail"] + np.array([0, 1.2, 0.2]), length=0.7, colour=E["IVORY"])
    fd = B["fork"]
    for x in (-1, 1):  # a vine of living wood twined up each fork leg, leaves budding from it
        a, b = H + X_ * x * 0.95 - fd * 0.4, Fc + X_ * x * 0.95 + fd * -0.2 + fd * 2.0
        u_, v_ = perp_frame(unit(b - a))
        vp = [a + (b - a) * t + (u_ * np.cos(t * 9 + x) + v_ * np.sin(t * 9 + x)) * 0.5 for t in np.linspace(0, 1, 12)]
        ea.living_wood(sc, vp, 0.16, 0.14, E["WOOD_DK"], strand=False, leaves=(4, 8), leaf_size=0.7, seed=50 + x)
    hands_on_bars(f, B["grips"], sides=(L,))
    d = unit((-0.2, -0.45, 0.87))
    u = unit(np.array([0, 1.0, 0.3]) - d * np.dot((0, 1.0, 0.3), d))
    P0 = f.J["shoulderR"] + np.array([-1.0, -3.6, -0.6])
    hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.6))
    ea.repeater(sc, P0, d, u)
    ea.finish(sc, f, seed, head="helm", cloak_="short", tab=False)
    return f


X_ = np.array([1.0, 0, 0])


def elf_packrat(sc):
    """An elf bent under an elegant, absurd heap lashed to a silver-shod staff: green and ivory bags tied with gold
    cord, a rolled carpet, a bundle of scroll cases, a crescent harp, a tower of books, an oval mirror and two potted
    saplings riding on top; both hands on the straps, long rifle slung at the hip."""
    seed = 34
    E = ea.E
    f = ea.elf(sc, seed, ea.STRIDE, drop=1.2, lean=0.32, twist=0.12, head_turn=-0.25, head_tilt=-0.08, hem=8.0)
    rot = ea.rot
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    fc = -Y
    z = np.array([0, 0, 1.0])
    bk = f.t(0, 3.2, 20.4)
    sc.box(bk, (2.2, 1.4, 2.8), 0.6, E["NIGHT_DK"], axes=(X, Y), k=0.2)
    sc.box(bk + z * 2.4 + Y * 0.1, (2.25, 1.5, 0.5), 0.3, E["NIGHT"], axes=(X, Y), k=0.1)
    for sd in (R, L):
        x = sgn(sd)
        place_hand(f, sd, f.t(x * 1.7, -2.4, 21.4), rot(f, (0, -0.2, 1)), rot(f, (0, 1, 0)), "fist",
                   pole=(x, 0.4, -0.8))
    at = tower(sc, bk + z * 1.8 + Y * 0.5, 19.0, -X * 0.7, Y, E["SILVER_DK"], r=0.38, lean=1.0, sway=1.0)
    rng = np.random.default_rng(seed)

    def bag(t, off, size, col):
        p, up = at(t)
        c = p + off
        sc.ellipsoid(c, size, col, axes=(X, Y), k=0.3, noise=(0.03, 5, 0))
        sc.torus(c + z * size[2] * 0.8, z, size[0] * 0.35, 0.16, colour=E["GOLD"], k=0.03)
        sc.ellipsoid(c + z * size[2] * 1.05, (size[0] * 0.3, size[1] * 0.3, 0.5), col, axes=(X, Y), k=0.1)
    bag(0.0, X * 0.4, (3.2, 2.4, 2.3), E["IVORY_DK"])
    p, up = at(0.12)  # a rolled carpet across the load
    sc.capsule(p - X * 4.2 + z * 0.3, p + X * 4.2 + z * 0.3, 1.15, None, E["NIGHT"], k=0.08)
    for s_ in (-1, 1):
        sc.cylinder(p + X * s_ * 4.25 + z * 0.3, X, 1.0, 0.1, 0.04, E["IVORY"], k=0.02)
        sc.torus(p + X * s_ * 2.6 + z * 0.3, X, 1.2, 0.12, colour=E["GOLD"], k=0.02)
    bag(0.22, -X * 2.1 + Y * 0.3, (2.4, 2.0, 1.9), E["NIGHT_LT"])
    p, up = at(0.3)  # bundle of scroll cases, crosswise
    for i in range(6):
        a = (i - 2.5) * 0.2
        dd = unit(X * np.cos(a) + Y * np.sin(a) * 0.6 + z * 0.08 * (i - 2.5))
        o = p + X * 0.8 + z * (0.5 * (i % 2)) + Y * 0.3 * (i - 2.5)
        sc.capsule(o - dd * 3.6, o + dd * 3.6, 0.5, None, (E["WOOD"], E["IVORY"], E["NIGHT"])[i % 3], k=0.05)
        for s_ in (-1, 1):
            sc.cylinder(o + dd * s_ * 3.6, dd, 0.56, 0.22, 0.05, E["SILVER"], k=0.03)
    sc.torus(p + X * 0.8 + z * 0.25, X, 1.3, 0.16, Rv=1.6, colour=E["GOLD"], k=0.03)
    p, up = at(0.42)  # the harp, standing out to the right
    ea.harp(sc, p - X * 0.4 - z * 1.0, unit(z - X * 0.3), -X, fc, H=8.0, Wd=3.6)
    bag(0.48, X * 2.0, (2.3, 1.9, 1.8), E["NIGHT"])
    p, up = at(0.6)  # a tower of books
    for i in range(6):
        a = rng.uniform(-0.35, 0.35)
        bx = unit(X * np.cos(a) + Y * np.sin(a))
        sc.box(p + z * (i * 0.72 - 1.4) + X * 0.2, (1.9, 1.4, 0.32), 0.07,
               (E["NIGHT_DK"], E["IVORY_DK"], E["NIGHT_LT"], E["WOOD_DK"])[i % 4], axes=(bx, np.cross(z, bx)), k=0.05)
    p, up = at(0.7)  # an oval silver mirror facing the viewer
    mc = p - X * 2.0 + fc * 0.6
    sc.ellipsoid(mc, (1.5, 0.25, 2.0), E["SILVER"], axes=(X, fc), k=0.05, mat="metal")
    sc.ellipsoid(mc + fc * 0.18, (1.2, 0.12, 1.7), E["MOON_LT"], axes=(X, fc), k=0.03, mat="gloss")
    sc.capsule(mc, p, 0.2, None, E["SILVER"], k=0.04)
    bag(0.78, X * 1.0, (2.0, 1.7, 1.6), E["IVORY_DK"])

    def sapling(c, h, s_):
        sc.cylinder(c, z, 1.6, 1.1, 0.25, E["IVORY"], k=0.08)
        sc.torus(c + z * 1.1, z, 1.6, 0.2, colour=E["GOLD"], k=0.03)
        sc.cylinder(c + z * 1.0, z, 1.4, 0.12, 0.05, "#4a3a2a", k=0.03)
        top = c + z * h + X * s_ * 0.5
        sc.chain([c + z * 0.9, c + z * h * 0.5 + X * s_ * 0.25, top], [0.26, 0.2, 0.14], E["WOOD_DK"], k=0.05)
        for i in range(9):
            a = i * 2.4
            lp = top + np.array([np.cos(a), np.sin(a), 0]) * 1.1 - z * (i % 3) * 0.7
            sc.ellipsoid(lp, (1.0, 0.45, 0.6), (E["NIGHT_LT"], E["NIGHT"])[i % 2],
                         axes=(unit(lp - top + z * 0.01), (0, 0, 1)), k=0.15)
            sc.capsule(top - z * (i % 3) * 0.7, lp, 0.09, None, E["WOOD_DK"], k=0.02)
    p, up = at(0.9)
    sapling(p + X * 1.3, 4.2, 1)
    p, up = at(1.0)
    sapling(p - X * 0.9 + z * 0.4, 5.0, -1)
    for sd in (R, L):
        strap(sc, f, sgn(sd), E["LEATHER"])
    P0, d, u = slung_axes(f)
    ea.long_rifle(sc, P0, d, u)
    sc.chain([P0 - d * 2.5 + u * 0.3, f.t(-3.0, 0.8, 23.0), f.t(-2.2, 0.0, 24.6)], [0.14] * 3, E["LEATHER"], k=0.05)
    ea.finish(sc, f, seed, head="bare", cloak_=False)
    return f


# ---------------------------------------------------------------- the kobolds
def kobold_rider(sc):
    """A kobold scorcher on an ore-cart motorbike: a riveted iron tub slung between two flanged mine wheels, a
    pot-boiler belching smoke behind, candles burning on the handlebars, a lamp up front; one claw on the bars and
    the big musket raised in the other, grinning."""
    seed = 29
    K = kb.K
    kb.kb_base(sc, seed, radius=12.0, timber=False)
    z = np.array([0, 0, 1.0])
    rw, fw_ = np.array([0, 5.0, 2.6 + 3.0]), np.array([0, -5.2, 2.6 + 3.0])
    for c in (rw, fw_):
        wheel_x(sc, c, 2.6, 1.2, K["IRON_DK"], kb.PLANK, kb.PLANK_DK, K["IRON"], n=8)
    tub = np.array([0, 0.4, 7.2])
    sc.box(tub, (1.5, 2.6, 1.3), 0.25, K["IRON"], k=0.08, noise=(0.02, 5, 0))
    sc.box(tub + z * 1.25, (1.6, 2.7, 0.14), 0.08, K["IRON_DK"], k=0.04)
    for y in (-2.0, 0.0, 2.0):
        for x in (-1, 1):
            sc.sphere(tub + np.array([x * 1.55, y, 0.6]), 0.14, K["IRON_LT"], k=0.02)
    for x in (-1, 1):  # forks and rear stays
        sc.capsule(fw_ + np.array([x * 0.85, 0, 0]), np.array([x * 0.7, -4.2, 11.2]), 0.3, 0.28, K["IRON_DK"], k=0.05)
        sc.capsule(rw + np.array([x * 0.85, 0, 0]), tub + np.array([x * 1.2, 2.2, 0.0]), 0.3, 0.28, K["IRON_DK"],
                   k=0.05)
        sc.capsule(np.array([x * 0.6, -1.8, 6.4]), np.array([x * 1.9, -2.6, 5.6]), 0.25, 0.22, K["IRON_DK"],
                   k=0.04)  # foot-peg
    sc.capsule(np.array([0, -4.2, 11.2]), tub + np.array([0, -2.4, 0.8]), 0.38, 0.35, K["IRON_DK"], k=0.05)
    bars = np.array([0, -4.4, 11.6])
    sc.capsule(bars + np.array([-2.4, 0.5, 0.3]), bars + np.array([2.4, 0.5, 0.3]), 0.28, None, K["IRON"], k=0.05)
    sc.sphere(bars, 0.45, K["IRON"], k=0.05)
    for x in (-1, 1):  # candles on the bar ends
        c = bars + np.array([x * 2.5, 0.5, 0.5])
        sc.capsule(c, c + z * 1.2, 0.26, 0.24, K["WAX"], k=0.04)
        sc.ellipsoid(c + z * 1.7, (0.16, 0.16, 0.38), K["FLAME"], k=0.03, mat="glow")
    lamp(sc, bars + np.array([0, -0.6, -1.0]), (0, -1, -0.1), 0.6, kb.KV)
    seat = tub + np.array([0, 0.6, 1.55])
    sc.ellipsoid(seat, (1.3, 1.9, 0.45), K["LEATHER"], k=0.2)
    bo = tub + np.array([0, 3.4, 0.6])  # pot-boiler behind the seat
    sc.capsule(bo - z * 1.0, bo + z * 0.8, 1.2, 1.1, K["IRON"], k=0.12)
    sc.sphere(bo + np.array([0, 1.1, -0.5]), 0.4, K["FLAME_DK"], k=0.05, mat="glow")
    kb.stack(sc, bo + z * 1.6 + np.array([0, 0.5, 0]), h=4.0, r=0.42)
    # the rider at kobold scale, seated by a pivot
    Sw = seat + z * 0.4
    q_seat = np.array([0, 0.1, 14.9])
    P = (Sw - kb.KS * q_seat) / (1 - kb.KS)
    rig = lambda w: P + (np.asarray(w, float) - P) / kb.KS  # noqa: E731
    legs_ = []
    for x in (-1, 1):
        kn = Sw + np.array([x * 1.6, -2.6, 0.2])
        an = Sw + np.array([x * 1.9, -2.4, -2.9])
        legs_.append((rig(kn), rig(an), (x * 0.1, -1, -0.2)))
    with sc.scaled(kb.KS, pivot=P):
        f = kb.kobold(sc, seed, tuple(legs_), drop=0.0, lean=0.25, twist=-0.1, turn=0.2, tilt=0.0, grounded=False,
                      kit=dict(pouches=2, rope=False, coil=False), tail_dir=(0.3, 1, -0.3))
        for sd, x in ((R, -1), (L, 1)):
            kb.free_foot(sc, f, sd, (x * 0.1, -1, -0.2))
        hold_shaft(f, L, rig(bars + np.array([2.0, 0.5, 0.3])), (1, 0, 0), (0, 0.3, -1), pole=(1, 0.3, -0.6))
        d = unit((-0.15, -0.5, 0.85))
        u = unit(np.array([0, 1.0, 0.3]) - d * np.dot((0, 1.0, 0.3), d))
        P0 = f.J["shoulderR"] + kb.rot(f, (-1.0, -3.8, -1.2))
        hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.6))
        kb.musket(sc, P0, d, u)
        kb.uniform(sc, f)
        kb.cap(sc, f, "lamp", seed=seed, mouth="open")
    return kb.finish_at(f, P)


def kobold_packrat(sc):
    """A kobold scurrying bent double under a tottering tower of loot lashed to a pick-haft: ore sacks, two
    pickaxes jutting out, an iron pot and a kettle, gold trinkets (coins, a goblet, a crown), candles stuck on top
    and, cradled at the summit in a rope sling, a stolen egg nearly as big as its head. Musket slung."""
    seed = 30
    K = kb.K
    GOLD, EGG, EGG_DK = "#c8a040", "#d8cbb0", "#a8987a"
    kb.kb_base(sc, seed, timber=False)
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, kb.STRIDE, drop=1.6, lean=0.4, twist=0.1, turn=-0.15, tilt=-0.2,
                      kit=dict(pouches=2, rope=False, coil=False), tail_dir=(-0.5, 1, -0.35))
        sc.material("metal", GOLD)
        sc.material("gloss", EGG)
        rot = kb.rot
        X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
        z = np.array([0, 0, 1.0])
        for sd in (R, L):
            x = sgn(sd)
            place_hand(f, sd, f.t(x * 1.8, -2.6, 21.0), rot(f, (0, -0.2, 1)), rot(f, (0, 1, 0)), "fist",
                       pole=(x, 0.4, -0.8))
        bk = f.t(0, 3.2, 20.0)
        sc.box(bk, (2.1, 1.3, 2.6), 0.5, K["CANVAS"], axes=(X, Y), k=0.25)
        rng = np.random.default_rng(seed)
        with sc.scaled(1.45, pivot=bk + z * 1.6):  # the whole heap at comic scale
            at = tower(sc, bk + z * 1.6, 19.0, X * 0.9, Y, K["WOOD"], r=0.4, lean=1.2, sway=1.3)

            def sack(t, off, size):
                p, up = at(t)
                c = p + off
                sc.ellipsoid(c, size, K["CANVAS"], axes=(X, Y), k=0.3, noise=(0.04, 6, 0))
                sc.torus(c + z * size[2] * 0.85, z, size[0] * 0.3, 0.16, colour=K["ROPE"], k=0.03)
                for i in range(4):
                    a = rng.uniform(0, 2 * np.pi)
                    sc.ellipsoid(c + z * size[2] * 0.95 + (X * np.cos(a) + Y * np.sin(a)) * 0.35, (0.45, 0.4, 0.35),
                                 K["ORE"], k=0.05, noise=(0.05, 6, 0), mat="metal")
            sack(0.06, X * 0.6, (2.5, 1.9, 1.9))
            sack(0.2, -X * 1.6, (2.0, 1.7, 1.7))
            sack(0.12, X * 2.0 + Y * 0.4, (1.7, 1.5, 1.5))
            sack(0.03, X * 3.0 + Y * 0.5, (2.4, 2.0, 2.0))  # the heap bulges out wide past both shoulders
            sack(0.06, -X * 2.9 + Y * 0.3, (2.3, 1.9, 2.1))
            p, up = at(0.17)  # a fat bedroll lashed crosswise behind
            br = p + Y * 0.9
            sc.capsule(br - X * 4.8 + z * 0.3, br + X * 4.6 - z * 0.2, 1.05, 1.0, K["RAG"], k=0.1, noise=(0.04, 6, 1))
            for t_ in (-3.4, 0.0, 3.2):
                sc.torus(br + X * t_ + z * (0.05 - 0.05 * t_ / 3.3), X, 1.08, 0.15, colour=K["ROPE"], k=0.03)
            sack(0.26, -X * 3.2 + Y * 0.2, (2.0, 1.7, 1.8))
            sack(0.24, X * 3.4 - Y * 0.2, (1.9, 1.6, 1.7))
            p, up = at(0.3)  # two pickaxes jutting out crosswise
            kb.pick(sc, p - X * 2.0, unit(X + z * 0.35), Y, length=7.0, below=0.0, w=2.6)
            kb.pick(sc, p + X * 1.6 + z * 0.6, unit(-X + z * 0.5 - Y * 0.2), -Y, length=6.0, below=0.0, w=2.2)
            p, up = at(0.42)  # an iron pot, and a kettle hanging off it
            pc = p + X * 1.2
            sc.cylinder(pc, z, 1.7, 1.1, 0.4, K["IRON_DK"], k=0.08)
            sc.cylinder(pc + z * 1.05, z, 1.4, 0.1, 0.05, "#2a2420", k=0.03)
            sc.torus(pc + z * 1.1, z, 1.75, 0.16, colour=K["IRON"], k=0.03)
            for s_ in (-1, 1):
                sc.torus(pc + X * s_ * 1.85 + z * 0.6, Y, 0.45, 0.12, colour=K["IRON"], k=0.02)
            kt = p - X * 1.7 - z * 0.8
            sc.ellipsoid(kt, (1.1, 1.1, 0.9), K["BRASS"], k=0.1)
            sc.capsule(kt + X * 0.7, kt - X * 0.1 + rot(f, (0, -1, 0)) * 1.6 + z * 0.4, 0.2, 0.12, K["BRASS"], k=0.03)
            sc.torus(kt + z * 1.0, Y, 0.65, 0.1, colour=K["BRASS"], k=0.02)
            sack(0.56, -X * 0.4 + Y * 0.3, (2.2, 1.7, 1.6))
            sack(0.46, X * 3.6 + Y * 0.3, (1.9, 1.6, 1.6))
            sack(0.5, -X * 3.2 + Y * 0.5, (1.8, 1.6, 1.5))
            p, up = at(0.68)  # trinkets: a gold goblet, a crown, a stack of coins
            gb = p + X * 1.0
            sc.cylinder(gb - z * 0.6, z, 0.6, 0.12, 0.05, GOLD, k=0.03)
            sc.capsule(gb - z * 0.5, gb + z * 0.3, 0.2, None, GOLD, k=0.03)
            sc.cone(gb[0], gb[1], gb[2] + 0.3, gb[2] + 1.5, 0.3, 0.75, GOLD, folds=0, famp=0, shell=0.1, k=0.05)
            cr = p - X * 1.2 + z * 0.2
            sc.torus(cr, z, 0.95, 0.22, colour=GOLD, k=0.04)
            for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
                o = np.array([np.cos(a), np.sin(a), 0]) * 0.95
                sc.capsule(cr + o, cr + o * 1.05 + z * 0.7, 0.16, 0.05, GOLD, k=0.02)
                sc.sphere(cr + o * 1.05 + z * 0.75, 0.14, K["BLOOD"], k=0.02)
            for i in range(5):
                sc.cylinder(p + Y * 0.75 + z * (i * 0.18 - 0.4) + X * 0.05 * i, z, 0.45, 0.1, 0.03, GOLD, k=0.02)
            sack(0.64, X * 3.3 + Y * 0.6, (1.8, 1.6, 1.5))  # and stays lumpy and wide up the top half
            sack(0.64, -X * 3.8 + Y * 0.6, (1.8, 1.6, 1.5))
            sack(0.78, X * 2.7 + Y * 0.3, (1.6, 1.4, 1.4))
            sack(0.76, -X * 2.8 + Y * 0.4, (1.7, 1.5, 1.4))
            sack(0.8, X * 0.7, (1.9, 1.6, 1.5))
            sack(0.92, -X * 1.4, (1.6, 1.4, 1.3))
            p, up = at(0.84)  # candles stuck in the top sack
            for i, a in enumerate((0.3, 2.3, 4.2)):
                c = p + X * 0.7 + np.array([np.cos(a), np.sin(a), 0]) * 0.9 + z * 1.2
                sc.capsule(c, c + z * (1.0 + 0.3 * i), 0.24, 0.22, K["WAX"], k=0.04)
                sc.ellipsoid(c + z * (1.45 + 0.3 * i), (0.14, 0.14, 0.32), K["FLAME"], k=0.03, mat="glow")
            p, up = at(1.0)  # the stolen egg in a rope sling on top
            eg = p + z * 1.6
            sc.ellipsoid(eg, (1.7, 1.7, 2.2), EGG, k=0.05)
            for a in (0.5, 1.7, 3.1, 4.4, 5.6):
                q = sc.surface(eg + np.array([np.cos(a), np.sin(a), 0.3 * np.sin(3 * a)]) * 4, -np.array([np.cos(a), np.sin(a), 0]),
                               reach=4)
                if q is not None:
                    sc.ellipsoid(q, (0.32, 0.32, 0.06), EGG_DK, axes=(np.cross((0, 0, 1), unit(q - eg)), (0, 0, 1)),
                                 k=0.02)
            for a in np.linspace(0, np.pi, 3, endpoint=False):
                dd = np.array([np.cos(a), np.sin(a), 0])
                sc.chain([eg - z * 1.9 + dd * 0.5, eg + dd * 1.75 - z * 0.3, eg + dd * 1.55 + z * 0.9], [0.16] * 3,
                         K["ROPE"], k=0.04)
                sc.chain([eg - z * 1.9 - dd * 0.5, eg - dd * 1.75 - z * 0.3, eg - dd * 1.55 + z * 0.9], [0.16] * 3,
                         K["ROPE"], k=0.04)
        for sd in (R, L):
            strap(sc, f, sgn(sd), K["LEATHER_DK"])
        P0, d, u = slung_axes(f)
        P0 = P0 + rot(f, (-0.2, 0, -1.0))
        kb.musket(sc, P0, d, u)
        sc.chain([P0 - d * 3.0 + u * 0.3, f.t(-3.0, 0.8, 23.0), f.t(-2.2, 0.0, 24.6)], [0.16] * 3, K["LEATHER_DK"],
                 k=0.05)
        kb.uniform(sc, f)
        kb.cap(sc, f, "candle", seed=seed, mouth="snarl")
    return kb.finish(sc, f)


# ---------------------------------------------------------------- the wounded
BLOOD = "#5e2622"  # dull, dark: a stain, not a splash


def crutch_p0(B, off, go, s):
    """P0 for a gun drawn scaled s about P0 + go, so that its offset `off` (from P0) lands on B."""
    return np.asarray(B, float) - go - (np.asarray(off, float) - go) * s


def crutch_pt(P0, off, go, s):
    return P0 + go + (np.asarray(off, float) - go) * s


def crutch_axes(lean=(-0.08, 0.05)):
    """A long gun planted butt-down beside the raised left knee, leaning in a little; its top faces forward."""
    d = unit(np.array([lean[0], lean[1], 1.0]))
    u = unit(np.array([0, -1.0, 0]) - d * np.dot((0, -1.0, 0), d))
    return d, u


CRUTCH_AT = np.array([4.5, -2.8, 2.9])  # the butt, sunk a hair into the base top (z 3.0)


def lean_on(f, P0, go, s, d, at, pole=(1, 0.2, -0.9)):
    """The left hand closed round the planted gun's stock at offset `at` (along d, from P0)."""
    g = crutch_pt(P0, at, go, s)
    sh = f.J["shoulderL"]
    hint = np.array([g[0] - sh[0], g[1] - sh[1], 0.0])
    hold_shaft(f, L, g, d, hint, pole=pole)


def press(sc, f, side, start, inward, fwd, pole):
    """An open hand pressed flat on the body where a probe from `start` along `inward` meets it."""
    inward = unit(inward)
    q = sc.surface(np.asarray(start, float), inward, reach=8.0)
    if q is None:
        return None
    place_hand(f, side, q - inward * 0.12, fwd, inward, "open", pole=pole)
    return q


def bandage(sc, c, axis, colour, turns=3, step=0.38, reach=4.0, cap=2.6, r=0.2, stain=None, stain_dir=None):
    """Turns of bandage probed round a limb (centre c, along axis); a dull stain on the outside if asked."""
    axis = unit(axis)
    u, v = perp_frame(axis)
    out = None
    for i in range(turns):
        cc = c + axis * (i - (turns - 1) / 2) * step
        pts = probe_ring(sc, cc, u, v, reach=reach, n=22, lift=0.1, cap=cap)
        if len(pts) > 10:
            sc.chain(pts + [pts[0]], [r] * (len(pts) + 1), colour, k=0.06, noise=(0.03, 7, 0))
            if stain_dir is not None and i == turns // 2:
                out = max(pts, key=lambda p: np.dot(p - cc, stain_dir))
    if stain and out is not None:
        n_ = unit(out - c - axis * np.dot(out - c, axis))
        sc.ellipsoid(out + n_ * r * 0.75, (0.55, 0.42, 0.1), stain, axes=(axis, unit(np.cross(n_, axis))), k=0.05)
    return out


def fae_wounded(sc):
    """A fern-soldier gone down on one knee, leaning on her planted wood rifle, one glove pressed to her side: the
    cedar-bark vest is split open beneath it and the wood under weeps amber sap down over the hip; a field dressing
    of torn gauze hangs off her, and dry leaves have come down round her knee."""
    seed = 38
    SAP, SAP_DK = "#b8781c", "#8a5414"
    f = fae.fern_soldier(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.26, twist=0.12, head_turn=-0.2, head_tilt=0.32)
    sc.material("gloss", SAP, SAP_DK)
    rot = ea.rot
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    z = np.array([0, 0, 1.0])
    d, u = crutch_axes()
    s = fae.HEROIC
    go = np.zeros(3)
    P0 = crutch_p0(CRUTCH_AT, -d * 4.0 - u * 0.25, go, s)
    lean_on(f, P0, go, s, d, d * 2.6)
    with sc.scaled(s, pivot=P0):
        fae.wood_rifle(sc, P0, d, u)
    press(sc, f, R, f.t(-6.5, -1.6, 18.8), rot(f, (1, 0.25, 0)), rot(f, (0.25, -0.55, -0.8)), pole=(-1, 0.7, -0.5))
    fae.finish(sc, f, seed, fruit=False, wind=False)
    # the split: a jagged groove down the belly beside the hand, sap welling in it and running down
    rng = np.random.default_rng(seed)
    crack = []
    for i, zz in enumerate(np.linspace(20.2, 16.6, 7)):
        x = -0.7 + 0.35 * (-1) ** i + rng.uniform(-0.1, 0.1)
        q = sc.surface(f.t(x, -6, zz), Y, reach=6.0)
        if q is not None:
            crack.append(q)
    if len(crack) > 3:
        sc.chain([q + Y * 0.12 for q in crack], [0.22] * len(crack), None, op="s", k=0.04)
        sc.chain([q + Y * 0.12 for q in crack], [0.1] * len(crack), SAP_DK, k=0.04)
        for q in crack[1::2]:  # beads welling out of the split
            sc.sphere(q - Y * 0.05, 0.2, SAP, k=0.05)
        for j, q0 in enumerate(crack[2::2]):  # runs of sap down over the belly and hip
            pts = [q0]
            for t in range(1, 5):
                pr = q0 - z * 0.9 * t + X * 0.12 * (j - 1) * t
                h = sc.surface(pr - Y * 4, Y, reach=5.0)
                if h is None:
                    break
                pts.append(h - Y * 0.06)
            if len(pts) > 1:
                sc.chain(pts, list(np.linspace(0.2, 0.13, len(pts))), SAP, k=0.05)
                sc.sphere(pts[-1] - z * 0.15, 0.2, SAP, k=0.05)  # the drop gathering at the end
        for q in crack[::3]:  # bark splinters lifting at the edges
            sc.capsule(q + X * 0.25, q + X * 0.45 - Y * 0.35 + z * 0.15, 0.08, 0.04, fae.CEDAR_DK, k=0.03)
    # a torn gauze dressing slung slantwise round the waist, the torn end hanging loose
    pts = probe_ring(sc, f.t(0, 0.2, 16.4), X, Y, reach=7.0, n=30, lift=0.12, cap=5.0, z_of=lambda a: 0.6 * np.sin(a))
    if len(pts) > 10:
        sc.chain(pts + [pts[0]], [0.24] * (len(pts) + 1), fae.GAUZE, k=0.06, noise=(0.04, 7, 1))
        e = min(pts, key=lambda p: np.dot(p, X) - 0.5 * np.dot(p, Y))  # front right, below the hand
        sc.chain([e, e - z * 1.0 - Y * 0.3, e - z * 2.0 - Y * 0.2 + X * 0.2, e - z * 2.8 - Y * 0.35],
                 [0.24, 0.22, 0.18, 0.12], fae.GAUZE, k=0.05, noise=(0.05, 8, 1))
        sc.chain([e - z * 2.0 - Y * 0.2 + X * 0.2, e - z * 2.7 - Y * 0.15 + X * 0.45], [0.14, 0.08], fae.GAUZE_DK,
                 k=0.03)  # frayed
    # leaves come down round the knee: lying on the base, and one caught on the thigh
    for i in range(7):
        a = rng.uniform(0, 2 * np.pi)
        rr = rng.uniform(3.0, 7.5)
        c = np.array([np.cos(a) * rr, np.sin(a) * rr - 1.5, 3.02])
        a2 = rng.uniform(0, np.pi)
        sc.ellipsoid(c, (0.62, 0.32, 0.09), (fae.CEDAR_LT, fae.LEAF, fae.GOURD)[i % 3],
                     axes=((np.cos(a2), np.sin(a2), 0), (-np.sin(a2), np.cos(a2), 0)), k=0.03)
    m = f.J["hipL"] * 0.45 + f.J["kneeL"] * 0.55
    q = sc.surface(m + z * 4, -z, reach=4)
    if q is not None:
        sc.ellipsoid(q + z * 0.05, (0.6, 0.3, 0.08), fae.CEDAR_LT, axes=(unit(X + Y * 0.4), unit(Y - X * 0.4)),
                     k=0.04)
    return f


def elf_wounded(sc):
    """An elf down on one knee, leaning on her long rifle, right hand clamped over a bloodied field dressing on her
    raised thigh; the broken stub of an arrow juts from her right shoulder; face set, composed, grim."""
    seed = 39
    f = ea.elf(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.2, twist=0.12, head_turn=-0.15, head_tilt=0.12,
               female=True, skirt_=False)
    rot = ea.rot
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    z = np.array([0, 0, 1.0])
    d, u = crutch_axes()
    s = ea.WS
    go = ea._grip(d, u)
    P0 = crutch_p0(CRUTCH_AT, -d * 3.55 - u * 0.55, go, s)
    lean_on(f, P0, go, s, d, d * 4.2 - u * 0.22)
    ea.long_rifle(sc, P0, d, u)
    hp, kn = f.J["hipL"], f.J["kneeL"]
    th = unit(kn - hp)
    bandage(sc, hp + (kn - hp) * 0.66, th, ea.E["IVORY"], turns=3, step=0.42, stain=BLOOD, stain_dir=X + z * 0.6)
    m = hp + (kn - hp) * 0.44
    press(sc, f, R, m + z * 5, -z, unit(X * 0.55 + th * 0.8), pole=(-1, 0.4, -0.4))
    ea.finish(sc, f, seed, cloak_=False)
    ea.cloak(sc, f, z0=3.4, r0=4.4)
    # the broken arrow in the right shoulder, splintered, a dark stain round it
    ad = unit(rot(f, (-0.35, -1, 0.5)))
    q = sc.surface(f.J["shoulderR"] + rot(f, (0.6, -0.4, -1.4)) + ad * 6, -ad, reach=7.0)
    if q is not None:
        tip = q + ad * 2.4
        sc.capsule(q - ad * 0.8, tip, 0.14, 0.13, ea.E["WOOD_DK"], k=0.02)
        a1, a2 = perp_frame(ad)
        for o, ln in ((a1, 0.7), (-a1 * 0.6 + a2 * 0.8, 0.5), (a2 * -0.9, 0.6)):
            sc.capsule(tip - ad * 0.1 + o * 0.05, tip + ad * ln + o * 0.12, 0.08, 0.04, ea.E["WOOD_DK"], k=0.01)
        sc.ellipsoid(q, (0.55, 0.45, 0.1), BLOOD, axes=(a1, a2), k=0.08)
        sc.capsule(q, q - z * 1.1 + a1 * 0.1, 0.12, 0.06, BLOOD, k=0.06)  # a single run down the breastplate
    return f


def kobold_wounded(sc):
    """A kobold slumped down on one knee, propped on its musket, claw clutched to its ribs; a bloody rag bound round
    the forearm, the tail bandaged, the iron cap dented in at the side and the candle on it guttering low; the
    big grin clenched into a grimace."""
    seed = 31
    K = kb.K
    tail_dir = (0.45, 1, -0.35)
    kb.kb_base(sc, seed, timber=False)
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.3, twist=0.12, turn=0.15, tilt=0.35, kneel=True,
                      kit=dict(pouches=2, rope=False, coil=False), tail_dir=tail_dir)
        rot = kb.rot
        X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
        z = np.array([0, 0, 1.0])
        d, u = crutch_axes()
        s = kb.WS
        go = kb.grip_pt(np.zeros(3), d, u)
        P0 = crutch_p0(CRUTCH_AT, -d * 3.7 - u * 0.8, go, s)
        lean_on(f, P0, go, s, d, d * 3.0 - u * 0.24)
        kb.musket(sc, P0, d, u)
        press(sc, f, R, f.t(-6.5, -1.2, 19.0), rot(f, (1, 0.3, 0)), rot(f, (0.3, -0.5, -0.8)), pole=(-1, 0.7, -0.4))
        kb.uniform(sc, f)
        # the forearm bound with a stained rag
        el, wr = f.J["elbowL"], f.J["wristL"]
        bandage(sc, el + (wr - el) * 0.55, wr - el, K["RAG"], turns=3, step=0.34, r=0.2, stain=BLOOD,
                stain_dir=rot(f, (0.3, -1, 0.3)))
        # the tail bandaged near the root: follow the same curve kobold() drew it on
        rng = np.random.default_rng(seed)
        rng.uniform(-0.3, 0.3)
        curl = rng.choice([-1, 1]) * rng.uniform(0.5, 1.0)
        st = f.J["pelvis"] + (0, 1.3, -0.5)
        td = unit(tail_dir)
        dh = np.array([td[0], td[1], 0.0])
        hl = np.linalg.norm(dh)
        dh = dh / hl
        n_, L_ = 10, 8.5
        pts, qq = [], np.zeros(3)
        for i in range(n_):
            t = i / (n_ - 1)
            if i:
                a = curl * 1.5 * (t - 0.5 / (n_ - 1)) ** 1.3
                h = np.array([dh[0] * np.cos(a) - dh[1] * np.sin(a), dh[0] * np.sin(a) + dh[1] * np.cos(a), 0.0])
                qq = qq + h * hl * L_ / (n_ - 1)
            p = st + qq + np.array([0, 0, td[2] * L_ * t - 0.06 * L_ * t * t])
            pts.append(np.array([p[0], p[1], max(p[2], 3.3)]))
        i0 = 3
        bandage(sc, pts[i0], pts[i0 + 1] - pts[i0 - 1], K["RAG"], turns=3, step=0.36, reach=3.0, cap=1.6, r=0.18,
                stain=BLOOD, stain_dir=z)
        F = kb.cap(sc, f, "candle", seed=seed, mouth="closed", flame="#c87a30", blood=False)
        with sc.scaled(kb.KH, pivot=f.J["neck"]):  # the dent in the cap, and a bright scrape across it
            hc = F(0, -0.3, 0.42)
            dd = unit(F.d(-0.75, 0.15, 0.7))
            sc.sphere(hc + dd * 2.12, 0.6, None, op="s", k=0.08)
            q = kb.hprobe(sc, f, hc + dd * 4.0, -dd, 4.0)
            if q is not None:
                t_ = unit(np.cross(dd, F.f))
                sc.capsule(q - t_ * 0.7 + F.f * 0.5, q + t_ * 0.6 - F.f * 0.3, 0.07, None, None, op="s", k=0.02)
    return kb.finish(sc, f)

# ---------------------------------------------------------------- the fae line: core roles
def on_limb(sc, a, b, t, out, reach=4.0):
    """The surface point of the limb a->b at t, probed from the side `out`."""
    c = a + (b - a) * t
    out = unit(out)
    return sc.surface(c + out * reach, -out, reach=reach)


def fae_sergeant(sc):
    """The line's sergeant remembered wrong: striding on and waving the line forward with an open glove, a hollow
    reed whistle shrilling in her teeth, wood rifle trailed in the other hand; her chevrons are three leaves stuck
    on the sleeve upside-down and crooked."""
    seed = 40
    f = fae.fern_soldier(sc, seed, fae.STRIDE, drop=0.8, lean=0.1, twist=0.35, head_turn=0.45, head_tilt=-0.05)
    rot = ea.rot
    z = np.array([0, 0, 1.0])
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.9, -3.4, 4.4)), rot(f, (0.1, -0.6, 1)), rot(f, (0, -1, -0.3)),
               "open", pole=(1, 0.4, -0.5))
    d = unit(rot(f, (-0.1, -1, -0.45)))
    u = unit(z - d * d[2])
    G = f.J["hipR"] + rot(f, (-1.6, -1.4, 0.4))
    P0 = G + unit(u - d * 0.25) * 0.85
    hold(f, P0, d, u, left=False, poleR=(-1, 0.4, -0.2))
    with sc.scaled(fae.HEROIC, pivot=G):
        fae.wood_rifle(sc, P0, d, u)
    fae.finish(sc, f, seed, fruit=False)
    # the reed whistle, clamped in the mouth and pointing off forward and down
    hf = unit(f.hp(0, -1, 0) - f.J["head"])
    m = f.hp(0, -0.55, -0.72)  # starts inside the face so it is seated in the mouth
    wd = unit(hf - z * 0.35)
    w1 = m + wd * 2.3
    sc.capsule(m, w1, 0.17, 0.2, fae.LICHEN, k=0.04)
    for t in (0.55, 0.85):
        sc.torus(m + (w1 - m) * t, wd, 0.2, 0.06, colour=fae.BARK_LT, k=0.02)  # nodes
    sc.cylinder(w1, wd, 0.13, 0.12, 0.02, None, op="s", k=0.02)  # open end
    s_ = unit(np.cross(wd, z))
    q = m + (w1 - m) * 0.7 + unit(np.cross(s_, wd)) * 0.22
    sc.sphere(q, 0.08, None, op="s", k=0.02)  # the notch
    # chevrons: three leaves stuck on the left sleeve, upside down and askew
    sh, el = f.J["shoulderL"], f.J["elbowL"]
    out = unit(rot(f, (1, -0.15, 0)))
    ax = unit(sh - el)
    for i, (t, tw) in enumerate(((0.3, 0.25), (0.46, -0.15), (0.62, 0.4))):
        q = on_limb(sc, el, sh, 1 - t, out)
        if q is not None:
            n_ = unit(q - (el + (sh - el) * (1 - t)))
            along = unit(-ax + np.cross(n_, ax) * tw)  # tip pointing down the arm: upside-down chevrons
            sc.ellipsoid(q + n_ * 0.04, (0.32, 0.62, 0.07), (fae.FERN_LT, fae.LEAF_LT, fae.GOURD)[i],
                         axes=(unit(np.cross(n_, along)), along), k=0.04)
            sc.capsule(q + along * 0.5, q + along * 0.85 + n_ * 0.12, 0.05, 0.03, fae.BARK_LT, k=0.02)  # stalk
    return f


def fae_kneeling(sc):
    """A fern rifleman firing from one knee, the carved rifle shouldered, the reed scope at her eye."""
    seed = 41
    f = fae.fern_soldier(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.22, twist=0.45, head_tilt=0.16)
    P0, d, u = shouldered(f, pitch=0.02)
    P0, H = fae.big_hold(f, P0, d, u, fore=2.4, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    with sc.scaled(fae.HEROIC, pivot=H):
        fae.wood_rifle(sc, P0, d, u)
    fae.finish(sc, f, seed)
    return f


def fae_scout(sc):
    """A lightly-kitted scout crouched low, spying through a monocular that is a hollow twig with an acorn cup
    for its eyepiece hood, the rifle held low in the other hand; a fern frond tucked in the helmet."""
    seed = 42
    f = fae.fern_soldier(sc, seed, fae.CROUCH, drop=2.6, lean=0.42, twist=-0.2, head_turn=0.1, head_tilt=-0.25)
    rot = ea.rot
    z = np.array([0, 0, 1.0])
    hf = unit(f.hp(0, -1, 0) - f.J["head"])
    eye = f.hp(-0.38, -0.7, 0.12)
    d = unit(hf + z * 0.05)
    t0, t1 = eye + d * 0.25, eye + d * 2.9
    hold_shaft(f, L, eye + d * 1.9, d, unit(np.cross(d, z)) * -1 + z * 0.2, pole=(1, -0.2, -1))
    dr = unit(rot(f, (0.05, -1, -0.6)))
    ur = unit(z - dr * dr[2])
    G = f.J["hipR"] + rot(f, (-1.4, -2.2, 1.0))
    P0 = G + unit(ur - dr * 0.25) * 0.85
    hold(f, P0, dr, ur, left=False, poleR=(-1, 0.6, -0.2))
    with sc.scaled(fae.HEROIC, pivot=G):
        fae.wood_rifle(sc, P0, dr, ur)
    fae.finish(sc, f, seed, fronds=False, fruit=False)
    sc.capsule(t0, t1, 0.27, 0.23, fae.BARK_LT, k=0.05, noise=(0.03, 7, 1))  # the hollow twig
    sc.cylinder(t1, d, 0.13, 0.15, 0.02, None, op="s", k=0.02)  # its bore
    sc.capsule(t0 + d * 1.1, t0 + d * 1.1 + unit(np.cross(d, z)) * 0.5 + z * 0.4, 0.07, 0.04, fae.BARK_LT, k=0.02)
    sc.ellipsoid(t0 + d * 1.1 + unit(np.cross(d, z)) * 0.6 + z * 0.55, (0.25, 0.08, 0.15), fae.FERN_LT,
                 axes=(unit(np.cross(d, z)), z), k=0.03)  # a sprouting leaf
    # the acorn cup: a scaly hood round the eye end
    cc = t0 + d * 0.35
    sc.ellipsoid(cc, (0.46, 0.46, 0.32), fae.CONE, axes=perp_frame(d), k=0.08, noise=(0.05, 9, 0),
                 clip=(-d, cc - d * 0.05))
    sc.cylinder(cc + d * 0.1, d, 0.32, 0.4, 0.05, None, op="s", k=0.03)
    fae.frond(sc, f.hp(1.5, -0.2, 0.9), f.hp(0.6, 0.6, 1.0) - f.J["head"], (0, 0, 1), 2.6, fae.FERN_LT, n=7)
    return f


def root_staff(sc, foot, top, seed, colour, n=3):
    """A staff of roots twisted round each other, splaying at the foot and opening at the head into a cradle."""
    rng = np.random.default_rng(seed)
    ax = unit(top - foot)
    u, v = perp_frame(ax)
    L_ = np.linalg.norm(top - foot)
    for k in range(n):
        ph = k * 2 * np.pi / n
        pts, rr = [], []
        for t in np.linspace(0, 1, 14):
            a = ph + t * 2.6 * np.pi
            rad = 0.32 + (0.5 * (1 - t / 0.12) if t < 0.12 else 0) + (0.9 * (t - 0.88) / 0.12 if t > 0.88 else 0)
            pts.append(foot + ax * L_ * t + (u * np.cos(a) + v * np.sin(a)) * rad)
            rr.append(0.3 - 0.08 * t)
        sc.chain(pts, rr, colour, k=0.12, noise=(0.04, 6, k))
    for k in range(4):  # rootlets clawing at the ground
        a = rng.uniform(0, 2 * np.pi)
        o = u * np.cos(a) + v * np.sin(a)
        sc.chain([foot + ax * 0.6, foot + o * 1.0 + ax * 0.15, foot + o * 1.7 - ax * 0.15], [0.22, 0.15, 0.08],
                 colour, k=0.05)
    return top + ax * 0.3


def fae_arcanist(sc):
    """A mage the wood half-remembers: a long robe of grey gauze, a staff of twisted roots cradling a glowing seed,
    and over the other open glove a slow spell of drifting seed-lights and pollen."""
    seed = 43
    GLOW, GLOW_LT = "#e8c060", "#fff0b0"
    f = fae.fern_soldier(sc, seed, STAND, drop=0.3, lean=-0.02, twist=0.2, head_turn=0.25, head_tilt=0.12)
    sc.material("glow", GLOW, GLOW_LT)
    rot = ea.rot
    z = np.array([0, 0, 1.0])
    skirt(sc, f, fae.GAUZE_MD, 3.05, 19.5, 5.2, 2.3, folds=9, famp=0.5, k=0.5, noise=(0.05, 6, 1))
    sc.cone(0, 0.3, 3.0, 4.2, 5.6, 5.2, fae.GAUZE_DK, folds=9, famp=0.5, k=0.3, noise=(0.07, 8, 1))  # ragged hem
    foot = f.t(-4.2, -2.2, 0) * np.array([1, 1, 0]) + z * 3.0
    top = foot + unit(rot(f, (0.1, 0.05, 1))) * 22.0
    g = foot + (top - foot) * 0.68
    hold_shaft(f, R, g, unit(top - foot), rot(f, (1, 0.1, 0)), pole=(-1, 0.3, -0.6))
    head = root_staff(sc, foot, top, seed, fae.BARK_LT)
    sc.sphere(top + z * 0.5, 0.75, GLOW, k=0.1, mat="glow")  # the seed in its cradle
    sc.ellipsoid(top + z * 1.05, (0.3, 0.3, 0.55), fae.FERN_LT, k=0.06)  # sprouting
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.6, -3.4, -1.2)), rot(f, (0.2, -1, 0.2)), z, "open",
               pole=(1, 0.3, -1))
    fae.finish(sc, f, seed, fruit=False, fronds=False)
    pc = f.J["gripL"] + z * 0.35
    sc.capsule(f.J["gripL"] - z * 0.35, pc, 0.42, 0.4, GLOW, k=0.1, mat="glow")  # the light sits in the palm
    for i in range(6):  # seed-lights rising off the palm on curling pollen trails
        a = i * np.pi / 3 + 0.3
        b = pc + np.array([np.cos(a) * 1.6, np.sin(a) * 1.6, 2.2 + 0.7 * (i % 3)])
        wisp(sc, pc, b, (GLOW, "#d8b050", GLOW_LT)[i % 3], seed=430 + i, curl=0.45, r0=0.18, r1=0.12)
        sc.sphere(b, 0.3, GLOW_LT if i % 2 else GLOW, k=0.06, mat="glow")
    sc.sphere(pc, 0.4, GLOW_LT, k=0.08, mat="glow")
    for i in range(3):  # pollen trailing up off the staff head
        a = i * 2.1
        wisp(sc, top + z * 0.6, top + np.array([np.cos(a) * 1.4, np.sin(a) * 1.4, 2.4 + i * 0.5]), "#d8b050",
             seed=440 + i, curl=0.35, r0=0.16, r1=0.1)
    return f


def fae_chaplain(sc):
    """A field chaplain as the wood remembers one: a prayer book that is a sheaf of pressed leaves between bark
    boards, held open at the chest; a hollow gourd swung as a censer on vine cords, puffing spores; and on a cord
    round the neck a cross of two crossed twigs, not quite right (the bar low and askew, sprouting)."""
    seed = 44
    SPORE, SPORE_LT = "#b8b48c", "#d4d0b0"
    f = fae.fern_soldier(sc, seed, STAND, drop=0.3, lean=0.04, twist=-0.15, head_turn=-0.2, head_tilt=0.28)
    sc.material("matte", SPORE, SPORE_LT)
    rot = ea.rot
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    z = np.array([0, 0, 1.0])
    skirt(sc, f, fae.GAUZE, 3.05, 18.0, 4.4, 2.2, folds=8, famp=0.45, k=0.5, noise=(0.05, 6, 1))  # a gauze cassock
    # the book on the left palm
    bg = f.t(1.0, -3.6, 18.8)
    place_hand(f, L, bg, unit(rot(f, (-0.5, -0.6, 0))), z, "open", pole=(1, 0.4, -1))
    bk = f.J["gripL"] + z * 0.32
    bx, by = unit(rot(f, (1, 0.25, 0))), unit(rot(f, (-0.25, 1, 0)))
    sc.box(bk, (1.25, 0.95, 0.1), 0.06, fae.BARK, axes=(bx, by), k=0.03)  # lower board
    for i in range(5):  # the pressed leaves, a little fanned
        a = (i - 2) * 0.07
        lx = bx * np.cos(a) + by * np.sin(a)
        sc.ellipsoid(bk + z * (0.18 + 0.1 * i), (1.3, 0.85, 0.07), (fae.FERN, fae.GOURD, fae.CEDAR_LT, fae.LEAF_LT,
                                                                  fae.MOSS)[i],
                     axes=(lx, np.cross(z, lx)), k=0.02)
    sc.box(bk + z * 0.75 - bx * 0.6, (0.62, 0.95, 0.08), 0.05, fae.BARK, axes=(bx, by), k=0.03)  # top board, half open
    sc.torus(bk + z * 0.4 + bx * 0.2, by, 0.48, 0.07, Rv=0.5, u=z, colour=fae.MOSS, k=0.02)  # twine
    # the censer: a hollow gourd on three vine cords from the right hand
    hg = f.J["hipR"] + rot(f, (-2.0, -2.0, 1.4))
    place_hand(f, R, hg, -z, rot(f, (1, 0, 0)), "fist", pole=(-1, 0.4, -0.4))
    g0 = f.J["gripR"]
    gc = g0 - z * 4.4 + rot(f, (-0.4, -0.5, 0))
    sc.ellipsoid(gc, (1.0, 1.0, 1.15), fae.GOURD, k=0.15)
    sc.ellipsoid(gc + z * 1.15, (0.55, 0.55, 0.5), fae.GOURD, k=0.15)  # the neck
    for a in np.linspace(0, 2 * np.pi, 7, endpoint=False):  # pierced holes
        dd = np.array([np.cos(a), np.sin(a), 0.25])
        sc.sphere(gc + unit(dd) * 1.02, 0.16, None, op="s", k=0.02)
    for a in (0.3, 2.4, 4.5):
        sc.chain([gc + np.array([np.cos(a), np.sin(a), 0]) * 0.75 + z * 0.6, g0 - z * 1.2, g0], [0.08, 0.08, 0.1],
                 fae.MOSS, k=0.03)
    for i, (dx, dy) in enumerate(((1.0, -0.6), (-0.8, -0.9), (0.2, 1.2))):  # spore puffs curling up out of it
        st = gc + z * 1.45
        pts = [st + np.array([dx * t * 1.4, dy * t * 1.4, t * 3.4]) + np.array([np.sin(t * 5 + i), np.cos(t * 4), 0]) * 0.3 * t
               for t in np.linspace(0, 1, 7)]
        sc.chain(pts, list(np.linspace(0.16, 0.4, 7)), SPORE, k=0.08, noise=(0.08, 9, i))
        sc.sphere(pts[-1], 0.55, SPORE_LT, k=0.1, noise=(0.1, 9, i))
    fae.finish(sc, f, seed, fruit=False, fronds=False)
    # the twig cross on a cord: the bar set low and askew, a leaf sprouting off it
    cq = sc.surface(f.t(0.15, -6, 20.4), Y, reach=6.0)
    if cq is not None:
        c = cq - Y * 0.28
        vu = unit(z + X * 0.12)
        sc.capsule(c - vu * 1.1, c + vu * 1.2, 0.17, 0.15, fae.CEDAR_LT, k=0.03)
        hb = unit(X - z * 0.18)
        cb = c - vu * 0.35
        sc.capsule(cb - hb * 0.8, cb + hb * 0.9, 0.15, 0.13, fae.CEDAR_LT, k=0.03)
        sc.torus(cb, unit(np.cross(hb, vu)), 0.2, 0.06, colour=fae.MOSS, k=0.02)  # lashed
        sc.ellipsoid(cb + hb * 1.05 + z * 0.15, (0.22, 0.08, 0.13), fae.FERN_LT, axes=(hb, z), k=0.02)
        top = c + vu * 1.2
        for x in (-1, 1):
            q = sc.surface(f.t(x * 1.3, -5, 23.4), Y, reach=6.0)
            if q is not None:
                sc.chain([top, (top + q) / 2 - Y * 0.1, q - Y * 0.05], [0.07, 0.07, 0.07], fae.MOSS, k=0.03)
    return f

# ---------------------------------------------------------------- the flyers
def fly_legs(D):
    """Legs trailing in flight, lifted by D: right leg hanging long and back, left knee drawn up."""
    return (((-1.5, 0.6, 10.4 + D), (-1.7, 2.9, 5.6 + D), (0.0, 0.5, -1)),
            ((1.7, -2.0, 11.8 + D), (1.8, 0.6, 7.6 + D), (0.0, 0.3, -1)))


FLY_TOES = {R: (0.0, 0.5, -1), L: (0.0, 0.3, -1)}


def fae_flyer(sc):
    """A fern-soldier flying on the wood's memory of a jet pack: two hollow logs strapped on her back, blowing
    dandelion clocks and pollen out of their ends for thrust, seeds parachuting off the plumes; wood rifle
    shouldered and firing down."""
    seed = 45
    FLUFF, FLUFF_DK, POLLEN = "#e2ded2", "#c4c0b0", "#e0b040"
    D = 7.0
    f = fae_seated(sc, seed, fly_legs(D), drop=-D, lean=0.28, twist=-0.3, head_turn=-0.2, head_tilt=0.2)
    sc.material("matte", FLUFF, FLUFF_DK)
    sc.material("glow", POLLEN)
    rot = ea.rot
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    z = np.array([0, 0, 1.0])
    P0, d, u = shouldered(f, pitch=-0.22)
    P0, H = fae.big_hold(f, P0, d, u, fore=2.4, poleR=(-1, 0.3, -0.6))
    with sc.scaled(fae.HEROIC, pivot=H):
        fae.wood_rifle(sc, P0, d, u)
    bk = f.t(0, 3.0, 20.2)  # a bark harness plate on the back
    sc.box(bk, (1.9, 0.9, 2.4), 0.4, fae.BARK, axes=(X, Y), k=0.2, noise=(0.04, 6, 1))
    for sd in (R, L):
        strap(sc, f, sgn(sd), fae.MOSS)
    ax = unit(rot(f, (0, 0.25, 1)))
    rng = np.random.default_rng(seed)
    for x in (-1, 1):
        c = bk + X * x * 1.75 + Y * 1.0
        sc.cylinder(c, ax, 1.0, 2.9, 0.25, fae.BARK_LT, k=0.15, noise=(0.05, 5, 1))  # the log
        for e in (c + ax * 2.9, c - ax * 2.9):
            sc.cylinder(e, ax, 0.68, 0.6, 0.1, None, op="s", k=0.05)  # hollow both ends
        sc.torus(c + ax * 1.2, ax, 1.05, 0.16, colour=fae.MOSS, k=0.04)  # lashed on
        sc.torus(c - ax * 1.3, ax, 1.05, 0.16, colour=fae.MOSS, k=0.04)
        sc.ellipsoid(c + X * x * 0.6 + ax * 0.4, (0.35, 0.2, 0.6), fae.MOSS, k=0.1)  # moss on the bark
        # the thrust: a billow of dandelion fluff blowing out of the lower end and down
        b = c - ax * 2.7
        pts, rr = [], []
        for i, t in enumerate(np.linspace(0, 1, 7)):
            pts.append(b - z * 6.0 * t + X * x * 0.8 * t * t + Y * 0.6 * t + rng.uniform(-0.15, 0.15, 3) * t)
            rr.append(0.6 + 0.65 * t)
        sc.chain(pts, rr, FLUFF, k=0.25, noise=(0.12, 7, 2))
        for p, r_ in zip(pts[2::2], rr[2::2]):  # the puffs bulge
            sc.sphere(p + rng.uniform(-0.3, 0.3, 3), r_ * 0.8, FLUFF_DK, k=0.3, noise=(0.12, 8, 1))
        for j in range(4):  # seeds parachuting off the billow: a stalk from inside it and a tuft at the end
            p = pts[2 + j]
            a = rng.uniform(0, 2 * np.pi)
            o = np.array([np.cos(a), np.sin(a), rng.uniform(0.1, 0.6)])
            o = unit(o)
            s0 = p + o * rr[2 + j] * 0.5
            s1 = p + o * (rr[2 + j] + 1.3)
            sc.capsule(s0, s1, 0.1, 0.08, FLUFF_DK, k=0.02)
            sc.ellipsoid(s0 + o * 0.1, (0.16, 0.16, 0.26), fae.BARK, axes=perp_frame(o), k=0.02)
            u_, v_ = perp_frame(o)
            for k in range(6):
                ang = k * np.pi / 3
                sc.capsule(s1, s1 + (u_ * np.cos(ang) + v_ * np.sin(ang)) * 0.6 + o * 0.35, 0.07, 0.05, FLUFF,
                           k=0.02)
        wisp(sc, b, pts[-1] + X * x * 1.0 + Y * 1.2, POLLEN, seed=450 + x, curl=0.6, r0=0.2, r1=0.12)
        wisp(sc, b, pts[-2] - X * x * 1.2 - Y * 0.6, POLLEN, seed=460 + x, curl=0.5, r0=0.18, r1=0.12)
    fae.finish(sc, f, seed, fruit=False)
    flight_stand(sc, f.J["pelvis"] + rot(f, (0, 0.3, 0)), foot=(0.0, 1.2))
    return f


def elf_flyer(sc):
    """An elf glider in flight: a silver back-pack carrying two long leaf-shaped wings of silver inlaid with
    green, pale moonlight jetting from two nozzles beneath; long carbine shouldered, aiming down."""
    seed = 46
    E = ea.E
    D = 7.0
    f = ea.elf(sc, seed, fly_legs(D), drop=-D, lifted=(R, L), toes=FLY_TOES, skirt_=False, lean=0.3, twist=0.3,
               head_tilt=0.22, female=seed % 2 == 0)
    rot = ea.rot
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    z = np.array([0, 0, 1.0])
    d = aim_dir(f.twist, -0.25)
    P0, d, u = ea.shoulder(f, d)
    hold(f, P0, d, u, fore=3.0, scale=ea.WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    ea.long_rifle(sc, P0, d, u)
    ea.finish(sc, f, seed, cloak_=False)
    bk = f.t(0, 2.9, 20.4)
    sc.box(bk, (1.7, 0.8, 2.3), 0.5, E["SILVER"], axes=(X, Y), k=0.2, mat="metal")
    sc.box(bk + Y * 0.75, (1.2, 0.1, 1.8), 0.3, E["NIGHT"], axes=(X, Y), k=0.05)
    ea.crescent(sc, bk + Y * 0.9 + z * 0.6, Y, z, 0.9, probe=False)
    for sd in (R, L):
        strap(sc, f, sgn(sd), E["LEATHER"])
    for x in (-1, 1):
        root = bk + X * x * 1.5 + z * 1.2 + Y * 0.3
        wd = unit(X * x + Y * 0.55 + z * 0.3)
        wn = unit(np.cross(wd, unit(Y - X * x * 0.3)))
        if wn[2] < 0:
            wn = -wn
        wb = unit(np.cross(wn, wd))
        c = root + wd * 4.6
        sc.ellipsoid(c, (5.0, 2.0, 0.26), E["SILVER"], axes=(wd, wb), k=0.05, sharp=0.95, mat="metal")
        sc.ellipsoid(c + wn * 0.12 + wd * 0.2, (4.1, 1.45, 0.16), E["NIGHT"], axes=(wd, wb), k=0.03)
        sc.capsule(root - wd * 0.2, c + wd * 4.8, 0.22, 0.1, E["SILVER_DK"], k=0.04)  # midrib
        for t in (-2.2, -0.6, 1.0, 2.5):
            for s_ in (-1, 1):
                sc.capsule(c + wd * t + wn * 0.2, c + wd * (t + 1.1) + wb * s_ * 1.2 + wn * 0.16, 0.1, 0.07,
                           E["SILVER"], k=0.02)  # veins
        sc.capsule(root, bk + X * x * 0.6, 0.35, 0.3, E["SILVER_DK"], k=0.1)  # wing root into the pack
        nz = bk + X * x * 0.85 - z * 2.5 + Y * 0.2
        sc.cylinder(nz, z, 0.5, 0.45, 0.12, E["SILVER"], k=0.08, mat="metal")
        sc.torus(nz - z * 0.35, z, 0.5, 0.1, colour=E["GOLD"], k=0.03)
        sc.ellipsoid(nz - z * 1.6, (0.38, 0.38, 1.5), E["MOON"], k=0.08, mat="glow")
        sc.ellipsoid(nz - z * 1.1, (0.22, 0.22, 0.9), E["MOON_LT"], k=0.05, mat="glow")
        for j in range(2):
            wisp(sc, nz - z * 0.5, nz - z * (3.6 + j) + X * x * (0.6 + j * 0.5) + Y * 0.5, E["MOON"],
                 seed=470 + j + 3 * x, curl=0.4, r0=0.16, r1=0.1)
    flight_stand(sc, f.J["pelvis"] + rot(f, (0, 0.3, 0)), foot=(0.0, 1.2))
    return f


def kobold_flyer(sc):
    """A kobold rocketeer: two powder kegs strapped to its back with candle-lit fuses fizzing on top, gouts of
    sparking flame roaring out underneath; musket shouldered and the big grin wide open."""
    seed = 32
    K = kb.K
    D = 8.0
    kb.kb_base(sc, seed, timber=False)
    sc.material("glow", "#fff0b0", "#ffc04a")
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, fly_legs(D), drop=-D, lean=0.3, twist=-0.25, turn=-0.1, tilt=0.2, grounded=False,
                      kit=dict(pouches=2, rope=False, coil=False), tail_dir=(0.2, 1, -0.7))
        for sd in (R, L):
            kb.free_foot(sc, f, sd, FLY_TOES[sd])
        P0, d, u = kb.shouldered(f, kb.aim(f, 0.05, -0.25))
        hold(f, P0, d, u, fore=2.8, scale=kb.WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
        kb.musket(sc, P0, d, u)
        rot = kb.rot
        X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
        z = np.array([0, 0, 1.0])
        bk = f.t(0, 3.0, 20.0)
        sc.box(bk, (2.2, 0.9, 2.2), 0.4, K["LEATHER"], axes=(X, Y), k=0.2)
        for sd in (R, L):
            strap(sc, f, sgn(sd), K["LEATHER_DK"])
        ax = unit(rot(f, (0, 0.2, 1)))
        for x in (-1, 1):
            c = bk + X * x * 1.6 + Y * 1.5
            sc.cylinder(c, ax, 1.35, 2.5, 0.35, K["WOOD"], k=0.12, noise=(0.03, 6, 1))   # the keg
            sc.ellipsoid(c, (1.5, 1.5, 1.3), K["WOOD"], axes=perp_frame(ax), k=0.4)     # its belly
            for t in (-1.9, 0.0, 1.9):
                sc.torus(c + ax * t, ax, 1.42 if t else 1.55, 0.14, colour=K["IRON_DK"], k=0.03)  # hoops
            top = c + ax * 2.5
            sc.cylinder(top + ax * 0.15, ax, 0.32, 0.18, 0.05, K["IRON_DK"], k=0.04)  # bung
            sc.capsule(top + ax * 0.2, top + ax * 1.1, 0.22, 0.2, K["WAX"], k=0.04)  # a candle stub for a fuse
            sc.capsule(top + ax * 1.1, top + ax * 1.3, 0.05, None, K["SOOT"], k=0.01)
            sc.ellipsoid(top + ax * 1.5, (0.16, 0.16, 0.32), K["FLAME"], k=0.03, mat="glow")
            for a in (0.4, 2.2, 4.1):  # sparks fizzing off the fuse
                o = unit(np.array([np.cos(a), np.sin(a), 0.6]))
                sc.capsule(top + ax * 1.35, top + ax * 1.35 + o * 0.7, 0.12, 0.08, K["FLAME"], k=0.02, mat="glow")
            # the thrust: a gout of flame roaring out of the bottom, sparks flying off it
            b = c - ax * 2.5
            sc.cylinder(b - ax * 0.15, ax, 0.7, 0.25, 0.08, K["IRON_DK"], k=0.04)   # nozzle ring
            sc.ellipsoid(b - z * 2.4, (0.9, 0.9, 2.6), K["FLAME"], k=0.12, mat="glow", noise=(0.08, 6, x))
            sc.ellipsoid(b - z * 1.4, (0.55, 0.55, 1.5), "#fff0b0", k=0.08, mat="glow")
            rng = np.random.default_rng(seed + x)
            for j in range(6):
                a = rng.uniform(0, 2 * np.pi)
                zz = rng.uniform(1.0, 4.0)
                o = unit(np.array([np.cos(a), np.sin(a), -0.5]))
                p = b - z * zz
                sc.capsule(p, p + o * (1.6 + rng.uniform(0, 0.8)), 0.2, 0.12, "#ffc04a", k=0.02, mat="glow")
        kb.uniform(sc, f)
        kb.cap(sc, f, "candle", seed=seed, mouth="open")
    f = kb.finish(sc, f)
    flight_stand(sc, f.J["pelvis"] + np.array([0, 0.2, 0.0]), foot=(0.0, 0.8))
    return f

# ---------------------------------------------------------------- the necromancers
GHOST, GHOST_LT, GHOST_DK = "#7affc0", "#d8fff0", "#3ad890"
BONE = "#d6ccb0"


def spirit(sc, a, b, seed, colour=GHOST, head=0.55):
    """A wailing spirit streaming from a to b: a curling glow trail ending in a hollow-eyed head."""
    wisp(sc, a, b, colour, seed=seed, curl=0.45, r0=0.22, r1=head * 0.5)
    d = unit(b - a)
    u, v = perp_frame(d)
    sc.ellipsoid(b, (head, head, head * 1.25), GHOST_LT, axes=(u, v), k=0.1, mat="glow")
    fw = unit(np.cross(d, (0, 0, 1))) if abs(d[2]) < 0.95 else np.array([0, -1.0, 0])
    for x in (-1, 1):
        sc.sphere(b + fw * head * 0.8 + np.cross(fw, d) * x * head * 0.35 + d * head * 0.15, head * 0.24, None, op="s",
                  k=0.03)
    sc.sphere(b + fw * head * 0.8 - d * head * 0.4, head * 0.26, None, op="s", k=0.03)  # the open mouth


def moth(sc, c, fwd, s, colour, dark):
    """A moth-spirit, wings spread flat: a body and two pairs of wings, glowing."""
    fwd = unit(fwd)
    side = unit(np.cross(fwd, (0, 0, 1)))
    up = np.cross(side, fwd)
    sc.capsule(c - fwd * 0.45 * s, c + fwd * 0.4 * s, 0.16 * s, 0.12 * s, dark, k=0.03, mat="glow")
    for x in (-1, 1):
        for fo, (ra, rb) in ((0.15, (0.75, 0.48)), (-0.35, (0.5, 0.36))):
            wc = c + side * x * ra * 0.9 * s + fwd * fo * s + up * 0.12 * s
            wd = unit(side * x + fwd * (0.45 if fo > 0 else -0.3) + up * 0.95)
            sc.ellipsoid(wc, (ra * s, rb * s, 0.09), colour, axes=(wd, unit(np.cross(up, wd))), k=0.05, mat="glow")
    sc.capsule(c + fwd * 0.4 * s, c + fwd * 0.85 * s + side * 0.3 * s + up * 0.3 * s, 0.06, 0.05, dark, k=0.02,
               mat="glow")
    sc.capsule(c + fwd * 0.4 * s, c + fwd * 0.85 * s - side * 0.3 * s + up * 0.3 * s, 0.06, 0.05, dark, k=0.02,
               mat="glow")


def fae_necromancer(sc):
    """A grave-witch of the deep wood: grey gauze robe, a staff of roots grown through a stag's skull, bone charms
    knotted at the belt; moth-spirits of pale green light rise off her open glove."""
    seed = 47
    MOTH, MOTH_DK = "#b8f0d0", "#6ac8a0"
    f = fae.fern_soldier(sc, seed, STAND, drop=0.3, lean=0.05, twist=-0.2, head_turn=-0.25, head_tilt=-0.1)
    sc.material("glow", MOTH, MOTH_DK, GHOST, GHOST_LT)
    sc.material("satin", BONE)
    rot = ea.rot
    z = np.array([0, 0, 1.0])
    skirt(sc, f, fae.GAUZE_DK, 3.05, 19.5, 5.0, 2.3, folds=9, famp=0.5, k=0.5, noise=(0.05, 6, 1))
    sc.cone(0, 0.3, 3.0, 4.2, 5.4, 5.0, fae.GAUZE_MD, folds=9, famp=0.5, k=0.3, noise=(0.07, 8, 1))
    foot = f.t(-4.3, -2.0, 0) * np.array([1, 1, 0]) + z * 3.0
    top = foot + unit(rot(f, (0.08, 0.05, 1))) * 21.0
    hold_shaft(f, R, foot + (top - foot) * 0.68, unit(top - foot), rot(f, (1, 0.1, 0)), pole=(-1, 0.3, -0.6))
    root_staff(sc, foot, top, seed, fae.BARK)
    fw = unit(rot(f, (0, -1, 0)))
    sk = top + z * 0.9
    skull(sc, sk, fw, z, s=1.05, bone=BONE, dark=GHOST_DK)
    for x in (-1, 1):  # the stag's antlers growing out of it
        fae.antlers(sc, sk + z * 0.7 + unit(rot(f, (x, 0, 0))) * 0.6, fw, unit(z + rot(f, (x * 0.6, 0.2, 0))), size=0.8,
                    tines=3)
    for x in (-1, 1):
        sc.sphere(sk + fw * 0.85 + unit(rot(f, (x, 0, 0))) * 0.36, 0.2, GHOST, k=0.02, mat="glow")  # eyes lit
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.8, -3.4, 0.6)), rot(f, (0.2, -1, 0.3)), z, "open",
               pole=(1, 0.3, -1))
    fae.finish(sc, f, seed, fruit=False, fronds=False)
    pc = f.J["gripL"] + z * 0.3
    sc.capsule(f.J["gripL"] - z * 0.3, pc, 0.36, 0.34, GHOST, k=0.1, mat="glow")
    for i, (dx, dy, dz) in enumerate(((1.6, -1.0, 3.0), (-0.6, -1.8, 4.6), (2.4, 0.6, 5.4), (0.4, 0.8, 2.4))):
        b = pc + rot(f, (dx, dy, 0)) + z * dz
        wisp(sc, pc, b, GHOST, seed=470 + i, curl=0.5, r0=0.16, r1=0.12)
        moth(sc, b, rot(f, (np.cos(i * 1.7), np.sin(i * 1.7), 0)), 1.0 if i % 2 else 1.25, MOTH, MOTH_DK)
    rng = np.random.default_rng(seed)
    for i, x in enumerate((-1.6, -0.6, 0.5, 1.5)):  # bone charms knotted at the belt
        q = sc.surface(f.t(x, -6, 17.0), rot(f, (0, 1, 0)), reach=6.0)
        if q is not None:
            e = q - z * rng.uniform(1.0, 1.6)
            sc.capsule(q, e, 0.06, None, fae.MOSS, k=0.02)
            if i % 2:
                sc.capsule(e - z * 0.1, e - z * 1.0, 0.13, 0.11, BONE, k=0.03)
                for t in (0.0, 0.9):
                    sc.sphere(e - z * (0.1 + t), 0.17, BONE, k=0.03)
            else:
                skull(sc, e - z * 0.6, unit(rot(f, (0, -1, 0))), z, s=0.42, bone=BONE, dark=fae.BARK)
    return f


def kobold_necromancer(sc):
    """A warren bone-shaman in a ragged hood: a crooked staff topped by a skull with three candles burning on its
    crown, wax running down the brow; in the other claw, held up by its wire bail, a jar of trapped ghost-light."""
    seed = 33
    K = kb.K
    kb.kb_base(sc, seed, timber=False)
    sc.material("glow", GHOST, GHOST_LT, GHOST_DK)
    sc.material("satin", BONE)
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, kb.IDLE, drop=0.9, lean=0.2, twist=0.25, turn=-0.2, tilt=0.1,
                      kit=dict(pouches=3, rope=False, jerkin="#3e3428"))
        rot = kb.rot
        z = np.array([0, 0, 1.0])
        h = unit(rot(f, (-0.1, -0.1, 1)))
        hold_shaft(f, R, f.J["shoulderR"] + rot(f, (-1.6, -1.6, -2.6)), h, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.6))
        g = f.J["gripR"]
        rng = np.random.default_rng(seed)
        pts = [g - h * 9.0, g - h * 4.0 + rng.normal(0, 0.15, 3), g, g + h * 3.5 + rng.normal(0, 0.2, 3), g + h * 6.2]
        pts[0][2] = 3.1
        sc.chain(pts, [0.32, 0.3, 0.3, 0.28, 0.3], K["WOOD_DK"], k=0.1, noise=(0.04, 6, 1))
        fw = unit(rot(f, (0, -1, 0)))
        sk = pts[-1] + z * 1.2
        skull(sc, sk, fw, z, s=1.5, bone=BONE, dark=K["SOOT"])
        for x in (-1, 1):
            sc.sphere(sk + fw * 1.35 + unit(rot(f, (x, 0, 0))) * 0.54, 0.28, GHOST, k=0.02, mat="glow")
        for i, (dx, dy) in enumerate(((-0.6, 0.2), (0.6, 0.1), (0.0, 0.7))):  # candles stuck on the crown
            c = sk + rot(f, (dx, dy, 0)) + z * 1.2
            hh = 1.0 + 0.4 * i
            sc.capsule(c - z * 0.3, c + z * hh, 0.3, 0.27, K["WAX"], k=0.05)
            sc.ellipsoid(c + z * (hh + 0.45), (0.16, 0.16, 0.36), K["FLAME"], k=0.03, mat="glow")
            sc.chain([c + rot(f, (0, -0.25, 0)) + z * hh * 0.6, c + rot(f, (0, -0.4, 0)) - z * 0.2,
                      c + rot(f, (0.1, -0.7, 0)) - z * 0.9], [0.12, 0.14, 0.16], K["WAX"], k=0.05)  # wax run
        # the jar, held up by its bail
        place_hand(f, L, f.J["shoulderL"] + rot(f, (1.4, -3.6, -1.6)), rot(f, (-1, -0.2, 0)), -z, "fist",
                   pole=(1, 0.2, -0.8))
        gl = f.J["gripL"]
        jc = gl - z * 3.0
        sc.torus(gl - z * 0.95, rot(f, (0, 1, 0)), 0.9, 0.08, Rv=1.1, colour=K["IRON_DK"], k=0.03)  # wire bail
        sc.cylinder(jc + z * 1.55, z, 1.05, 0.22, 0.08, K["IRON"], k=0.05)  # lid
        sc.cylinder(jc, z, 1.0, 1.35, 0.3, GHOST, k=0.1, mat="glow")
        sc.cylinder(jc, z, 1.05, 0.12, 0.05, K["IRON_DK"], k=0.03)  # a hoop round it
        fj = unit(rot(f, (0, -1, 0)))
        for x in (-1, 1):  # the face of the thing inside, pressed to the glass
            sc.sphere(jc + fj * 1.05 + unit(rot(f, (x, 0, 0))) * 0.32 + z * 0.4, 0.2, None, op="s", k=0.03)
        sc.ellipsoid(jc + fj * 1.05 - z * 0.2, (0.22, 0.1, 0.32), None, axes=(unit(rot(f, (1, 0, 0))), fj), op="s",
                     k=0.03)
        for i in range(3):  # ghost-light leaking from under the lid
            a = i * 2.1 + 0.4
            o = np.array([np.cos(a), np.sin(a), 0])
            wisp(sc, jc + z * 1.4 + o * 0.9, jc + z * 3.2 + o * 1.6, GHOST, seed=330 + i, curl=0.3, r0=0.18, r1=0.1)
        kb.uniform(sc, f)
        nk = f.J["neck"]
        for i, a in enumerate(np.linspace(-1.0, 1.0, 5)):  # finger-bone charms
            p = nk + rot(f, (1.2 * np.sin(a), -1.1 * np.cos(a) + 0.1, -0.9 - 0.25 * np.cos(a)))
            sc.capsule(p, p + rot(f, (0, -0.1, -0.7)), 0.14, 0.1, BONE, k=0.03)
        sc.torus(nk + rot(f, (0, 0, -0.75)), unit(rot(f, (0, 0.3, 1))), 1.2, 0.07, Rv=1.15, colour=K["LEATHER_DK"],
                 k=0.03)
        F = kb.cap(sc, f, None, seed=seed, mouth="snarl")
        with sc.scaled(kb.KH, pivot=f.J["neck"]):  # a ragged hood
            sc.ellipsoid(F(0, -0.45, 0.45), (1.75, 1.9, 1.65), "#3e3428", axes=(F.r, F.f), shell=0.15, k=0.15,
                         clip=(F.d(0, 0.55, -1), F(0, 0, 0.9)), clipk=0.08, noise=(0.04, 7, 1))
            sc.cone(*F(0, -1.0, 0)[:2], F(0, -1.0, -1.6)[2], F(0, -1.0, 0.3)[2], 1.9, 1.5, "#3e3428", folds=5,
                    famp=0.15, shell=0.15, k=0.2, clip=(F.f, F(0, -0.2, 0)))
    return kb.finish(sc, f)


def rd_necromancer(sc):
    """A junk-shaman of the wastes: a car battery lashed to the top of a pipe staff, jumper cables run off its
    terminals to two skulls clamped by the crown and dangling, green current crackling through their eyes; the
    other hand thrust out with the same current arcing off the palm. Long duster, goggles up, bones in the hair."""
    seed = 12
    K = rd.K
    SKIN = "#a87656"
    f = rd.raider(sc, seed, SKIN, legs=STAND, build="avg", head_turn=-0.2, head_tilt=-0.08, lean=0.04)
    sc.material("glow", GHOST, GHOST_LT)
    sc.material("satin", BONE, "#b02a20")
    rot = rd.rot
    z = np.array([0, 0, 1.0])
    f.trousers(K["CLOTH"], thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.5, cuff=K["SCRAP"])
    f.torso(colour=K["CLOTH"])
    f.shirt(K["CLOTH"], thick=0.18, noise=(0.07, 4, 0))
    rd.bandolier(sc, f, side=1)
    f.belt(17.4, K["LEATHER_DK"], K["SCRAP"])
    h = unit(rot(f, (-0.08, -0.1, 1)))
    gp = f.J["shoulderR"] + rot(f, (-1.8, -2.2, 0.4))
    rd.hold_shaft(f, R, gp, h, rot(f, (1, 0.2, 0)), pole=(-1, 0.4, -0.5))
    g = f.J["gripR"]
    lo = g - h * ((g[2] - 3.1) / h[2])
    hi = g + h * 5.0
    sc.capsule(lo, hi, 0.34, 0.32, K["SCRAP_DK"], k=0.04, mat="metal")
    for t in (-1.2, 1.2, 3.4):
        sc.torus(g + h * t, h, 0.4, 0.12, colour=K["CLOTH"], k=0.03)  # rag wraps
    fw = unit(rot(f, (0, -1, 0)))
    sx = unit(np.cross(fw, h))
    bt = hi + h * 1.0
    sc.box(bt, (1.35, 0.85, 1.0), 0.12, K["RUBBER"], axes=(sx, fw), k=0.06)  # the car battery
    sc.box(bt + fw * 0.86, (1.0, 0.04, 0.45), 0.03, "#c8a02a", axes=(sx, fw), k=0.02)  # its label
    sc.capsule(hi - h * 0.3, bt - h * 0.8, 0.3, None, K["SCRAP_DK"], k=0.05)
    for t in (-0.5, 0.5):
        sc.torus(bt + h * t * 0.9, h, 1.35, 0.1, Rv=0.88, u=sx, colour=K["LEATHER_DK"], k=0.03)  # strapped on
    for e, col in ((-1, "#b02a20"), (1, K["RUBBER"])):
        tm = bt + h * 1.0 + sx * e * 0.8
        sc.cylinder(tm + h * 0.15, h, 0.2, 0.18, 0.04, K["SCRAP"], k=0.03)  # terminal post
        sk = bt + sx * e * 2.2 - h * 4.6 + fw * 0.3
        top = sk + h * 1.1
        sc.chain([tm + h * 0.3, tm + h * 0.9 + sx * e * 0.8, bt + sx * e * 2.2 + h * 0.2, top + h * 1.2],
                 [0.15, 0.15, 0.15, 0.15], col, k=0.05)  # jumper cable
        sc.box(top + h * 0.6, (0.22, 0.4, 0.55), 0.05, col, axes=(sx, fw), k=0.03)  # clamp handle
        for s_ in (-1, 1):
            sc.capsule(top + h * 0.3 + fw * s_ * 0.3, top - h * 0.15 + fw * s_ * 0.75, 0.12, 0.08, K["SCRAP"], k=0.02)
        skull(sc, sk, fw, h, s=1.0, bone=BONE, dark="#2a2420")
        for x in (-1, 1):
            sc.sphere(sk + fw * 0.95 + sx * x * 0.36, 0.2, GHOST, k=0.02, mat="glow")
        crackle(sc, tm + h * 0.4, sk + fw * 0.9 + h * 0.2, GHOST, seed=seed + e, n=7, jag=0.35, r=0.09)
    vf = unit(rot(f, (0.2, -1, 0.15)))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.6, -4.4, 0.8)), rot(f, (0.1, -0.3, 1)), vf, "open",
               pole=(1, 0.3, -1))
    for sd in (R, L):
        f.sleeve(sd, K["CLOTH"], thick=0.18, to=0.6, noise=(0.07, 4, 0))
    rd.duster(sc, f, "#5a4a3a", hem=6.0)
    palm = f.J["gripL"] + vf * 0.2
    sc.sphere(palm, 0.42, GHOST_LT, k=0.08, mat="glow")
    for i in range(4):
        a = i * np.pi / 2 + 0.3
        end = palm + vf * 2.4 + (sx * np.cos(a) + z * np.sin(a)) * 1.2
        crackle(sc, palm, end, GHOST, seed=seed + 10 + i, n=6, jag=0.35, r=0.08)
    f.head()
    f.brows("#2a1a12", 1.2)
    rd.war_paint(sc, f, "#d8d0bc")
    rd.goggles(sc, f, on_eyes=False)
    rd.mohawk(sc, f, "#2a1a12", 0.9)
    for i, a in enumerate((-0.6, 0.0, 0.6)):  # finger bones knotted into the crest
        p = f.hp(0, 0.6 + a * 1.5, 1.3 - abs(a) * 0.3)
        sc.capsule(p, p + np.array([0.35 * (i - 1), 0.2, 0.7]), 0.12, 0.09, BONE, k=0.03)
    return f


def ct_necromancer(sc):
    """A hooded death-cultist swinging a censer made from a skull on chains of bone beads, green grave-smoke
    pouring from its sockets; the other hand plants a long staff of lashed femurs crowned with a skull."""
    seed = 25
    C = ct.C
    f = ct.cultist(sc, seed, STAND, drop=0.4, lean=0.06, twist=0.2, head_tilt=0.12, head_turn=0.2)
    sc.material("glow", GHOST, GHOST_LT)
    sc.material("satin", BONE)
    rot = ea.rot
    z = np.array([0, 0, 1.0])
    h = unit(rot(f, (-0.08, -0.1, 1)))
    hold_shaft(f, R, f.J["shoulderR"] + rot(f, (-1.8, -2.2, 0.4)), h, rot(f, (1, 0.2, 0)), pole=(-1, 0.4, -0.5))
    g = f.J["gripR"]
    lo = g - h * ((g[2] - 3.1) / h[2])
    hi = g + h * 5.2
    n_ = 5
    for i in range(n_):  # femurs lashed end to end
        a = lo + (hi - lo) * i / n_
        b = lo + (hi - lo) * (i + 1) / n_
        sc.capsule(a, b, 0.26, 0.26, BONE, k=0.04)
        for e in (a, b):
            sc.ellipsoid(e, (0.38, 0.38, 0.3), BONE, axes=perp_frame(h), k=0.05)
        sc.torus(b, h, 0.36, 0.08, colour=C["ROPE"], k=0.02)
    fw = unit(rot(f, (0, -1, 0)))
    sk = hi + h * 1.2
    skull(sc, sk, fw, h, s=1.15, bone=BONE, dark="#2a2420")
    for x in (-1, 1):
        sc.sphere(sk + fw * 1.05 + unit(np.cross(fw, h)) * x * 0.4, 0.22, GHOST, k=0.02, mat="glow")
    # the bone censer swung out in the left hand
    place_hand(f, L, f.J["shoulderL"] + rot(f, (2.2, -2.4, -2.6)), rot(f, (0.2, -1, 0)), -z, "fist",
               pole=(1, 0.3, -0.8))
    gl = f.J["gripL"]
    cb = gl + rot(f, (0.9, -0.6, -3.6))
    top = cb + z * 1.25
    for i in range(3):
        a = i * 2 * np.pi / 3
        e = top + np.array([np.cos(a), np.sin(a), 0]) * 0.55
        n = 6
        for t in np.linspace(0, 1, n):
            sc.sphere(gl + (e - gl) * t, 0.16, BONE, k=0.05)
        sc.capsule(gl, e, 0.06, None, BONE, k=0.03)
    skull(sc, cb, unit(rot(f, (0.3, -1, 0))), z, s=1.15, bone=BONE, dark="#2a2420")
    sc.cylinder(top, z, 0.6, 0.12, 0.05, C["BRASS_DK"], k=0.04)
    sfw = unit(rot(f, (0.3, -1, 0)))
    sx = unit(np.cross(sfw, z))
    for x in (-1, 1):  # grave-smoke out of the sockets, curling up and back
        e = cb + sfw * 1.0 + sx * x * 0.4 + z * 0.15
        sc.sphere(e, 0.25, GHOST, k=0.03, mat="glow")
        pts = [e]
        p = e
        for i in range(4):
            p = p + np.array([0.3 * np.sin(i + x), 0.5, 0.75]) + sfw * 0.2
            pts.append(p)
        sc.chain(pts, [0.2, 0.3, 0.42, 0.5, 0.55], GHOST, k=0.25, noise=(0.1, 4, 1 + x), mat="glow")
    ct.finish(sc, f)
    return f


def orc_necromancer(sc):
    """A grave-caller of the warband in a hide cloak, a bone totem planted beside him (a pole stacked with skulls
    under a horned beast skull, green ghost-fire in their eyes); his other palm pressed down at a grave mound out
    of which spectral hands are clawing up toward it."""
    from horde import leaned_cape
    seed = 31
    G = gs.G
    f = gs.orc_body(sc, seed, gs.OWIDE, drop=0.8, build="muscular", lean=0.12, twist=0.25, head_tilt=0.2,
                    head_turn=0.35)
    sc.material("glow", GHOST, GHOST_LT, GHOST_DK)
    leaned_cape(sc, f, G["FUR"], z0=5.6, r0=5.0, collar=False)
    gs.orc_kit(sc, f)
    gs.trophy_skulls(sc, f, 3, side=L)
    rot = ea.rot
    z = np.array([0, 0, 1.0])
    h = unit(rot(f, (-0.1, -0.12, 1)))
    gs.grip_on(f, R, f.J["shoulderR"] + rot(f, (-1.8, -2.2, 0.6)), h, rot(f, (1, 0.2, 0)), pole=(-1, 0.4, -0.5))
    g = f.J["gripR"]
    lo = g - h * ((g[2] - 3.1) / h[2])
    hi = g + h * 6.0
    sc.capsule(lo, hi, 0.38, 0.32, G["WOOD_DK"], k=0.04, noise=(0.03, 7, 1))
    fwh = unit(rot(f, (0, -1, 0)))
    sx = unit(np.cross(fwh, h))
    for i, t in enumerate((1.6, 3.4)):  # skulls skewered on the pole
        c = g + h * t + fwh * 0.4
        skull(sc, c, fwh, h, s=0.85 - 0.1 * i, bone=G["BONE"], dark=GHOST_DK)
        for x in (-1, 1):
            sc.sphere(c + fwh * (0.8 - 0.1 * i) + sx * x * 0.3, 0.17, GHOST, k=0.02, mat="glow")
    sk = hi + h * 1.0
    skull(sc, sk, fwh, h, s=1.7, bone=G["BONE"], dark=GHOST_DK)  # the beast skull on top
    sc.capsule(hi - h * 0.2, sk - h * 0.7, 0.34, None, G["WOOD_DK"], k=0.05)
    for e in (-1, 1):
        a0 = sk + h * 0.9 + sx * e * 1.0
        sc.chain([a0, a0 + sx * e * 1.4 + h * 0.4 - fwh * 0.3, a0 + sx * e * 1.9 + h * 1.8 + fwh * 0.4],
                 [0.42, 0.3, 0.08], G["BONE"], k=0.05)  # horns
        sc.sphere(sk + fwh * 1.55 + sx * e * 0.6, 0.3, GHOST, k=0.03, mat="glow")
        wisp(sc, sk + fwh * 1.6 + sx * e * 0.6, sk + fwh * 2.2 + sx * e * 1.6 + h * 2.4, GHOST, seed=310 + e,
             curl=0.35, r0=0.2, r1=0.06)
    for e in (-1, 1):  # a crossbar of long bones with feathers and teeth hanging
        cb = hi - h * 1.0
        sc.capsule(cb, cb + sx * e * 1.8, 0.2, 0.16, G["BONE"], k=0.04)
        a1 = cb + sx * e * 1.7
        sc.capsule(a1, a1 - z * 1.6, 0.06, None, G["LEATHER_DK"], k=0.02)
        sc.capsule(a1 - z * 1.5, a1 - z * 2.6, 0.15, 0.08, G["TEETH"], k=0.03)
    # the grave, and the hands clawing up out of it
    mc = f.t(4.6, -4.4, 0) * np.array([1, 1, 0]) + z * 3.0
    r_ = np.linalg.norm(mc[:2])
    if r_ > 6.8:
        mc[:2] *= 6.8 / r_
    sc.ellipsoid(mc, (2.6, 1.9, 0.75), "#4a3a2a", k=0.4, noise=(0.08, 4, 1))
    rng = np.random.default_rng(seed)
    tips = []
    for i, (dx, dy, hh) in enumerate(((-0.9, 0.2, 4.4), (0.9, -0.4, 3.4), (0.1, 0.9, 2.4))):
        b = mc + np.array([dx, dy, 0.3])
        wr = b + np.array([rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), hh])
        sc.chain([b, (b + wr) / 2 + rng.uniform(-0.2, 0.2, 3), wr], [0.42, 0.34, 0.3], GHOST, k=0.1, mat="glow")
        sc.ellipsoid(wr + z * 0.45, (0.6, 0.32, 0.7), GHOST_LT, k=0.08, mat="glow")
        for j in range(4):
            a = (j - 1.5) * 0.4
            dd = unit(np.array([np.sin(a), 0.2, 1.0]))
            sc.chain([wr + z * 0.9 + np.array([(j - 1.5) * 0.28, 0, 0]), wr + z * 0.9 + dd * 1.0,
                      wr + z * 0.9 + dd * 1.6 + np.array([0, -0.4, -0.15])], [0.17, 0.15, 0.1], GHOST_LT, k=0.03,
                     mat="glow")
        sc.chain([wr + np.array([0.5, 0, 0.3]), wr + np.array([0.95, -0.2, 0.9]), wr + np.array([1.05, -0.45, 1.3])],
                 [0.17, 0.15, 0.1], GHOST_LT, k=0.03, mat="glow")  # thumb
        tips.append(wr + z * 2.0)
    vf = unit(rot(f, (0.3, -0.6, -1)))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (2.4, -3.6, -2.4)), rot(f, (0.4, -1, -0.1)), vf, "open",
               pole=(1, 0.3, -0.6))
    gs.orc_arms(sc, f, spikes=3)
    palm = f.J["gripL"] + vf * 0.25
    sc.sphere(palm, 0.45, GHOST, k=0.08, mat="glow")
    for i, t in enumerate(tips[:2]):
        wisp(sc, palm, t, GHOST, seed=320 + i, curl=0.3, r0=0.16, r1=0.12)
    gs.orc_face(sc, f, hair="topknot", paint="claw", mouth="snarl", tusk=1.1)
    hx, hf = unit(f.hp(1, 0, 0) - f.J["head"]), unit(f.hp(0, -1, 0) - f.J["head"])
    for s_ in (-1, 1):
        q = sc.surface(f.hp(s_ * 0.52, -3.5, 0.02), -hf, reach=4)
        if q is not None:
            sc.sphere(q, 0.28, GHOST, k=0.03, mat="glow")
    return f

WANDERERS = {"fae_rider": fae_rider, "fae_packrat": fae_packrat, "elf_rider": elf_rider, "elf_packrat": elf_packrat,
             "kobold_rider": kobold_rider, "kobold_packrat": kobold_packrat,
             "fae_wounded": fae_wounded, "elf_wounded": elf_wounded, "kobold_wounded": kobold_wounded,
             "fae_sergeant": fae_sergeant, "fae_kneeling": fae_kneeling, "fae_scout": fae_scout,
             "fae_arcanist": fae_arcanist, "fae_chaplain": fae_chaplain,
             "fae_flyer": fae_flyer, "elf_flyer": elf_flyer, "kobold_flyer": kobold_flyer,
             "fae_necromancer": fae_necromancer, "kobold_necromancer": kobold_necromancer,
             "rd_necromancer": rd_necromancer, "ct_necromancer": ct_necromancer, "orc_necromancer": orc_necromancer}
