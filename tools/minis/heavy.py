"""Heavy weapons: filling the role gaps between the armies, each figure in its own army's kit and palette.
  mr_emplacement   a Marine crewman on a heavy machine gun behind sandbags flanked by HESCO bastions
  ct_emplacement   a cultist kneeling at a brass-jacketed gun behind the ruined wall of a chapel, candles on the
                   stones, a broken arch rising beside him (a manned post, unlike ct_turret's crewless altar gun)
  fae_emplacement  a fern soldier laying a giant thorn-ballista over a barricade of boulders, roots and a fallen log
  rd_gunner        a raider hip-firing a belt-fed scrap machine gun, belts of rounds crossed over his chest
  fae_gunner       a fern soldier hip-firing a reed-barrelled repeating thorn-gun fed by a bramble belt from a cask
  mr_rocket        a Marine braced under a recoilless launcher tube, spare rounds on his pack
  ct_rocket        a cultist bearing a brass reliquary launcher: a relic box on its flank, a candle and a wax seal on
                   top, a bone-white warhead with a red eye; spare blessed rockets in a coffer on her back
Built like specialists.py: each army's own body and kit helpers, plus the emplacement pieces from specialists
(sandbag_wall, tripod, spade_grips, man_the_gun, gun_frame)."""
import numpy as np

from body import sgn, R, L
from scene import unit, perp_frame, shade
from squad import place_hand, hold, KNEEL, KNEEL_DROP
from specialists import (sandbag_wall, tripod, spade_grips, man_the_gun, gun_frame, EMPLACE_S, frame, grip_scaled,
                         magic_materials, thrust_rays)
import legion as lg
import raiders as rd
import marines as mr
import cultists as ct
import fae

hold_shaft = rd.hold_shaft


def _S(P0, s):
    """Map a point of a gun drawn s times bigger about P0."""
    return lambda p: P0 + (np.asarray(p, float) - P0) * s


# ---------------------------------------------------------------- Marines: HMG behind sandbags and HESCO
HESCO, HESCO_DK, BAG, DIRT = "#8a7e5e", "#5e5a4e", "#7a7454", "#5a4a36"


def hesco_wall(sc, cy, rows=11, seed=0):
    """Sandbags across the middle, a wire-mesh HESCO bastion of earth either side. Returns the height of the top."""
    sc.material("matte", HESCO, BAG, DIRT)
    sc.material("metal", HESCO_DK)
    top = sandbag_wall(sc, cy, rows, BAG, width=4.6, curve=0.05, seed=seed)
    h = (top - 3.0) / 2 + 0.3
    for s_ in (-1, 1):
        c = np.array([s_ * 3.65, cy + 1.0, 3.0 + h])
        sc.box(c, (1.2, 1.25, h), 0.12, HESCO, k=0.1, noise=(0.03, 5, 0))
        sc.box(c + (0, 0, h - 0.05), (1.05, 1.1, 0.2), 0.1, DIRT, k=0.1, noise=(0.05, 6, 0))  # earth fill on top
        fy = c[1] - 1.27
        for x in np.linspace(-1.05, 1.05, 5):  # wire mesh on the front and outer faces
            sc.capsule((c[0] + x, fy, 3.1), (c[0] + x, fy, c[2] + h - 0.1), 0.08, None, HESCO_DK, k=0.02)
        for z in np.arange(3.8, c[2] + h - 0.2, 1.3):
            sc.capsule((c[0] - 1.15, fy, z), (c[0] + 1.15, fy, z), 0.08, None, HESCO_DK, k=0.02)
            ox = c[0] + s_ * 1.22
            sc.capsule((ox, c[1] - 1.2, z), (ox, c[1] + 1.2, z), 0.08, None, HESCO_DK, k=0.02)
        for j in range(4):  # grass growing out of the earth on top
            p = c + np.array([-0.6 + 0.4 * j, -0.3 + 0.2 * (j % 2), h + 0.1])
            sc.capsule(p, p + (0.15 * (j - 1.5), -0.1, 0.8), 0.12, 0.09, "#4f6a2e", k=0.03)
    return top


def _mr_hmg(sc, P0, d, u):
    """Heavy machine gun: slab receiver with a feed cover, a long heavy barrel in a perforated jacket, carry handle,
    ladder sight and a smart optic with the marines' red eye."""
    M = mr.M
    d, u, v = frame(d, u)
    ax, G, GL = (v, d), M["GUN"], M["GUN_LT"]
    sc.box(P0 + d * 1.2, (0.62, 1.65, 0.7), 0.12, G, axes=ax, k=0.05, sharp=1.0)
    sc.box(P0 + d * 1.0 + u * 0.76, (0.56, 1.2, 0.12), 0.05, GL, axes=ax, k=0.03, sharp=1.0)  # feed cover
    sc.capsule(P0 + d * 2.8, P0 + d * 9.2, 0.26, None, G, k=0.03, sharp=1.0)  # barrel
    sc.capsule(P0 + d * 2.8, P0 + d * 4.8, 0.45, None, GL, k=0.04, sharp=1.0)  # jacket
    for t in np.linspace(3.2, 4.4, 4):
        for a in (0.0, 1.57, 3.14, 4.71):
            sc.sphere(P0 + d * t + (u * np.cos(a) + v * np.sin(a)) * 0.47, 0.12, None, op="s", k=0.02)
    sc.cylinder(P0 + d * 9.3, d, 0.4, 0.3, 0.06, GL, k=0.04)  # muzzle booster
    sc.cylinder(P0 + d * 9.6, d, 0.16, 0.25, 0.02, None, op="s", k=0.02)
    sc.capsule(P0 + d * 5.6 + u * 0.3, P0 + d * 5.6 + u * 0.9, 0.1, None, G, k=0.02)  # carry handle
    sc.capsule(P0 + d * 5.0 + u * 0.9, P0 + d * 6.2 + u * 0.9, 0.12, None, M["POLY"], k=0.03)
    sc.capsule(P0 + d * 6.2 + u * 0.3, P0 + d * 6.2 + u * 0.9, 0.1, None, G, k=0.02)
    sc.box(P0 + d * 0.1 + u * 1.0, (0.18, 0.1, 0.32), 0.03, G, axes=ax, k=0.02)  # ladder sight
    sc.box(P0 + d * 8.8 + u * 0.55, (0.06, 0.08, 0.22), 0.03, G, axes=ax, k=0.02)
    sc.box(P0 + d * 1.6 + u * 1.05 - v * 0.2, (0.24, 0.5, 0.22), 0.06, M["ARMOR"], axes=ax, k=0.03)  # optic
    sc.sphere(P0 + d * 2.12 + u * 1.05 - v * 0.2, 0.14, M["LENS"], k=0.02, mat="glow")
    spade_grips(sc, P0, d, u, M["POLY"], G)


