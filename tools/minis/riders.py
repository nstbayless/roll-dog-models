"""Riders and packrats for the Legion, the Squad and the Marines.

Riders: a soldier astride his army's own machine, the base under the vehicle, a big weapon in hand. They are kept
apart from the armies' horse cavalry (mounts.py, assault.py):
  lg_rider    Legion dispatch rider on a steam motorcycle with a sidecar: brass boiler between his knees, a smoking
              stack behind the saddle, a clockwork key on the rack, a pintle machine gun and mail sacks in the
              sidecar; leather flying helmet, goggles, a silk scarf streaming; he aims a big revolver ahead.
  sq_rider    Squad outrider on a hover-bike riding on two glowing repulsor washes: sleek armoured fairing, tail
              fins, twin underslung guns; he fires his carbine one-handed out to the side.
  ma_rider    Marine scout on a mud-caked military dirt bike popping a wheelie: knobbly tyres, high pipe, panniers,
              jerrycan and poncho on the rack; he fires the SMG one-handed over the bars.
Packrats: the army's soldier stooped and staggering under a towering, toppling load (bedroll, pots and pans,
crates, ammo tins, jerrycan, spare boots, lantern, and the army's own junk), rifle slung on the free shoulder.
  lg_packrat  + brass gadgets: gramophone horn, a clock, a telescope, and a brass teapot on top.
  sq_packrat  + glowing power cells, a folded quad-rotor drone, an antenna mast.
  ma_packrat  + sandbags, ration cartons, a field radio with a whip antenna.
"""
import numpy as np

from body import Figure, sgn, R, L, flight_stand
from scene import unit, shade, rot_point
from characters2 import std_material, sword, robe, hood_up, hood_down
from bards import skull, grip, rot, BONE
from specialists import wisp
from squad import place_hand, bared_teeth
import squad as sq
import legion as lg
import marines as mr

X, Y, Z = np.eye(3)
BASE_R = 14.5  # vehicles need a bigger base than a standing soldier
PV = np.array([0, 0, 3.0])  # base-top centre: vehicles are drawn small and scaled up about it


def sc_pt(p, s, pv=PV):
    return pv + s * (np.asarray(p, float) - pv)


# ---------------------------------------------------------------- shared pieces
def seated(f, knees, ankles, feet):
    """Legs of a rider: knees/ankles per side, nothing planted on the base."""
    for sd in (R, L):
        f.leg(sd, knees[sd], ankles[sd], foot=feet[sd], grounded=False)


def riding_boots(sc, f, colour, height=0.55, toe=1.0):
    """Boots for ungrounded legs: shaft up the shin, foot along the leg's foot direction."""
    for sd in (R, L):
        kn, an, fd = f.J["knee" + sd], f.J["ankle" + sd], unit(f.J["foot" + sd])
        sc.capsule(an - (0, 0, 0.2), an + (kn - an) * height, 0.7, 0.8, colour, k=0.2, sharp=0.9)
        sc.ellipsoid(an + fd * 0.95 * toe - (0, 0, 0.45), (0.62, 1.4, 0.55), colour,
                     axes=(unit(np.cross(fd, Z)), fd), k=0.3, sharp=0.9)


def bar_grip(f, sd, g):
    """Hand closed round a handlebar end running along X, palm down and forward."""
    mr.grip_on(f, sd, g, X, (0, -0.4, -1), pole=(sgn(sd), 0.6, -0.6))


def gun_grip(f, sd, P0, d, u):
    """Pistol-grip hand for a gun whose bore passes P0 along d (squad/marine convention)."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    g = unit(u - d * 0.25)
    place_hand(f, sd, P0 - g * 0.85, d, np.cross(g, d) * (1 if sd == R else -1), pole=(sgn(sd), 0.3, -0.7))
    return d, u


def wheel(sc, c, r, tyre, rim, hub, w=1.15, spokes=12, knobs=0, spoke_r=0.09):
    """Spoked wheel turning about X: tyre ring, rim, hub, spokes; knobs > 0 adds a knobbly tread."""
    c = np.asarray(c, float)
    tr = w / 2
    sc.torus(c, X, r - tr, tr, colour=tyre, k=0.05)
    sc.torus(c, X, r - 2 * tr - 0.05, 0.14, colour=rim, k=0.04)
    sc.cylinder(c, X, 0.55, 0.98, 0.12, hub, k=0.05)
    for i in range(spokes):
        a = i * 2 * np.pi / spokes
        e = np.array([0, np.cos(a), np.sin(a)])
        sc.capsule(c + e * 0.45 + X * (0.25 if i % 2 else -0.25), c + e * (r - 2 * tr - 0.05), spoke_r, None, rim,
                   k=0.02)
    for i in range(knobs):
        a = i * 2 * np.pi / knobs
        e = np.array([0, np.cos(a), np.sin(a)])
        sc.box(c + e * (r - 0.02), (tr * 0.95, 0.22, 0.16), 0.06, tyre, axes=(X, np.cross(X, e)), k=0.03)


def mudguard(sc, c, r, colour, th=0.16, front=True, w=0.8):
    """Half-shell over the top of a wheel."""
    c = np.asarray(c, float)
    sc.ellipsoid(c + (0, 0, 0.1), (w, r + 0.45, r + 0.45), colour, shell=th, k=0.08, sharp=0.95,
                 clip=((0, 0, -1), c + (0, 0, 0.4 if front else -0.2)), clipk=0.04)


def mud(sc, rng, n, box_lo, box_hi, colour, size=(0.25, 0.6)):
    """Mud splashes probed onto whatever lies in a box, from both flanks."""
    lo, hi = np.asarray(box_lo, float), np.asarray(box_hi, float)
    with sc.detail(0.07):
        for _ in range(n):
            s_ = rng.choice((-1, 1))
            p = np.array([s_ * (hi[0] + 3.0), rng.uniform(lo[1], hi[1]), rng.uniform(lo[2], hi[2])])
            q = sc.surface(p, (-s_, 0, 0), reach=hi[0] - lo[0] + 6.0)
            if q is not None:
                a, b = rng.uniform(*size), rng.uniform(*size)
                sc.ellipsoid(q, (0.12, a, b), colour, k=0.08, noise=(0.05, 5, 1))


def sweat(sc, f, spots, colour="#d8f2ff"):
    """Beads of sweat on the head/helmet at head-space points (x, y, z)."""
    sc.material("gloss", colour)
    J = f.J["head"]
    up = unit(f.hp(0, 0, 1) - J)
    for x, y, z, s_ in spots:
        o = f.hp(x, y, z)
        q = sc.surface(o, unit(J - o), reach=2.5)
        if q is not None:
            out = unit(o - J)
            sc.capsule(q + out * 0.1 + up * 0.3 * s_, q + out * 0.18 - up * 0.12 * s_, 0.06, 0.24 * s_, colour, k=0.05)


# ---------------------------------------------------------------- the Legion's steam motorcycle and sidecar
LG_FRAME, LG_SIDE = "#3e3626", "#5e5238"


def steam_bike(sc, rng):
    """Front toward -Y. Returns handlebar grips (R, L)."""
    C = lg.C
    B, S, T, D = C["BRASS"], C["STEEL"], "#1e1c1a", LG_FRAME
    fw, rw = np.array([0, -7.6, 5.95]), np.array([0, 6.4, 5.95])
    for c in (fw, rw):
        wheel(sc, c, 3.0, T, S, B)
    mudguard(sc, fw, 3.0, D)
    mudguard(sc, rw, 3.0, D, front=False)
    head = np.array([0, -6.0, 12.2])
    for x in (-0.75, 0.75):  # girder fork
        sc.capsule(head + (x, -0.1, -0.2), fw + (x, 0, 0), 0.22, None, S, k=0.04)
    sc.capsule(head + (0, 0.1, -0.6), head + (0, 0, 0.6), 0.36, None, D, k=0.05)
    for dz in (-0.3, 0.45):  # triple clamps tie the fork legs to the head
        sc.box(head + (0, -0.1, dz), (1.1, 0.35, 0.16), 0.08, S, k=0.05)
    sc.capsule(head, (0, 3.0, 11.0), 0.36, 0.32, D, k=0.06)                                        # backbone
    sc.capsule(head + (0, 0.2, -0.6), (0, -2.0, 6.4), 0.34, None, D, k=0.06)                       # down tube
    for x in (-0.8, 0.8):
        sc.capsule((x, 0.4, 6.6), rw + (x, 0, 0), 0.22, None, D, k=0.05)                          # chain stays
        sc.capsule((x, 3.0, 10.8), rw + (x, 0, 0), 0.2, None, D, k=0.05)                          # seat stays
    # the boiler between the knees: riveted brass drum, bands, a domed front, the pressure gauge on top
    bc = np.array([0, -3.0, 10.4])
    sc.cylinder(bc, Y, 1.65, 2.3, 0.6, B, k=0.08)
    sc.sphere(bc - Y * 2.2, 1.35, B, k=0.2)
    for t in (-1.5, 0.0, 1.5):
        sc.torus(bc + Y * t, Y, 1.66, 0.12, colour=S, k=0.03)
        for a in np.linspace(0.3, np.pi - 0.3, 5):
            sc.sphere(bc + Y * (t + 0.35) + np.array([np.cos(a), 0, np.sin(a)]) * 1.66, 0.1, S, k=0.01, sharp=1.0)
    gz = bc + (0.0, -1.2, 1.75)
    sc.cylinder(gz, unit((0, -0.5, 1)), 0.55, 0.15, 0.05, B, k=0.03)
    sc.cylinder(gz + unit((0, -0.5, 1)) * 0.12, unit((0, -0.5, 1)), 0.44, 0.04, 0.02, C["WHITE"], k=0.01)
    sc.capsule(gz + unit((0, -0.5, 1)) * 0.17, gz + unit((0, -0.5, 1)) * 0.17 + unit((0.7, -0.3, 0.15)) * 0.36,
               0.04, None, C["RED"], k=0.01)
    # firebox under the boiler, glowing door, twin pistons driving the back wheel
    sc.box((0, -0.6, 7.6), (1.3, 2.0, 1.4), 0.3, "#2b2622", k=0.1)
    for s_ in (-1, 1):
        sc.box((s_ * 1.32, -0.9, 7.4), (0.06, 0.6, 0.5), 0.05, C["FLAME"], k=0.02, mat="glow")
        cy = np.array([s_ * 1.5, 1.8, 7.3])
        sc.cylinder(cy, unit((0, 1, -0.25)), 0.45, 1.0, 0.12, S, k=0.05)
        sc.torus(cy, unit((0, 1, -0.25)), 0.46, 0.08, colour=B, k=0.02)
        sc.capsule(cy + unit((0, 1, -0.25)) * 1.0, rw + (s_ * 1.05, 0, 0), 0.13, None, S, k=0.03)
    # saddle on springs, steam stack behind it trailing smoke, rack with the clockwork key
    sc.box((0, 1.4, 11.15), (1.4, 1.8, 0.45), 0.4, C["LEATHER"], k=0.12)
    for x in (-0.7, 0.7):
        for z in (10.35, 10.6):
            sc.torus((x, 2.6, z), Z, 0.35, 0.08, colour=S, k=0.02)
    sc.capsule((0, -0.6, 8.6), (0, 4.0, 9.0), 0.3, None, S, k=0.05)                               # steam pipe
    st0, st1 = np.array([0, 4.2, 8.6]), np.array([0, 5.0, 14.6])
    sc.capsule(st0, st1, 0.5, 0.45, "#2b2622", k=0.06)
    for t in (0.35, 0.7):
        sc.torus(st0 + (st1 - st0) * t, unit(st1 - st0), 0.5, 0.1, colour=B, k=0.02)
    sc.cylinder(st1 + unit(st1 - st0) * 0.3, unit(st1 - st0), 0.8, 0.35, 0.15, B, k=0.05)
    sm = st1 + unit(st1 - st0) * 0.6
    puffs = [sm + np.array([rng.uniform(-0.3, 0.3) * i, 0.8 * i, 0.75 * i + 0.1 * i * i]) for i in range(0, 7)]
    for i, p in enumerate(puffs):
        sc.sphere(p, 0.55 + 0.17 * i, "#b8b4ac" if i % 2 else "#cfccc4", k=0.6, noise=(0.12, 3, 0))
    sc.box((0, 6.6, 10.5), (1.2, 1.7, 0.15), 0.06, D, k=0.04)                                     # rack
    for x in (-1.0, 1.0):
        sc.capsule((x, 7.6, 10.4), rw + (x * 0.8, 0.4, 0), 0.12, None, D, k=0.03)
    ky = np.array([0, 7.4, 10.6])
    sc.capsule(ky, ky + Z * 1.4, 0.2, None, B, k=0.04)
    sc.sphere(ky + Z * 1.5, 0.35, B, k=0.05)
    for s_ in (-1, 1):  # the wind-up key's two lobes
        sc.torus(ky + Z * 1.75 + X * s_ * 0.95, Y, 0.75, 0.2, Rv=0.6, colour=B, k=0.06)
    # headlamp, handlebars
    sc.capsule(head + (0, -0.1, -0.2), head + (0, -2.0, -0.4), 0.2, None, S, k=0.04)
    lc = head + (0, -1.9, -0.4)
    sc.cylinder(lc, (0, -1, 0), 0.75, 0.35, 0.15, B, k=0.05)
    sc.sphere(lc - Y * 0.3, 0.6, "#ffe7a0", k=0.03, mat="glow")
    grips = []
    bar = [np.array([-3.0, -7.0, 14.6]), np.array([-1.2, -6.4, 13.4]), np.array([1.2, -6.4, 13.4]),
           np.array([3.0, -7.0, 14.6])]
    sc.chain(bar, [0.18] * 4, S, k=0.04)
    sc.capsule(head + (0, 0, 0.4), (0, -6.4, 13.4), 0.24, None, S, k=0.04)
    for s_ in (-1, 1):
        g = np.array([s_ * 2.85, -7.0, 14.6])
        sc.capsule(g - X * s_ * 0.55, g + X * s_ * 0.45, 0.3, None, C["LEATHER"], k=0.04)
        grips.append(g)
    for s_ in (-1, 1):  # footpegs
        sc.capsule((s_ * 1.2, -4.6, 5.6), (s_ * 3.1, -4.6, 5.6), 0.2, None, S, k=0.04)
    return grips  # [R (x<0), L (x>0)]


def sidecar(sc, rng):
    """Sidecar on the bike's left (+X): boat-tailed tub, its own wheel, a pintle machine gun, mail sacks."""
    C = lg.C
    B, S = C["BRASS"], C["STEEL"]
    c = np.array([6.6, -0.6, 7.8])
    sc.ellipsoid(c, (2.3, 4.8, 2.0), LG_SIDE, shell=0.25, k=0.1, sharp=0.95,
                 clip=((0, 0, 1), c + (0, 0, 0.7)), clipk=0.04)
    sc.ellipsoid(c + (0, 0, 0.1), (2.1, 4.6, 1.6), shade(LG_SIDE, 0.6), k=0.1,
                 clip=((0, 0, 1), c + (0, 0, 0.3)), clipk=0.04)                                         # floor fill
    sc.torus(c + (0, 0, 0.72), Z, 2.15, 0.13, Rv=4.55, colour=B, k=0.03)                                # brass rim
    for y in (-3.0, 3.6):  # chassis tubes to the bike
        sc.capsule((0.8, y, 6.8), (5.0, y, 6.9), 0.24, None, LG_FRAME, k=0.05)
    sw = np.array([7.0, 1.2, 5.35])
    wheel(sc, sw, 2.4, "#1e1c1a", S, B, spokes=10)
    sc.capsule(sw + (-0.5, 0, 0), c + (0, 1.8, -1.2), 0.22, None, LG_FRAME, k=0.05)
    mudguard(sc, sw, 2.4, LG_FRAME, front=False, w=0.75)
    for y in (-2.0, 0.6):  # bolt rows down the flank
        for z in (7.2, 8.0):
            q = sc.surface((12.0, y, z), (-1, 0, 0), reach=6.0)
            if q is not None:
                sc.sphere(q, 0.12, B, k=0.01, sharp=1.0)
    sc.box(c + (0, 2.4, 0.9), (1.6, 1.3, 0.35), 0.3, C["LEATHER"], k=0.1)                              # cushion
    for i, (dx, dy) in enumerate(((-0.6, 1.6), (0.7, 2.6), (0.0, 3.4))):  # mail sacks, tied at the neck
        p = c + (dx, dy, 1.3 + 0.35 * i)
        sc.ellipsoid(p, (0.9, 0.8, 0.75), "#a89a72" if i % 2 else "#8a7a5a", k=0.25, noise=(0.04, 5, 1))
        sc.capsule(p + (0, 0, 0.6), p + (0.1, 0.2, 1.1), 0.22, 0.12, "#8a7a5a", k=0.1)
        sc.torus(p + (0, 0, 0.62), Z, 0.26, 0.07, colour=C["RED"], k=0.02)
    # pintle machine gun on a post at the front of the tub
    post = c + (0, -3.0, 0.4)
    sc.capsule(post, post + Z * 2.4, 0.2, None, S, k=0.04)
    d, u = unit((-0.08, -1, 0.06)), Z
    P0 = post + Z * 3.1 + d * 0.4
    sc.capsule(post + Z * 2.4, P0 - u * 0.3, 0.2, None, S, k=0.04)
    lg.lmg(sc, P0, d, u, s=1.3)
    return c


