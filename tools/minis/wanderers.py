"""Wanderers: a rider on a thematic two-wheeler (or skiff) and a packrat staggering under a towering load, for
the fae, the elven host and the kobolds; each in its army's own look and built from that army's helpers.
  fmr_rider       a fern-soldier on a forest's memory of a motorbike: wooden cartwheels on a root frame, antler
                  handlebars, a mossy seat, driven by a humming wasp-nest that puffs amber pollen; wood rifle raised
  fmr_packrat     a fern-soldier lugging a whole bush on her back, root ball and all, for no apparent reason; a
                  small teacup held up politely in the other hand; rifle slung
  elf_rider       an elf on a motorbike given the elven treatment (leaf mudguards, filigree, moonstone lamp)
  elf_packrat     an elf under an elegant, absurd heap of bags, scroll cases, a harp and potted saplings
  kobold_rider    a kobold on a rattling ore-cart motorbike with a smoking boiler, candles on the bars, big musket
  kobold_packrat  a kobold under ore sacks, pickaxes, pots, candles, trinkets and a stolen egg
  fmr_wounded     a fern-soldier down on one knee on her planted rifle, a split in her bark weeping amber sap
  elf_wounded     an elf down on one knee on her rifle, a bloodied thigh dressing, a broken arrow in the shoulder
  kobold_wounded  a kobold slumped on its musket: rag-bound arm and tail, dented cap, guttering candle
  fmr_sergeant    waving the line on, a reed whistle in her teeth, leaf chevrons stuck on upside-down
  fmr_kneeling    a fern rifleman firing from one knee
  fmr_scout       crouched, spying through a hollow-twig monocular with an acorn-cup eyepiece
  fmr_arcanist    gauze robe, a staff of twisted roots cradling a glowing seed, seed-lights over the palm
  fmr_chaplain    a book of pressed leaves, a gourd censer puffing spores, a crooked cross of two twigs
  fmr_flyer       two hollow logs on her back blowing dandelion fluff and pollen for thrust; flight stand
  elf_flyer       a silver glider pack with leaf wings and moonlight jets; flight stand
  kobold_flyer    two powder kegs with candle fuses and sparking flame for thrust; flight stand
  *_necromancer   fae grave-witch with moth-spirits; kobold candle-skull shaman with a ghost-light jar; raider
                  junk-shaman with a car-battery staff and jumper-cabled skulls; hooded cultist with a skull censer
                  and femur staff; orc grave-caller with a bone totem raising spectral hands from a grave
Shared pieces: wheel_x (spoked wheel turning about X), tower (a crooked lashed pole up the load, every item
touching it), strap (pack strap probed over the shoulder), slung (a long gun hung muzzle-down at the right side)."""
import numpy as np

from body import R, L, sgn, flight_stand
from scene import unit, perp_frame, rot_point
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


def fae_seated(sc, seed, legs, drop, radius=10.5, ground=True, **kw):
    """fern_soldier with both feet off the ground (riding): boots drawn along the shins, feet along the given
    toes. ground=False leaves the base to the caller (a leaning bike draws its base outside the lean)."""
    fae.materials(sc)
    if ground:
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


FR_ROLL, FR_STEER = 0.2, 0.24  # the ridden bike leans hard into a left-hand turn, front wheel turned into it


def fmr_rider(sc, rider=True):
    """A fern-soldier riding the wood's memory of a motorbike: two wooden cartwheels on a frame of grown roots,
    antler handlebars, a seat of moss; where the engine should be, a papery wasp-nest hums and puffs amber pollen
    out behind. Wood rifle raised one-handed at the port, the other glove on an antler. Ridden, the bike leans
    into a turn, the front wheel turned into it, spokes blurred, the rider crouched forward over the bars."""
    seed = 35
    fae.materials(sc)
    fae.fae_base(sc, seed, radius=12.0)
    if not rider:  # the machine alone (crews_a.fmr_bike parks it) on the same base
        return _fae_ride(sc, seed, False)
    pv = np.array([0, 0, 3.0])  # the wheels' contact line stays on the base
    with sc.rotated((0, 1, 0), FR_ROLL, pivot=pv):
        f = _fae_ride(sc, seed, True)
    for k_, v_ in f.J.items():
        if "axis" not in k_ and not k_.startswith("foot"):
            f.J[k_] = rot_point(v_, (0, 1, 0), FR_ROLL, pv)
    return f


def _fae_ride(sc, seed, rider):
    WASP, WASP_DK = "#a89878", "#7e705a"
    if rider:
        f = fae_seated(sc, seed, SEAT_FAE, drop=4.9, radius=12.0, ground=False, lean=0.3, twist=-0.15,
                       head_turn=0.3, head_tilt=0.1)
    sc.material("glow", fae.AMBER, "#ffd070")
    sc.material("matte", WASP, WASP_DK)
    z = np.array([0, 0, 1.0])
    rw, fw_ = np.array([0, 7.2, 6.4]), np.array([0, -7.2, 6.4])
    head = np.array([0, -5.4, 13.4])
    seat = np.array([0, 0.9, 10.2])
    steer = FR_STEER if rider else 0.0
    sax = unit(head - fw_)  # steering axis: down the fork through the front hub
    rng = np.random.default_rng(seed)
    wheel_x(sc, rw, 3.4, 1.0, fae.CEDAR_DK, fae.CEDAR, fae.CEDAR_LT, fae.BARK, n=10)
    if rider:
        spoke_blur(sc, rw, 3.4, 1.0, fae.CEDAR_LT, n=10)

    def root(pts, r0, r1):
        sc.chain([np.asarray(p, float) for p in pts], list(np.linspace(r0, r1, len(pts))), fae.BARK, k=0.12,
                 noise=(0.06, 5, 1))
    with sc.rotated(sax, steer, pivot=head):  # front wheel, fork roots and antler bars turn together
        wheel_x(sc, fw_, 3.4, 1.0, fae.CEDAR_DK, fae.CEDAR, fae.CEDAR_LT, fae.BARK, n=10)
        if rider:
            spoke_blur(sc, fw_, 3.4, 1.0, fae.CEDAR_LT, n=10, phase=0.2)
        for x in (-1, 1):
            root([head + np.array([x * 0.5, 0, -0.5]), fw_ + np.array([x * 1.0, 1.4, 3.0]),
                  fw_ + np.array([x * 0.95, 0, 0])], 0.55, 0.4)
            pts = [head + z * 0.6, head + np.array([x * 1.4, -0.4, 1.4]), head + np.array([x * 3.0, -0.6, 2.2]),
                   head + np.array([x * 3.6, -0.2, 3.0])]
            sc.chain(pts, [0.42, 0.36, 0.3, 0.22], fae.ANTLER, k=0.08)
            for j, (p0, dd) in enumerate(((pts[1], (x * 0.2, -0.5, 1)), (pts[2], (x * 0.4, 0.3, 1)))):
                sc.chain([p0, p0 + np.array(dd) * 1.2, p0 + np.array(dd) * 2.0 + np.array([x * 0.3, 0, 0.3])],
                         [0.22, 0.15, 0.06], fae.ANTLER, k=0.05)
    for x in (-1, 1):  # stays to the rear hub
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
    if not rider:
        return dict(head=head, front=fw_, rear=rw, seat=seat + z * 1.15, nest=nest)
    # the rider: left glove on the left antler (turned with the bars), right hand raising the wood rifle
    gl = rot_point(head + np.array([3.0, -0.6, 2.2]), sax, steer, head)
    hold_shaft(f, L, gl, rot_point((1, 0, 0.3), sax, steer, (0, 0, 0)), (0, 0.3, -1), pole=(1, 0.3, -0.6))
    d = unit((-0.15, -0.55, 0.82))
    u = unit(np.array([0, 1.0, 0.25]) - d * np.dot((0, 1.0, 0.25), d))
    P0 = f.J["shoulderR"] + np.array([-0.9, -4.2, -1.4])
    hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.6))
    G = P0 - unit(u - d * 0.25) * 0.85
    with sc.scaled(fae.HEROIC, pivot=G):
        fae.wood_rifle(sc, P0, d, u)
    fae.finish(sc, f, seed, fruit=False, wind=True)
    return f