def mr_emplacement(sc):
    """A Marine crewman kneeling on a heavy machine gun behind a sandbag wall flanked by HESCO bastions, an ammo
    can feeding the belt in from his left."""
    f = mr.marine(sc, 31, KNEEL, drop=KNEEL_DROP, head_tilt=0.22, lean=0.22, build="heavy")
    magic_materials(sc)
    mr.materials(sc)
    top = hesco_wall(sc, -8.3, seed=3)
    P0, d, u = gun_frame(f, top)
    man_the_gun(f, P0, d, u)
    with sc.scaled(EMPLACE_S, pivot=P0):
        _mr_hmg(sc, P0, d, u)
    tripod(sc, P0, d, u, top, mr.M["GUN"], s=EMPLACE_S)
    S = _S(P0, EMPLACE_S)
    d, u, v = frame(d, u)
    bx = np.array([2.3, P0[1] - 2.4, top + 0.55])
    sc.box(bx, (0.5, 0.85, 0.55), 0.08, mr.M["OLIVE"], k=0.05)
    sc.box(bx + (0, 0, 0.6), (0.3, 0.6, 0.08), 0.03, mr.M["GUN_LT"], k=0.02)
    pts = [S(P0 + d * 1.3 - v * 0.6), S(P0 + d * 1.5 - v * 1.3 - u * 0.4), bx + (0, 0.1, 0.65)]
    sc.chain(pts, [0.2] * 3, mr.M["BRASS"], k=0.1, mat="metal")
    mr.finish(sc, f, 31, armour_kw=dict(elbows=True), web_kw=dict(pouches=2, canteen=False))
    return f


# ---------------------------------------------------------------- Cult: gun behind a ruined chapel wall
STONE, STONE_DK, STONE_LT = "#5e5852", "#4a4540", "#6e6862"


def chapel_wall(sc, cy, rows=11, seed=0):
    """Ashlar wall of a ruined chapel: ragged on the left, a pillar and half a broken pointed arch rising on the
    right, candles and wax runs along the top, an oxblood cloth with the eye hung over the front."""
    C = ct.C
    rng = np.random.default_rng(seed)
    sc.material("matte", STONE, STONE_DK, STONE_LT)
    for r in range(rows):
        z = 3.5 + 0.9 * r
        off = 0.75 if r % 2 else 0.0
        for x in np.arange(-4.4 + off, 4.41, 1.5):
            if r >= rows - 2 and x > 2.4 and (r == rows - 1 or x > 3.4):
                continue  # broken away
            sc.box((x, cy + rng.uniform(-0.05, 0.05), z), (0.72, 0.9, 0.43), 0.08,
                   (STONE, STONE_DK, STONE_LT)[int(rng.integers(3))], k=0.06, noise=(0.03, 5, 0))
    top = 3.5 + 0.9 * (rows - 1) + 0.43
    for i, z in enumerate(np.arange(top + 0.45, 20.0, 0.9)):  # pillar continuing up on the right
        sc.box((-4.1, cy, z), (0.8, 0.95, 0.43), 0.08, (STONE, STONE_LT)[i % 2], k=0.06, noise=(0.03, 5, 0))
    cap = np.array([-4.1, cy, 20.3])
    sc.box(cap, (1.0, 1.1, 0.3), 0.1, STONE_LT, k=0.06)
    c = np.array([-0.7, cy, 20.5])
    Ra = 3.4
    for a in np.radians((172, 154, 136)):  # the arch springing toward the middle, broken off
        p = c + Ra * np.array([np.cos(a), 0, np.sin(a)])
        tg = np.array([-np.sin(a), 0, np.cos(a)])
        sc.box(p, (0.62, 0.85, 0.45), 0.08, STONE, axes=(tg, (0, 1, 0)), k=0.06, noise=(0.03, 5, 0))
    for x in (-2.9, -1.0, 1.9, 3.0):  # candles on the stones, wax running down the front
        hh = rng.uniform(0.4, 1.0)
        zc = top if x < 2.4 else top - 1.8
        p = np.array([x, cy - 0.3 + rng.uniform(-0.2, 0.2), zc])
        sc.ellipsoid(p, (0.6, 0.5, 0.15), C["WAX"], k=0.1)
        sc.cylinder(p + (0, 0, hh), (0, 0, 1), 0.3, hh, 0.08, C["WAX"], k=0.08)
        ct.candle_flame(sc, p + (0, 0, 2 * hh + 0.05), 0.85)
        sc.capsule(p + (0, -0.75, 0), p + (0.1, -0.95, -1.2 - hh), 0.14, 0.11, C["WAX"], k=0.05)
    cl = np.array([0.6, cy - 0.98, top - 2.4])  # oxblood cloth hung over the front, the eye on it
    sc.box(cl, (1.5, 0.1, 2.4), 0.1, C["ROBE"], k=0.1, noise=(0.04, 4, 0))
    sc.box(cl + (0, 0.5, 2.4), (1.5, 0.6, 0.12), 0.06, C["ROBE"], k=0.1)
    e = cl + np.array([0, -0.12, 0.5])
    sc.ellipsoid(e, (1.0, 0.05, 0.5), C["MASK"], k=0.02)
    sc.cylinder(e + (0, -0.04, 0), (0, -1, 0), 0.36, 0.04, 0.02, C["SIGIL"], k=0.01, mat="glow")
    sc.cylinder(e + (0, -0.08, 0), (0, -1, 0), 0.14, 0.04, 0.01, "#120c0c", k=0.01)
    return top