S_LG = 1.25
SCARF = "#d8cfb6"  # off-white silk flying scarf


def flying_scarf(sc, nk, U, back, colour, seed=0, tails=((6.4, 1.25), (4.2, 1.0)), wrap=1.0):
    """A silk scarf: a flat band wound twice round the neck, knotted at the back-left, and two broad, thin, flat
    tails flapping back in the wind like a flag (vertical cloth, rippling sideways), each ending in a fringe.
    wrap scales the turns' radius, so the band can lie over a high collar instead of through it."""
    rng = np.random.default_rng(seed)
    back = unit(back)
    with sc.detail(0.12):
        for dz, r_ in ((-0.2, 1.1), (0.22, 1.02)):  # the wound band, two flat turns
            sc.torus(nk + U * dz, unit(U + Y * 0.15), r_ * wrap, 0.24, Rv=r_ * 0.95 * wrap, colour=colour, k=0.08,
                     sharp=0.95)
        kn = nk + unit(X * 0.6 + Y) * 1.05 * wrap - U * 0.1
        sc.ellipsoid(kn, (0.45, 0.4, 0.38), colour, k=0.08, sharp=0.95)  # the knot
        for i, (L_, w) in enumerate(tails):
            dr = unit(back + X * (0.12 - 0.22 * i) - U * (0.12 + 0.1 * i))
            up = unit(U - dr * np.dot(U, dr))
            nrm = np.cross(dr, up)
            ph, n = rng.uniform(0, 6), 14
            pts = [kn + dr * (L_ * t) + nrm * (0.5 * t + 0.15) * np.sin(t * 9 + ph) - up * 0.6 * t * t
                   for t in np.linspace(0, 1, n + 1)]
            for j, (a, b) in enumerate(zip(pts, pts[1:])):
                t = (j + 0.5) / n
                tg = unit(b - a)
                wv = unit(up - tg * np.dot(up, tg))
                hw = w * (0.55 + 0.45 * (1 - t))  # narrows a little toward the end
                hl = np.linalg.norm(b - a) / 2 + 0.12
                if t < 0.86:
                    sc.box((a + b) / 2, (hl, hw / 2, 0.11), 0.05, colour, axes=(tg, wv), k=0.08, sharp=0.95)
                else:  # fringe: the end split into loose strands
                    for e in (-1, 0, 1):
                        sc.box((a + b) / 2 + wv * e * hw * 0.33 + tg * 0.1 * abs(e), (hl + 0.1, hw * 0.12, 0.09),
                               0.04, colour, axes=(tg, wv), k=0.05, sharp=0.95)


def lg_rider(sc, rider=True):
    """Legion dispatch rider on a steam motorcycle and sidecar, aiming his revolver ahead.
    rider=False: the machine alone; returns its grips (crews_a.lg_bike parks it)."""
    C = lg.C
    lg.materials(sc); std_material(sc)
    sc.material("satin", LG_SIDE, LG_FRAME, "#a89a72", "#8a7a5a")
    rng = np.random.default_rng(41)
    lg.legion_base(sc, 41, radius=BASE_R)
    with sc.scaled(S_LG, pivot=PV):
        grips = steam_bike(sc, rng)
        sidecar(sc, rng)
    grips = [sc_pt(g, S_LG) for g in grips]
    if not rider:
        return grips
    f = Figure(sc, C["SKIN"][3], build="avg", drop=2.3, lean=0.5, twist=0.12, head_turn=-0.15, head_tilt=-0.3)
    seated(f, {R: (-3.2, -6.6, 12.4), L: (3.2, -6.6, 12.4)}, {R: (-3.0, -5.3, 6.95), L: (3.0, -5.3, 6.95)},
           {R: (-0.1, -1, -0.15), L: (0.1, -1, -0.15)})
    f.trousers(C["TROUSERS"], thick=0.22)
    riding_boots(sc, f, C["BOOT"])
    f.torso(colour=C["WOOL"], chest=False)
    f.shirt(C["WOOL"], thick=0.2, noise=(0.025, 4, 0))
    f.belt(17.6, C["LEATHER"], C["BRASS"], thick=0.34)
    U = unit(f.t(0, 0, 21) - f.t(0, 0, 20))  # straps follow the lean
    sc.torus(f.t(0, 0.2, 21.0), unit(-0.6 * X + 0.8 * U), 2.95, 0.12, Rv=1.95, colour=C["LEATHER"], k=0.08)
    sc.torus(f.t(0, 0.2, 20.6), unit(0.62 * X + 0.78 * U), 2.9, 0.1, Rv=1.95, colour=C["LEATHER"], k=0.06)
    sc.box(f.t(1.9, -0.6, 16.4), (0.4, 0.9, 0.85), 0.2, C["LEATHER"], k=0.1)                              # satchel
    bar_grip(f, L, grips[1])
    fwd = unit((-0.12, -1, 0.04))
    s_ = unit(Z - fwd * fwd[2])
    place_hand(f, R, f.J["shoulderR"] + np.array([-0.9, -6.4, -0.2]), fwd, np.cross(s_, fwd), pole=(-1, 0.2, -0.7))
    lg.dress_arms(sc, f)
    lg.revolver(sc, f.J["gripR"], unit(f.J["gripaxisR"]), fwd, s=2.4)
    # leather flying helmet with ear flaps, brass goggles pushed up, a long silk scarf streaming back
    hp = f.hp
    f.head()
    f.brows(C["HAIR"], 1.0)
    up = unit(hp(0, 0, 1) - f.J["head"])
    with sc.dense(1.6):
        sc.ellipsoid(hp(0, 0.2, 0.45), (1.95, 2.1, 1.75), C["LEATHER"], k=0.15, sharp=0.95,
                     clip=(-up, hp(0, 0, -0.1)), clipk=0.08)
        for sd_ in (-1, 1):
            sc.ellipsoid(hp(sd_ * 1.6, 0.1, -0.6), (0.4, 0.9, 1.0), C["LEATHER"], k=0.15, sharp=0.95)
            sc.capsule(hp(sd_ * 1.35, -0.4, -1.4), hp(0, -1.0, -1.95), 0.07, None, C["LEATHER"], k=0.03)
        for sd_ in (-1, 1):  # goggles up on the brow
            g = hp(sd_ * 0.68, -1.7, 1.0)
            n = unit(hp(sd_ * 0.3, -1, 0.6) - f.J["head"])
            sc.torus(g, n, 0.5, 0.13, colour=C["BRASS"], k=0.03)
            sc.cylinder(g - n * 0.02, n, 0.42, 0.06, 0.03, C["GLASS"], k=0.02)
        sc.capsule(hp(-0.2, -1.85, 1.05), hp(0.2, -1.85, 1.05), 0.09, None, C["BRASS"], k=0.02)
        sc.torus(hp(0, 0.1, 0.75), up, 1.9, 0.12, Rv=2.05, colour=shade(C["LEATHER"], 0.7), k=0.04)
    nk = f.t(0, 0.3, 24.3)
    with sc.tag("scarf"):  # wound snugly over the tunic's high collar (radius ~1.3), not through it
        flying_scarf(sc, nk, U, (0.2, 1.0, 0.12), SCARF, seed=41, wrap=1.42)
    return f


# ---------------------------------------------------------------- the Squad's hover-bike
def hover_bike(sc):
    """Front toward -Y, riding on two repulsor washes down to the base. Returns grips (R, L) and foot pegs."""
    P = sq.P
    A, AD, G, GL, S = P["ARMOR"], P["ARMOR_DK"], P["GUN"], P["GUN_LT"], P["STRIPE"]
    sc.material("glow", P["LAMP"], P["LENS"], "#9fe6ff")
    sc.material("gloss", P["VISOR"])
    sc.ellipsoid((0, 0.2, 7.8), (1.9, 7.6, 1.3), AD, k=0.2, sharp=0.95)                              # keel
    sc.ellipsoid((0, -5.8, 9.2), (2.05, 3.6, 1.55), A, k=0.3, sharp=0.95)                            # nose
    sc.box((0, -2.4, 10.0), (1.45, 2.3, 0.85), 0.6, A, k=0.25)                                     # tank
    sc.box((0, 1.4, 9.95), (1.3, 1.9, 0.42), 0.35, sq.P["UNDER"], k=0.15)                         # seat
    sc.ellipsoid((0, 5.4, 9.1), (1.55, 2.8, 1.0), A, k=0.3, sharp=0.95)                              # tail
    for s_ in (-1, 1):  # canted tail fins
        sc.box((s_ * 0.85, 6.4, 10.0), (0.12, 1.4, 1.0), 0.08, AD, axes=(unit((1, 0, s_ * 0.6)), Y), k=0.12)
        sc.capsule((s_ * 2.0, -8.0, 9.0), (s_ * 2.1, 4.0, 8.6), 0.08, None, S, k=0.03)               # stripe
        sc.box((s_ * 1.95, -3.0, 8.4), (0.1, 1.2, 0.5), 0.05, G, k=0.03)                            # intake
        for i in range(3):
            sc.box((s_ * 2.03, -3.6 + 0.6 * i, 8.4), (0.05, 0.12, 0.4), 0.02, GL, k=0.01)
        g0 = np.array([s_ * 2.0, -3.2, 7.3])                                                         # twin guns
        sc.box(g0, (0.4, 1.4, 0.4), 0.12, G, k=0.06)
        sc.capsule(g0 - Y * 1.2, g0 - Y * 6.4, 0.22, None, G, k=0.03)
        sc.cylinder(g0 - Y * 6.5, Y, 0.32, 0.25, 0.06, GL, k=0.03)
        sc.box((s_ * 2.0, -2.3, 6.55), (0.9, 1.4, 0.14), 0.06, G, k=0.04)                            # foot boards
        sc.box((s_ * 1.3, 5.8, 8.6), (0.5, 0.06, 0.18), 0.03, "#ff3a1a", k=0.02, mat="glow")         # tail lights
    sc.box((0, -7.9, 10.6), (1.4, 0.9, 0.08), 0.06, P["VISOR"], axes=(X, unit((0, 0.7, 0.75))), k=0.05)  # screen
    sc.box((0, -9.3, 9.1), (0.9, 0.08, 0.25), 0.05, P["LENS"], k=0.02, mat="glow")                    # headlight bar
    sc.cylinder((0, 7.7, 9.1), Y, 0.75, 0.35, 0.15, G, k=0.05)                                        # thruster
    sc.cylinder((0, 8.1, 9.1), Y, 0.55, 0.06, 0.03, P["LAMP"], k=0.02, mat="glow")
    for y in (-5.6, 4.6):  # repulsor pods (their washes are drawn full size by hover_wash)
        sc.ellipsoid((0, y, 6.5), (1.8, 1.5, 0.75), AD, k=0.2)
        sc.torus((0, y, 5.85), Z, 1.15, 0.22, colour=P["LAMP"], k=0.04, mat="glow")
    # bars
    bar = [np.array([-2.7, -5.7, 11.5]), np.array([-1.0, -5.1, 11.2]), np.array([1.0, -5.1, 11.2]),
           np.array([2.7, -5.7, 11.5])]
    sc.chain(bar, [0.17] * 4, G, k=0.04)
    sc.capsule((0, -4.6, 10.6), (0, -5.1, 11.2), 0.25, None, G, k=0.04)
    grips = []
    for s_ in (-1, 1):
        g = np.array([s_ * 2.5, -5.62, 11.45])
        sc.capsule(g - X * s_ * 0.5, g + X * s_ * 0.45, 0.28, None, P["UNDER"], k=0.04)
        grips.append(g)
    sc.box((0, -4.4, 10.95), (0.6, 0.35, 0.2), 0.08, AD, k=0.04)                                      # dash
    sc.box((0, -4.55, 11.1), (0.45, 0.05, 0.12), 0.03, P["LENS"], k=0.01, mat="glow")
    return grips


def hover_wash(sc, y, z_top, r_top):
    """A repulsor wash from a pod at height z_top down to the base: a glowing core, a field cone, dust kicked up."""
    P = sq.P
    rng = np.random.default_rng(int(abs(y) * 10))
    sc.capsule((0, y, z_top + 0.1), (0, y, 3.2), 0.6, 1.0, "#9fe6ff", k=0.1, mat="glow")
    sc.cone(0.0, y, 3.25, z_top, r_top + 0.9, r_top, P["LENS"], expo=1.0, squash=1.0, folds=0, famp=0.0,
            shell=0.08, k=0.05, mat="glow")
    for t in (0.35, 0.7):
        sc.torus((0, y, z_top - (z_top - 3.25) * t), Z, r_top + 0.9 * t, 0.1, colour="#9fe6ff", k=0.03, mat="glow")
    sc.torus((0, y, 3.3), Z, r_top + 1.2, 0.5, colour="#6f6a62", k=0.3, noise=(0.08, 4, 1))
    for _ in range(7):
        a = rng.uniform(0, 2 * np.pi)
        rr = r_top + 1.6
        sc.ellipsoid((rr * np.cos(a), y + rr * np.sin(a), 3.8), (0.6, 0.6, 0.75), "#7a766e", k=0.3, noise=(0.1, 3, 0))


S_SQ = 1.3