def fmr_packrat(sc):
    """A fern-soldier staggering forward with a whole bush on her back, for no reason anyone can give: dug up root
    ball and all, the clod bound in a moss sling with roots trailing out of it, the bush's crooked stems and leafy
    crowns spilling up and out over her helm, a few berries in it. Left glove white-knuckled on a strap; the right
    holds a small teacup up before her, very politely, little finger out. Rifle slung at the hip."""
    seed = 33
    CUP, CUP_DK = "#e6e0d2", "#7a8aa0"
    f = fae.fern_soldier(sc, seed, fae.STRIDE, drop=1.4, lean=0.34, twist=0.15, head_turn=0.25, head_tilt=-0.1)
    sc.material("gloss", CUP, CUP_DK)
    rot = ea.rot
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    fc = -Y
    z = np.array([0, 0, 1.0])
    rng = np.random.default_rng(seed)
    bk = f.t(0, 3.6, 19.6)  # the root ball, dug up whole, slung on the back in moss
    sc.ellipsoid(bk, (2.7, 2.1, 2.6), fae.BARK, axes=(X, Y), k=0.25, noise=(0.12, 4, 0))
    for zz in (-0.9, 0.5):
        sq = np.sqrt(1 - (zz / 2.7) ** 2)
        sc.torus(bk + z * zz, z, 2.75 * sq, 0.22, Rv=2.15 * sq, u=X, colour=fae.MOSS, k=0.06, noise=(0.04, 8, 0))
    for i in range(9):  # roots trailing out of the clod
        a = rng.uniform(0, 2 * np.pi)
        o = bk + X * np.cos(a) * 1.9 + Y * (np.sin(a) * 1.4 + 0.3) - z * rng.uniform(1.2, 2.0)
        d = unit(X * np.cos(a) * 0.5 + Y * (np.sin(a) * 0.4 + 0.5) - z * 1.0)
        L_ = rng.uniform(2.0, 3.6)
        w = unit(np.cross(d, z))
        pts = [o - d * 0.4, o + d * L_ * 0.4 + w * 0.3, o + d * L_ * 0.75 - w * 0.2, o + d * L_]
        sc.chain(pts, [0.3, 0.22, 0.15, 0.11], fae.BARK_LT, k=0.06, noise=(0.03, 6, 1))
    top = bk + z * 2.0 + Y * 0.2
    crowns = []
    for i, (sx, sy, h) in enumerate(((-0.9, 0.2, 10.5), (0.9, 0.5, 11.5), (-2.4, 0.9, 7.5), (2.6, 0.6, 8.0),
                                     (0.0, 1.6, 9.0), (-1.4, -0.4, 13.0), (1.6, 1.4, 13.5), (-2.0, 1.8, 3.5),
                                     (2.2, 2.0, 3.0))):
        o = top + X * sx * 0.35 + Y * sy * 0.3
        tip = top + X * sx * 2.2 + Y * (sy * 1.6 + 1.2) + z * h
        mid = (o + tip) / 2 + X * rng.uniform(-0.8, 0.8) + Y * rng.uniform(-0.3, 0.6)
        sc.chain([o, mid, tip], [0.48, 0.34, 0.22], fae.BARK, k=0.1, noise=(0.04, 6, 1))
        crowns.append(tip)
        if i < 4:
            crowns.append(mid + X * np.sign(sx) * 0.4)
    LEAVES = (fae.LEAF, fae.PINE, fae.FERN, fae.MOSS, fae.LEAF_LT)
    for j, c in enumerate(crowns):  # leafy crowns: clumps of foliage round every stem end
        for i in range(4):
            off = (X * rng.uniform(-1, 1) + Y * rng.uniform(-0.6, 1.0) + z * rng.uniform(-0.6, 0.9)) * 1.4
            sz = rng.uniform(1.5, 2.3)
            sc.ellipsoid(c + off, (sz, sz * 0.85, sz * 0.75), LEAVES[(i + j) % len(LEAVES)], axes=(X, Y), k=0.35,
                         noise=(0.12, 5, 0))
    for i in range(14):  # berries peeking out of the leaves
        a = rng.uniform(0, 2 * np.pi)
        c = crowns[i % len(crowns)]
        dirn = unit(X * np.cos(a) + Y * np.sin(a) * 0.5 - fc * 0.2 + z * 0.3)
        q = sc.surface(c + dirn * 6.0, -dirn, reach=6.0)
        if q is not None:
            sc.sphere(q - dirn * 0.1, 0.34, fae.BERRY, k=0.05)
    for j, (x, h) in enumerate(((-2.8, 6.0), (2.9, 4.5))):  # a fern frond or two caught up in it
        fae.frond(sc, top + X * x * 0.6 + z * h * 0.4, X * np.sign(x) + z * 0.7, z, 4.0, fae.FERN_LT if j else fae.FERN)
    place_hand(f, L, f.t(1.7, -2.5, 21.4), rot(f, (0, -0.2, 1)), rot(f, (0, 1, 0)), "fist", pole=(1, 0.4, -0.8))
    # the right hand holds a small teacup up before her by its handle, little finger out
    G = f.t(-1.5, -4.6, 22.0)
    place_hand(f, R, G, rot(f, (0.85, -0.1, 0.25)), rot(f, (0, 0, -1)), "fist", pole=(-1, 0.4, -0.8))
    cc = G + X * 1.45 + z * 0.15
    sc.cylinder(cc, z, 0.85, 0.6, 0.18, CUP, k=0.04)
    sc.cylinder(cc + z * 0.55, z, 0.68, 0.12, 0.04, None, op="s", k=0.02)
    sc.cylinder(cc + z * 0.45, z, 0.66, 0.06, 0.03, "#6a4a2a", k=0.02)  # tea
    sc.torus(cc + z * 0.2, z, 0.86, 0.06, colour=CUP_DK, k=0.02)
    sc.torus(cc - X * 0.85, Y, 0.38, 0.13, colour=CUP, k=0.03)  # handle, through the fist
    sc.cylinder(cc - z * 0.72, z, 1.3, 0.1, 0.06, CUP, k=0.04)    # saucer under it
    sc.torus(cc - z * 0.68, z, 1.22, 0.06, colour=CUP_DK, k=0.02)
    sc.capsule(cc - z * 0.62, cc - z * 0.55, 0.5, 0.5, CUP, k=0.06)
    pk = f.J["wristR"] + (G - f.J["wristR"]) * 0.9 - z * 0.25  # the raised little finger
    sc.chain([pk, pk + X * 0.15 - fc * 0.45 + z * 0.2, pk + X * 0.1 - fc * 0.9 + z * 0.55], [0.17, 0.15, 0.13], f.skin,
             k=0.05)
    for sd in (R, L):  # sling straps
        strap(sc, f, sgn(sd), fae.BARK_LT)
    P0, d, u = slung_axes(f)
    with sc.scaled(fae.HEROIC, pivot=P0):
        fae.wood_rifle(sc, P0, d, u)
    sc.chain([P0 - d * 2.6 * fae.HEROIC + u * 0.3, f.t(-3.0, 0.8, 23.0), f.t(-2.2, 0.0, 24.6)], [0.14] * 3, fae.MOSS,
             k=0.05)
    fae.finish(sc, f, seed, fruit=False, fronds=False, wind=False)
    return f


# ---------------------------------------------------------------- the elves
def elf_rider(sc, rider=True):
    """An elf outrider on a conventional motorbike given the elven treatment: a silver frame and ivory tank with a
    carved leaf inlaid down its top and the crescent on each flank, silver filigree scrolling along the tank, tall
    slender spoked wheels under leaf-shaped green mudguards with silver midribs, a moonstone headlamp cupped in
    silver leaves, a green leather saddle, a tail swept up into a frond curl, a living-wood vine twined up the
    forks. One hand on the bars, the other holding her repeater raised at the port."""
    from outriders import bike, hands_on_bars, RIDE, RIDE_DROP, TOES
    seed = 37
    E = ea.E
    if rider:
        f = ea.elf(sc, seed, RIDE, drop=RIDE_DROP, lifted=(R, L), toes=TOES, skirt_=False, lean=0.15, twist=-0.2,
                   head_turn=0.3, head_tilt=0.02, female=True, radius=15.0)
    else:  # the machine alone (crews_a.elf_bike parks it) on the same base
        ea.materials(sc)
        ea.elf_base(sc, seed, radius=15.0)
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
    if not rider:
        return B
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
KR_ROLL, KR_STEER = 0.16, 0.26  # the ridden bike leans into a left-hand turn, front wheel turned into it


def spoke_blur(sc, c, r, w, colour, n=8, phase=0.0, sweep=0.6):
    """Motion blur as geometry: each spoke of an X-axis wheel drags a thinning fan of ghost spokes behind it
    (the wheel rolls forward, toward -Y, so its spokes sweep top-forward)."""
    X = np.array([1.0, 0, 0])
    for s_ in (-1, 1):
        o = np.asarray(c, float) + X * s_ * (w / 2 + 0.05)
        for a in np.linspace(0, 2 * np.pi, n, endpoint=False) + phase:
            for j in range(3):
                b = a - sweep * (j + 1) / 3  # angles grow the way the wheel turns: ghosts trail at smaller angles
                rr = np.array([0, np.cos(b), np.sin(b)])
                sc.capsule(o + rr * r * 0.3, o + rr * (r - 0.55), 0.13 - 0.03 * j, None, colour, k=0.08)