def _ct_gun(sc, P0, d, u):
    """The cult's old gun: iron receiver, a brass water jacket hooped in dark brass, a bone-white shield with the
    painted eye and a view slit, a candle stuck on the receiver."""
    C = ct.C
    d, u, v = frame(d, u)
    ax = (v, d)
    sc.box(P0 + d * 1.3, (0.62, 1.55, 0.68), 0.15, C["IRON"], axes=ax, k=0.05, sharp=1.0)
    sc.capsule(P0 + d * 2.6, P0 + d * 8.0, 0.64, None, C["BRASS"], k=0.05, sharp=1.0)
    for t in np.linspace(3.2, 7.6, 5):
        sc.torus(P0 + d * t, d, 0.66, 0.09, colour=C["BRASS_DK"], k=0.02, sharp=1.0)
    sc.capsule(P0 + d * 8.0, P0 + d * 9.0, 0.42, 0.26, C["IRON"], k=0.04, sharp=1.0)
    sc.cylinder(P0 + d * 9.1, d, 0.13, 0.25, 0.02, None, op="s", k=0.02)
    sh = P0 + d * 2.7 + u * 0.35
    sc.box(sh, (1.9, 0.12, 1.3), 0.12, C["MASK"], axes=ax, k=0.05)  # shield
    sc.box(sh + u * 0.62, (0.5, 0.3, 0.09), 0.03, None, axes=ax, op="s", k=0.02)  # view slit
    for s_ in (-1, 1):
        sc.capsule(sh + v * s_ * 1.9 + u * 1.25, sh + v * s_ * 1.9 - u * 1.25, 0.12, None, C["BRASS_DK"], k=0.03)
    e = sh + d * 0.14 - u * 0.35
    sc.ellipsoid(e, (1.0, 0.05, 0.42), "#d0c6b0", axes=ax, k=0.02)
    sc.cylinder(e + d * 0.04, d, 0.34, 0.04, 0.02, C["SIGIL"], k=0.01, mat="glow")
    sc.cylinder(e + d * 0.08, d, 0.13, 0.04, 0.01, "#120c0c", k=0.01)
    cp = P0 + d * 0.5 + u * 0.7 + v * 0.35
    sc.cylinder(cp + u * 0.5, u, 0.24, 0.5, 0.06, C["WAX"], k=0.06)
    sc.capsule(cp + u * 0.1 - d * 0.25, cp - u * 0.3 - d * 0.35, 0.1, 0.08, C["WAX"], k=0.04)  # drip
    ct.candle_flame(sc, cp + u * 1.05, 0.75)
    spade_grips(sc, P0, d, u, lg.C["WOOD"], C["IRON"])


def ct_emplacement(sc):
    """A robed cultist kneeling at a brass-jacketed gun laid over the ruined wall of a chapel: a broken arch rises
    beside him, candles burn along the stones, the cult's eye hangs on an oxblood cloth below the muzzle."""
    f = ct.cultist(sc, 32, KNEEL, drop=KNEEL_DROP, head_tilt=0.22, lean=0.22, build="heavy")
    magic_materials(sc)
    top = chapel_wall(sc, -8.3, seed=4)
    P0, d, u = gun_frame(f, top)
    man_the_gun(f, P0, d, u)
    with sc.scaled(EMPLACE_S, pivot=P0):
        _ct_gun(sc, P0, d, u)
    tripod(sc, P0, d, u, top, ct.C["IRON"], s=EMPLACE_S)
    S = _S(P0, EMPLACE_S)
    dd, uu, vv = frame(d, u)
    bx = np.array([2.0, P0[1] - 2.4, top + 0.5])  # ammunition in an iron-bound casket
    sc.box(bx, (0.6, 0.85, 0.5), 0.1, ct.C["ROBE_DK"], k=0.05)
    for t in (-0.5, 0.5):
        sc.box(bx + (0, t, 0), (0.64, 0.08, 0.54), 0.03, ct.C["IRON"], k=0.02)
    sc.chain([S(P0 + dd * 1.4 - vv * 0.6), S(P0 + dd * 1.6 - vv * 1.3 - uu * 0.4), bx + (0, 0.1, 0.6)], [0.2] * 3,
             ct.C["BRASS"], k=0.1, mat="metal")
    ct.finish(sc, f)
    return f


# ---------------------------------------------------------------- fae: thorn-ballista behind roots and stone
ROCK, ROCK_DK = "#6a6a58", "#56564a"


def root_barricade(sc, cy, seed=0):
    """Boulders heaped two rows high, roots snaking up over them, a fallen log across the top for the gun to rest
    on, moss and ferns. Returns the height of the log's top."""
    rng = np.random.default_rng(seed)
    sc.material("matte", ROCK, ROCK_DK)
    for z, xs, r in ((4.4, (-3.6, -1.2, 1.2, 3.6), 1.55), (7.3, (-2.4, 0.0, 2.4), 1.5), (9.8, (-3.4, -1.1, 1.2, 3.4), 1.2)):
        for x in xs:
            c = np.array([x + rng.uniform(-0.2, 0.2), cy + rng.uniform(-0.2, 0.2), z])
            sc.ellipsoid(c, (r * rng.uniform(0.95, 1.15), r * 0.95, r * rng.uniform(0.8, 0.95)),
                         (ROCK, ROCK_DK)[int(rng.integers(2))], k=0.3, noise=(0.06, 3, 0))
    log_c = np.array([0.0, cy - 0.1, 11.1])
    sc.cylinder(log_c, (1, 0, 0), 1.0, 4.6, 0.4, fae.BARK, k=0.2, noise=(0.05, 5, 1))
    for s_ in (-1, 1):
        sc.cylinder(log_c + (s_ * 4.6, 0, 0), (1, 0, 0), 0.78, 0.08, 0.05, fae.CEDAR_LT, k=0.04)  # cut ends
        sc.capsule(log_c + (s_ * 2.8, 0, 0.6), log_c + (s_ * 3.6, -0.4, 1.8), 0.2, 0.12, fae.BARK, k=0.06)  # snag
    for j, x0 in enumerate((-3.0, -0.4, 2.2, 3.8)):  # roots climbing the front, pressed into the stones
        pts = []
        for i, z in enumerate(np.arange(3.3, 12.2, 0.45)):
            q = sc.surface(np.array([x0 + 0.1 * i * (1 if j % 2 else -1) + 0.3 * np.sin(0.6 * i + j), cy - 6, z]),
                           (0, 1, 0))
            if q is not None:
                pts.append(q + np.array([0, 0.3, 0]))
        pts.append(np.array([pts[-1][0], cy + 0.6, 12.0]))
        sc.chain(pts, list(np.linspace(0.36, 0.22, len(pts))), fae.BARK, k=0.2, noise=(0.03, 7, 1))
    for x in (-3.2, 2.9):  # moss on the log and ferns between the stones
        sc.ellipsoid(log_c + (x, -0.2, 0.85), (0.9, 0.7, 0.25), fae.MOSS, k=0.15, noise=(0.04, 9, 0))
    for x, z in ((-2.4, 5.8), (2.4, 8.6)):  # rooted in the cracks
        q = sc.surface(np.array([x, cy - 6, z]), (0, 1, 0))
        if q is not None:
            fae.frond(sc, q + np.array([0, 0.35, 0]), (0.3 * np.sign(x), -0.6, 0.8), (0, -1, 0.3), 2.6, fae.FERN, n=7)
    return log_c[2] + 1.0