def sq_rider(sc):
    """Squad outrider on a hover-bike, carbine out to the side, firing one-handed."""
    P = sq.P
    sq.materials(sc); std_material(sc)
    sq.squad_base(sc, 42, radius=BASE_R, rocks=[(9.5, 6.0, 1.3, 1.0, 0.5), (-9.0, -7.5, 1.1, 0.9, 0.4)])
    with sc.scaled(S_SQ, pivot=PV):
        grips = hover_bike(sc)
    grips = [sc_pt(g, S_SQ) for g in grips]
    for y in (-5.6, 4.6):
        hover_wash(sc, y * S_SQ, sc_pt((0, 0, 5.85), S_SQ)[2], 1.15 * S_SQ)
    f = Figure(sc, P["UNDER"], build="muscular", drop=3.5, lean=0.45, twist=-0.2, head_turn=-0.75, head_tilt=-0.1)
    sc.material("matte", P["UNDER"])
    seated(f, {R: (-3.0, -6.8, 12.6), L: (3.0, -6.8, 12.6)}, {R: (-2.7, -2.7, 8.1), L: (2.7, -2.7, 8.1)},
           {R: (-0.1, -1, -0.35), L: (0.1, -1, -0.35)})
    f.torso(chest=False)
    bar_grip(f, L, grips[1])
    d, u = unit((-1, -0.3, 0.06)), Z
    P0 = f.J["shoulderR"] + np.array([-5.2, -2.0, 0.4])
    gun_grip(f, R, P0, d, u)
    sq.kit(sc, f, feet=False)
    for sd in (R, L):  # armoured riding boots on the foot boards
        an, fd = f.J["ankle" + sd], unit(f.J["foot" + sd])
        sc.ellipsoid(an + fd * 0.9 - (0, 0, 0.45), (0.68, 1.45, 0.58), P["ARMOR_DK"],
                     axes=(unit(np.cross(fd, Z)), fd), k=0.3, sharp=0.9)
    sq.gun(sc, P0, d, u, "carbine")
    sq.helmet(sc, f)
    return f


# ---------------------------------------------------------------- the Marines' dirt bike, popping a wheelie
WHEELIE = -0.24
S_MR = 1.12


def dirt_bike(sc, rng, oy, pv, s=S_MR, wheelie=WHEELIE):
    """Local frame: front toward -Y, both wheels on z = 3; drawn shifted by oy and turned about the rear contact
    pv. Returns a point mapper W(local) -> world, for the rider's grips and pegs."""
    M = mr.M
    T, G, GL, O, BK = "#1c1c1a", M["GUN"], M["GUN_LT"], M["OLIVE"], M["BLACK"]

    def B(x, y, z):
        return np.array([x, y + oy, z])

    def W(p):
        return rot_point(pv + s * (B(*p) - pv), X, wheelie, pv)

    with sc.rotated(X, wheelie, pivot=pv), sc.scaled(s, pivot=pv):
        fw, rw = B(0, -7.4, 6.1), B(0, 6.4, 6.1)
        for c in (fw, rw):
            wheel(sc, c, 3.1, T, GL, G, w=1.35, spokes=14, knobs=26)
        sc.ellipsoid(fw + (0, -0.4, 3.55), (0.85, 2.6, 0.5), O, k=0.08, sharp=0.95,
                     clip=((0, 0, -1), fw + (0, 0, 3.3)), clipk=0.04)                                    # high front guard
        mudguard(sc, rw, 3.1, O, front=False, w=0.85)
        hd = B(0, -5.8, 13.2)
        for x in (-0.85, 0.85):  # long-travel fork, gaiters
            sc.capsule(hd + (x, -0.1, -0.3), fw + (x, 0, 0), 0.3, 0.24, GL, k=0.05)
            sc.capsule(hd + (x, -0.5, -3.0), hd + (x, -1.0, -5.0), 0.38, 0.38, BK, k=0.05)
        sc.capsule(hd + (0, 0.1, -0.6), hd + (0, 0, 0.7), 0.4, None, G, k=0.05)
        for dz in (-0.4, 0.5):  # triple clamps
            sc.box(hd + (0, -0.1, dz), (1.3, 0.4, 0.18), 0.08, GL, k=0.05)
        sc.capsule(hd, B(0, 2.6, 11.4), 0.36, 0.3, G, k=0.06)                                          # frame
        sc.capsule(hd + (0, 0.2, -0.8), B(0, -1.6, 6.6), 0.34, None, G, k=0.06)
        sc.box(B(0, -0.5, 8.0), (1.25, 1.9, 1.5), 0.35, G, k=0.12)                                     # engine
        for i in range(4):
            sc.box(B(0, -1.6 + 0.7 * i, 9.2), (1.35, 0.1, 0.4), 0.04, GL, k=0.02)                     # fins
        sc.box(B(0, -3.2, 9.4), (1.5, 0.3, 1.1), 0.15, BK, k=0.05)                                     # radiator
        for x in (-0.8, 0.8):
            sc.capsule(B(x, 0.8, 7.2), rw + (x, 0, 0), 0.24, None, G, k=0.05)                          # swingarm
        sc.capsule(B(0, 1.2, 9.6), B(0, 4.2, 8.0), 0.45, 0.4, BK, k=0.05)                               # shock
        sc.box(B(0, -3.0, 11.1), (1.35, 2.0, 0.9), 0.6, O, k=0.2)                                      # tank
        sc.box(B(0, -3.0, 12.0), (0.3, 0.3, 0.12), 0.08, GL, k=0.02)
        sc.box(B(0, 2.0, 11.6), (1.15, 3.6, 0.42), 0.35, BK, k=0.12)                                   # long seat
        for s_ in (-1, 1):
            sc.box(B(s_ * 1.2, 3.4, 10.6), (0.18, 2.6, 0.9), 0.15, O, k=0.06)                          # side panels
        sc.capsule(B(-1.0, -1.4, 7.2), B(-1.6, 2.6, 9.6), 0.3, None, "#5a5650", k=0.05)               # high pipe
        sc.capsule(B(-1.6, 2.6, 9.6), B(-1.7, 6.6, 10.8), 0.5, 0.45, "#3a3836", k=0.05)               # silencer
        sc.cylinder(B(-1.7, 6.9, 10.9), unit((0, 1, 0.3)), 0.32, 0.1, 0.03, BK, k=0.02)
        sc.capsule(hd + (0, -0.3, 0.2), B(0, -8.0, 12.6), 0.25, None, G, k=0.05)                        # plate bracket
        sc.box(B(0, -8.2, 12.9), (1.2, 0.18, 1.0), 0.15, O, axes=(X, unit((0, 1, 0.35))), k=0.05)     # number plate
        sc.box(B(0, -8.38, 13.2), (0.55, 0.06, 0.35), 0.04, "#e6e2d0", axes=(X, unit((0, 1, 0.35))), k=0.02)
        sc.cylinder(B(0, -8.3, 12.2), (0, -1, 0.1), 0.55, 0.2, 0.08, BK, k=0.04)                      # headlamp
        sc.sphere(B(0, -8.5, 12.2), 0.42, "#ffe7a0", k=0.02, mat="glow")
        for x in (-0.3, 0.3):
            sc.box(B(x, -8.85, 12.2), (0.06, 0.06, 0.55), 0.02, BK, k=0.02)                            # lamp guard
        # rack: panniers, a jerrycan and a rolled poncho
        sc.box(B(0, 6.6, 12.05), (1.3, 2.0, 0.14), 0.05, G, k=0.03)
        for s_ in (-1, 1):
            sc.capsule(B(s_ * 1.2, 7.8, 12.0), rw + (s_ * 0.9, 0.6, 0), 0.12, None, G, k=0.03)
            pb = B(s_ * 1.85, 5.6, 10.8)
            sc.box(pb, (0.65, 1.6, 1.3), 0.3, O, k=0.12, noise=(0.03, 5, 0))                           # pannier
            sc.box(pb + (s_ * 0.05, 0, 1.05), (0.72, 1.65, 0.35), 0.15, shade(O, 0.85), k=0.06)
            sc.box(pb + (s_ * 0.66, 0, 0.3), (0.06, 0.18, 0.7), 0.03, M["WEB"], k=0.02)
        sc.box(B(0, 6.2, 13.4), (0.55, 1.1, 1.3), 0.2, "#4f5a46", k=0.05)                              # jerrycan
        sc.capsule(B(0, 5.6, 14.8), B(0, 6.8, 14.8), 0.15, None, "#4f5a46", k=0.03)
        sc.capsule(B(-1.4, 7.9, 12.75), B(1.4, 7.9, 12.75), 0.6, None, M["BROWN"], k=0.1, noise=(0.04, 6, 1))
        for x in (-0.8, 0.8):
            sc.torus(B(x, 7.9, 12.75), X, 0.66, 0.08, colour=M["WEB"], k=0.02)
        # bars with hand guards
        bar = [B(-3.1, -6.6, 14.8), B(-1.3, -6.0, 14.2), B(1.3, -6.0, 14.2), B(3.1, -6.6, 14.8)]
        sc.chain(bar, [0.18] * 4, GL, k=0.04)
        sc.capsule(hd + (0, 0, 0.5), B(0, -6.0, 14.2), 0.26, None, G, k=0.04)
        for s_ in (-1, 1):
            g = B(s_ * 2.85, -6.55, 14.75)
            sc.capsule(g - X * s_ * 0.5, g + X * s_ * 0.45, 0.3, None, BK, k=0.04)
            sc.ellipsoid(g + (0, -0.55, 0.1), (0.95, 0.35, 0.55), O, k=0.12)                         # hand guard
            sc.capsule(B(s_ * 1.0, -3.0, 6.9), B(s_ * 3.0, -3.0, 6.9), 0.2, None, GL, k=0.04)         # pegs
        sc.box(B(1.1, -3.0, 11.6), (0.12, 0.7, 0.25), 0.04, M["TAN"], k=0.02)                          # tac sign
    return W


def ma_rider(sc, rider=True):
    """Marine scout popping a wheelie on a military dirt bike, SMG in the right hand, firing over the bars.
    rider=False: the bike alone with both wheels down; returns its point mapper (crews_a.ma_bike parks it)."""
    M = mr.M
    mr.materials(sc); std_material(sc)
    sc.material("satin", "#4f5a46", "#3a3836", "#5a5650")
    rng = np.random.default_rng(43)
    mr.marine_base(sc, 43, radius=BASE_R)
    oy = -2.76  # puts the turned, scaled saddle over y = 0.6
    pv = np.array([0, 6.4 + oy, 3.0])
    W = dirt_bike(sc, rng, oy, pv) if rider else dirt_bike(sc, rng, oy, pv, wheelie=0.0)
    mud(sc, rng, 70, (-2.6, -14.0, 3.2), (2.6, 9.0, 13.0), M["BROWN"])
    mud(sc, rng, 30, (-2.6, -14.0, 3.2), (2.6, 9.0, 9.0), "#4a3a26")
    if not rider:
        return W
    gR, gL = W((-2.85, -6.55, 14.75)), W((2.85, -6.55, 14.75))
    pg = {R: W((-2.4, -3.0, 6.9)), L: W((2.4, -3.0, 6.9))}
    f = Figure(sc, mr.SKINS[3], build="muscular", drop=2.4, lean=0.15, twist=0.15, head_turn=-0.2, head_tilt=-0.15)
    f._seed = 43
    ank = {sd: pg[sd] + np.array([sgn(sd) * 0.1, 0.4, 0.75]) for sd in (R, L)}
    kn = {sd: ank[sd] + np.array([sgn(sd) * 0.6, -0.6, 5.4]) for sd in (R, L)}
    seated(f, kn, ank, {R: (-0.05, -1, 0.35), L: (0.05, -1, 0.35)})
    f.trousers(M["OLIVE"], thick=0.26)
    riding_boots(sc, f, M["BOOT"])
    f.torso(chest=False)
    f.shirt(M["OLIVE"], thick=0.22)
    bar_grip(f, L, gL)
    d, u = unit((-0.3, -1, 0.12)), Z
    P0 = f.J["shoulderR"] + np.array([-1.4, -5.4, 0.2])
    gun_grip(f, R, P0, d, u)
    f.foot = lambda *a, **k: None
    mr.finish(sc, f, 43, armour_kw=dict(knees=False, hips=False), web_kw=dict(pouches=2, canteen=False))
    mr.mr_smg(sc, P0, d, u)
    tip = P0 + d * 3.8 * mr.WS
    mr.muzzle_flash(sc, tip, d, seed=43)
    with sc.detail(0.08):  # spray of earth off the back tyre
        for i in range(9):
            p = pv + np.array([rng.uniform(-1.2, 1.2), 1.2 + 0.5 * i, 0.3 + 0.25 * i * (1 - i / 14)])
            sc.ellipsoid(p, (0.5, 0.45, 0.35), M["BROWN"] if i % 2 else "#4a3a26", k=0.4, noise=(0.1, 3, 0))
    return f


# ---------------------------------------------------------------- packrats
STAGGER = (((-2.5, -4.0, 9.0), (-3.0, -2.2, 4.1), (-0.45, -1, 0)),
           ((2.3, 1.0, 8.8), (2.7, 4.0, 4.4), (0.25, -1, 0.35)))
LOAD_S = 1.45  # the load is drawn at kit size, then blown up about the back of the pack


class Pack:
    """A frame on the soldier's back: x across, y back, z up the tower (which leans a little back against the
    stoop and topples off to one side)."""

    def __init__(self, f, o=(0, 1.9, 19.8), back_lean=0.45, side=0.12):
        self.f = f
        self.O = f.t(*o)
        ux = unit(f.t(1, 0, 20) - f.t(0, 0, 20))
        uz = unit(f.t(0, 0, 21) - f.t(0, 0, 20))
        uy = unit(np.cross(uz, ux))
        self.ux, self.uy, self.uz = ux, uy, uz
        self.tz = uz + uy * back_lean + ux * side
        self.z = 0.0

    def p(self, x, y, z):
        return self.O + self.ux * x + self.uy * y + self.tz * z

    def ax(self, yaw=0.0):
        c, s = np.cos(yaw), np.sin(yaw)
        return (self.ux * c + self.uy * s, -self.ux * s + self.uy * c)

    def stack(self, h, overlap=0.2):
        """Reserve the next layer of half-height h: returns its centre z and moves the cursor to its top."""
        zc = self.z + h - overlap
        self.z = zc + h
        return zc


def box_item(sc, pk, x, y, zc, half, colour, yaw=0.0, rnd=0.2, **kw):
    sc.box(pk.p(x, y, zc), half, rnd, colour, axes=pk.ax(yaw), k=0.08, **kw)


def crate(sc, pk, x, y, zc, half, wood, yaw=0.0, stencil=None):
    box_item(sc, pk, x, y, zc, half, wood, yaw, rnd=0.12, noise=(0.03, 6, 0))
    a, b = pk.ax(yaw)
    c = pk.p(x, y, zc)
    for t in (-0.55, 0.55):  # plank seams and corner battens
        sc.box(c + pk.uz * half[2] * t - b * (half[1] + 0.02), (half[0] * 0.98, 0.04, 0.05), 0.02, shade(wood, 0.6),
               axes=(a, b), k=0.01)
    for s_ in (-1, 1):
        sc.box(c + a * s_ * (half[0] - 0.15) - b * (half[1] + 0.03), (0.15, 0.05, half[2] * 0.98), 0.03,
               shade(wood, 0.75), axes=(a, b), k=0.02)
    if stencil:
        sc.box(c - b * (half[1] + 0.06), (half[0] * 0.45, 0.03, 0.18), 0.02, stencil, axes=(a, b), k=0.01)


def bedroll(sc, pk, zc, colour, strap, length=3.2, r=0.95, x=0.0):
    a, b = pk.p(x - length, 1.3, zc), pk.p(x + length, 1.3, zc)
    sc.capsule(a, b, r, None, colour, k=0.15, noise=(0.04, 6, 1))
    for t in (0.25, 0.75):
        sc.torus(a + (b - a) * t, unit(b - a), r + 0.04, 0.09, colour=strap, k=0.02)


def pot(sc, c, n, r, h, colour, lid=None, handle=None):
    sc.cylinder(c, n, r, h, 0.12, colour, k=0.06)
    sc.cylinder(c + n * (h + 0.05), n, r * 1.02, 0.07, 0.04, lid or shade(colour, 1.15), k=0.03)
    sc.sphere(c + n * (h + 0.2), 0.16, handle or shade(colour, 0.6), k=0.03)