def kobold_rider(sc, rider=True):
    """A kobold scorcher on an ore-cart motorbike: a riveted iron tub slung between two flanged mine wheels, a
    pot-boiler belching smoke behind, candles burning on the handlebars, a lamp up front; one claw on the bars and
    the big musket raised in the other, grinning. Ridden, the bike leans into a turn with the front wheel turned
    and the spokes blurred."""
    seed = 29
    kb.kb_base(sc, seed, radius=12.0, timber=False)
    if not rider:
        return _kobold_ride(sc, seed, False)
    pv = np.array([0, 0, 3.0])  # the wheels' contact line stays on the base
    with sc.rotated((0, 1, 0), KR_ROLL, pivot=pv):
        f = _kobold_ride(sc, seed, True)
    for k_, v_ in f.J.items():
        if "axis" not in k_ and not k_.startswith("foot"):
            f.J[k_] = rot_point(v_, (0, 1, 0), KR_ROLL, pv)
    return f


def _kobold_ride(sc, seed, rider):
    K = kb.K
    z = np.array([0, 0, 1.0])
    rw, fw_ = np.array([0, 5.0, 2.6 + 3.0]), np.array([0, -5.2, 2.6 + 3.0])
    head = np.array([0, -4.2, 11.2])
    steer = KR_STEER if rider else 0.0
    sax = unit(head - fw_)  # steering axis: down the fork through the front hub
    wheel_x(sc, rw, 2.6, 1.2, K["IRON_DK"], kb.PLANK, kb.PLANK_DK, K["IRON"], n=8)
    if rider:
        spoke_blur(sc, rw, 2.6, 1.2, kb.PLANK_DK)
    tub = np.array([0, 0.4, 7.2])
    sc.box(tub, (1.5, 2.6, 1.3), 0.25, K["IRON"], k=0.08, noise=(0.02, 5, 0))
    sc.box(tub + z * 1.25, (1.6, 2.7, 0.14), 0.08, K["IRON_DK"], k=0.04)
    for y in (-2.0, 0.0, 2.0):
        for x in (-1, 1):
            sc.sphere(tub + np.array([x * 1.55, y, 0.6]), 0.14, K["IRON_LT"], k=0.02)
    for x in (-1, 1):  # rear stays
        sc.capsule(rw + np.array([x * 0.85, 0, 0]), tub + np.array([x * 1.2, 2.2, 0.0]), 0.3, 0.28, K["IRON_DK"],
                   k=0.05)
        sc.capsule(np.array([x * 0.6, -1.8, 6.4]), np.array([x * 1.9, -2.6, 5.6]), 0.25, 0.22, K["IRON_DK"],
                   k=0.04)  # foot-peg
    sc.capsule(np.array([0, -4.2, 11.2]), tub + np.array([0, -2.4, 0.8]), 0.38, 0.35, K["IRON_DK"], k=0.05)
    bars = np.array([0, -4.4, 11.6])
    with sc.rotated(sax, steer, pivot=head):  # front wheel, forks, bars, candles and lamp turn together
        wheel_x(sc, fw_, 2.6, 1.2, K["IRON_DK"], kb.PLANK, kb.PLANK_DK, K["IRON"], n=8)
        if rider:
            spoke_blur(sc, fw_, 2.6, 1.2, kb.PLANK_DK)
        for x in (-1, 1):  # forks
            sc.capsule(fw_ + np.array([x * 0.85, 0, 0]), np.array([x * 0.7, -4.2, 11.2]), 0.3, 0.28, K["IRON_DK"],
                       k=0.05)
        sc.capsule(bars + np.array([-2.4, 0.5, 0.3]), bars + np.array([2.4, 0.5, 0.3]), 0.28, None, K["IRON"],
                   k=0.05)
        sc.sphere(bars, 0.45, K["IRON"], k=0.05)
        fl = unit((0, 0.8, 1.0)) if rider else z  # candle flames streaming back in the wind
        for x in (-1, 1):  # candles on the bar ends
            c = bars + np.array([x * 2.5, 0.5, 0.5])
            sc.capsule(c, c + z * 1.2, 0.26, 0.24, K["WAX"], k=0.04)
            sc.ellipsoid(c + z * 1.35 + fl * 0.35, (0.16, 0.16, 0.42), K["FLAME"],
                         axes=(np.array([1.0, 0, 0]), np.cross(fl, (1.0, 0, 0))), k=0.03, mat="glow")
        lamp(sc, bars + np.array([0, -0.6, -1.0]), (0, -1, -0.1), 0.6, kb.KV)
    seat = tub + np.array([0, 0.6, 1.55])
    sc.ellipsoid(seat, (1.3, 1.9, 0.45), K["LEATHER"], k=0.2)
    bo = tub + np.array([0, 3.4, 0.6])  # pot-boiler behind the seat
    sc.capsule(bo - z * 1.0, bo + z * 0.8, 1.2, 1.1, K["IRON"], k=0.12)
    sc.sphere(bo + np.array([0, 1.1, -0.5]), 0.4, K["FLAME_DK"], k=0.05, mat="glow")
    kb.stack(sc, bo + z * 1.6 + np.array([0, 0.5, 0]), h=4.0, r=0.42)
    if not rider:  # the machine alone (crews_a.kobold_bike parks it)
        return dict(head=np.array([0, -4.2, 11.2]), front=fw_, rear=rw, seat=seat + z * 0.45, tub=tub, bars=bars)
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
        bar_dir = rot_point((1.0, 0, 0), sax, steer, (0, 0, 0))
        hold_shaft(f, L, rig(rot_point(bars + np.array([2.0, 0.5, 0.3]), sax, steer, head)), bar_dir, (0, 0.3, -1),
                   pole=(1, 0.3, -0.6))
        d = unit((-0.15, -0.5, 0.85))
        u = unit(np.array([0, 1.0, 0.3]) - d * np.dot((0, 1.0, 0.3), d))
        P0 = f.J["shoulderR"] + kb.rot(f, (-1.0, -3.8, -1.2))
        hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.6))
        kb.musket(sc, P0, d, u)
        kb.uniform(sc, f)
        kb.cap(sc, f, "lamp", seed=seed, mouth="open")
    return kb.finish_at(f, P)