ANTLER = "#d6c6a2"


def _thorn_ballista(sc, P0, d, u):
    """A siege crossbow at full size: a thick cedar stock as long as the kneeling soldier is tall, recurved bow arms
    of bent antler spanning the base, lashed to a living-wood bow block that still sprouts leaves, a thick gut cord
    drawn back to the nut, a thorn bolt as long as a spear in the groove, and a cedar tiller bar with two horn
    handles at the back."""
    d, u, v = frame(d, u)
    ax = (v, d)
    sc.box(P0 + d * 5.0 + u * 0.6, (0.75, 6.0, 0.6), 0.25, fae.CEDAR_DK, axes=ax, k=0.1, noise=(0.03, 7, 1))
    sc.box(P0 + d * 5.0 + u * 1.22, (0.22, 5.4, 0.08), 0.03, None, axes=ax, op="s", k=0.03)  # bolt groove
    sc.box(P0 + d * 1.2 + u * 1.45, (0.85, 0.7, 0.4), 0.15, fae.BARK, axes=ax, k=0.06)  # nut block
    for t in (3.0, 6.0):
        sc.box(P0 + d * t + u * 0.6, (0.8, 0.18, 0.66), 0.06, fae.MOSS, axes=ax, k=0.03)  # vine lashings
    fr = P0 + d * 9.0 + u * 0.9
    sc.ellipsoid(fr, (1.9, 1.0, 1.0), fae.BARK, axes=ax, k=0.2, noise=(0.04, 6, 1))  # living bow block
    for s_ in (-1, 1):
        for k_ in range(3):
            lp = fr + v * s_ * (0.6 + 0.5 * k_) + u * 0.85
            sc.ellipsoid(lp + u * 0.3 + d * 0.2 * (k_ - 1), (0.22, 0.55, 0.07), fae.FERN_LT,
                         axes=(v, unit(u + d * 0.4 * (k_ - 1))), k=0.05)
    nut = P0 + d * 1.2 + u * 1.9
    tips = []
    for s_ in (-1, 1):
        pts = [fr, fr + v * s_ * 2.2 - d * 0.5, fr + v * s_ * 4.6 - d * 1.8, fr + v * s_ * 6.8 - d * 2.8,
               fr + v * s_ * 8.3 - d * 2.5, fr + v * s_ * 9.0 - d * 1.6]
        sc.chain(pts, [0.9, 0.75, 0.6, 0.45, 0.33, 0.26], ANTLER, k=0.15, noise=(0.04, 5, 1))
        for t, tine in ((1, 1.3), (2, 1.1), (3, 0.9)):  # antler tines pointing forward
            sc.capsule(pts[t], pts[t] + d * tine + u * 0.4 + v * s_ * 0.2, 0.26, 0.06, ANTLER, k=0.08)
        sc.torus(fr + v * s_ * 1.4 - d * 0.25, unit(pts[1] - pts[0]), 0.82, 0.16, colour=fae.MOSS, k=0.05)
        tips.append(pts[-1])
        sc.capsule(pts[-1], nut + v * s_ * 0.5, 0.2, None, "#e0d6b4", k=0.03)  # the cord
    a, b = P0 + d * 0.9 + u * 1.6, P0 + d * 11.2 + u * 1.6
    sc.capsule(a, b, 0.36, None, fae.CEDAR_LT, k=0.05)  # the bolt
    sc.capsule(b - d * 0.3, b + d * 3.0, 0.9, 0.08, fae.THORN, k=0.08)  # the thorn head
    for s_ in (-1, 1):
        sc.capsule(b + d * 0.4 + v * s_ * 0.4, b - d * 0.6 + v * s_ * 1.3 + u * 0.3, 0.24, 0.06, fae.THORN, k=0.04)
        sc.ellipsoid(a + d * 1.0 + v * s_ * 0.45 + u * 0.2, (0.45, 1.1, 0.09), fae.FERN_LT, axes=(v, d), k=0.03)
    # tiller: a cedar crossbar at the butt with two horn handles where the hands go (man_the_gun's grips)
    sc.capsule(P0 - d * 0.75 - v * 1.05 - u * 0.0, P0 - d * 0.75 + v * 1.05 - u * 0.0, 0.3, None, fae.CEDAR, k=0.08)
    sc.capsule(P0 - d * 0.75, P0 - d * 0.1 + u * 0.4, 0.4, None, fae.CEDAR, k=0.08)
    for s_ in (-1, 1):
        gp = P0 - d * 0.78 + v * s_ * 0.91 - u * 0.45
        sc.capsule(gp + u * 0.6, gp - u * 0.65, 0.24, 0.2, ANTLER, k=0.06)
    hub = P0 + d * 1.6 - v * 0.95 + u * 0.6  # the spanning windlass on the right side of the stock
    sc.cylinder(hub, v, 0.55, 0.22, 0.08, fae.BARK, k=0.05)
    for a_ in np.linspace(0, np.pi, 3, endpoint=False):
        o = u * np.cos(a_) + d * np.sin(a_)
        sc.capsule(hub - v * 0.15 - o * 1.1, hub - v * 0.15 + o * 1.1, 0.12, None, ANTLER, k=0.03)