def pan(sc, top, colour, handle, down=-Z, r=0.95, side=X):
    """Frying pan hanging by its handle from `top`, face toward side."""
    hc = top + down * 1.2
    sc.capsule(top, hc, 0.13, 0.1, handle, k=0.04)
    c = hc + down * (r + 0.05)
    sc.cylinder(c, side, r, 0.12, 0.06, colour, k=0.05)
    return c


def dangling_boots(sc, top, colour, lace="#2a1c14", side=X):
    """A pair of spare boots tied together by the laces, hanging from `top`."""
    for i, s_ in enumerate((-1, 1)):
        k = top + np.array([0, s_ * 0.45, -1.4 - 0.2 * i])
        sc.capsule(top, k + (0, 0, 0.6), 0.06, None, lace, k=0.02)
        sc.capsule(k + (0, 0, 0.5), k + (0, 0, -0.9), 0.5, 0.55, colour, k=0.15, sharp=0.9)
        sc.ellipsoid(k + (0, -0.6, -1.15), (0.5, 1.15, 0.42), colour, k=0.2, sharp=0.9)


def lantern(sc, pk, z0, metal, glass, glow=None, x=-1.6, h=5.0):
    """A stick jammed in the load with a hurricane lantern swinging from its end."""
    a = pk.p(x * 0.4, 1.4, z0 - 3.0)
    o = np.sign(x)
    b = pk.p(x + o * 2.6, 2.6, z0 + h)
    sc.capsule(a, b, 0.17, 0.13, "#6e4524", k=0.05)
    top = b + pk.ux * o * 0.6 - Z * 0.1
    sc.capsule(b, top, 0.12, None, "#6e4524", k=0.04)
    lc = top - Z * 1.4
    sc.capsule(top, lc + Z * 0.75, 0.05, None, metal, k=0.02)
    sc.torus(lc + Z * 0.85, Y, 0.3, 0.05, colour=metal, k=0.02)
    sc.cylinder(lc + Z * 0.55, Z, 0.45, 0.12, 0.08, metal, k=0.03)
    sc.cylinder(lc, Z, 0.38, 0.42, 0.1, glass, k=0.03, **({"mat": "glow"} if glow else {}))
    sc.cylinder(lc - Z * 0.5, Z, 0.48, 0.1, 0.05, metal, k=0.03)
    for a_ in np.linspace(0, 2 * np.pi, 4, endpoint=False):
        sc.capsule(lc - Z * 0.45 + np.array([np.cos(a_), np.sin(a_), 0]) * 0.42,
                   lc + Z * 0.45 + np.array([np.cos(a_), np.sin(a_), 0]) * 0.42, 0.04, None, metal, k=0.01)


def jerrycan_on(sc, pk, x, y, zc, colour, yaw=0.0):
    a, b = pk.ax(yaw)
    c = pk.p(x, y, zc)
    sc.box(c, (0.55, 1.1, 1.5), 0.2, colour, axes=(a, b), k=0.05)
    sc.capsule(c + pk.uz * 1.6 - b * 0.5, c + pk.uz * 1.6 + b * 0.5, 0.15, None, colour, k=0.04)
    for t in (-0.5, 0.5):
        sc.box(c + a * 0.56 + b * t * 0.9, (0.04, 0.25, 1.1), 0.03, shade(colour, 0.8), axes=(a, b), k=0.01)


def strap_hands(f, flail=L):
    """One fist hauling on a shoulder strap at the chest, the other arm thrown out for balance."""
    keep = R if flail == L else L
    place_hand(f, keep, f.t(sgn(keep) * 1.2, -2.4, 21.2), (0, 0.1, 1), (0, 1, 0), "fist",
               pole=(sgn(keep), 0.2, -1.0))
    sh = f.J["shoulder" + flail]
    o = sgn(flail)
    f.arm(flail, sh + np.array([o * 3.2, -0.6, 1.5]), sh + np.array([o * 5.6, -1.6, 3.4]), "open",
          palm=(0, -0.3, -1), fwd=unit((o * 0.6, -0.2, 0.8)))


def slung(f, side=L):
    """Rifle hanging muzzle-up off a shoulder: bore point, bore direction, top direction."""
    o = sgn(side)
    d = unit((o * 0.08, 0.35, 1.0))
    u = np.array([o * 1.0, 0, 0])
    P0 = f.J["shoulder" + side] + np.array([o * 0.9, 1.2, -6.0])
    return P0, d, u


def sling(sc, f, P0, d, side, colour):
    sh = f.J["shoulder" + side] + np.array([0, 0, 0.6])
    sc.chain([P0 - d * 2.6, sh + np.array([0, 0.6, 0.2]), sh + np.array([0, -0.6, 0.2]), P0 + d * 3.6],
             [0.12] * 4, colour, k=0.04)


def lg_packrat(sc):
    """Legion private staggering under a tower of kit: crate, bedroll, mess tins, ammo, jerrycan, a brass gramophone
    horn and clock, a telescope, a brass teapot on top, boots and a frying pan dangling, a lantern on a stick."""
    C = lg.C
    f = lg.soldier(sc, 44, legs=STAGGER, drop=2.2, skin=1, lean=0.75, twist=0.1, head_turn=0.2, head_tilt=-0.6)
    lg.dress_body(sc, f, cross_strap=False)
    strap_hands(f, flail=L)
    lg.dress_arms(sc, f, follow=(L,))
    P0, d, u = slung(f, R)
    lg.rifle(sc, P0, d, u, T=lg.RIFLE_T)
    sling(sc, f, P0, d, R, C["LEATHER"])
    lg.helmet(sc, f, tip=0.15)  # seated on the pitched head, brim clear of the face
    bared_teeth(sc, f, open_=0.0)
    pk = Pack(f, side=0.14)
    with sc.scaled(LOAD_S, pivot=pk.O.copy()):
        W_, WD, KH, LE, BR, ST = C["WOOD"], C["WOOL_DK"], C["KHAKI"], C["LEATHER"], C["BRASS"], C["STEEL"]
        box_item(sc, pk, 0, 1.4, pk.stack(2.7, 0.0), (2.2, 1.45, 2.7), KH, rnd=0.6, noise=(0.03, 5, 0))     # pack
        for s_ in (-1, 1):
            sc.capsule(pk.p(s_ * 1.3, -0.1, 2.6), pk.O + (f.J["shoulder" + (L if s_ > 0 else R)] + (0, -0.5, 0.6) - pk.O) / LOAD_S,
                           0.16 / LOAD_S, None,
                       LE, k=0.05)
        bedroll(sc, pk, pk.stack(0.95), WD, LE)
        crate(sc, pk, 0.2, 1.3, pk.stack(1.35), (2.1, 1.5, 1.35), W_, yaw=0.12, stencil=C["RED"])
        zc = pk.stack(0.75)
        for x in (-1.0, 1.05):  # ammo tins
            box_item(sc, pk, x, 1.1, zc, (0.95, 0.75, 0.75), "#5d6650", yaw=-0.1, rnd=0.12)
            sc.capsule(pk.p(x - 0.4, 1.1, zc + 0.85), pk.p(x + 0.4, 1.1, zc + 0.85), 0.1, None, ST, k=0.03)
        zg = zc = pk.stack(1.1)  # gramophone: box with a flaring brass horn off the side
        box_item(sc, pk, -0.3, 1.4, zc, (1.4, 1.2, 0.9), W_, yaw=0.3, rnd=0.15)
        hb = pk.p(0.3, 1.2, zc + 0.3)
        pts = [hb, hb + pk.ux * 1.0 + pk.tz * 0.8, hb + pk.ux * 2.0 + pk.tz * 1.2 - pk.uy * 0.6]
        hd_ = unit(pts[2] - pts[1])
        pts += [pts[2] + hd_ * 0.9, pts[2] + hd_ * 1.6]
        sc.chain(pts, [0.4, 0.45, 0.7, 1.05, 1.45], BR, k=0.1)                                         # gramophone horn
        sc.torus(pts[-1], hd_, 1.4, 0.14, colour=BR, k=0.04)
        sc.cylinder(pts[-1] + hd_ * 0.1, hd_, 1.25, 0.08, 0.04, "#2a1c14", k=0.02)
        zc = pk.stack(1.0)  # mess pot and lid
        pot(sc, pk.p(0.4, 1.3, zc - 0.9), pk.tz / np.linalg.norm(pk.tz), 1.05, 0.9, "#7a7a72")
        zc = pk.stack(0.9)  # brass teapot crowning the lot
        tp = pk.p(0.4, 1.3, zc - 0.55)
        sc.ellipsoid(tp, (1.0, 1.0, 0.8), BR, k=0.1)
        sc.capsule(tp, pk.p(-0.1, 1.4, zg), 0.16, None, LE, k=0.05)  # lashed down through the pot handle
        sc.cylinder(tp + Z * 0.8, Z, 0.45, 0.12, 0.08, BR, k=0.04)
        sc.sphere(tp + Z * 1.05, 0.2, ST, k=0.02)
        sc.capsule(tp + pk.ux * 0.8 - Z * 0.2, tp + pk.ux * 1.7 + Z * 0.6, 0.18, 0.1, BR, k=0.05)            # spout
        sc.torus(tp - pk.ux * 1.0 + Z * 0.1, pk.uy, 0.5, 0.1, colour=BR, k=0.03)                               # handle
        # off the sides: a carriage clock and a telescope lashed on, a frying pan and spare boots dangling
        ck = pk.p(-2.5, 1.2, 6.2)
        sc.box(ck, (0.5, 0.55, 0.75), 0.15, BR, axes=pk.ax(), k=0.06)
        sc.cylinder(ck - pk.uy * 0.56, pk.uy, 0.36, 0.04, 0.02, C["WHITE"], k=0.01)
        sc.capsule(pk.p(2.0, 2.0, 5.0), pk.p(3.2, 3.0, 8.2), 0.3, 0.22, BR, k=0.06)                            # telescope
        sc.torus(pk.p(2.6, 2.5, 6.6), unit(pk.p(3.2, 3.0, 8.2) - pk.p(2.0, 2.0, 5.0)), 0.32, 0.07, colour=LE, k=0.02)
        pan(sc, pk.p(1.95, 1.0, 1.2), "#2a2a2a", "#2a2a2a", side=pk.ux)
        dangling_boots(sc, pk.p(-1.95, 1.2, 2.2), C["BOOT"])
        jerrycan_on(sc, pk, 0.3, 3.2, 1.6, "#5d6650", yaw=0.0)
        lantern(sc, pk, pk.z - 2.5, BR, "#ffe7a0", glow=True)
    return f


def sq_packrat(sc):
    """Squad trooper bent double under a mountain of kit: power cells, a folded drone, ammo cans, a crate, bedroll,
    cook pot and pan, spare boots, a lantern and an antenna mast whipping off the top."""
    P = sq.P
    f = sq.soldier(sc, 45, legs=STAGGER, drop=2.2, lean=0.75, twist=0.1, head_turn=0.25, head_tilt=-0.45)
    f.J["head"] = f.J["neck"] + (f.J["head"] - f.J["neck"]) * 0.72  # a short neck: the helmet sits down on it
    strap_hands(f, flail=L)
    sq.kit(sc, f)
    P0, d, u = slung(f, R)
    sq.gun(sc, P0, d, u, "carbine")
    sling(sc, f, P0, d, R, P["GUN"])
    sq.helmet(sc, f)
    nk, hd = f.J["neck"], f.J["head"]  # a ribbed armoured neck seal from the collar up under the helmet's rim
    nax = unit(hd - nk)
    for i_, t_ in enumerate(np.linspace(0.0, 0.6, 5)):
        sc.torus(nk + (hd - nk) * t_, nax, 1.2 - 0.03 * i_, 0.3, colour=P["ARMOR_DK"], k=0.18, sharp=0.95)
    sc.capsule(nk - nax * 0.2, nk + (hd - nk) * 0.64, 1.12, 1.05, P["ARMOR_DK"], k=0.25)
    sweat(sc, f, [(1.6, -0.4, 0.2, 1.1), (-1.6, -0.5, 0.1, 0.9)])
    sc.material("glow", P["LAMP"], P["LENS"], "#9fe6ff")
    A, AD, G, GL = P["ARMOR"], P["ARMOR_DK"], P["GUN"], P["GUN_LT"]
    pk = Pack(f, side=-0.14)
    with sc.scaled(LOAD_S, pivot=pk.O.copy()):
        box_item(sc, pk, 0, 1.4, pk.stack(2.7, 0.0), (2.2, 1.4, 2.7), AD, rnd=0.6)
        bedroll(sc, pk, pk.stack(0.95), "#3a4658", G)
        crate(sc, pk, -0.2, 1.3, pk.stack(1.3), (2.1, 1.5, 1.3), "#4a4f58", yaw=-0.12, stencil=P["STRIPE"])
        zc = pk.stack(1.1)  # rack of power cells, glowing caps
        box_item(sc, pk, 0, 1.3, zc - 0.5, (1.9, 1.1, 0.5), G, rnd=0.15)
        for i in range(5):
            cx = -1.5 + 0.75 * i
            sc.cylinder(pk.p(cx, 1.3, zc + 0.2), pk.uz, 0.32, 0.8, 0.08, GL, k=0.03)
            sc.cylinder(pk.p(cx, 1.3, zc + 1.05), pk.uz, 0.26, 0.1, 0.04, P["LAMP"], k=0.02, mat="glow")
        zc = pk.stack(0.8)  # ammo cans
        for x in (-0.9, 1.0):
            box_item(sc, pk, x, 1.2, zc, (0.9, 0.7, 0.8), "#3c4048", yaw=0.15, rnd=0.12)
            box_item(sc, pk, x, 0.45, zc + 0.3, (0.5, 0.06, 0.15), P["STRIPE"], yaw=0.15, rnd=0.03)
        zc = pk.stack(0.9)  # a folded quad-rotor drone: body, four arms with rotor rings, a glowing eye
        dc = pk.p(0.3, 1.4, zc)
        sc.ellipsoid(dc, (1.2, 1.0, 0.55), A, k=0.1)
        sc.sphere(dc - pk.uy * 0.95, 0.3, P["LENS"], k=0.02, mat="glow")
        for sx in (-1, 1):
            for sy in (-1, 1):
                e = dc + pk.ux * sx * 1.9 + pk.uy * sy * 1.3 + pk.tz * 0.15
                sc.capsule(dc, e, 0.15, None, AD, k=0.04)
                sc.torus(e, pk.uz, 0.75, 0.1, colour=GL, k=0.03)
                sc.cylinder(e, pk.uz, 0.18, 0.15, 0.04, AD, k=0.02)
        zc = pk.stack(0.85)  # cook pot on top, antenna mast off it
        pot(sc, pk.p(-0.3, 1.4, zc - 0.8), unit(pk.tz), 0.95, 0.8, "#8a8e96")
        mb = pk.p(-1.4, 2.0, zc - 0.8)
        pts = [mb + Z * 3.0 * t + Y * 0.8 * t * t for t in np.linspace(0, 1, 5)]
        sc.chain([mb] + [p + Z * 2.0 for p in pts], [0.14, 0.12, 0.1, 0.08, 0.07, 0.06], G, k=0.03)
        sc.sphere(pts[-1] + Z * 2.0, 0.2, P["LAMP"], k=0.02, mat="glow")
        # off the sides
        for i in range(3):  # spare cells clipped down the left of the pack
            sc.cylinder(pk.p(2.15, 1.0 + 0.7 * i, 3.0), pk.uz, 0.3, 0.75, 0.08, GL, k=0.06)
            sc.cylinder(pk.p(2.15, 1.0 + 0.7 * i, 3.85), pk.uz, 0.24, 0.08, 0.03, P["LAMP"], k=0.02, mat="glow")
        pan(sc, pk.p(-1.95, 1.0, 1.4), "#3a3e46", GL, side=pk.ux)
        dangling_boots(sc, pk.p(1.95, 1.4, 1.2), AD)
        jerrycan_on(sc, pk, -0.2, 3.2, 1.6, "#3c4048")
        lantern(sc, pk, pk.z - 2.3, GL, "#9fe6ff", glow=True, x=1.6)
    return f