def kobold_packrat(sc):
    """A kobold scurrying bent double under one giant, overstuffed rucksack: bulging canvas, a buckled leather
    flap, side pockets, a bedroll on top with a stolen egg roped on above it and a pick-haft jutting out; a frying
    pan, a brass kettle, a lantern, a pair of boots and a string of sausages dangling off it on cords. In its arms
    it hugs an iron-bound strongbox, lid thrown back on a heap of gold with a crown on top. Musket slung."""
    seed = 30
    K = kb.K
    GOLD, EGG, EGG_DK, SAUS = "#c8a040", "#d8cbb0", "#a8987a", "#8a4a32"
    kb.kb_base(sc, seed, timber=False)
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, kb.STRIDE, drop=1.6, lean=0.4, twist=0.1, turn=-0.15, tilt=-0.2,
                      kit=dict(pouches=2, rope=False, coil=False), tail_dir=(-0.5, 1, -0.35))
        sc.material("metal", GOLD)
        sc.material("gloss", EGG)
        rot = kb.rot
        Xh, Yh = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))  # level, turned with the body
        z = np.array([0, 0, 1.0])
        rng = np.random.default_rng(seed)
        # ---- the strongbox hugged to the chest
        cc = f.t(0, -3.5, 19.6)
        cc[2] = f.t(0, 0, 19.6)[2]
        bx = (Xh, Yh)
        sc.box(cc, (1.9, 1.25, 1.2), 0.15, K["WOOD"], axes=bx, k=0.05, noise=(0.02, 8, 1))
        for e in (-1.2, 0.0, 1.2):  # iron bands over the top and down the sides
            sc.box(cc + Xh * e, (0.16, 1.3, 1.25), 0.05, K["IRON"], axes=bx, k=0.03)
        sc.box(cc - Yh * 1.28 + z * 0.55, (0.3, 0.08, 0.35), 0.04, K["IRON_DK"], axes=bx, k=0.02)   # hasp
        hinge = cc + Yh * 1.2 + z * 1.2
        ld = unit(z * np.cos(0.35) + Yh * np.sin(0.35))
        sc.box(hinge + ld * 1.2, (1.95, 1.25, 0.15), 0.08, K["WOOD"], axes=(Xh, ld), k=0.05)            # lid, thrown back
        sc.capsule(hinge - Xh * 1.9, hinge + Xh * 1.9, 0.15, None, K["IRON"], k=0.03)
        sc.ellipsoid(cc + z * 1.15, (1.75, 1.1, 0.75), GOLD, axes=bx, k=0.2, noise=(0.08, 7, 0))        # heap of gold
        for i in range(9):
            a = rng.uniform(0, 2 * np.pi)
            p = cc + z * 1.55 + (Xh * np.cos(a) * 1.2 + Yh * np.sin(a) * 0.7) * rng.uniform(0.3, 1.0)
            sc.cylinder(p, unit(z + rng.normal(size=3) * 0.4), 0.38, 0.07, 0.03, GOLD, k=0.02)
        cr = cc + z * 1.95 - Xh * 0.4
        sc.torus(cr, z, 0.7, 0.17, colour=GOLD, k=0.04)
        for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
            o = Xh * np.cos(a) * 0.7 + Yh * np.sin(a) * 0.7
            sc.capsule(cr + o, cr + o * 1.05 + z * 0.6, 0.14, 0.05, GOLD, k=0.02)
            sc.sphere(cr + o * 1.05 + z * 0.62, 0.12, K["BLOOD"], k=0.02)
        for sd in (R, L):
            x = sgn(sd)
            place_hand(f, sd, cc + Xh * x * 2.05 - z * 0.2, unit(-Yh - z * 0.3), -x * Xh, "open", pole=(x, 0.4, -0.8))
        # ---- the giant rucksack
        with sc.scaled(1.45, pivot=f.t(0, 2.0, 17.5)):  # the pack and its danglers at comic scale
            ux = unit(f.t(1, 0, 20) - f.t(0, 0, 20))
            uz = unit(f.t(0, 0, 21) - f.t(0, 0, 20))
            uy = np.cross(uz, ux)
            pc = f.t(0, 4.6, 23.0)
            pa = (ux, uy)
            sc.box(pc, (3.6, 2.6, 5.8), 1.4, K["CANVAS"], axes=pa, k=0.3, noise=(0.05, 4, 1))
            for o, r in (((2.6, 0.6, 2.0), (1.6, 2.2, 2.4)), ((-2.5, 0.4, -1.6), (1.7, 2.2, 2.6)),
                         ((0.4, 1.8, 0.4), (2.4, 1.4, 3.0)), ((-1.0, 0.8, 4.6), (2.2, 2.0, 1.6))):  # overstuffed bulges
                sc.ellipsoid(pc + ux * o[0] + uy * o[1] + uz * o[2], r, K["CANVAS"], axes=pa, k=0.8,
                             noise=(0.05, 4, 1))
            sc.box(pc + uz * 5.75 + uy * 0.1, (3.4, 2.7, 0.35), 0.3, K["LEATHER"], axes=pa, k=0.1)            # flap
            sc.box(pc + uz * 4.5 + uy * 2.75, (3.0, 0.2, 1.4), 0.2, K["LEATHER"], axes=pa, k=0.1)
            for x in (-1.6, 1.6):  # buckled straps down the back
                sc.box(pc + ux * x + uy * 2.85 + uz * 0.6, (0.35, 0.14, 4.6), 0.06, K["LEATHER_DK"], axes=pa, k=0.04)
                sc.box(pc + ux * x + uy * 3.0 + uz * 3.0, (0.42, 0.1, 0.3), 0.04, K["IRON"], axes=pa, k=0.02)
            for s in (-1, 1):  # side pockets
                sp = pc + ux * s * 3.9 - uz * 2.0 + uy * 0.3
                sc.box(sp, (0.8, 1.6, 1.8), 0.35, K["CANVAS"], axes=pa, k=0.15, noise=(0.04, 5, 1))
                sc.box(sp + uz * 1.7 + ux * s * 0.05, (0.85, 1.65, 0.25), 0.1, K["LEATHER"], axes=pa, k=0.05)
            for i in range(4):  # coins spilling out of the left pocket flap
                sc.cylinder(pc + ux * (4.0 + 0.2 * i) - uz * (0.1 + 0.25 * i) + uy * (0.6 - 0.4 * i), unit(ux + z),
                            0.36, 0.07, 0.03, GOLD, k=0.03)
            # bedroll across the top, the stolen egg roped on above it, a pick-haft jutting out
            br = pc + uz * 7.0 + uy * 0.2
            sc.capsule(br - ux * 4.4, br + ux * 4.4, 1.25, None, K["RAG"], k=0.15, noise=(0.04, 6, 1))
            for t_ in (-2.8, 2.8):
                sc.torus(br + ux * t_, ux, 1.3, 0.16, colour=K["ROPE"], k=0.03)
            eg = br + uz * 2.6
            sc.ellipsoid(eg, (1.5, 1.5, 1.9), EGG, k=0.1)
            for a in (0.5, 1.7, 3.1, 4.4, 5.6):
                q = sc.surface(eg + np.array([np.cos(a), np.sin(a), 0.3 * np.sin(3 * a)]) * 4,
                               -np.array([np.cos(a), np.sin(a), 0]), reach=4)
                if q is not None:
                    sc.ellipsoid(q, (0.3, 0.3, 0.06), EGG_DK, axes=(np.cross((0, 0, 1), unit(q - eg)), (0, 0, 1)), k=0.02)
            for a in np.linspace(0, np.pi, 3, endpoint=False):
                dd = np.array([np.cos(a), np.sin(a), 0])
                for sg in (-1, 1):
                    sc.chain([br + uz * 0.9 + dd * sg * 0.5, eg + dd * sg * 1.5 - z * 0.3, eg + dd * sg * 1.3 + z * 0.9],
                             [0.16] * 3, K["ROPE"], k=0.04)
            kb.pick(sc, pc - ux * 2.2 + uz * 4.0, unit(-ux * 0.55 + uz + uy * 0.2), uy, length=7.5, below=0.0, w=2.6)
            # ---- dangling off the pack on cords
            def cord(a, b):
                sc.capsule(a, b, 0.17, None, K["ROPE"], k=0.04)
            an = pc - ux * 3.9 + uz * 2.4 + uy * 0.8  # frying pan, hung by its handle
            cord(an, an - z * 1.0)
            ph = an - z * 1.0
            sc.capsule(ph, ph - z * 2.0, 0.22, None, K["IRON_DK"], k=0.04)
            sc.cylinder(ph - z * 3.4 - ux * 0.25, ux, 1.4, 0.16, 0.08, K["IRON_DK"], k=0.05)
            an = pc - ux * 3.4 - uz * 5.2 - uy * 0.2  # brass kettle off the bottom corner
            cord(an, an - z * 1.4)
            kt = an - z * 2.3
            sc.ellipsoid(kt, (1.0, 1.0, 0.85), K["BRASS"], k=0.1)
            sc.torus(kt + z * 0.85, Yh, 0.55, 0.1, colour=K["BRASS"], k=0.02)
            sc.capsule(kt - Yh * 0.6, kt - Yh * 1.5 + z * 0.55, 0.2, 0.1, K["BRASS"], k=0.03)
            an = pc + ux * 3.9 + uz * 2.2 + uy * 0.8  # lantern
            cord(an, an - z * 0.6)
            kb.lantern(sc, an - z * 0.5, s=0.85)
            an = pc + ux * 3.4 - uz * 5.2 - uy * 0.2  # a pair of boots tied by the laces
            for i, e in enumerate((-0.6, 0.7)):
                tp = an + Yh * e
                cord(an, tp - z * (1.0 + 0.4 * i))
                bt = tp - z * (1.0 + 0.4 * i)
                sc.capsule(bt, bt - z * 1.6, 0.55, 0.6, K["LEATHER_DK"], k=0.1)
                sc.ellipsoid(bt - z * 1.9 - Yh * 0.6, (0.55, 1.05, 0.45), K["LEATHER_DK"], axes=(Xh, Yh), k=0.15)
            sa = [pc + uy * 2.0 - uz * 5.0 + ux * x for x in (-2.6, 2.6)]  # a string of sausages slung under the back
            pts = [sa[0] + (sa[1] - sa[0]) * t - z * 1.6 * np.sin(np.pi * t) for t in np.linspace(0, 1, 9)]
            cord(sa[0], pts[1])
            cord(sa[1], pts[-2])
            for a_, b_ in zip(pts[1:-2], pts[2:-1]):
                sc.capsule(a_ + (b_ - a_) * 0.1, b_ - (b_ - a_) * 0.1, 0.42, None, SAUS, k=0.15)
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


def fmr_wounded(sc):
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


def fmr_sergeant(sc):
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