def fae_emplacement(sc):
    """A fern soldier kneeling at the tiller of a siege thorn-ballista: antler bow arms spanning the base, a thorn
    bolt as long as a spear, the whole piece swivelling on a living-wood post grown up behind a barricade of
    boulders and roots; spare thorns rest against the stones."""
    f = fae.fern_soldier(sc, 33, KNEEL, drop=KNEEL_DROP, head_tilt=0.22, lean=0.22, build="avg")
    magic_materials(sc)
    top = root_barricade(sc, -8.3, seed=5)
    P0, d, u = gun_frame(f, top)
    P0 = P0 + np.array([0, 0, 0.4])
    man_the_gun(f, P0, d, u, s=1.3)
    _thorn_ballista(sc, P0, d, u)
    dd, uu, vv = frame(d, u)
    piv = P0 + dd * 2.2  # pivot post grown up from the ground behind the stones, a yoke cradling the stock
    foot = np.array([piv[0] + 0.2, piv[1] + 0.4, 3.0])
    sc.chain([foot, foot + (0.3, -0.2, 4.0), foot + (-0.2, -0.3, 8.0), np.array([piv[0], piv[1], piv[2] - 1.2])],
             [1.0, 0.85, 0.75, 0.7], fae.BARK, k=0.25, noise=(0.04, 6, 1))
    for a_ in (0.6, 2.4, 4.3):  # root flare
        sc.capsule(foot + (0, 0, 0.6), foot + np.array([np.cos(a_) * 2.0, np.sin(a_) * 2.0, -0.1]), 0.55, 0.2,
                   fae.BARK, k=0.2)
    sc.cylinder(piv - uu * 0.95, uu, 1.05, 0.25, 0.1, fae.CEDAR_LT, k=0.08)  # swivel
    for s_ in (-1, 1):
        sc.chain([piv - uu * 0.9 + vv * s_ * 0.6, piv + vv * s_ * 1.0, piv + vv * s_ * 0.95 + uu * 1.2], [0.4, 0.32, 0.25],
                 fae.BARK, k=0.1)
    sc.ellipsoid(piv - uu * 1.4 + dd * 0.2, (0.9, 0.7, 0.35), fae.MOSS, k=0.2, noise=(0.04, 9, 0))
    for x in (2.2, 2.8):  # spare thorn bolts leaning on the barricade
        a, b = np.array([x, -6.2, 3.0]), np.array([x + 0.4, -7.2, 10.4])
        sc.capsule(a, b, 0.22, None, fae.CEDAR_LT, k=0.04)
        sc.capsule(b - unit(b - a) * 0.2, b + unit(b - a) * 1.8, 0.5, 0.06, fae.THORN, k=0.06)
    fae.finish(sc, f, 33, wind=False)
    return f


# ---------------------------------------------------------------- raiders: belt-fed scrap MG from the hip
RD_MG_S = 1.45


def _scrap_mg(sc, P0, d, u):
    """Belt-fed scrap machine gun: a toolbox receiver with a red lid and painted teeth, a fat pipe barrel with washer
    cooling fins, a tin-can muzzle brake, a bent-pipe stock, a door-handle carry handle, an ammo can on the left."""
    K = rd.K
    d, u, v = frame(d, u)
    ax = (v, d)
    g = unit(u - d * 0.25)
    sc.capsule(P0 + u * 0.3, P0 - g * 0.9, 0.25, 0.23, K["RUBBER"], k=0.05)  # grip
    sc.box(P0 + d * 0.9 + u * 0.1, (0.75, 1.9, 0.8), 0.12, K["SCRAP_DK"], axes=ax, k=0.05, sharp=1.0)  # receiver
    sc.box(P0 + d * 0.9 + u * 0.92, (0.78, 1.92, 0.08), 0.03, "#8a2a1e", axes=ax, k=0.02)  # its red lid
    for s_ in (-1, 1):  # painted teeth on both flanks
        for i in range(6):
            q = P0 + d * (-0.5 + 0.55 * i) + v * s_ * 0.77
            sc.capsule(q + u * 0.45, q, 0.13, 0.05, "#d8d0b8", k=0.02)
    sc.chain([P0 - d * 0.8, P0 - d * 2.0 - u * 0.3, P0 - d * 3.0 - u * 0.4], [0.26, 0.26, 0.26], K["RUST"],
             k=0.06)  # pipe stock
    sc.box(P0 - d * 3.1 - u * 0.4, (0.36, 0.14, 0.65), 0.06, K["RUBBER"], axes=ax, k=0.04)
    sc.capsule(P0 + d * 2.6, P0 + d * 7.2, 0.36, None, K["SCRAP"], k=0.03)  # barrel
    for t in np.arange(3.0, 5.6, 0.42):
        sc.cylinder(P0 + d * t, d, 0.74, 0.09, 0.03, K["RUST"], k=0.03)  # washer fins
    sc.cylinder(P0 + d * 7.5, d, 0.6, 0.45, 0.06, K["SCRAP_DK"], k=0.04)  # tin-can brake
    sc.cylinder(P0 + d * 7.9, d, 0.25, 0.3, 0.02, None, op="s", k=0.02)
    for s_ in (-1, 1):
        sc.sphere(P0 + d * 7.5 + v * s_ * 0.6, 0.18, None, op="s", k=0.02)
    sc.capsule(P0 + d * 2.1 - u * 0.4, P0 + d * 3.0 - u * 0.4, 0.42, None, K["WOOD"], k=0.06)  # handguard block
    sc.chain([P0 + d * 0.3 + u * 0.95, P0 + d * 0.6 + u * 1.55, P0 + d * 1.5 + u * 1.55, P0 + d * 1.8 + u * 0.95],
             [0.13] * 4, K["CHROME"], k=0.03)  # door-handle carry handle
    for s_ in (-0.3, 0.3):  # fork sight
        sc.capsule(P0 + d * 6.6 + u * 0.3, P0 + d * 6.6 + u * 0.9 + v * s_, 0.08, None, K["CHROME"], k=0.02)
    can = P0 + d * 1.0 - v * 1.25 - u * 0.35  # ammo can hung on the left, belt looping up into the receiver
    sc.box(can, (0.5, 0.85, 0.75), 0.08, "#5e6a3e", axes=ax, k=0.05)
    sc.box(can + u * 0.78, (0.52, 0.87, 0.07), 0.03, K["SCRAP_DK"], axes=ax, k=0.02)
    sc.capsule(can + v * 0.5, P0 + d * 1.0 - v * 0.7, 0.2, None, K["SCRAP_DK"], k=0.05)  # bracket
    sc.chain([can + u * 0.8, can + u * 1.2 + v * 0.4, P0 + d * 1.0 - v * 0.7 + u * 0.5], [0.22] * 3, K["BRASS"],
             k=0.06, mat="metal")