def ma_packrat(sc):
    """Marine humping a ridiculous load: sandbags, ration cartons, a field radio with a whip antenna, ammo tins,
    jerrycan, bedroll, a crate, a pot and pan, spare boots and a lantern, rifle slung on the right."""
    M = mr.M
    f = mr.marine(sc, 46, STAGGER, drop=2.2, lean=0.75, twist=0.1, head_turn=0.25, head_tilt=-0.6, lifted=L)
    strap_hands(f, flail=L)
    P0, d, u = slung(f, R)
    mr.finish(sc, f, 46, web_kw=dict(pouches=3))
    mr.mr_rifle(sc, P0, d, u)
    sling(sc, f, P0, d, R, M["WEB"])
    sweat(sc, f, [(1.7, -0.4, 0.3, 1.1), (-1.7, -0.6, 0.2, 0.9), (0.6, -1.6, -0.2, 0.7)])
    O, BR, WB = M["OLIVE"], M["BROWN"], M["WEB"]
    pk = Pack(f, side=0.13)
    with sc.scaled(LOAD_S, pivot=pk.O.copy()):
        box_item(sc, pk, 0, 1.4, pk.stack(2.7, 0.0), (2.2, 1.4, 2.7), O, rnd=0.6, noise=(0.03, 5, 0))
        for s_ in (-1, 1):
            sc.capsule(pk.p(s_ * 1.3, -0.1, 2.6), pk.O + (f.J["shoulder" + (L if s_ > 0 else R)] + (0, -0.5, 0.6) - pk.O) / LOAD_S,
                           0.16 / LOAD_S, None,
                       WB, k=0.05)
        bedroll(sc, pk, pk.stack(0.95), BR, WB)
        zc = pk.stack(0.85)  # two sandbags slumped side by side
        for x, yaw in ((-1.1, 0.2), (1.1, -0.15)):
            a, b = pk.ax(yaw)
            sc.ellipsoid(pk.p(x, 1.3, zc), (1.25, 1.0, 0.85), "#9a8a62", axes=(a, b), k=0.2, noise=(0.05, 5, 1))
            sc.torus(pk.p(x + 1.1, 1.3, zc), a, 0.35, 0.08, colour=WB, k=0.03)
        zc = pk.stack(1.0)  # field radio
        box_item(sc, pk, 0.1, 1.3, zc, (1.6, 1.0, 1.0), O, yaw=-0.1, rnd=0.2)
        a, b = pk.ax(-0.1)
        rc = pk.p(0.1, 1.3, zc)
        sc.box(rc - b * 1.02, (1.2, 0.05, 0.7), 0.04, M["ARMOR"], axes=(a, b), k=0.02)
        for i in range(3):
            sc.cylinder(rc - b * 1.1 + a * (-0.7 + 0.5 * i) + pk.uz * 0.25, b, 0.16, 0.08, 0.03, M["GUN_LT"], k=0.01)
        wb = rc + a * 1.3 + pk.uz * 1.0
        sc.chain([wb + Z * 5.0 * t + Y * 1.2 * t * t for t in np.linspace(0, 1, 6)],
                 [0.12, 0.1, 0.09, 0.08, 0.07, 0.06], M["GUN"], k=0.03)
        zc = pk.stack(0.75)  # ration cartons, stencilled
        for x, yaw in ((-0.8, 0.15), (0.9, -0.2)):
            box_item(sc, pk, x, 1.3, zc, (0.85, 0.85, 0.75), "#b8a77a", yaw=yaw, rnd=0.08)
            a, b = pk.ax(yaw)
            sc.box(pk.p(x, 1.3, zc) - b * 0.87, (0.5, 0.03, 0.14), 0.02, BR, axes=(a, b), k=0.01)
        zc = pk.stack(0.85)  # third sandbag and the pot crowning it
        sc.ellipsoid(pk.p(0.2, 1.3, zc), (1.4, 1.05, 0.85), "#9a8a62", axes=pk.ax(0.4), k=0.2, noise=(0.05, 5, 1))
        zc = pk.stack(0.8)
        pot(sc, pk.p(0.4, 1.3, zc - 0.7), unit(pk.tz), 0.95, 0.75, "#5d6650")
        crate(sc, pk, -2.6, 1.4, 6.0, (0.6, 1.3, 1.6), "#7a6244", yaw=0.0)
        for i in range(2):  # ammo tins strapped on the right
            box_item(sc, pk, 2.4, 1.2, 4.2 + 1.6 * i, (0.45, 0.85, 0.7), O, rnd=0.1)
        pan(sc, pk.p(1.95, 1.2, 1.2), "#2a2a2a", "#2a2a2a", side=pk.ux)
        dangling_boots(sc, pk.p(-1.95, 1.2, 2.0), M["BOOT"])
        jerrycan_on(sc, pk, 0.0, 3.2, 1.6, "#4f5a46")
        lantern(sc, pk, pk.z - 2.4, M["GUN_LT"], "#ffd890", glow=True)
    return f


# ---------------------------------------------------------------- wounded
BLOOD, BLOOD_DK = "#7a1a14", "#4e0f0c"


def blood(sc, rng, pts, toward, size=(0.18, 0.4), colour=BLOOD):
    """Dabs of blood probed onto the surface from points, along direction toward."""
    with sc.detail(0.05):
        for p in pts:
            q = sc.surface(np.asarray(p, float) - unit(toward) * 2.0, toward, reach=4.0)
            if q is not None:
                a = rng.uniform(*size)
                sc.ellipsoid(q, (a, a * rng.uniform(0.6, 1.0), 0.06), colour, axes=(unit(np.cross(toward, Z) + 1e-6),
                             unit(np.cross(np.cross(toward, Z) + 1e-6, toward))), k=0.04)


def crutch_rifle(f, side, butt, lean_dir, hand_t):
    """Rifle stood on its butt beside the knee and leant on, the hand round the barrel. Returns P0, d, u."""
    d = unit(lean_dir)
    u = unit(np.cross(d, X)) if abs(d[0]) < 0.9 else Y
    P0 = np.asarray(butt, float) + d * 4.2
    mr.grip_on(f, side, P0 + d * hand_t, d, (-sgn(side), 0.2, 0), pole=(sgn(side), 0.3, -0.8))
    return P0, d, u


def lg_wounded(sc):
    """Legion private down on one knee, left arm in a bloodied sling, coat sleeve torn away, leaning on his rifle
    with a grimace."""
    C = lg.C
    rng = np.random.default_rng(47)
    f = lg.soldier(sc, 47, legs=sq.KNEEL, drop=sq.KNEEL_DROP, skin=4, lean=0.22, twist=-0.1, head_turn=0.2,
                   head_tilt=0.12)
    lg.dress_body(sc, f, cross_strap=False)
    P0, d, u = crutch_rifle(f, R, (-3.9, -3.2, 3.15), (0.05, -0.08, 1), 5.6)
    place_hand(f, L, f.t(-0.5, -2.7, 19.4), (-1, 0, 0.2), (0, 1, 0), "relaxed", pole=(1, 0.3, -1))
    lg.dress_arms(sc, f, bare=(L,))
    lg.rifle(sc, P0, d, u, T=lg.RIFLE_T)
    # the torn sleeve: ragged tatters hanging off the stump of the left sleeve
    sh, el = f.J["shoulderL"], f.J["elbowL"]
    a = unit(el - sh)
    cut = sh + a * 1.7
    for i in range(6):
        ang = i * 2 * np.pi / 6
        o = unit(np.cross(a, Y)) * np.cos(ang) + unit(np.cross(a, unit(np.cross(a, Y)))) * np.sin(ang)
        tip = cut + o * 1.1 + a * rng.uniform(0.5, 1.0) - Z * rng.uniform(0.2, 0.7)
        sc.capsule(cut + o * 0.95, tip, 0.2, 0.05, C["WOOL"], k=0.08)
    # bloodied sling: a cloth cradle under the forearm, its strap round the neck
    wr, elb = f.J["wristL"], f.J["elbowL"]
    fa = unit(wr - elb)
    mid = (wr + elb) / 2 - Z * 0.35
    sc.ellipsoid(mid, (0.95, np.linalg.norm(wr - elb) / 2 + 0.6, 0.75), C["WHITE"], axes=(unit(np.cross(fa, Z)), fa),
                 k=0.2, noise=(0.03, 6, 1), clip=(Z, mid + Z * 0.35), clipk=0.1)
    # the strap: up from each end of the cradle to the front of the neck, then one continuous band round the back of
    # the neck lying over the collar (lower at the front, riding up over the nape)
    def ring(th, r=1.55):
        return f.t(r * np.cos(th), 0.25 + r * np.sin(th), 23.9 + 0.5 * np.sin(th))
    loop = [ring(th) for th in np.linspace(np.radians(-120), np.radians(240), 19)]   # right-front, back, left-front
    sc.chain([wr + Z * 0.2, f.t(-1.2, -1.9, 21.6), f.t(-0.95, -1.55, 22.9)] + loop
             + [f.t(0.95, -1.55, 22.9), f.t(1.6, -1.9, 21.4), elb + Z * 0.2], [0.17] * (len(loop) + 6), C["WHITE"],
             k=0.06)
    for t in (0.2, 0.6):  # bandage turns on the forearm peeking out
        sc.torus(elb + (wr - elb) * t, fa, 0.66, 0.12, colour=C["WHITE"], k=0.05)
    blood(sc, rng, [mid + (0, -1.2, rng.uniform(-0.3, 0.2)) + fa * rng.uniform(-0.8, 0.8) for _ in range(5)],
          (0, 1, 0), size=(0.2, 0.45))
    blood(sc, rng, [sh + a * 0.8 + (0, -1.6, -0.2), cut + (0, -1.6, -0.3)], (0, 1, 0), colour=BLOOD_DK)
    lg.helmet(sc, f)
    bared_teeth(sc, f, open_=0.0)
    sweat(sc, f, [(1.5, -0.7, 0.0, 0.9), (-1.6, -0.5, -0.1, 0.8)])
    return f


def sq_wounded(sc):
    """Squad trooper on one knee, carbine braced across the raised thigh, a hand clamped over a wound in the side:
    blood smeared down the armour, a scorched hole in the chest plate still sparking, the visor cracked."""
    P = sq.P
    rng = np.random.default_rng(48)
    f = sq.soldier(sc, 48, legs=sq.KNEEL, drop=sq.KNEEL_DROP, lean=0.3, twist=0.15, head_turn=0.25, head_tilt=0.15)
    d, u = unit((0.3, -1, -0.12)), Z
    P0 = np.array([0.7, -3.3, 12.1])
    gun_grip(f, R, P0, d, u)
    wound = f.t(-1.7, -1.8, 18.2)
    place_hand(f, L, wound + (0, -0.3, 0), (-1, -0.1, -0.15), (0, 1, 0), "relaxed", pole=(1, 0.2, -1))
    sq.kit(sc, f)
    sq.gun(sc, P0, d, u, "carbine")
    sq.helmet(sc, f)
    sc.material("glow", "#ffe27a", "#ff9a3a")
    # blood smeared down from under the hand
    blood(sc, rng, [wound + (rng.uniform(-0.6, 0.6), -2.0, -rng.uniform(0.2, 2.6)) for _ in range(9)], (0, 1, 0.1),
          size=(0.15, 0.35))
    for i in range(3):
        a_ = wound + (-0.4 + 0.4 * i, -2.5, -0.4)
        q0 = sc.surface(a_, (0, 1, 0.1), reach=4.0)
        q1 = sc.surface(a_ + (0, 0, -2.2), (0, 1, 0.1), reach=4.0)
        if q0 is not None and q1 is not None:
            sc.capsule(q0, q1, 0.12, 0.05, BLOOD, k=0.04)
    # sparking breach in the upper chest plate
    q = sc.surface(f.t(1.2, -6, 21.6), (0, 1, 0), reach=6.0)
    if q is not None:
        n = np.array([0, -1.0, 0.15])
        sc.ellipsoid(q, (0.75, 0.6, 0.1), "#141414", axes=(X, unit(np.cross(n, X))), k=0.04)
        sc.sphere(q + Y * 0.15, 0.42, None, op="s", k=0.04)
        sc.sphere(q + Y * 0.35, 0.22, "#ff9a3a", k=0.02, mat="glow")
        for i in range(7):  # sparks
            v = unit(n + rng.normal(size=3) * 0.7)
            ln = rng.uniform(0.8, 1.8)
            sc.capsule(q + v * 0.2, q + v * ln, 0.07, 0.03, "#ffe27a", k=0.02, mat="glow")
            sc.sphere(q + v * ln, 0.09, "#ffe27a", k=0.01, mat="glow")
    # cracked visor: a star of light cracks from an impact on the left lens
    J = f.J["head"]
    hc = f.hp(0.55, -2.0, 0.2)
    q0 = sc.surface(hc + (hc - J) * 1.5, unit(J - hc), reach=4.0)
    if q0 is not None:
        sc.sphere(q0, 0.12, "#e6f2ff", k=0.01)
        for i in range(6):
            ang = i * np.pi / 3 + rng.uniform(-0.3, 0.3)
            pts = [q0]
            for r_ in (0.45, 0.9):
                o = f.hp(0.55 + np.cos(ang) * r_ * 1.3, -2.0, 0.2 + np.sin(ang) * r_ * 0.45)
                qq = sc.surface(o + (o - J) * 1.5, unit(J - o), reach=4.0)
                if qq is not None:
                    pts.append(qq + (o - J) * 0.01)
            if len(pts) > 1:
                sc.chain(pts, [0.08] * len(pts), "#eef6ff", k=0.01)
    return f