def fmr_kneeling(sc):
    """A fern rifleman firing from one knee, the carved rifle shouldered, the reed scope at her eye."""
    seed = 41
    f = fae.fern_soldier(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.22, twist=0.45, head_tilt=0.16)
    P0, d, u = shouldered(f, pitch=0.02)
    P0, H = fae.big_hold(f, P0, d, u, fore=2.4, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    with sc.scaled(fae.HEROIC, pivot=H):
        fae.wood_rifle(sc, P0, d, u)
    fae.finish(sc, f, seed)
    return f


def fmr_scout(sc):
    """A lightly-kitted scout crouched low, spying through a monocular that is a hollow twig with an acorn cup
    for its eyepiece hood, the rifle held low in the other hand; a fern frond tucked in the helmet."""
    seed = 42
    f = fae.fern_soldier(sc, seed, fae.CROUCH, drop=2.6, lean=0.42, twist=-0.2, head_turn=0.1, head_tilt=-0.25)
    rot = ea.rot
    z = np.array([0, 0, 1.0])
    hf = unit(f.hp(0, -1, 0) - f.J["head"])
    eye = f.hp(-0.38, -0.7, 0.12)
    d = unit(hf + z * 0.05)
    t0, t1 = eye + d * 0.3, eye + d * 5.0
    hold_shaft(f, L, eye + d * 3.3, d, unit(np.cross(d, z)) * -1 + z * 0.2, pole=(1, -0.2, -1))
    dr = unit(rot(f, (0.05, -1, -0.6)))
    ur = unit(z - dr * dr[2])
    G = f.J["hipR"] + rot(f, (-1.4, -2.2, 1.0))
    P0 = G + unit(ur - dr * 0.25) * 0.85
    hold(f, P0, dr, ur, left=False, poleR=(-1, 0.6, -0.2))
    with sc.scaled(fae.HEROIC, pivot=G):
        fae.wood_rifle(sc, P0, dr, ur)
    fae.finish(sc, f, seed, fronds=False, fruit=False)
    sc.capsule(t0, t1, 0.5, 0.62, fae.BARK_LT, k=0.05, noise=(0.03, 7, 1))  # the hollow twig, flaring out
    sc.cylinder(t1, d, 0.38, 0.3, 0.03, None, op="s", k=0.02)  # its bore
    for t_ in (0.45, 0.8):  # bark rings round the tube
        sc.torus(t0 + (t1 - t0) * t_, d, 0.5 + 0.12 * t_, 0.1, colour=fae.BARK, k=0.03)
    sc.torus(t1, d, 0.58, 0.14, colour=fae.BARK, k=0.03)  # the objective rim
    sd_ = unit(np.cross(d, z))
    sc.capsule(t0 + d * 2.0, t0 + d * 2.0 + sd_ * 0.9 + z * 0.7, 0.13, 0.1, fae.BARK_LT, k=0.02)
    sc.ellipsoid(t0 + d * 2.0 + sd_ * 1.05 + z * 0.95, (0.45, 0.12, 0.28), fae.FERN_LT, axes=(sd_, z), k=0.03)  # a leaf
    # the acorn cup: a scaly hood round the eye end
    cc = t0 + d * 0.35
    sc.ellipsoid(cc, (0.82, 0.82, 0.55), fae.CONE, axes=perp_frame(d), k=0.08, noise=(0.05, 9, 0),
                 clip=(-d, cc - d * 0.05))
    sc.cylinder(cc + d * 0.1, d, 0.6, 0.4, 0.05, None, op="s", k=0.03)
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


def fmr_arcanist(sc):
    """A mage the wood half-remembers: a long robe of grey gauze, torn open where a shin pushes through, a staff of twisted roots cradling a glowing seed,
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
    # where a shin pushes out through the gauze, the robe is torn open from there to the hem: probe down each shin
    # for the stretch that shows, then hang ragged flaps along both torn edges and a tattered lip over the top
    fw = unit(rot(f, (0, -1, 0)))
    rng = np.random.default_rng(seed + 7)
    for sd in (R, L):
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        ax = unit(an - kn)
        side = unit(np.cross(ax, fw))
        out = unit(np.cross(side, ax))
        shown = []
        for t in np.linspace(0.0, 1.0, 14):
            p = kn + (an - kn) * t
            q = sc.surface(p + out * 6.0, -out, reach=8.0)
            if q is not None and np.linalg.norm((q - p) - ax * np.dot(q - p, ax)) < 1.3:
                shown.append(p)
        if len(shown) < 2:
            continue
        for p in shown:                                     # ragged flaps down both torn edges
            for sg in (-1, 1):
                b0 = p + side * sg * 1.15 + out * 0.2
                ln = rng.uniform(0.8, 1.5)
                tip = b0 + side * sg * rng.uniform(0.2, 0.5) - z * ln + out * rng.uniform(0.0, 0.3)
                sc.capsule(b0, tip, 0.2, 0.06, fae.GAUZE_DK, k=0.1)
        top = shown[0]
        for a_ in np.linspace(-1.3, 1.3, 7):                # the torn lip hanging over where the shin comes out
            o = out * np.cos(a_) + side * np.sin(a_)
            b0 = top + o * 1.1 + z * 0.4
            sc.capsule(b0, b0 + o * 0.35 - z * rng.uniform(0.9, 1.6), 0.22, 0.07, fae.GAUZE_DK, k=0.12)
        print(f"  arcanist robe torn open over the {sd} shin: {len(shown)} of 14 samples show")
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


def fmr_chaplain(sc):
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


def fmr_flyer(sc):
    """A fern-soldier flying on the wood's memory of a jet pack: two hollow logs strapped on her back, blowing
    dandelion clocks and pollen out of their ends for thrust; wood rifle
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
        wisp(sc, b, pts[-1] + X * x * 1.0 + Y * 1.2, POLLEN, seed=450 + x, curl=0.6, r0=0.2, r1=0.12)
        wisp(sc, b, pts[-2] - X * x * 1.2 - Y * 0.6, POLLEN, seed=460 + x, curl=0.5, r0=0.18, r1=0.12)
    fae.finish(sc, f, seed, fruit=False)
    flight_stand(sc, f.J["pelvis"] + rot(f, (0, 0.3, 0)), foot=(0.0, 1.2))
    return f


def elf_flyer(sc):
    """An elf glider in flight: a silver back-pack carrying four great leaf-shaped wings of silver inlaid with
    green (a long upper pair raised, a shorter lower pair swept back), pale moonlight jetting from two nozzles beneath; long carbine shouldered, aiming down."""
    return _elf_flyer(sc)


def elf_flyer_bow(sc):
    """The elf glider's archer sister: the same four-winged silver pack and moonlight jets, but she flies with a
    short recurved bow of pale wood tipped in silver, an arrow drawn to the jaw and loosing down at the ground,
    a quiver of green-fletched arrows at her hip."""
    return _elf_flyer(sc, bow=True)


def _elf_flyer(sc, bow=False):
    seed = 46 if not bow else 47
    E = ea.E
    D = 7.0
    f = ea.elf(sc, seed, fly_legs(D), drop=-D, lifted=(R, L), toes=FLY_TOES, skirt_=False, lean=0.3, twist=0.3,
               head_tilt=0.22, female=seed % 2 == 0)
    rot = ea.rot
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    z = np.array([0, 0, 1.0])
    if bow:  # a shortbow held out ahead and below in the left fist, drawn to the jaw
        from troupe import bow_draw
        g = bow_draw(sc, f, f.J["shoulderL"] + rot(f, (1.4, -4.6, -1.4)), E["WOOD"], string=E["IVORY"], length=3.4,
                     arrow=E["WOOD_DK"], head=E["SILVER"])
        for s_ in (-1, 1):  # silver tips on the recurved limbs
            sc.sphere(g + np.array([0, 0, s_ * 3.4]) + unit((f.J["shoulderL"] - g) * np.array([1, 1, 0])) * 1.3,
                      0.2, E["SILVER"], k=0.04)
        qv = f.J["hipL"] + rot(f, (0.9, 0.6, 0.4))  # quiver at the left hip, arrows fletched in green
        qd = unit(rot(f, (0.15, 0.5, 1)))
        sc.capsule(qv - qd * 1.8, qv + qd * 1.6, 0.55, 0.62, E["LEATHER"], k=0.1)
        for j in range(4):
            a0 = qv + qd * 1.6 + rot(f, (0.25 * (j - 1.5), 0.15 * (j % 2), 0))
            sc.capsule(a0, a0 + qd * 1.0, 0.07, None, E["WOOD_DK"], k=0.02)
            sc.ellipsoid(a0 + qd * 0.9, (0.18, 0.06, 0.32), E["NIGHT_LT"], axes=(rot(f, (1, 0, 0)), qd), k=0.02)
    else:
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
    for x, tier in ((-1, 0), (1, 0), (-1, 1), (1, 1)):  # four great wings: a long upper pair, a lower pair
        up_, sz = (0.42, 1.0) if tier == 0 else (-0.2, 0.82)
        root = bk + X * x * 1.5 + z * (1.5 if tier == 0 else -0.6) + Y * 0.3
        wd = unit(X * x + Y * (0.5 if tier == 0 else 0.75) + z * up_)
        wn = unit(np.cross(wd, unit(Y - X * x * 0.3)))
        if wn[2] < 0:
            wn = -wn
        wb = unit(np.cross(wn, wd))
        L_ = 7.2 * sz  # half-length of the wing (was 5.0)
        c = root + wd * (L_ - 0.5)
        sc.ellipsoid(c, (L_, 2.7 * sz, 0.28), E["SILVER"], axes=(wd, wb), k=0.05, sharp=0.95, mat="metal")
        sc.ellipsoid(c + wn * 0.12 + wd * 0.25, (L_ - 1.0, 2.0 * sz, 0.17), E["NIGHT"], axes=(wd, wb), k=0.03)
        sc.capsule(root - wd * 0.2, c + wd * (L_ - 0.1), 0.26, 0.1, E["SILVER_DK"], k=0.04)  # midrib
        for t in np.linspace(-0.7, 0.5, 5) * L_:
            for s_ in (-1, 1):
                sc.capsule(c + wd * t + wn * 0.2, c + wd * (t + 1.5 * sz) + wb * s_ * 1.7 * sz + wn * 0.16, 0.11,
                           0.07, E["SILVER"], k=0.02)  # veins
        sc.capsule(root, bk + X * x * 0.6 + z * (0.3 if tier == 0 else -0.4), 0.38, 0.32, E["SILVER_DK"], k=0.1)
        if tier:
            continue  # one pair of jets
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
    sparking flame roaring out underneath; musket shouldered, round-faced and grinning under a strapped cap
    with flying goggles pushed up on it."""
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
        F = kb.cap(sc, f, "candle", seed=seed, face="round")
        with sc.scaled(kb.KH, pivot=f.J["neck"]):  # flying goggles pushed up on the cap, strapped round the crown
            c0 = F(0, -0.1, 0.42)
            ring = [(np.sin(a) * 1.0, np.cos(a) * 1.0, 0.62 + 0.25 * np.cos(a)) for a in np.linspace(-2.6, 2.6, 11)]
            band = kb._strap(sc, F, c0, ring, 0.13, K["LEATHER_DK"], probe=lambda p, d, r: kb.hprobe(sc, f, p, d, r))
            for x in (-1, 1):
                dv = F.d(x * 0.6, 0.85, 1.25)
                q = kb.hprobe(sc, f, c0 + dv * 4, -dv, 4)
                if q is not None:
                    sc.cylinder(q + dv * 0.14, dv, 0.44, 0.16, 0.06, K["BRASS"], k=0.04, mat="metal")
                    sc.cylinder(q + dv * 0.31, dv, 0.33, 0.03, 0.02, "#8fb4b8", k=0.02, mat="gloss")  # glass lens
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


# the grave-witch's wood is dead: every leaf, frond, needle and moss of the fern-soldier kit withered brown and grey
WITHERED = dict(LEAF="#3e3426", LEAF_LT="#4e4230", MOSS="#6a6450", FERN="#7a6240", FERN_LT="#9a845a",
                PINE="#3a3630", PINE_DK="#27241f", NEEDLE="#5e4a32", LICHEN="#a8a690")
DEAD, DEAD_LT, DEAD_DK, STALK, SEEDHEAD = "#6e5636", "#93784e", "#463626", "#8a7650", "#5e4450"


def fmr_necromancer(sc):
    """A grave-witch of the deep wood, and the wood about her is dead: every leaf and frond of her kit withered brown,
    dead vines with curled leaves trailing down her grey gauze robe, bundles of dried flowers hung head-down at her
    belt, a dead briar spiralling up her staff of roots grown through a stag's skull, bone charms knotted at the
    belt, dead leaves drifting round her feet and crumbling off her open glove as moth-spirits of pale green light
    rise from it."""
    saved = {k: getattr(fae, k) for k in WITHERED}
    for k, v in WITHERED.items():
        setattr(fae, k, v)
    try:
        return _fae_necromancer(sc)
    finally:
        for k, v in saved.items():
            setattr(fae, k, v)


def dead_leaf(sc, c, out, along, s=1.0, colour=DEAD):
    """A curled dead leaf lying on a surface: a thin cupped blade with a darker midrib."""
    out, along = unit(out), unit(along)
    side = unit(np.cross(out, along))
    sc.ellipsoid(c, (0.34 * s, 0.6 * s, 0.1 * s), colour, axes=(side, along), k=0.04, noise=(0.02, 9, 0))
    sc.capsule(c - along * 0.55 * s + out * 0.06, c + along * 0.7 * s + out * 0.12, 0.06 * s + 0.04, None, DEAD_DK,
               k=0.02)


def _fae_necromancer(sc):
    seed = 47
    MOTH, MOTH_DK = "#b8f0d0", "#6ac8a0"
    f = fae.fern_soldier(sc, seed, STAND, drop=0.3, lean=0.05, twist=-0.2, head_turn=-0.25, head_tilt=-0.1)
    sc.material("matte", DEAD, DEAD_LT, DEAD_DK, STALK, SEEDHEAD)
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
    dcol = (DEAD, DEAD_LT, DEAD_DK, fae.FERN)
    for j, a in enumerate((-2.2, -1.0, 0.4, 1.5, 2.6)):  # dead vines trailing down the robe from the belt
        pts = []
        for i, zz in enumerate(np.linspace(17.2, 5.0, 8)):
            aa = a + 0.18 * np.sin(i * 1.3 + j)
            o = rot(f, (np.cos(aa - np.pi / 2), np.sin(aa - np.pi / 2), 0))
            c = np.array([0, 0.3, zz])
            q = sc.surface(c + o * 8.0, -o, reach=8.0)
            if q is not None:
                pts.append((q + o * 0.06, o))
        if len(pts) > 2:
            sc.chain([p for p, _ in pts], [0.17] + [0.13] * (len(pts) - 1), DEAD_DK, k=0.06, noise=(0.02, 8, 1))
            for i, (p, o) in enumerate(pts[1:], 1):
                sd_ = unit(np.cross(o, z))
                dead_leaf(sc, p + o * 0.1 + sd_ * (0.35 if i % 2 else -0.35), o, unit(sd_ * (1 if i % 2 else -1) - z * 0.6),
                          s=1.0 + 0.15 * (i % 3), colour=dcol[(i + j) % 4])
    for x in (-2.4, 2.1):  # bundles of dried flowers hung head-down at the belt
        q = sc.surface(f.t(x, -6, 17.2), rot(f, (0, 1, 0)), reach=6.0)
        if q is None:
            continue
        o = unit(rot(f, (np.sign(x) * 0.5, -1, 0)))
        b = q + o * 0.25 - z * 0.3
        sc.torus(b, z, 0.32, 0.1, colour=fae.BARK_LT, k=0.03)
        sc.capsule(q - z * 0.1, b, 0.1, None, fae.BARK_LT, k=0.03)
        for i in range(7):
            a = i * 2 * np.pi / 7
            r_ = np.array([np.cos(a), np.sin(a), 0])
            tip = b + r_ * 0.55 + o * 0.15 - z * (2.6 + 0.3 * (i % 3))
            sc.capsule(b + r_ * 0.12 + z * 0.5, tip, 0.11, 0.1, STALK, k=0.03)
            sc.ellipsoid(tip - z * 0.2, (0.24, 0.24, 0.32), SEEDHEAD if i % 2 else DEAD_LT, k=0.05, noise=(0.04, 9, 0))
    ax = unit(top - foot)  # a dead briar spiralling up the staff, its leaves curled
    u_, v_ = perp_frame(ax)
    sl = np.linalg.norm(top - foot)
    spts = [foot + ax * sl * t + (u_ * np.cos(t * 5 * np.pi) + v_ * np.sin(t * 5 * np.pi)) * 0.62
            for t in np.linspace(0.08, 0.92, 26)]
    sc.chain(spts, [0.16] * len(spts), DEAD_DK, k=0.05, noise=(0.02, 8, 1))
    for i in range(2, len(spts) - 1, 3):
        o = unit(spts[i] - (foot + ax * np.dot(spts[i] - foot, ax)))
        dead_leaf(sc, spts[i] + o * 0.35, o, unit(-ax + o * 0.3), s=1.0, colour=dcol[i % 3])
        sc.capsule(spts[i], spts[i] + o * 0.45 + ax * 0.2, 0.1, 0.05, DEAD_DK, k=0.02)  # thorn
    for i in range(5):  # dead leaves crumbling off the open glove
        c = pc + rot(f, (0.3 * (i - 2), -0.4 * i, 0)) - z * (0.9 + 1.1 * i)
        dead_leaf(sc, c, unit(rot(f, (np.cos(i * 2.1), np.sin(i * 2.1), 0.6))), unit(rot(f, (1, 0.3 * i, 0.4))),
                  s=0.9, colour=dcol[i % 3])
        if i == 0:
            sc.capsule(pc - z * 0.3, c, 0.12, None, DEAD_DK, k=0.04)
        else:
            sc.capsule(c + z * 1.1 + rot(f, (-0.3, 0.4, 0)), c, 0.1, None, DEAD_DK, k=0.03)
    with sc.part("base"):  # dead leaves drifted round her feet
        brng = np.random.default_rng(seed + 7)
        for i in range(16):
            a = brng.uniform(0, 2 * np.pi)
            r_ = brng.uniform(5.6, 9.4)
            c = np.array([r_ * np.cos(a), r_ * np.sin(a), 3.05])
            b_ = brng.uniform(0, 2 * np.pi)
            dead_leaf(sc, c, (0.1 * np.cos(b_), 0.1 * np.sin(b_), 1.0), (np.cos(b_ + 1.4), np.sin(b_ + 1.4), 0.05),
                      s=brng.uniform(0.9, 1.3), colour=dcol[i % 4])
    return f


def kobold_necromancer(sc):
    """A warren bone-shaman in a ragged hood: a crooked staff topped by a skull with three candles burning on its
    crown, wax running down the brow, crossed bones lashed under it and a rat skull dangling; in the other claw,
    held up by its wire bail, a jar of trapped ghost-light. Finger bones strung from the belt, a little skull at
    the hip, and a bone pendant hung on a cord through one of its fangs."""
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
            # a bone pendant on a cord through a hole bored in one of the upper fangs, hanging against the jaw
            ups = [r_ for i, r_ in enumerate(F.grin) if i % 2 == 0 and abs(r_[0]) <= 1.42 * 0.92]
            th, q, d, hh = min(ups, key=lambda r_: abs(r_[0] - 0.45))
            lip = q - d * 0.12 + F.u * (hh + 0.02)
            ring = lip - F.u * (0.55 * hh + 0.18) * 0.55 + d * 0.02
            sc.torus(ring, unit(F.u + d * 0.2), 0.24, 0.13, colour=K["ROPE"], k=0.02)
            hang = ring + d * 0.25 - z * 1.3
            nk_ = f.J["neck"]  # the head is already scaled up about the neck: probe it there, map the hit back
            jq = sc.surface(nk_ + kb.KH * (hang + d * 2.0 - nk_), -d, reach=3.0 * kb.KH)
            jq = None if jq is None else nk_ + (jq - nk_) / kb.KH
            hang = (jq + d * 0.12) if jq is not None and np.linalg.norm(jq - hang) < 0.8 else hang
            sc.chain([ring + d * 0.22, (ring + hang) / 2 + d * 0.12, hang + z * 0.35], [0.12, 0.12, 0.12],
                     K["ROPE"], k=0.03)
            bone_bit(sc, hang + z * 0.3, hang - z * 0.75, 0.17, BONE)
        # more bones: crossed bones lashed under the staff's skull, a rat skull tied below them, finger bones
        # strung from the belt, a little skull hanging at the left hip
        st = sk - z * 2.6
        fs = unit(rot(f, (1, 0, 0)))
        for s_ in (-1, 1):
            bone_bit(sc, st + fs * 1.3 * s_ + z * 0.9 + fw * 0.35, st - fs * 1.3 * s_ - z * 0.9 + fw * 0.35, 0.2, BONE)
        sc.torus(st + fw * 0.05, z, 0.42, 0.12, colour=K["ROPE"], k=0.03)
        rs = st - z * 2.6 + fw * 0.55
        sc.capsule(st - z * 0.4 + fw * 0.3, rs + z * 0.45, 0.12, None, K["ROPE"], k=0.03)
        skull(sc, rs, unit(fw - z * 0.3), z, s=0.55, bone=BONE, dark=K["SOOT"])
        for i, x in enumerate((-1.9, -1.45, -1.0)):  # finger bones hung from the belt over the right hip
            a = f.t(x, -1.5 + 0.25 * (x < -1.6), 17.0)
            q = sc.surface(a + fw * 3.0, -fw, reach=4.0)
            a = q + fw * 0.1 if q is not None else a
            ln = 1.3 + 0.3 * (i % 2)
            sc.capsule(a + z * 0.2, a - z * 0.5, 0.12, None, K["ROPE"], k=0.03)
            bone_bit(sc, a - z * 0.45, a - z * (0.45 + ln), 0.17, BONE)
        hs = f.t(1.3, -1.0, 15.4)  # the little skull on the front of the left thigh, on a thong from the belt
        q = sc.surface(hs + fw * 3.0, -fw, reach=4.0)
        hs = q + fw * 0.5 if q is not None else hs
        sc.capsule(f.t(1.3, -1.4, 17.2), hs + z * 0.55, 0.12, None, K["ROPE"], k=0.03)
        skull(sc, hs, unit(fw - z * 0.2), z, s=0.55, bone=BONE, dark=K["SOOT"])
    return kb.finish(sc, f)


def bone_bit(sc, a, b, r, colour):
    """A small long bone: a shaft with knobbed ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    sc.capsule(a, b, r, r * 0.85, colour, k=0.05)
    u, _ = perp_frame(unit(b - a))
    for e in (a, b):
        for s_ in (-1, 1):
            sc.sphere(e + u * s_ * r * 0.7, r * 1.15, colour, k=0.06)


def rd_necromancer(sc):
    """The gang's junk-shaman: a car battery lashed to the top of a pipe staff, jumper cables run off its
    terminals to two skulls clamped by the crown and dangling, green current crackling through their eyes, a spine
    of vertebrae wound down the staff; the other hand thrust out with the same current arcing off the palm. Black
    leather riding duster with the club's colours on the back and a leather mantle, a tyre pauldron crowned with a
    horned skull, spiked collar and wristbands, a ribcage strapped over his chest like armour, a skull for a belt
    buckle, denims and engineer boots. Goggles up, bones in the crest."""
    seed = 12
    K = rd.K
    SKIN = "#a87656"
    f = rd.raider(sc, seed, SKIN, legs=STAND, build="avg", head_turn=-0.2, head_tilt=-0.08, lean=0.04)
    sc.material("glow", GHOST, GHOST_LT)
    sc.material("satin", BONE, "#b02a20")
    rot = rd.rot
    z = np.array([0, 0, 1.0])
    COAT, COAT_DK, DENIM, TEE = "#2a2422", "#1c1817", "#30364a", "#3a3632"
    sc.material("leather", COAT, COAT_DK)
    f.trousers(DENIM, thick=0.24)
    rd.boots(f, K["LEATHER_DK"], height=0.5, cuff=K["CHROME"])
    f.torso(colour=TEE)
    f.shirt(TEE, thick=0.18, noise=(0.07, 4, 0))
    rd.bandolier(sc, f, side=1)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"])
    h = unit(rot(f, (-0.08, -0.1, 1)))
    gp = f.J["shoulderR"] + rot(f, (-1.8, -2.2, 0.4))
    rd.hold_shaft(f, R, gp, h, rot(f, (1, 0.2, 0)), pole=(-1, 0.4, -0.5))
    g = f.J["gripR"]
    lo = g - h * ((g[2] - 3.1) / h[2])
    hi = g + h * 5.0
    sc.capsule(lo, hi, 0.34, 0.32, K["SCRAP_DK"], k=0.04, mat="metal")
    for t in (-1.2, 1.2, 3.4):
        sc.torus(g + h * t, h, 0.4, 0.12, colour=K["CLOTH"], k=0.03)  # rag wraps
    hu, hv = perp_frame(h)
    for i in range(14):  # a spine of vertebrae wound down the staff below the hand
        a_ = i * 0.75
        c_ = g - h * (2.0 + 0.42 * i)
        o_ = hu * np.cos(a_) + hv * np.sin(a_)
        sc.ellipsoid(c_ + o_ * 0.42, (0.24, 0.24, 0.17), BONE, axes=(hu, hv), k=0.03)
        sc.capsule(c_ + o_ * 0.5, c_ + o_ * 0.78 - h * 0.1, 0.09, 0.05, BONE, k=0.02)  # spinous process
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
        f.sleeve(sd, COAT, thick=0.18, to=0.6, noise=(0.07, 4, 0))
        rd.spiked_band(sc, f, sd, K["LEATHER_DK"], at=0.3, n=6)
    # a ribcage strapped over the chest like a breastplate: sternum and five pairs of ribs, probed onto the shirt
    fw_ = unit(rot(f, (0, -1, 0)))
    st = [sc.surface(f.t(0, -6, zz), -fw_, reach=7) for zz in (22.9, 21.1, 19.4)]
    if all(q is not None for q in st):
        sc.chain([q + fw_ * 0.12 for q in st], [0.2, 0.18, 0.15], BONE, k=0.05)
        for j, zz in enumerate(np.linspace(22.5, 19.9, 5)):
            for s_ in (-1, 1):
                rib = []
                for xx in np.linspace(0.25, 2.1 - 0.12 * j, 5):
                    q = sc.surface(f.t(s_ * xx, -6, zz - 0.35 * (xx - 0.25)), -fw_, reach=7)
                    if q is not None:
                        rib.append(q + fw_ * 0.08)
                if len(rib) > 2:
                    sc.chain(rib, [0.13] * len(rib), BONE, k=0.04)
        for s_ in (-1, 1):  # leather straps holding it on, round to the back
            q = sc.surface(f.t(s_ * 2.0, -6, 21.0), -fw_, reach=7)
            if q is not None:
                sc.chain([q + fw_ * 0.05, f.t(s_ * 2.55, -0.6, 21.2), f.t(s_ * 2.2, 1.6, 21.3)], [0.12] * 3,
                         K["LEATHER_DK"], k=0.04)
    q = sc.surface(f.t(0, -6, 17.4), -fw_, reach=7)
    if q is not None:  # a skull for a belt buckle
        skull(sc, q + fw_ * 0.3, fw_, z, s=0.5, bone=BONE, dark="#2a2420")
    rd.duster(sc, f, COAT, hem=6.0)
    rd.back_patch(sc, f, z=18.3)
    # a shoulder cape over the duster's top: the coat hangs from the shoulders instead of off a hoop behind them
    sc.ellipsoid(f.t(0, 0.55, 22.2), (3.25, 2.55, 2.2), COAT, shell=0.22, k=0.35, sharp=0.9,
                 clip=((0, 0, -1), f.t(0, 0, 20.9)), clipk=0.2, noise=(0.05, 4, 0))
    sc.ellipsoid(f.t(0, 0.55, 21.6), (3.0, 2.3, 1.8), COAT, k=0.35, sharp=0.9,
                 clip=((0, 0, -1), f.t(0, 0, 21.0)), clipk=0.2)  # solid core so it sits on the body
    with sc.detail(0.15):
        for a in np.linspace(-2.4, 2.4, 9):  # ragged scallops along the cape's edge
            o = rot(f, (np.sin(a), np.cos(a) * 0.8, 0))
            q = sc.surface(f.t(0, 0.55, 21.15) + o * 6.0, -o, reach=6.0)
            if q is not None:
                sc.ellipsoid(q - z * 0.15, (0.45, 0.2, 0.35), COAT_DK, axes=(unit(np.cross(z, o)), o), k=0.2)
    sc.torus(f.J["neck"] + z * -0.4 + rot(f, (0, 0.2, 0)), z, 1.35, 0.32, colour=COAT_DK, k=0.2,
             noise=(0.04, 5, 0))  # turned-up collar
    rd.spiked_collar(sc, f, lift=0.25)
    rd.tyre_pauldron(sc, f, L, spikes=False)  # a tyre pauldron crowned with a horned skull
    shL = f.J["shoulderL"]
    pc = shL + np.array([0.5, 0, 1.0])
    skull(sc, pc + z * 0.55, fw_, z, s=0.6, bone=BONE, dark="#2a2420")
    for s_ in (-1, 1):
        hb = pc + z * 0.9 + rot(f, (s_ * 0.45, 0.1, 0))
        sc.chain([hb, hb + rot(f, (s_ * 0.6, 0.1, 0.35)), hb + rot(f, (s_ * 0.8, -0.2, 0.95))], [0.14, 0.1, 0.03],
                 BONE, k=0.03)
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
    from characters2 import mantle
    sc.material("glow", GHOST, GHOST_LT, GHOST_DK)
    leaned_cape(sc, f, G["FUR"], z0=5.6, r0=5.0, collar=False)
    mantle(sc, f, G["FUR"], thick=0.3, noise=(0.04, 9, 1))  # the hide laid over the shoulders: the cape hangs from it
    gs.orc_kit(sc, f)
    gs.trophy_skulls(sc, f, 3, side=L)
    rot = ea.rot
    z = np.array([0, 0, 1.0])
    fwc = gs.front(f)
    for sgx in (-1, 1):  # a ribcage of real bones lashed over the breastplate, and a sternum down the middle
        for j, zz in enumerate((22.9, 22.0, 21.1, 20.2)):
            pts = [gs.onto(sc, f.t(sgx * x, -6, zz - 0.3 * x - 0.06 * j * x), fwc, off=0.05)
                   for x in (0.55, 1.2, 1.85, 2.45 - 0.1 * j)]
            sc.chain(pts, [0.24, 0.22, 0.2, 0.17], G["BONE"], k=0.06, sharp=0.95)
            sc.sphere(pts[-1], 0.22, G["BONE"], k=0.04)
    st = [gs.onto(sc, f.t(0, -6, zz), fwc, off=0.08) for zz in (23.4, 22.3, 21.2, 20.1)]
    sc.chain(st, [0.32, 0.28, 0.28, 0.24], G["BONE"], k=0.06, sharp=0.95)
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
    # his left arm reaches down over the grave, palm flat toward it and fingers spread, drawing the dead up to it
    hand_at = f.J["shoulderL"] + rot(f, (2.4, -3.4, -6.4))
    tips = []
    for i, (dx, dy, hh) in enumerate(((-0.9, 0.2, 6.2), (0.9, -0.4, 5.2), (0.1, 0.9, 4.0))):
        b = mc + np.array([dx, dy, 0.3])
        reach = unit((hand_at - b) * np.array([0.5, 0.5, 1.0]))  # every arm strains up toward the palm
        wr = b + reach * hh + np.array([rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0])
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
    vf = unit(rot(f, (0.1, -0.15, -1)))  # palm down at the grave
    place_hand(f, L, hand_at, rot(f, (0.45, -1, -0.25)), vf, "open", pole=(1, 0.5, -0.3))
    gs.orc_arms(sc, f, spikes=3)
    sc.torus(f.t(0, 0.35, 24.1), (0, 0.25 - f.lean, 1), 2.3, 0.75, Rv=1.9, colour=G["FUR"], k=0.4,
             noise=(0.04, 9, 1))  # fur collar where the hide meets the neck
    pc = f.J["shoulderL"]  # two long bones crossed and lashed on the pauldron
    po = unit(rot(f, (1, 0, 0.9)))
    q = gs.onto(sc, pc + po * 5.0, po, off=0.1)
    for e in (-1, 1):
        a = unit(rot(f, (0, 1, 0)) * 0.9 + z * e * 0.5)
        a = unit(a - po * np.dot(a, po))
        sc.capsule(q - a * 1.3, q + a * 1.3, 0.2, 0.2, G["BONE"], k=0.04)
        for s_ in (-1, 1):
            for o in (-0.15, 0.15):
                sc.sphere(q + a * s_ * 1.35 + np.cross(a, po) * o, 0.24, G["BONE"], k=0.04)
    sc.sphere(q + po * 0.1, 0.3, G["LEATHER_DK"], k=0.04)  # the lashing
    palm = f.J["gripL"] + vf * 0.3
    sc.ellipsoid(palm, (0.7, 0.7, 0.3), GHOST, axes=perp_frame(vf)[:2], k=0.08, mat="glow")  # light in the palm
    for i, t in enumerate(tips):  # ghost-light streaming up off the clawing fingers into the palm
        wisp(sc, t - z * 0.6, palm, GHOST, seed=320 + i, curl=0.45, r0=0.22, r1=0.14)
        wisp(sc, t - z * 0.9, palm + rng.normal(0, 0.3, 3), GHOST_LT, seed=330 + i, curl=0.6, r0=0.14, r1=0.1)
    gs.orc_face(sc, f, hair="topknot", paint="claw", mouth="snarl", tusk=1.1)
    hx, hf = unit(f.hp(1, 0, 0) - f.J["head"]), unit(f.hp(0, -1, 0) - f.J["head"])
    for s_ in (-1, 1):
        q = sc.surface(f.hp(s_ * 0.52, -3.5, 0.02), -hf, reach=4)
        if q is not None:
            sc.sphere(q, 0.28, GHOST, k=0.03, mat="glow")
    return f

WANDERERS = {"fmr_rider": fmr_rider, "fmr_packrat": fmr_packrat, "elf_rider": elf_rider, "elf_packrat": elf_packrat,
             "kobold_rider": kobold_rider, "kobold_packrat": kobold_packrat,
             "fmr_wounded": fmr_wounded, "elf_wounded": elf_wounded, "kobold_wounded": kobold_wounded,
             "fmr_sergeant": fmr_sergeant, "fmr_kneeling": fmr_kneeling, "fmr_scout": fmr_scout,
             "fmr_arcanist": fmr_arcanist, "fmr_chaplain": fmr_chaplain,
             "fmr_flyer": fmr_flyer, "elf_flyer": elf_flyer, "elf_flyer_bow": elf_flyer_bow, "kobold_flyer": kobold_flyer,
             "fmr_necromancer": fmr_necromancer, "kobold_necromancer": kobold_necromancer,
             "rd_necromancer": rd_necromancer, "ct_necromancer": ct_necromancer, "orc_necromancer": orc_necromancer}