def _chest_belt(sc, f, top, bot, K):
    """A belt of rounds slung diagonally across the chest, laid on the body's surface; returns its points."""
    pts = []
    for t in np.linspace(0, 1, 9):
        x, z = top[0] + (bot[0] - top[0]) * t, top[1] + (bot[1] - top[1]) * t
        q = sc.surface(f.t(x, -6, z), mr.rot(f, (0, 1, 0)))
        pts.append((q if q is not None else f.t(x, -1.8, z)) + mr.rot(f, (0, 0.05, 0)))
    sc.chain(pts, [0.24] * len(pts), K["LEATHER_DK"], k=0.08)
    out = mr.rot(f, (0, -1, 0))
    for a, b in zip(pts[:-1], pts[1:]):
        for t in (0.25, 0.75):
            p = a + (b - a) * t
            o = unit(np.cross(unit(b - a), out))
            sc.capsule(p - o * 0.4 + out * 0.12, p + o * 0.4 + out * 0.12, 0.15, 0.1, K["BRASS"], k=0.02, mat="metal")
    return pts


def rd_gunner(sc):
    """A hulking raider hip-firing a belt-fed scrap machine gun, leaning back into the recoil, two belts of rounds
    crossed over his leather vest, a tyre on his shoulder, goggles down, muzzle flashing, spent cases tumbling."""
    K = rd.K
    f = rd.raider(sc, 34, "#9a6a48", legs=mr.BRACED, build="heavy", drop=0.9, lean=-0.18, twist=-0.3,
                  head_tilt=-0.1, head_turn=0.1)
    magic_materials(sc)
    sc.material("glow", mr.M["GLOW"])
    f.trousers(K["LEATHER_DK"], thick=0.26)
    f.boots(K["LEATHER"], height=0.5, cuff=K["SCRAP"])
    f.torso()
    f.shirt(K["LEATHER"], thick=0.2, noise=(0.04, 4, 0))
    f.belt(17.3, K["LEATHER_DK"], K["CHROME"], thick=0.5)
    _chest_belt(sc, f, (2.5, 24.2), (-2.3, 17.9), K)
    _chest_belt(sc, f, (-2.5, 24.2), (2.3, 17.9), K)
    P0, d, u = mr.hip_ready(f, pitch=0.05)
    P0 = P0 + mr.rot(f, (0.4, 0.4, 0.3))
    hold(f, P0, d, u, fore=2.5, poleR=(-1, 0.6, -0.6), poleL=(0.6, 0.2, -1), scale=RD_MG_S)
    rd.tyre_pauldron(sc, f, L)
    rd.wraps(sc, f, R, K["LEATHER"])
    rd.wraps(sc, f, L, K["LEATHER"])
    with grip_scaled(sc, P0, d, u, RD_MG_S):
        _scrap_mg(sc, P0, d, u)
    dd, uu, vv = frame(d, u)
    G = P0 - unit(uu - dd * 0.25) * 0.85
    S = _S(G, RD_MG_S)
    mr.muzzle_flash(sc, S(P0 + dd * 8.1), dd, 34)
    cases = [S(P0 + dd * 0.9 + vv * 0.8) + mr.rot(f, (0.3 * i, 0.2 * i, -0.8 * i)) for i in range(5)]
    sc.chain(cases, [0.09] * 5, "#c8a050", k=0.02, mat="metal")  # spent cases tumbling out, linked so none floats
    for p in cases[1:]:
        sc.capsule(p, p + (0.3, 0.1, -0.2), 0.13, None, K["BRASS"], k=0.02, mat="metal")
    f.head()
    f.brows("#1a1210", 1.3)
    f.beard("short", "#1a1210")
    rd.goggles(sc, f, on_eyes=True)
    rd.mohawk(sc, f, "#c83a2a", 1.1)
    return f


# ---------------------------------------------------------------- fae: repeating thorn-gun
def fae_gunner(sc):
    """A fern soldier hip-firing a heavy repeating thorn-gun: three hollow reed barrels bound with vine on a cedar
    body, a pinecone hopper on top, a bramble belt feeding it from a cask on her back; thorns leave the muzzles on
    trails of amber light."""
    f = fae.fern_soldier(sc, 35, mr.BRACED, drop=1.0, lean=-0.12, twist=-0.45, head_turn=-0.2, head_tilt=0.0,
                         build="avg")
    sc.material("satin", "#a8a060")
    P0, d, u = mr.hip_ready(f, pitch=0.04)
    P0, H = fae.big_hold(f, P0, d, u, fore=2.6, poleR=(-1, 0.3, -0.8), shift=1.6)
    big = lambda p: H + (p - H) * fae.HEROIC  # noqa: E731
    dd, uu, vv = frame(d, u)
    REED = "#a8a060"
    with sc.scaled(fae.HEROIC, pivot=H):
        sc.capsule(P0 - dd * 2.2 - uu * 0.35, P0 + dd * 1.6, 0.42, 0.4, fae.CEDAR_DK, k=0.1, noise=(0.03, 7, 1))
        sc.capsule(P0 - uu * 0.2, P0 - uu * 1.2 - dd * 0.1, 0.22, 0.2, fae.BARK_LT, k=0.05)  # grip
        sc.capsule(P0 + dd * 1.9 - uu * 0.2, P0 + dd * 3.2 - uu * 0.2, 0.36, None, fae.CEDAR, k=0.06)  # fore-stock
        ends = []
        for a in (0.0, 2.1, 4.2):
            o = (uu * np.cos(a) + vv * np.sin(a)) * 0.36
            sc.capsule(P0 + dd * 1.2 + o, P0 + dd * 6.4 + o, 0.25, None, REED, k=0.04)
            for t in (2.6, 4.0, 5.4):
                sc.torus(P0 + dd * t + o, dd, 0.26, 0.06, colour=shade(REED, 0.8), k=0.02)
            sc.cylinder(P0 + dd * 6.5 + o, dd, 0.12, 0.2, 0.02, None, op="s", k=0.02)
            ends.append(P0 + dd * 6.5 + o)
        for t in (3.3, 5.8):
            sc.torus(P0 + dd * t, dd, 0.64, 0.12, colour=fae.MOSS, k=0.04)
        fae.pinecone(sc, P0 + dd * 0.5 + uu * 1.3, uu, 0.95)  # hopper
        sc.capsule(P0 + dd * 0.5 + uu * 0.3, P0 + dd * 0.5 + uu * 0.8, 0.4, None, fae.BARK, k=0.08)
    hose0 = fae.bramble_tank(sc, f)  # bramble belt from the cask round into the gun's left side
    feed = big(P0 + dd * 0.6 - vv * 0.45)
    pts = [hose0, hose0 + fae.rot(f, (0.6, -0.4, -2.2)), (hose0 + feed) / 2 + np.array([0, 0, -1.2]), feed]
    sc.chain(pts, [0.24] * 4, fae.BRAMBLE, k=0.06)
    for i in range(1, 9):
        t = i / 9 * 3
        j = min(int(t), 2)
        p = pts[j] + (pts[j + 1] - pts[j]) * (t - j)
        o = unit(np.cross(unit(pts[j + 1] - pts[j]), (0, 0, 1)) + np.array([0, 0, 0.5]))
        sc.capsule(p + o * 0.15, p + o * 0.6, 0.11, 0.04, fae.THORN, k=0.02)
    for k_, e in enumerate(ends):  # thorns leaving the muzzles on amber trails
        e = big(e)
        ln = 2.2 + 0.7 * k_
        sc.capsule(e, e + dd * ln, 0.22, 0.13, fae.AMBER, k=0.04, mat="glow")
        sc.capsule(e + dd * (ln - 0.2), e + dd * (ln + 1.3), 0.3, 0.05, fae.THORN, k=0.04)
    with sc.dense(1.2):
        thrust_rays(sc, big(P0 + dd * 6.6), dd, fae.AMBER, count=7, length=1.8, spread=0.8, rad=0.13, seed=35,
                    r_in=0.2)
    fae.finish(sc, f, 35)
    return f