def ma_wounded(sc):
    """Marine down on one knee, helmet knocked off and lying on the ground, a field dressing clamped to his thigh
    with one hand, leaning on his rifle with the other, teeth gritted."""
    M = mr.M
    rng = np.random.default_rng(49)
    f = mr.marine(sc, 49, sq.KNEEL, drop=sq.KNEEL_DROP, skin=mr.SKINS[0], lean=0.28, twist=0.1, head_turn=-0.25,
                  head_tilt=0.1)
    P0, d, u = crutch_rifle(f, R, (-4.0, -2.6, 3.15), (-0.08, -0.12, 1), 5.0)
    hip, kn = f.J["hipL"], f.J["kneeL"]
    th = unit(kn - hip)
    dc = hip + (kn - hip) * 0.55
    top = dc + Z * 0.95
    place_hand(f, L, top + Z * 0.2, unit(th + Z * -0.3), -Z, "relaxed", pole=(1, 0.3, -1))
    mr.sleeves(sc, f)
    mr.camo(sc, f, 49)
    mr.armour(sc, f, knees=False)
    mr.webbing(sc, f, pouches=2)
    mr.mr_rifle(sc, P0, d, u)
    # field dressing: bandage turns round the thigh, a pad soaked through on top
    for t in (-0.7, -0.25, 0.2, 0.65):
        sc.torus(dc + th * t, th, 1.22, 0.16, colour="#e4dfcc", k=0.06)
    sc.ellipsoid(dc + Z * 1.05 + th * 0.1, (0.9, 1.2, 0.2), "#e4dfcc", axes=(unit(np.cross(th, Z)), th), k=0.1)
    blood(sc, rng, [dc + th * rng.uniform(-0.6, 0.6) + (rng.uniform(-0.5, 0.5), 0, 2.0) for _ in range(4)],
          (0, 0, -1), size=(0.25, 0.5))
    blood(sc, rng, [dc + th * 0.3 + (0, -2.0, -0.2)], (0, 1, 0), size=(0.3, 0.4), colour=BLOOD_DK)
    # bare head: helmet lost, hair, a grimace
    f.head()
    f.hair("short", mr.HAIRS[0])
    f.brows(mr.HAIRS[0], 1.2)
    bared_teeth(sc, f, open_=0.15)
    sweat(sc, f, [(1.5, -0.8, 0.3, 0.6), (-1.4, -0.9, 0.5, 0.5)])
    with sc.part("figure"):  # the helmet, knocked off, lying upturned in front of him (tall enough for the profile)
        c = np.array([5.6, -4.6, 4.9])
        sc.ellipsoid(c, (2.0, 2.2, 1.85), M["OLIVE"], shell=0.2, k=0.1, sharp=0.95, clip=(Z, c + Z * 0.15),
                     clipk=0.08)
        sc.torus(c + Z * 0.05, Z, 1.95, 0.14, Rv=2.15, colour=M["BLACK"], k=0.04)
        sc.capsule(c + (-1.9, 0, 0.1), c + (-2.6, -1.2, -1.7), 0.08, None, M["WEB"], k=0.03)       # chin strap
    return f


# ---------------------------------------------------------------- flyers on a clear stand
FLY_DROP = -6.0  # hips raised ~6 above a standing soldier's
FLY_LEGS = {R: ((-2.3, 1.4, 16.9), (-2.6, 4.9, 13.4), (0, 0.5, -1)), L: ((2.1, -1.4, 17.0), (2.4, 1.6, 12.9), (0, 0.2, -1))}
STAND_FOOT = np.array([0.0, 1.6])


def fly_legs(f):
    seated(f, {sd: FLY_LEGS[sd][0] for sd in (R, L)}, {sd: FLY_LEGS[sd][1] for sd in (R, L)},
           {sd: FLY_LEGS[sd][2] for sd in (R, L)})


def stand_top(f):
    return f.J["pelvis"] + np.array([0, 0.3, 0.0])


def rod_at(f, z):
    """Point on the flight stand's axis at height z."""
    a, b = np.array([*STAND_FOOT, 2.9]), stand_top(f)
    return a + (b - a) * (z - a[2]) / (b[2] - a[2])


def back_frame(f):
    """Torso right, up and back unit vectors (following lean and twist)."""
    xr = unit(f.t(1, 0, 20) - f.t(0, 0, 20))
    up = unit(f.t(0, 0, 21) - f.t(0, 0, 20))
    bk = unit(np.cross(xr, up))
    return xr, up, bk


def plume(sc, f, a, d, z_end, radii, colour, mat="glow", noise=None, side=1):
    """Thrust from a nozzle mouth a along d, bending down to merge into the stand at height z_end."""
    a, d = np.asarray(a, float), unit(d)
    end = rod_at(f, z_end)
    p1 = a + d * 2.2
    p2 = p1 + (end - p1) * 0.5 + np.array([side * 0.5, 0.4, 0.3])
    pts = [a, p1, p2, end + np.array([side * 0.15, 0.1, 0.4]), end]
    kw = dict(mat=mat) if mat else {}
    if noise:
        kw["noise"] = noise
    sc.chain(pts, radii, colour, k=0.3, **kw)
    return pts


def lg_flyer(sc):
    """Legion jump trooper mid-leap on a brass steam pack: twin riveted boiler tanks, a clockwork key, steam
    roaring from the nozzles down into the stand and venting from the valves; sabre swung high, revolver firing."""
    C = lg.C
    lg.materials(sc); std_material(sc)
    lg.legion_base(sc, 50)
    f = Figure(sc, C["SKIN"][2], build="avg", drop=FLY_DROP, lean=0.3, twist=-0.15, head_turn=0.05, head_tilt=-0.1)
    fly_legs(f)
    f.trousers(C["TROUSERS"], thick=0.22)
    riding_boots(sc, f, C["BOOT"])
    for sd in (R, L):  # puttees
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        for t in np.linspace(0.5, 0.85, 4):
            sc.torus(an + (kn - an) * t, unit(kn - an), 0.72 + 0.2 * t, 0.12, colour=C["KHAKI"], k=0.1)
    f.torso(colour=C["WOOL"], chest=False)
    f.shirt(C["WOOL"], thick=0.2, noise=(0.025, 4, 0))
    f.belt(17.6, C["LEATHER"], C["BRASS"], thick=0.34)
    place_hand(f, R, sq.anchor(f, -0.9, -1.4, 4.2), (0, -0.6, 1), (1, 0, 0), pole=(-1, 0.4, -0.5))  # sabre up
    fwd = unit((0.15, -1, -0.25))
    s_ = unit(Z - fwd * fwd[2])
    place_hand(f, L, f.J["shoulderL"] + np.array([0.6, -6.2, -1.8]), fwd, -np.cross(s_, fwd), pole=(1, 0.2, -0.6))
    lg.dress_arms(sc, f)
    with sc.scaled(1.35, pivot=f.J["gripR"].copy()):
        sword(sc, f.J["gripR"], f.J["gripaxisR"], 7.5, width=0.42, curved=0.1, blade="#c3c7cf", hilt=C["BRASS"],
              grip=C["LEATHER"], guard=1.3, thick=0.12)
    lg.revolver(sc, f.J["gripL"], unit(f.J["gripaxisL"]), fwd, s=2.4)
    lg.helmet(sc, f)
    # the steam pack
    B, S = C["BRASS"], C["STEEL"]
    xr, up, bk = back_frame(f)
    sc.box(f.t(0, 1.9, 21.2), (1.7, 0.35, 2.3), 0.25, C["LEATHER"], axes=(xr, bk), k=0.1)              # back plate
    for sd in (R, L):
        sh = f.J["shoulder" + sd]
        sc.chain([f.t(sgn(sd) * 1.0, 1.7, 23.2), sh + (0, 0.4, 0.8), sh + (0, -1.2, 0.2), f.t(sgn(sd) * 1.2, -1.9, 21.0)],
                 [0.18] * 4, C["LEATHER"], k=0.08)
    nozzles = []
    for sx in (-1, 1):
        tc = f.t(sx * 1.1, 2.75, 21.3)
        sc.cylinder(tc, up, 0.95, 1.9, 0.5, B, k=0.08)
        sc.sphere(tc + up * 1.9, 0.85, B, k=0.2)
        for t in (-1.1, 0.0, 1.1):
            sc.torus(tc + up * t, up, 0.96, 0.1, colour=S, k=0.03)
        for a_ in np.linspace(-1.2, 1.2, 4):  # rivets down the outside
            sc.sphere(tc + up * a_ + xr * sx * 0.96, 0.1, S, k=0.01, sharp=1.0)
        valve = tc + up * 2.7 + xr * sx * 0.2
        sc.capsule(tc + up * 2.0, valve, 0.16, None, S, k=0.03)
        sc.torus(valve, up, 0.25, 0.08, colour=C["RED"], k=0.02)
        vp = [valve + up * (0.4 + 0.6 * i) + bk * (0.35 * i) + xr * sx * 0.25 * i for i in range(4)]
        for i, p in enumerate(vp):  # steam venting from the safety valve
            sc.sphere(p, 0.32 + 0.16 * i, "#e8e6e0", k=0.35, noise=(0.1, 3, 0))
        nd = unit(-up + bk * 0.3)
        nz = tc - up * 1.9
        sc.capsule(tc - up * 1.6, nz + nd * 0.6, 0.45, None, S, k=0.05)
        sc.cylinder(nz + nd * 0.9, nd, 0.7, 0.35, 0.1, B, k=0.05)                                      # nozzle bell
        sc.sphere(nz + nd * 1.2, 0.5, C["FLAME"], k=0.03, mat="glow")
        nozzles.append((nz + nd * 1.25, nd, sx))
    kc = f.t(0, 3.1, 22.8)  # clockwork key between the tanks
    sc.capsule(f.t(0, 2.2, 22.8), kc + bk * 0.4, 0.2, None, B, k=0.04)
    for sx in (-1, 1):
        sc.torus(kc + bk * 0.7 + xr * sx * 0.8, unit(np.cross(xr, bk)), 0.6, 0.18, colour=B, k=0.05)
    sc.cylinder(f.t(0, 2.65, 20.2), bk, 0.5, 0.1, 0.04, B, k=0.03)                                      # gauge
    sc.cylinder(f.t(0, 2.78, 20.2), bk, 0.4, 0.03, 0.02, C["WHITE"], k=0.01)
    flight_stand(sc, stand_top(f), foot=STAND_FOOT)
    for a_, nd, sx in nozzles:  # steam roaring down into the stand
        pts = plume(sc, f, a_, nd, 12.5, [0.55, 0.9, 1.2, 0.9, 0.55], "#e8e6e0", mat=None, noise=(0.12, 3, 0), side=sx)
        for i, p in enumerate(pts[1:-1]):
            sc.sphere(p + np.array([sx * 0.4, 0.3, 0]), 0.9 + 0.2 * i, "#cfccc4", k=0.4, noise=(0.12, 3, 0))
    return f


def sq_flyer(sc):
    """Squad jump trooper hovering on sleek twin jumpjets, blue-white thrust with shock rings pouring into the stand,
    carbine levelled at the enemy below."""
    P = sq.P
    sq.materials(sc); std_material(sc)
    sc.material("glow", P["LAMP"], P["LENS"], "#9fe6ff", "#eef8ff")
    sq.squad_base(sc, 51)
    f = Figure(sc, P["UNDER"], build="muscular", drop=FLY_DROP, lean=0.35, twist=0.1, head_turn=-0.05, head_tilt=0.1)
    fly_legs(f)
    f.torso(chest=False)
    P0, d, u = sq.low_ready(f)
    sq.hold(f, P0, d, u, scale=sq.GUN_SCALE["carbine"])
    sq.kit(sc, f, feet=False)
    for sd in (R, L):
        an, fd = f.J["ankle" + sd], unit(f.J["foot" + sd])
        sc.ellipsoid(an + fd * 0.9, (0.68, 1.45, 0.58), P["ARMOR_DK"], axes=(unit(np.cross(fd, Z)), fd), k=0.3)
    sq.gun(sc, P0, d, u, "carbine")
    sq.helmet(sc, f)
    xr, up, bk = back_frame(f)
    A, AD, G = P["ARMOR"], P["ARMOR_DK"], P["GUN"]
    nozzles = []
    for sx in (-1, 1):
        top, bot = f.t(sx * 1.05, 2.9, 23.8), f.t(sx * 1.05, 3.1, 19.0)
        sc.capsule(top, bot, 0.85, 0.7, A, k=0.15)                                                    # engine pod
        sc.torus(top - up * 0.2, up, 0.8, 0.12, colour=P["LAMP"], k=0.03, mat="glow")                    # intake
        sc.box((top + bot) / 2 + xr * sx * 0.95, (0.1, 1.0, 1.4), 0.08, AD, axes=(xr, bk), k=0.08)       # fin
        sc.capsule(top + xr * sx * 0.6, bot + xr * sx * 0.6, 0.08, None, P["STRIPE"], k=0.02)
        nd = unit(-up + bk * 0.25)
        sc.cylinder(bot + nd * 0.6, nd, 0.75, 0.3, 0.1, G, k=0.05)
        sc.torus(bot + nd * 0.85, nd, 0.6, 0.1, colour=P["LENS"], k=0.02, mat="glow")
        nozzles.append((bot + nd * 0.9, nd, sx))
    sc.box(f.t(0, 2.1, 21.4), (1.4, 0.35, 2.2), 0.3, AD, axes=(xr, bk), k=0.12)                       # spine
    flight_stand(sc, stand_top(f), foot=STAND_FOOT)
    for a_, nd, sx in nozzles:
        radii = [0.6, 0.8, 0.95, 0.75, 0.5]
        pts = plume(sc, f, a_, nd, 13.0, radii, "#9fe6ff", side=sx)
        for i in range(1, 4):  # shock rings down the jet
            c = pts[i - 1] + (pts[i] - pts[i - 1]) * 0.6
            rr = radii[i - 1] + (radii[i] - radii[i - 1]) * 0.6
            sc.torus(c, unit(pts[i] - pts[i - 1]), rr + 0.02, 0.12, colour="#eef8ff", k=0.03, mat="glow")
    return f