# ---------------------------------------------------------------- Marines: recoilless launcher
MR_TUBE_S = 1.35


def _mr_launcher(sc, P0, d, u):
    """Recoilless launcher: a fat olive tube with rubber-capped flared ends, a round showing in the muzzle, an
    optic with the red eye on the left, polymer grips and a shoulder pad."""
    M = mr.M
    d, u, v = frame(d, u)
    T = P0 + u * 1.05
    g = unit(u - d * 0.25)
    O = "#4e5636"
    sc.capsule(T - d * 4.6, T + d * 4.3, 0.64, None, O, k=0.05, sharp=1.0)
    for e, s_ in ((4.5, 1), (-4.7, -1)):
        sc.cylinder(T + d * e, d, 0.8, 0.32, 0.08, M["BLACK"], k=0.06)
        sc.cylinder(T + d * (e + s_ * 0.3), d, 0.55, 0.5, 0.05, None, op="s", k=0.03)
    sc.sphere(T + d * 4.35, 0.46, "#5a5a48", k=0.05)  # the round's nose in the bore
    for t in (-2.4, 1.8):
        sc.torus(T + d * t, d, 0.66, 0.09, colour=M["TAN"], k=0.02)
    sc.box(T - d * 1.2 - u * 0.72, (0.32, 1.0, 0.18), 0.1, M["POLY"], axes=(v, d), k=0.06)  # shoulder pad
    sc.capsule(P0 + u * 0.35, P0 - g * 0.85, 0.25, 0.23, M["POLY"], k=0.06)
    sc.capsule(P0 + d * 2.2 + u * 0.45, P0 + d * 2.2 - u * 0.4, 0.23, 0.21, M["POLY"], k=0.06)
    sc.box(T + d * 0.6 - v * 0.82 + u * 0.25, (0.24, 0.7, 0.3), 0.08, M["ARMOR"], axes=(v, d), k=0.04)  # optic
    sc.sphere(T + d * 1.32 - v * 0.82 + u * 0.25, 0.17, M["LENS"], k=0.02, mat="glow")
    sc.capsule(T - d * 3.0 + u * 0.6, T + d * 2.8 + u * 0.6, 0.08, None, M["WEB"], k=0.03)  # sling


def mr_rocket(sc):
    """A Marine braced wide under a recoilless launcher on his right shoulder, twisted into the shot, spare rounds
    strapped on his pack."""
    M = mr.M
    f = mr.marine(sc, 36, mr.BRACED, drop=0.8, lean=0.08, twist=-0.45, head_tilt=0.1, build="muscular")
    magic_materials(sc)
    d = mr.aim_dir(f.twist, 0.06)
    u = np.array([0, 0, 1.0])
    P0 = f.J["shoulderR"] + mr.rot(f, (0.25, -2.4, 0.6))
    hold(f, P0, d, u, fore=2.2, poleR=(-1, 0.2, -0.8), poleL=(1, 0.2, -1), scale=MR_TUBE_S)
    with grip_scaled(sc, P0, d, u, MR_TUBE_S):
        _mr_launcher(sc, P0, d, u)
    mr.finish(sc, f, 36, armour_kw=dict(elbows=True), web_kw=dict(pouches=2, pack=True))
    b = f.t(0, 2.9, 21.2)
    for x in (-1.0, 1.0):  # two spare rounds strapped upright on the pack
        lo, hi = b + mr.rot(f, (x, 1.1, -1.6)), b + mr.rot(f, (x * 1.1, 1.3, 3.0))
        sc.capsule(lo, hi, 0.5, 0.5, "#4e5636", k=0.05)
        sc.capsule(hi, hi + unit(hi - lo) * 1.1, 0.5, 0.12, "#5a5a48", k=0.06)
    sc.capsule(b + mr.rot(f, (-1.6, 1.4, 1.0)), b + mr.rot(f, (1.6, 1.4, 1.0)), 0.13, None, M["WEB"], k=0.04)
    return f


# ---------------------------------------------------------------- Cult: reliquary launcher
CT_TUBE_S = 1.35