def ma_flyer(sc):
    """Marine on a rugged military jet pack mid-leap, legs trailing, twin orange jets blasting outward and back from
    splayed nozzles, clear of his legs, pump shotgun fired from the hip."""
    M = mr.M
    mr.materials(sc); std_material(sc)
    sc.material("glow", "#ff7a1a", "#ffd27a")
    mr.marine_base(sc, 52)
    f = Figure(sc, mr.SKINS[5 % len(mr.SKINS)], build="muscular", drop=FLY_DROP, lean=0.3, twist=-0.35,
               head_turn=0.2, head_tilt=0.05)
    fly_legs(f)
    f.trousers(M["OLIVE"], thick=0.26)
    riding_boots(sc, f, M["BOOT"])
    f.torso(chest=False)
    f.shirt(M["OLIVE"], thick=0.22)
    P0, d, u = mr.hip_ready(f, pitch=-0.1)
    P0 = P0 + mr.rot(f, (0.2, 0.0, 0.8))
    sq.hold(f, P0, d, u, fore=3.0 * mr.WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
    f.foot = lambda *a, **k: None
    mr.finish(sc, f, 52, armour_kw=dict(knees=False), web_kw=dict(pouches=2, canteen=False))
    mr.mr_shotgun(sc, P0, d, u)
    mr.muzzle_flash(sc, P0 + (d * 5.8 + u * 0.12) * mr.WS, d, 52)
    xr, up, bk = back_frame(f)
    O, A, G, GL = M["OLIVE"], M["ARMOR"], M["GUN"], M["GUN_LT"]
    sc.box(f.t(0, 2.5, 21.6), (1.8, 0.8, 2.4), 0.35, A, axes=(xr, bk), k=0.12)                          # pack body
    sc.box(f.t(0, 3.35, 22.4), (1.2, 0.12, 0.9), 0.08, O, axes=(xr, bk), k=0.04)                        # panel
    for z in (21.0, 21.4):
        sc.box(f.t(0, 3.4, z), (1.0, 0.06, 0.06), 0.02, GL, axes=(xr, bk), k=0.01)
    sc.capsule(f.t(-1.0, 3.3, 24.4), f.t(1.0, 3.3, 24.4), 0.16, None, GL, k=0.03)                      # grab handle
    for sd in (R, L):
        sh = f.J["shoulder" + sd]
        sc.chain([f.t(sgn(sd) * 1.0, 1.8, 23.6), sh + (0, 0.4, 0.8), sh + (0, -1.2, 0.2)], [0.2] * 3, M["WEB"], k=0.08)
    nozzles = []
    for sx in (-1, 1):
        top, bot = f.t(sx * 1.55, 3.0, 23.6), f.t(sx * 1.55, 3.2, 18.8)
        sc.capsule(top, bot, 0.75, 0.75, G, k=0.1)                                                    # engines
        for t in (0.25, 0.5, 0.75):
            sc.torus(top + (bot - top) * t, unit(bot - top), 0.78, 0.1, colour=GL, k=0.02)
        sc.box((top + bot) / 2 + xr * sx * 0.55 + bk * 0.4, (0.08, 0.6, 1.5), 0.05, "#5a5650", axes=(xr, bk),
               k=0.04)                                                                                    # heat shield
        nd = unit(-up * 0.55 + bk * 0.45 + xr * sx * 0.75)  # splayed nozzles: thrust jets outward, off the legs
        sc.cylinder(bot + nd * 0.55, nd, 0.85, 0.35, 0.1, "#3a3836", k=0.05)
        sc.capsule(bot + nd * 0.7, bot + nd * 1.6, 0.5, 0.45, "#ffd27a", k=0.05, mat="glow")               # hot core
        nozzles.append((bot + nd * 1.0, nd, sx))
    flight_stand(sc, stand_top(f), foot=STAND_FOOT)
    for a_, nd, sx in nozzles:  # free jets flaring out from each nozzle, a hot core down the middle
        pts = [a_ + nd * t + up * 0.04 * t * t for t in (0.0, 1.6, 3.2, 4.8, 6.4)]
        sc.chain(pts, [0.7, 0.95, 1.0, 0.8, 0.45], "#ff7a1a", k=0.3, mat="glow", noise=(0.08, 4, 0))
        sc.chain(pts[:3], [0.45, 0.5, 0.35], "#ffd27a", k=0.2, mat="glow")
    return f


# ---------------------------------------------------------------- necromancers (spectral green)
GH, GH_LT, GH_DK = "#4dff9a", "#c8ffe0", "#1f9e5a"


def ghost_mats(sc):
    sc.material("glow", GH, GH_LT, GH_DK)


def hung_skull(sc, top, s, drop=1.0, cord="#3a2a1c", fwd=-Y):
    """A skull dangling on a short cord from top, its eye sockets lit spectral green."""
    c = np.asarray(top, float) - Z * (drop + 1.0 * s)
    sc.capsule(top, c + Z * 0.9 * s, 0.09, None, cord, k=0.04)
    skull(sc, c, fwd, Z, s=s, dark=GH)
    return c


def lg_necromancer(sc):
    """Legion bone-priest, a commissioned officer of the regiment: a long black greatcoat cut like the officers',
    double-breasted with brass buttons, red collar tabs, a Sam Browne belt with a holstered revolver, a ribbon bar
    and two medals, a peaked service cap over green-lit eyes, little skulls on the belt; the left hand plants a tall
    standard of skulls on a crossbar hung with the tattered regimental colour, numbered, the right hand raised,
    palm up, calling a spectral orb whose wisps curl round him from the earth."""
    C = lg.C
    f = lg.soldier(sc, 60, legs=sq.STAND, skin=4, lean=-0.04, head_tilt=-0.08, head_turn=-0.1)
    ghost_mats(sc)
    CAS, CAS_DK = "#1e1a1c", "#141012"
    f.trousers(CAS_DK, thick=0.25)
    robe(sc, f, CAS, hem=3.4, z1=18.2, r1=1.9, folds=8, famp=0.45)
    f.boots(C["BOOT"])
    f.torso(colour=CAS, chest=False)
    f.shirt(CAS, thick=0.22, noise=(0.03, 4, 0))
    f.belt(17.6, C["LEATHER"], C["BRASS"], thick=0.36)
    # the standard: a tall pole planted out at his left, gripped high; the colour hangs clear of his head
    pb, pt = f.t(5.8, -1.6, 3.0), f.t(5.8, -1.6, 35.0)
    pa = unit(pt - pb)
    grip(f, L, pb + pa * 17.0, pa, (-1, 0, 0), pole=(1, 0.3, -1))
    # right hand raised, palm up, conjuring
    place_hand(f, R, f.J["shoulderR"] + np.array([-1.6, -4.4, 0.6]), (0.2, -1, 0.25), (0, 0, 1), "open",
               pole=(-1, 0.3, -0.8))
    lg.dress_arms(sc, f, sigil=False)
    sc.capsule(pb, pt, 0.34, 0.3, C["WOOD"], k=0.05, sharp=0.95)
    for z in (12.0, 24.0):
        sc.cylinder(pb + pa * (z - 3), pa, 0.42, 0.2, 0.06, C["BRASS"], k=0.03)
    cb = pb + pa * 28.5
    xr = unit(f.t(1, 0, 20) - f.t(0, 0, 20))
    sc.capsule(cb - xr * 3.3, cb + xr * 3.3, 0.28, None, C["WOOD"], k=0.06)                              # crossbar
    for sx in (-1, 1):
        sc.sphere(cb + xr * sx * 3.4, 0.45, BONE, k=0.1)
    sc.box(cb - Z * 3.0 + Y * 0.3, (2.7, 0.1, 2.8), 0.08, "#5a1a16", axes=(xr, Y), k=0.1, noise=(0.08, 3, 0))  # rag
    for i in range(5):  # tattered hem
        p = cb - Z * 5.8 + Y * 0.3 + xr * (-2.2 + 1.1 * i)
        sc.capsule(p + Z * 0.4, p - Z * (0.5 + 0.4 * (i % 2)), 0.32, 0.12, "#5a1a16", k=0.15)
    for sx in (-1, 1):
        hung_skull(sc, cb + xr * sx * 2.5, 1.05, drop=0.9)
    hung_skull(sc, cb + xr * 1.2 - Z * 0.1, 0.8, drop=2.4)
    rc = cb - Z * 3.3 - xr * 0.9 + Y * 0.3  # the regiment's ring and number on the colour, both faces
    for sy in (-1, 1):
        sc.torus(rc + Y * sy * 0.12, Y, 1.0, 0.12, colour=C["BRASS"], k=0.02)
        sc.box(rc + Y * sy * 0.12 - xr * 0.3, (0.1, 0.05, 0.5), 0.02, C["BRASS"], axes=(xr, Y), k=0.01)
        for e in (-1, 1):
            sc.box(rc + Y * sy * 0.12 + xr * (0.3 + e * 0.17), (0.08, 0.05, 0.52), 0.02, C["BRASS"],
                   axes=(unit(xr + Z * e * 0.32), Y), k=0.01)
    top = pb + pa * 33.0                                                                                   # crowning skull
    skull(sc, top, -Y, Z, s=1.9, dark=GH)
    sc.cylinder(top - Z * 2.1, Z, 0.55, 0.35, 0.1, C["BRASS"], k=0.05)
    for i in range(3):  # ghost-fire licking up off the crowning skull
        wisp(sc, top + Z * 1.2, top + Z * (4.0 + 0.8 * i) + xr * (i - 1) * 1.2, GH, seed=60 + i, curl=0.6,
             r0=0.35, r1=0.08)
    # the spectral orb in the raised palm
    palm = f.J["gripR"] - np.array([0, 0, 0.2])
    sc.sphere(palm + Z * 0.6, 1.0, GH, k=0.2, mat="glow", noise=(0.1, 3, 0))
    sc.sphere(palm + Z * 0.7, 0.55, GH_LT, k=0.1, mat="glow")
    for i in range(3):
        wisp(sc, palm + Z * 0.6, palm + Z * 0.6 + np.array([(-1) ** i * 1.4, -0.6 * i, 2.4 + 0.6 * i]), GH,
             seed=70 + i, curl=0.5, r0=0.25, r1=0.06)
    # wisps rising from the earth, curling round the hem
    for i, (a_, b_) in enumerate(((f.t(-3.6, -2.4, 3.1), f.t(-2.6, -1.0, 10.5)), (f.t(1.8, -3.8, 3.1), f.t(1.6, -2.4, 9.0)),
                                  (f.t(-1.0, 3.6, 3.1), f.t(-0.8, 2.2, 12.0)))):
        wisp(sc, a_, b_, GH, seed=80 + i, curl=1.0, r0=0.35, r1=0.15)
    # officer's kit on the greatcoat: double-breasted brass buttons, red collar tabs, a Sam Browne cross strap,
    # a ribbon bar and two medals, the holstered revolver
    back = rot(f, (0, 1, 0))
    for x in (-1.1, 1.1):
        for z in (18.8, 20.4, 22.0, 23.6):
            q = sc.surface(f.t(x * (1 + 0.04 * (z - 18.8)), -6.0, z), back)
            if q is not None:
                sc.sphere(q, 0.22, C["BRASS"], k=0.02, sharp=1.0)
    for x in (-0.95, 0.95):
        q = sc.surface(f.t(x, -6.0, 25.3), back)
        if q is not None:
            sc.box(q, (0.42, 0.1, 0.3), 0.06, C["RED"], axes=(rot(f, (1, 0, 0)), -back), k=0.03)
    strap = []
    for t in np.linspace(0, 1, 11):
        q = sc.surface(f.t(-2.3 + 4.3 * t, -6.0, 25.6 - 7.6 * t), back)
        if q is not None:
            strap.append(q - back * 0.06)
    if len(strap) > 2:
        sc.chain(strap, [0.2] * len(strap), C["LEATHER"], k=0.05)
    q = sc.surface(f.t(1.9, -6.0, 23.4), back)
    if q is not None:
        rx = rot(f, (1, 0, 0))
        for i, col in enumerate((C["RED"], "#2e4a6e", "#c8b040")):
            sc.box(q + rx * (i - 1) * 0.34 - back * 0.05, (0.16, 0.08, 0.16), 0.03, col, axes=(rx, -back), k=0.01)
        for i in (-1, 1):
            sc.cylinder(q + rx * i * 0.35 - Z * 0.75 - back * 0.1, -back, 0.27, 0.06, 0.03, C["BRASS"], k=0.02)
            sc.box(q + rx * i * 0.35 - Z * 0.35 - back * 0.08, (0.12, 0.05, 0.22), 0.02, C["RED"], axes=(rx, -back),
                   k=0.01)
    lg.holster(sc, f)
    # the bone rosary back across the chest: a swag of bone beads strung with little skulls
    for i, t in enumerate(np.linspace(0, 1, 13)):
        p = f.t(-2.0 + 4.0 * t, -2.1 - 0.5 * np.sin(np.pi * t), 23.0 - 4.2 * np.sin(np.pi * t))
        q = sc.surface(p + rot(f, (0, -2.5, 0)), rot(f, (0, 1, 0)))
        if q is None:
            continue
        if i in (2, 4, 6, 8, 10):
            skull(sc, q + rot(f, (0, -0.25, 0)), rot(f, (0, -1, 0)), Z, s=0.5 if i == 6 else 0.38, dark=GH)
        else:
            sc.sphere(q, 0.24, BONE, k=0.03)
    # peaked service cap, its badge set with the glowing ward stone; eyes burning green under the visor
    lg.cap(sc, f, ward=True)
    for sx in (-1, 1):
        sc.ellipsoid(f.hp(sx * 0.48, -1.62, 0.15), (0.24, 0.12, 0.14), GH, k=0.02, mat="glow")
    # little skulls on the belt
    for x in (-1.3, 1.3):
        q = sc.surface(f.t(x, -4.0, 17.0), rot(f, (0, 1, 0)))
        if q is not None:
            skull(sc, q + rot(f, (0, -0.4, -0.6)), rot(f, (0, -1, 0)), Z, s=0.5, dark=GH)
    return f


def sq_necromancer(sc):
    """Squad field occultist: armoured trooper in a hooded field cloak hung with paper wards, a tech-lantern of
    trapped green ghost-light swinging from one fist and a rugged tablet in the other, its screen throwing up a
    column of ghost-smoke that becomes a hollow-eyed, open-mouthed skull-face trailing away into wisps; little
    skulls on a cord round his chest, one on the pauldron and two at the hip; antenna whip and cable to the pack."""
    P = sq.P
    f = sq.soldier(sc, 61, legs=sq.STAND, lean=0.02, head_tilt=0.35, head_turn=0.25)
    ghost_mats(sc)
    G, GL, A, AD = P["GUN"], P["GUN_LT"], P["ARMOR"], P["ARMOR_DK"]
    # lantern hand out to his right, tablet hand in front
    h = f.t(-3.4, -3.2, 17.6)
    place_hand(f, R, h, (0, -1, 0), (1, 0, 0), "fist", pole=(-1, 0.4, -0.8))
    tb = f.t(0.6, -5.0, 19.2)
    tn = unit(rot(f, (-0.2, 0.55, 1)))  # screen faces up and back to his eyes
    tx = unit(np.cross(rot(f, (0, 1, 0)), tn))
    # held by its outer edge like a clipboard: the fist closed round the edge, fingers under, thumb over the bezel
    place_hand(f, L, tb + tx * 1.72 - tn * 0.02, -tx, tn, "grip", pole=(1, 0.3, -1))
    sq.kit(sc, f)
    # field cloak over the shoulders, open at the front
    CL = "#3a3f3a"
    sc.ellipsoid(f.t(0, 0.9, 20.0), (3.0, 1.6, 5.6), CL, shell=0.2, k=0.3, noise=(0.05, 4, 0),
                 clip=(unit(rot(f, (0, -1, 0.1))), f.t(0, -0.4, 20)), clipk=0.2)
    sc.ellipsoid(f.t(0, 0.2, 23.6), (2.9, 2.0, 1.0), CL, k=0.4)
    sq.helmet(sc, f)
    hood_down(sc, f, CL)
    for i, (x, z) in enumerate(((-2.4, 21.0), (2.5, 20.4), (-1.3, 16.8), (1.5, 17.0))):  # paper wards
        q = sc.surface(f.t(x, -5, z), rot(f, (0, 1, 0)))
        if q is not None:
            sc.box(q + Z * -0.9 + rot(f, (0, -0.05, 0)), (0.32, 0.04, 0.95), 0.03, "#e8dfc4", axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))),
                   k=0.02)
            sc.box(q + Z * -0.7 + rot(f, (0, -0.1, 0)), (0.2, 0.03, 0.4), 0.02, "#2e8a54", axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))),
                   k=0.01)
            sc.sphere(q, 0.2, "#8a1a14", k=0.03)
    # the lantern: bail in the fist, a short chain, a caged cylinder of ghost-light
    sc.capsule(h - X * 0.55, h + X * 0.55, 0.13, None, G, k=0.03)
    lc = h - Z * 3.0
    sc.capsule(h, lc + Z * 1.4, 0.14, None, GL, k=0.03)
    sc.cylinder(lc + Z * 1.25, Z, 0.95, 0.22, 0.1, AD, k=0.05)
    sc.cylinder(lc - Z * 1.25, Z, 0.95, 0.22, 0.1, AD, k=0.05)
    sc.capsule(lc - Z * 1.0, lc + Z * 1.0, 0.75, None, GH, k=0.05, mat="glow")
    sc.capsule(lc - Z * 0.4, lc + Z * 0.5, 0.42, 0.3, GH_LT, k=0.2, mat="glow")
    for a in np.linspace(0, 2 * np.pi, 5)[:-1]:
        o = np.array([np.cos(a), np.sin(a), 0]) * 0.85
        sc.capsule(lc + o - Z * 1.1, lc + o + Z * 1.1, 0.1, None, AD, k=0.03)
    sc.cylinder(lc - Z * 1.6, Z, 0.4, 0.2, 0.05, P["STRIPE"], k=0.03)
    # the tablet and its ghost hologram
    ty = np.cross(tn, tx)
    sc.box(tb, (1.9, 1.35, 0.18), 0.12, G, axes=(tx, ty), k=0.05)
    sc.box(tb + tn * 0.17, (1.6, 1.1, 0.04), 0.04, GH_DK, axes=(tx, ty), k=0.02, mat="glow")
    for c_ in (tb + tx * 1.9 + ty * 1.35, tb - tx * 1.9 - ty * 1.35):  # rubber bumpers
        sc.sphere(c_, 0.32, AD, k=0.05)
    # the dead rising off the screen as smoke: a wispy column drawn up off the glass, twisting as it climbs, into a
    # gaunt hollow-eyed skull-face with its mouth open, its crown and cheeks thinning into smoke that trails back
    base_ = tb + tn * 0.2
    fw_ = rot(f, (0, -1, 0))
    sx_ = rot(f, (1, 0, 0))
    gh = base_ + Z * 3.9 + tn * 0.2
    chin_ = gh - Z * 1.05 + fw_ * 0.1
    rng_ = np.random.default_rng(71)
    col = [base_ + (chin_ - base_) * t + (sx_ * np.sin(t * 5.0) * 0.18 - fw_ * np.sin(t * 3.0 + 1) * 0.12)
           * np.sin(np.pi * t) for t in np.linspace(0, 1, 9)]
    sc.chain(col, list(np.linspace(0.2, 0.46, 9)), GH_DK, k=0.3, mat="glow", noise=(0.07, 4, 0))  # the smoke column
    for i in range(3):  # strands twisting up the column, close in, never splayed out
        a = base_ + (tx * np.cos(i * 2.1) + ty * np.sin(i * 2.1)) * 0.3
        wisp(sc, a, chin_ - fw_ * 0.15 + sx_ * 0.15 * (i - 1), GH if i == 1 else GH_DK, seed=70 + i, curl=0.22,
             r0=0.14, r1=0.2)
    with sc.scaled(1.3, pivot=chin_):  # the face big enough to read
        with sc.dense(2.0):
            sc.ellipsoid(gh + Z * 0.15 - fw_ * 0.05, (0.72, 0.74, 0.8), GH_DK, axes=(sx_, fw_), k=0.25, mat="glow",
                         noise=(0.05, 4, 0))                                                                 # cranium
            sc.ellipsoid(gh - Z * 0.62 + fw_ * 0.2, (0.5, 0.46, 0.42), GH_DK, axes=(sx_, fw_), k=0.3, mat="glow",
                         noise=(0.04, 5, 0))                                                                 # jaw
            sc.capsule(gh + fw_ * 0.62 + sx_ * -0.48 + Z * 0.28, gh + fw_ * 0.62 + sx_ * 0.48 + Z * 0.28, 0.12, None, GH,
                       k=0.1, mat="glow")                                                                    # brow ridge
            for s_ in (-1, 1):
                sc.sphere(gh + fw_ * 0.45 + sx_ * s_ * 0.62 - Z * 0.45, 0.26, None, op="s", k=0.15)        # hollow cheeks
                sc.capsule(gh + fw_ * 0.55 + sx_ * s_ * 0.42 - Z * 0.12, gh + fw_ * 0.1 + sx_ * s_ * 0.7 - Z * 0.2,
                           0.09, 0.07, GH, k=0.08, mat="glow")                                                # cheekbones
                sc.sphere(gh + fw_ * 0.66 + sx_ * s_ * 0.29 + Z * 0.04, 0.25, None, op="s", k=0.06)         # sockets
                sc.sphere(gh + fw_ * 0.42 + sx_ * s_ * 0.29 + Z * 0.04, 0.18, "#0b2416", k=0.03, mat="matte")
            sc.ellipsoid(gh + fw_ * 0.72 - Z * 0.2, (0.08, 0.12, 0.12), None, axes=(sx_, fw_), op="s", k=0.04)  # nose hole
            sc.ellipsoid(gh + fw_ * 0.62 - Z * 0.72, (0.27, 0.3, 0.3), None, axes=(sx_, fw_), op="s", k=0.06)  # open mouth
            sc.ellipsoid(gh + fw_ * 0.38 - Z * 0.72, (0.17, 0.12, 0.19), "#0b2416", axes=(sx_, fw_), k=0.04,
                         mat="matte")
        # the crown and temples thin out into smoke streaming straight back, paler toward the tips
        for j, (ox, oz) in enumerate(((-0.5, 0.35), (0.0, 0.6), (0.5, 0.35))):
            a = gh + Z * oz - fw_ * 0.45 + sx_ * ox
            m = a + Z * 0.15 - fw_ * 1.1 + sx_ * ox * 0.3
            e = m + Z * 0.3 - fw_ * 0.9 + sx_ * ox * 0.2
            wisp(sc, a, m, GH_DK, seed=80 + j, curl=0.1, r0=0.42, r1=0.26, n=7)
            wisp(sc, m, e, GH, seed=90 + j, curl=0.12, r0=0.26, r1=0.16, n=7)
        with sc.detail(0.05):  # pale glow on the crown, where the smoke is thinnest
            for k_ in range(40):
                d = unit(Z * 1.0 + sx_ * rng_.uniform(-0.6, 0.6) + fw_ * rng_.uniform(-0.7, 0.3))
                q = sc.surface(gh + d * 2.5, -d, reach=2.5)
                if q is not None and np.dot(q - gh, Z) > 0.45:
                    sc.point(q, GH_LT, mat="glow")
    # a necklace of little skulls on a cord over the chest plate, finger bones strung between them
    back_ = rot(f, (0, 1, 0))
    cord = []
    for x in np.linspace(-2.1, 2.1, 15):
        z = 23.3 - 1.9 * (1 - (x / 2.1) ** 2)
        q = sc.surface(f.t(x, -6.0, z), back_, reach=6)
        if q is not None:
            cord.append(q - back_ * 0.1)
    if len(cord) > 3:
        sc.chain(cord, [0.09] * len(cord), "#3a2a1c", k=0.04)
        for i, p_ in enumerate(cord):
            if i in (3, 5, 7, 9, 11):
                s_ = 0.42 if i == 7 else 0.32
                skull(sc, p_ - back_ * 0.9 * s_ - Z * 0.75 * s_, fw_ + Z * 0.25, Z, s=s_)
            elif 2 <= i <= 12:
                sc.capsule(p_ - back_ * 0.08, p_ - back_ * 0.12 - Z * 0.55, 0.08, 0.07, BONE, k=0.03)  # finger bones
    # skull trophies: one lashed on the left pauldron, two hung from the belt on the right hip
    shL = f.J["shoulderL"]
    q = sc.surface(shL + Z * 4 + sx_ * 0.6, -Z, reach=6)
    if q is not None:
        skull(sc, q + Z * 0.35 + sx_ * 0.1, unit(fw_ + sx_ * 0.6), Z, s=0.5)
        for dz in (0.05, 0.45):
            sc.torus(q + Z * dz, unit(fw_ * 0.3 + sx_), 0.42, 0.06, colour="#3a2a1c", k=0.03)
    for dx, dy, s_ in ((-2.5, -0.4, 0.38), (-2.3, 0.6, 0.33)):
        top = sc.surface(f.t(dx - 2.0, dy, 17.2), sx_, reach=4)
        if top is not None:
            c_ = top - sx_ * 0.35 * s_ - Z * (0.5 + 1.0 * s_)
            sc.capsule(top, c_ + Z * 0.9 * s_, 0.08, None, "#3a2a1c", k=0.04)
            skull(sc, c_ - sx_ * 0.6 * s_, unit(-sx_ + fw_ * 0.6), Z, s=s_)
    # antenna and cable to the pack
    sc.capsule(f.t(1.0, 1.4, 22.0), f.t(2.0, 2.8, 31.5), 0.14, 0.06, G, k=0.04)
    sc.sphere(f.t(2.0, 2.8, 31.6), 0.18, GH, k=0.02, mat="glow")
    sc.chain([tb - ty * 1.35 + tx * 0.6, tb - ty * 1.7 + tx * 0.8 - Z * 1.4, f.t(2.6, -0.6, 16.6), f.t(2.4, 1.6, 18.6)],
             [0.12] * 4, G, k=0.06)
    return f


def ma_necromancer(sc):
    """Marine death-psyker in sealed armour: a faceless gas-tight helmet with green eye slits and a psychic hood of
    cables, heavy plates, striding forward behind a skull-topped staff, the other hand thrust out with spectral
    wisps tearing off the palm."""
    M = mr.M
    f = mr.marine(sc, 62, mr.STRIDE, drop=1.0, lean=0.15, twist=0.25, head_turn=-0.2, head_tilt=0.08)
    ghost_mats(sc)
    sb, st = f.t(-3.6, -3.4, 3.0), f.t(-3.9, -4.4, 33.0)
    sa = unit(st - sb)
    grip(f, R, sb + sa * 17.5, sa, (1, 0, 0), pole=(-1, 0.3, -1))
    hL = f.J["shoulderL"] + rot(f, (0.9, -6.6, 0.4))
    place_hand(f, L, hL, rot(f, (0.1, -1, 0.15)), rot(f, (0, -0.2, 1)), "open", pole=(1, 0.2, -0.8))
    mr.finish(sc, f, 62, armour_kw=dict(), web_kw=dict(pouches=1, canteen=False))
    A, AL, G, GL = M["ARMOR"], M["ARMOR_LT"], M["GUN"], M["GUN_LT"]
    # sealed faceplate over the face, eye slits, respirator snout
    hf = unit(f.hp(0, -1, 0) - f.J["head"])
    hx = unit(np.cross(hf, Z))
    sc.ellipsoid(f.hp(0, -0.9, -0.35), (1.55, 1.35, 1.55), A, axes=(hx, hf), k=0.2)
    sc.box(f.hp(0, -2.2, 0.25), (1.1, 0.12, 0.16), 0.08, "#0a0f0c", axes=(hx, hf), k=0.03)
    for sx in (-1, 1):
        sc.ellipsoid(f.hp(sx * 0.5, -2.25, 0.25), (0.32, 0.1, 0.12), GH, axes=(hx, hf), k=0.02, mat="glow")
    sc.cylinder(f.hp(0, -2.3, -0.9), hf, 0.5, 0.3, 0.12, G, k=0.08)
    sc.cylinder(f.hp(0, -2.62, -0.9), hf, 0.35, 0.04, 0.02, GL, k=0.02)
    sc.torus(f.t(0, 0.0, 24.6), Z, 1.6, 0.45, colour=AL, k=0.3)                                          # gorget seal
    # psychic hood: a frame of cables rising from the psy-amp and standing up behind the helmet, well clear of
    # its rim, each tipped with a red emitter (the squad's red, not ghost-light)
    RED = M["LENS"]
    bk = rot(f, (0, 1, 0))
    for i, x in enumerate((-1.3, -0.45, 0.45, 1.3)):
        p0 = f.t(x * 1.0, 2.9, 23.0)
        p1 = f.hp(x * 1.05, 3.4, 1.9) + bk * 0.6
        sc.chain([p0, (p0 + p1) / 2 + bk * 0.7, p1], [0.2, 0.18, 0.16], G, k=0.08)
        sc.sphere(p1, 0.26, RED, k=0.03, mat="glow")
    sc.box(f.t(0, 2.7, 22.0), (1.5, 0.6, 1.4), 0.25, AL, axes=(rot(f, (1, 0, 0)), bk), k=0.1)  # psy-amp
    # a skull painted on the back of the psy-amp in bone, its eye sockets the two red lamps
    BONE_P = "#d8d0b8"
    with sc.detail(0.08):
        for x in np.arange(-1.2, 1.21, 0.07):
            for z in np.arange(-1.3, 1.21, 0.07):
                cran = (x / 1.0) ** 2 + ((z - 0.25) / 0.95) ** 2 < 1.0
                jaw = abs(x) < 0.6 and -1.2 < z < -0.45
                sock = ((abs(x) - 0.42) / 0.3) ** 2 + ((z - 0.05) / 0.28) ** 2 < 1.0
                nose = abs(x) < 0.12 * (1 - (z + 0.15) / 0.3) and -0.45 < z < -0.15
                teeth = abs(z + 0.82) < 0.04 or (abs(x) < 0.6 and -1.2 < z < -0.45 and (x + 0.6) % 0.24 < 0.045)
                if not (cran or jaw) or sock or nose or teeth:
                    continue
                q = sc.surface(f.t(x, 6.0, 22.0 + z), -bk, reach=4)
                if q is not None and np.dot(q - f.t(0, 2.7, 22.0), bk) > 0.5:
                    sc.point(q + bk * 0.02, BONE_P)
    for sx in (-1, 1):
        sc.cylinder(f.t(sx * 0.42, 3.3, 22.05), bk, 0.22, 0.06, 0.03, RED, k=0.02, mat="glow")
    # finger bones strung on wire, dangling from the bottom of the psy-amp
    for i, x in enumerate((-0.9, 0.0, 0.9)):
        a_ = f.t(x, 3.0, 20.7)
        b_ = a_ - Z * (0.9 + 0.25 * (i % 2)) + bk * 0.15
        sc.capsule(a_ + Z * 0.2, b_, 0.05, None, G, k=0.02)
        sc.capsule(b_ + Z * 0.05, b_ - Z * 0.7, 0.13, 0.1, BONE, k=0.03)
        sc.sphere(b_ - Z * 0.75, 0.14, BONE, k=0.03)
    # the staff: steel haft, cable-wrapped, crowned with a big skull in a ring of prongs
    sc.capsule(sb, st, 0.32, 0.3, G, k=0.05, sharp=0.95)
    for t in (0.35, 0.65):
        sc.torus(sb + sa * 30 * t, sa, 0.38, 0.12, colour=GL, k=0.03)
    for t in np.linspace(0.75, 0.9, 6):
        sc.torus(sb + sa * 30 * t, sa, 0.36, 0.1, colour=M["OLIVE"], k=0.03)
    top = st + sa * 1.4
    fw = unit(rot(f, (0, -1, 0)))
    skull(sc, top, fw, sa, s=2.0, dark=GH)
    fx = unit(np.cross(fw, sa))
    for a in np.linspace(0, 2 * np.pi, 5)[:-1] + np.pi / 4:
        o = fx * np.cos(a) + fw * np.sin(a)
        sc.capsule(st - sa * 0.4, st + o * 1.9 + sa * 2.4, 0.2, 0.08, GL, k=0.05)
    sc.sphere(top - fw * 0.1 - sa * 0.1, 0.6, GH, k=0.2, mat="glow")                                      # inner light
    for i in range(3):
        wisp(sc, top + sa * 1.6, top + sa * (4.0 + 0.6 * i) + fx * (i - 1) * 1.3, GH, seed=90 + i, curl=0.5,
             r0=0.32, r1=0.08)
    # wisps tearing off the open palm
    palm = f.J["gripL"]
    d0 = unit(rot(f, (0.05, -1, 0.1)))
    sc.sphere(palm + d0 * 0.5, 0.55, GH_LT, k=0.2, mat="glow")
    for i in range(4):
        wisp(sc, palm + d0 * 0.5, palm + d0 * (4.0 + 0.6 * i) + rot(f, ((-1) ** i * 0.9, 0, (i - 1.5) * 0.7)), GH,
             seed=100 + i, curl=0.6, r0=0.3, r1=0.07)
    return f

RIDERS = {"lg_rider": lg_rider, "lg_packrat": lg_packrat, "sq_rider": sq_rider, "sq_packrat": sq_packrat,
          "ma_rider": ma_rider, "ma_packrat": ma_packrat,
          "lg_wounded": lg_wounded, "sq_wounded": sq_wounded, "ma_wounded": ma_wounded,
          "lg_flyer": lg_flyer, "sq_flyer": sq_flyer, "ma_flyer": ma_flyer,
          "lg_necromancer": lg_necromancer, "sq_necromancer": sq_necromancer, "ma_necromancer": ma_necromancer}