def _ct_launcher(sc, P0, d, u):
    """Reliquary launcher: a brass tube hooped with filigree bands, a flared horn mouth with a bone-white warhead
    bearing the red eye, a glass-fronted relic box with a finger bone on the left flank, a candle and a wax seal
    with prayer strips on top, iron and wood grips."""
    C = ct.C
    d, u, v = frame(d, u)
    T = P0 + u * 1.05
    g = unit(u - d * 0.25)
    sc.capsule(T - d * 4.4, T + d * 3.6, 0.62, None, C["BRASS"], k=0.05, sharp=1.0)
    for t in np.linspace(-3.6, 2.8, 5):
        sc.torus(T + d * t, d, 0.64, 0.1, colour=C["BRASS_DK"], k=0.02, sharp=1.0)
        for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
            sc.sphere(T + d * (t + 0.35) + (u * np.cos(a) + v * np.sin(a)) * 0.62, 0.09, C["BRASS_DK"], k=0.02)
    sc.cylinder(T + d * 4.0, d, 0.95, 0.42, 0.1, C["BRASS"], k=0.1)  # horn mouth
    sc.cylinder(T + d * 4.3, d, 0.68, 0.3, 0.04, None, op="s", k=0.03)
    sc.cylinder(T - d * 4.55, d, 0.82, 0.2, 0.06, C["IRON"], k=0.05)
    sc.cylinder(T - d * 4.7, d, 0.48, 0.3, 0.03, None, op="s", k=0.03)
    wh = T + d * 4.2
    sc.sphere(wh, 0.58, C["MASK"], k=0.06)  # warhead in the mouth
    sc.capsule(wh, wh + d * 1.2, 0.58, 0.16, C["MASK"], k=0.08)
    sc.ellipsoid(wh + d * 0.55 + u * 0.4, (0.22, 0.08, 0.13), C["SIGIL"], axes=(v, d), k=0.01, mat="glow")
    sc.torus(wh + d * 0.15, d, 0.6, 0.08, colour=C["SEAL"], k=0.02)
    rb = T + d * 0.4 - v * 0.9  # relic box on the left flank
    sc.box(rb, (0.3, 0.85, 0.55), 0.08, C["ROBE_DK"], axes=(v, d), k=0.05)
    sc.box(rb - v * 0.28, (0.05, 0.62, 0.38), 0.03, "#2a3438", axes=(v, d), k=0.02, mat="gloss")
    sc.capsule(rb - v * 0.36 - d * 0.35, rb - v * 0.36 + d * 0.35, 0.09, None, C["MASK"], k=0.02)  # finger bone
    for t in (-0.85, 0.85):
        sc.box(rb + d * t, (0.34, 0.07, 0.6), 0.02, C["BRASS"], axes=(v, d), k=0.02)
    cp = T - d * 1.2 + u * 0.6  # candle on top
    sc.cylinder(cp, u, 0.4, 0.06, 0.03, C["BRASS"], k=0.03)
    sc.cylinder(cp + u * 0.55, u, 0.24, 0.5, 0.06, C["WAX"], k=0.06)
    ct.candle_flame(sc, cp + u * 1.1, 0.8)
    sp = T + d * 1.6 + u * 0.6  # wax seal and prayer strips hanging over the side
    sc.cylinder(sp, u, 0.38, 0.1, 0.06, C["SEAL"], k=0.05, noise=(0.03, 6, 0))
    for s_ in (-0.2, 0.2):
        a_ = sp + d * s_ + v * 0.3
        sc.chain([a_, a_ + v * 0.45 - u * 0.25, a_ + v * 0.72 - u * 1.0], [0.1, 0.1, 0.1], C["PARCH"], k=0.03)
    sc.capsule(P0 + u * 0.35, P0 - g * 0.85, 0.25, 0.23, lg.C["WOOD"], k=0.06)
    sc.capsule(P0 + d * 2.2 + u * 0.45, P0 + d * 2.2 - u * 0.4, 0.23, 0.21, lg.C["WOOD"], k=0.06)
    sc.box(T - d * 1.4 - u * 0.7, (0.3, 0.9, 0.18), 0.1, C["IRON"], axes=(v, d), k=0.05)  # shoulder rest


def ct_rocket(sc):
    """A cultist bearing a brass reliquary launcher on her shoulder, braced and twisted into the shot, a coffer of
    blessed rockets with bone-white warheads on her back."""
    C = ct.C
    f = ct.cultist(sc, 37, mr.BRACED, drop=0.8, lean=0.06, twist=-0.45, head_tilt=0.1, female=True)
    magic_materials(sc)
    d = mr.aim_dir(f.twist, 0.06)
    u = np.array([0, 0, 1.0])
    P0 = f.J["shoulderR"] + mr.rot(f, (0.25, -2.4, 0.6))
    hold(f, P0, d, u, fore=2.2, poleR=(-1, 0.2, -0.8), poleL=(1, 0.2, -1), scale=CT_TUBE_S)
    with grip_scaled(sc, P0, d, u, CT_TUBE_S):
        _ct_launcher(sc, P0, d, u)
    b = f.t(0, 2.7, 20.6)  # the coffer of rockets on her back
    X, Y = mr.rot(f, (1, 0, 0)), mr.rot(f, (0, 1, 0))
    sc.box(b, (1.6, 0.8, 1.9), 0.2, C["ROBE_DK"], axes=(X, Y), k=0.15)
    for z in (-1.2, 1.2):
        sc.box(b + (0, 0, z), (1.65, 0.85, 0.1), 0.04, C["BRASS_DK"], axes=(X, Y), k=0.03)
    for x in (-0.8, 0.0, 0.8):
        top = b + X * x + Y * 0.1 + np.array([0, 0, 1.9])
        sc.capsule(top - np.array([0, 0, 0.6]), top + np.array([0, 0, 0.6]), 0.42, 0.42, C["BRASS"], k=0.05)
        sc.capsule(top + np.array([0, 0, 0.6]), top + np.array([0, 0, 1.6]), 0.42, 0.12, C["MASK"], k=0.06)
        sc.sphere(top + np.array([0, 0, 1.0]) - Y * 0.38, 0.12, C["SIGIL"], k=0.01, mat="glow")
    for sd in (R, L):
        sh = f.J["shoulder" + sd]
        sc.chain([sh + (0, -0.3, 0.6), sh + mr.rot(f, (0, 1.3, 0.3)), b + mr.rot(f, (sgn(sd) * 1.0, -0.6, 1.4))],
                 [0.15] * 3, C["ROPE"], k=0.05)
    ct.finish(sc, f)
    return f


HEAVY = {"mr_emplacement": mr_emplacement, "ct_emplacement": ct_emplacement, "fae_emplacement": fae_emplacement,
         "rd_gunner": rd_gunner, "fae_gunner": fae_gunner, "mr_rocket": mr_rocket, "ct_rocket": ct_rocket}
