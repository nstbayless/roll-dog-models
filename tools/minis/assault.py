"""Assault roles to fill the gaps in the armies: flamers, grenadiers, shotgunners and cavalry for the marines,
the cult, the fae and the raiders, each built from its own army's kit, palette and stances."""
import numpy as np

from body import R, L
from scene import unit, perp_frame, shade
from squad import place_hand, hold, anchor, AIM as SQ_AIM, WIDE as SQ_WIDE
from specialists import fire_gout, frame, star_burst, magic_materials, HOLY, HOLY_LT, FIRE_LT
from characters2 import std_material, sword, mantle
import marines as mr
import cultists as ct
import fae
import raiders as rd
import mounts as mt
from marines import M, WS, rot, hip_ready, aim_dir, muzzle_flash, BRACED, LUNGE, STRIDE, THROW
from cultists import C
from raiders import K


# ---------------------------------------------------------------- flamers
def _mr_flamer_gun(sc, P0, d, u):
    """Marine flame wand: polymer grip and stock stub, a fuel tube under a perforated heat shield, igniter."""
    d, u, v = frame(d, u)
    ax, G, GL, PO = (v, d), M["GUN"], M["GUN_LT"], M["POLY"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.24, 0.22, PO, k=0.05)                       # pistol grip
    sc.box(P0 + d * 0.2, (0.4, 1.2, 0.5), 0.12, G, axes=ax, k=0.05)                         # valve body
    sc.box(P0 - d * 1.6 - u * 0.2, (0.3, 0.7, 0.45), 0.12, PO, axes=ax, k=0.08)            # stub stock
    sc.capsule(P0 + d * 1.2, P0 + d * 4.4, 0.36, 0.3, GL, k=0.05)                         # heat shield
    for t in np.linspace(1.6, 3.9, 6):  # perforations
        for a in (0.6, 1.6, 2.6):
            n = u * np.cos(a) + v * np.sin(a)
            sc.sphere(P0 + d * t + n * 0.37, 0.09, None, op="s", k=0.01)
    sc.capsule(P0 + d * 4.3, P0 + d * 4.9, 0.22, 0.2, G, k=0.03, sharp=1.0)               # nozzle
    sc.cylinder(P0 + d * 5.0, d, 0.27, 0.12, 0.04, GL, k=0.02)
    sc.box(P0 + d * 2.6 - u * 0.75, (0.22, 0.3, 0.55), 0.1, PO, axes=(v, unit(d - u * 0.2)), k=0.05)  # fore grip
    sc.capsule(P0 + d * 4.6 - u * 0.35, P0 + d * 4.9 - u * 0.35, 0.12, None, G, k=0.02)   # igniter
    sc.sphere(P0 + d * 5.0 - u * 0.35, 0.13, M["GLOW"], k=0.02, mat="glow")


def mr_flamer(sc):
    """Marine flamer braced against the recoil of a long roll of fire from the hip; twin fuel tanks and a
    pressure bottle on the back, hose looped round the hip to the wand."""
    f = mr.marine(sc, 20, BRACED, drop=1.0, lean=0.12, twist=-0.45, head_turn=-0.1, head_tilt=0.05)
    magic_materials(sc)
    P0, d, u = hip_ready(f, pitch=-0.14)
    P0 = P0 + rot(f, (0.2, 0.0, 0.7))
    hold(f, P0, d, u, fore=2.6 * WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
    with sc.scaled(WS, pivot=P0):
        _mr_flamer_gun(sc, P0, d, u)
    d_, u_, _ = frame(d, u)
    fire_gout(sc, P0 + d_ * 5.1 * WS, d_, u_, length=6.5, r1=1.7, seed=20)
    mr.finish(sc, f, 20, armour_kw=dict(elbows=True), web_kw=dict(pouches=2, canteen=False))
    ex, ey = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    for x in (-1.05, 1.05):  # twin fuel tanks, banded, with a pressure bottle between them
        sc.capsule(f.t(x, 3.0, 17.6), f.t(x, 3.0, 22.4), 1.05, None, M["ARMOR_LT"], k=0.15, sharp=0.95)
        for z in (18.6, 21.4):
            sc.torus(f.t(x, 3.0, z), (0, 0, 1), 1.08, 0.1, colour=M["BLACK"], k=0.03)
        sc.cylinder(f.t(x, 3.0, 23.5), (0, 0, 1), 0.38, 0.3, 0.06, M["GUN_LT"], k=0.04)
        sc.box(f.t(x, 3.0, 20.0) + ey * 1.0, (0.5, 0.05, 0.3), 0.03, "#a8281e", axes=(ex, ey), k=0.02)  # stencil
    sc.capsule(f.t(0, 3.9, 18.4), f.t(0, 3.9, 22.0), 0.55, None, M["OLIVE"], k=0.15)
    sc.cylinder(f.t(0, 3.9, 22.7), (0, 0, 1), 0.3, 0.4, 0.05, M["BRASS"], k=0.03)
    sc.chain([f.t(-1.05, 3.0, 17.0), f.t(-2.2, 2.2, 16.0), f.t(-2.9, 0.2, 15.6),
              P0 - d_ * 1.6 * WS - u_ * 0.5, P0 - d_ * 1.2 * WS - u_ * 0.1], [0.2] * 5, M["BLACK"], k=0.12)
    return f


def holy_gout(sc, tip, d, u, length=4.6, r1=1.3, seed=0):
    """A roll of golden holy fire: white-gold core, amber shell, licks curling up, embers trailing."""
    rng = np.random.default_rng(seed)
    for i in range(9):
        t = i / 8
        p = tip + d * length * t + u * (0.8 * t * t) + rng.normal(0, 0.16, 3) * t
        r = 0.3 + (r1 - 0.3) * t ** 0.8
        sc.sphere(p, r, HOLY_LT if i < 3 else HOLY, k=0.35, sharp=0.5, mat="glow", noise=(0.08, 3, 1))
    for j in range(5):
        a = rng.uniform(0.35, 0.95)
        p = tip + d * length * a + u * 0.8 * a * a
        sc.capsule(p, p + u * rng.uniform(1.0, 1.7) + d * 0.5 + rng.normal(0, 0.35, 3) * (1, 0, 0), 0.38, 0.08,
                   C["FLAME"], k=0.2, sharp=0.5, mat="glow")


def _thurible_gun(sc, P0, d, u):
    """A brass thurible on a long wand: wooden grip, ribbed brass tube, a pierced censer ball at the mouth with a
    flared lip, a little eye sigil on top, chains swinging from the ball."""
    d, u, v = frame(d, u)
    W = "#4a2e1e"
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.24, 0.22, W, k=0.05)
    sc.capsule(P0 - d * 1.4, P0 + d * 3.0, 0.24, 0.22, C["BRASS_DK"], k=0.05)
    sc.sphere(P0 - d * 1.5, 0.36, C["BRASS"], k=0.05)
    for t in (0.6, 1.4, 2.2):
        sc.torus(P0 + d * t, d, 0.26, 0.08, colour=C["BRASS"], k=0.02)
    sc.capsule(P0 + d * 1.6 - u * 0.3, P0 + d * 1.6 - u * 0.9, 0.2, 0.18, W, k=0.04)    # fore grip
    c = P0 + d * 3.8
    sc.ellipsoid(c, (0.85, 0.85, 1.0), C["BRASS"], axes=(u, v), k=0.1)                  # censer ball
    for a in np.linspace(0, 2 * np.pi, 7, endpoint=False):
        n = u * np.cos(a) + v * np.sin(a)
        sc.sphere(c + n * 0.85 + d * 0.15, 0.16, None, op="s", k=0.02)
    sc.cylinder(c + d * 1.0, d, 0.6, 0.15, 0.05, C["BRASS_DK"], k=0.04)                    # flared lip
    sc.sphere(c + u * 0.85 - d * 0.1, 0.2, C["SIGIL"], k=0.02, mat="glow")
    for a in (1.2, -1.2):  # dangling chains
        n = unit(u * 0.3 + v * np.sin(a))
        sc.chain([c + n * 0.8, c + n * 0.9 - u * 0.7 - d * 0.1, c + n * 0.8 - u * 1.4 - d * 0.3], [0.06] * 3,
                 C["BRASS_DK"], k=0.02)


def ct_flamer(sc):
    """Censer-flamer of the cult: a brass thurible on a long wand pouring golden holy fire, fed from a brass urn
    on the back crowned with candles."""
    f = ct.cultist(sc, 20, BRACED, drop=1.0, lean=0.1, twist=-0.5, head_turn=-0.1, build="muscular")
    magic_materials(sc)
    P0, d, u = hip_ready(f, pitch=-0.04)
    P0 = P0 + rot(f, (0.2, 0.0, 0.8))
    hold(f, P0, d, u, fore=1.6 * WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
    with sc.scaled(WS, pivot=P0):
        _thurible_gun(sc, P0, d, u)
    d_, u_, _ = frame(d, u)
    holy_gout(sc, P0 + d_ * 4.7 * WS, d_, u_, length=6.2, r1=1.6, seed=21)
    ct.finish(sc, f, flare=0.3)
    c = f.t(0, 3.4, 20.4)  # brass urn on the back
    sc.ellipsoid(c, (1.55, 1.25, 2.0), C["BRASS"], k=0.3)
    sc.torus(c + (0, 0, 0.4), (0, 0, 1), 1.55, 0.12, colour=C["BRASS_DK"], k=0.04)
    sc.cylinder(c + (0, 0, 2.05), (0, 0, 1), 0.95, 0.25, 0.1, C["BRASS_DK"], k=0.08)    # lid
    sc.sphere(c + rot(f, (0, 1.2, 0.5)), 0.3, C["SIGIL"], k=0.03, mat="glow")
    for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):  # candles on the lid
        p = c + (0.6 * np.cos(a + 0.4), 0.6 * np.sin(a + 0.4), 2.25)
        h = 0.5 + 0.35 * ((a * 3) % 1)
        sc.cylinder(p + (0, 0, h / 2), (0, 0, 1), 0.17, h / 2, 0.05, C["WAX"], k=0.05)
        ct.candle_flame(sc, p + (0, 0, h), 0.75)
    for sd in (R, L):  # straps
        sh = f.J["shoulder" + sd]
        sc.chain([sh + (0, -0.2, 0.7), sh + rot(f, (0, 1.4, 0.3)), c + rot(f, ((1 if sd == L else -1) * 1.1, -0.8, 1.2))],
                 [0.15] * 3, C["ROPE"], k=0.05)
    sc.chain([c + rot(f, (-0.8, 0.0, -1.8)), f.t(-2.4, 2.0, 16.2), f.t(-3.0, 0.0, 15.8),
              P0 - d_ * 1.3 * WS - u_ * 0.4, P0 - d_ * 1.3 * WS], [0.18] * 5, C["BRASS_DK"], k=0.12)
    return f


# ---------------------------------------------------------------- grenadiers
def pipe_bomb(sc, c, s_, length=2.4, r=0.42, fuse=True):
    """Steel pipe capped at both ends, a band of tape, a lit fuse fizzing out of one cap."""
    s_ = unit(s_)
    a, b = c - s_ * length / 2, c + s_ * length / 2
    sc.capsule(a, b, r, None, K["SCRAP_DK"], k=0.04, sharp=0.95)
    for p in (a, b):
        sc.cylinder(p, s_, r + 0.1, 0.22, 0.06, K["SCRAP"], k=0.03)
    sc.torus(c, s_, r + 0.02, 0.12, Rv=r + 0.02, colour="#8a7a4a", k=0.02)
    if fuse:
        u, v = perp_frame(s_)
        pts = [b + s_ * 0.2, b + s_ * 0.6 + u * 0.3, b + s_ * 0.9 + u * 0.1 + v * 0.3]
        sc.chain(pts, [0.07] * 3, K["CLOTH"], k=0.02)
        star_burst(sc, pts[-1], K["FIRE"], count=8, r_in=0.05, r_out=0.7, rad=0.07, seed=4, min_z=-1.0)
        sc.sphere(pts[-1], 0.18, FIRE_LT, k=0.03, mat="glow")


def rd_grenadier(sc):
    """Raider bomber wound up to hurl a lit pipe bomb, the other arm flung out to aim; pipe bombs in a chest
    bandolier, a rack of molotovs on the hip, a spiked tyre pauldron and goggles down."""
    SKIN = "#9a6a4a"
    f = rd.raider(sc, 22, SKIN, legs=SQ_AIM, build="muscular", lean=-0.12, twist=-0.15,
                  head_turn=0.4, head_tilt=-0.08)
    magic_materials(sc)
    f.trousers("#4a4636", thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.6, cuff=K["SCRAP"])
    f.torso()
    f.shirt("#3e3c36", thick=0.2, to_hips=True, noise=(0.04, 4, 0))
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.2, lapel=rd.CLUB)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.36)
    # chest bandolier of pipe bombs, probed onto the front
    sc.torus(f.t(0, 0.2, 20.8), unit((-0.6, 0.02, 0.8)), 2.95, 0.22, Rv=1.95, colour=K["LEATHER"], k=0.06)
    fw = rot(f, (0, -1, 0))
    for i in range(3):
        q = sc.surface(f.t(-1.5 + 1.1 * i, -6, 19.4 + 0.9 * i), fw)
        if q is not None:
            pipe_bomb(sc, q - fw * 0.3, unit(rot(f, (0.6, 0, 0.8))), length=1.7, r=0.36, fuse=False)
    for x in (1.6, 2.3):  # molotov rack on the left hip
        p = f.t(x, -1.0 + 0.5 * (x - 1.6), 15.9)
        sc.capsule(p, p + (0, 0, 1.4), 0.38, 0.36, "#3e5a3a", k=0.06, mat="gloss")
        sc.capsule(p + (0, 0, 1.4), p + (0, 0, 2.2), 0.15, 0.12, "#3e5a3a", k=0.03, mat="gloss")
        sc.capsule(p + (0, 0, 2.1), p + (0.1, 0, 2.7), 0.16, 0.08, K["CLOTH"], k=0.04)
        sc.torus(p + (0, 0, 0.7), (0, 0, 1), 0.42, 0.08, colour=K["LEATHER_DK"], k=0.02)
    place_hand(f, R, anchor(f, -0.6, 2.0, 3.2), (0, 0.3, 1), (1, 0, 0), pole=(-1, 0.6, -0.5))
    place_hand(f, L, f.J["shoulderL"] + (0.6, -5.6, 1.6), (0.1, -1, 0.35), (0, 0, -1), "open", pole=(1, 0, -0.6))
    rd.tyre_pauldron(sc, f, L, spikes=True)
    rd.wraps(sc, f, R)
    rd.spiked_band(sc, f, L, K["LEATHER_DK"], at=0.3, n=5)
    g, s_ = f.J["gripR"], unit(f.J["gripaxisR"])
    pipe_bomb(sc, g + s_ * 0.2, s_, length=2.6, r=0.45)
    rd.spiked_collar(sc, f, spikes=6)
    f.head()
    f.brows("#1a1210", 1.1)
    f.beard("short", "#2a1a12")
    rd.mohawk(sc, f, "#2a1a12", 1.1)
    rd.war_paint(sc, f, "#c8a02a")
    rd.goggles(sc, f, on_eyes=True)
    return f


def reliquary(sc, c, up, s=1.0, wick=True):
    """Brass reliquary egg: banded shell, glowing slit windows on the relic inside, a capped candle-stub fuse."""
    up = unit(up)
    u, v = perp_frame(up)
    sc.ellipsoid(c, (0.62 * s, 0.62 * s, 0.82 * s), C["BRASS"], axes=(u, v), k=0.08)
    sc.torus(c, up, 0.62 * s, 0.08 * s, colour=C["BRASS_DK"], k=0.02)
    for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):  # windows
        n = u * np.cos(a) + v * np.sin(a)
        sc.box(c + n * 0.55 * s + up * 0.3 * s, (0.1 * s, 0.1 * s, 0.25 * s), 0.04 * s, HOLY,
               axes=(np.cross(up, n), n), k=0.02, mat="glow")
    sc.cylinder(c + up * 0.85 * s, up, 0.22 * s, 0.12 * s, 0.03, C["BRASS_DK"], k=0.03)
    if wick:
        sc.cylinder(c + up * 1.15 * s, up, 0.14 * s, 0.22 * s, 0.03, C["WAX"], k=0.03)
        ct.candle_flame(sc, c + up * 1.35 * s, 0.8 * s)


def ct_grenadier(sc):
    """Cult bomber bowling a brass reliquary underarm, the candle fuse lit and incense pouring from the vents;
    more reliquaries on a rope bandolier."""
    f = ct.cultist(sc, 21, STRIDE, drop=1.2, lean=0.25, twist=0.35, head_turn=-0.3, head_tilt=0.1)
    magic_materials(sc)
    sh = f.J["shoulderR"]
    fwd = unit((0.05, -0.9, -0.4))
    palm = unit(np.cross(fwd, (1, 0, 0)))
    place_hand(f, R, sh + rot(f, (-0.4, -4.6, -2.2)), fwd, palm, "fist", pole=(-1, 0.6, -0.2))
    # a flintlock pistol held out low and forward in the left hand, covering the throw
    pd = unit(rot(f, (0.35, -1, -0.12)))
    pg = f.J["shoulderL"] + rot(f, (1.9, -3.6, -3.4))
    ct.grip_on(f, L, pg, unit(np.array([0, 0, -1.0]) + pd * 0.35), rot(f, (-1, 0, 0)), pole=(1, 0.4, -0.7))
    ct.flintlock(sc, f.J["gripL"], pd, s=2.2)
    g = f.J["gripR"]
    e = g + palm * 0.3 + fwd * 0.5 + np.array([0, 0, 0.5])
    reliquary(sc, e, (0, 0, 1), s=1.4)
    top = e + np.array([0, 0, 1.4 * 1.4])
    pts, p = [top], top.copy()  # incense curling up from the lit fuse
    for i in range(4):
        p = p + np.array([0.35 * np.sin(i * 1.7), -0.3, 0.7])
        pts.append(p.copy())
    sc.chain(pts, [0.12, 0.25, 0.35, 0.45, 0.4], "#8a8480", k=0.3, noise=(0.08, 3, 0))
    ct.finish(sc, f, flare=0.3)
    sc.torus(f.t(0, 0.2, 20.8), unit((0.6, 0.02, 0.8)), 2.95, 0.2, Rv=1.95, colour=C["ROPE"], k=0.06)
    fw = rot(f, (0, -1, 0))
    for i in range(3):
        q = sc.surface(f.t(1.5 - 1.1 * i, -6, 19.4 + 0.9 * i), fw)
        if q is not None:
            reliquary(sc, q - fw * 0.3, (0, 0, 1), s=0.7, wick=False)
    return f


def puffball(sc, c, s=1.0, seed=0):
    """A ripe puffball: a pale leathery ball with a darker cracked crown and a glowing spore puff leaking out."""
    rng = np.random.default_rng(seed)
    sc.ellipsoid(c, (0.8 * s, 0.8 * s, 0.72 * s), "#e2d6b4", k=0.1, noise=(0.03, 6, 0))
    sc.ellipsoid(c + (0, 0, 0.35 * s), (0.6 * s, 0.6 * s, 0.4 * s), "#b89a6a", k=0.2, noise=(0.05, 8, 1))
    for _ in range(9):
        a, z = rng.uniform(0, 2 * np.pi), rng.uniform(-0.3, 0.5)
        n = unit(np.array([np.cos(a), np.sin(a), z]))
        sc.sphere(c + n * 0.78 * s, 0.09 * s, "#a08a5a", k=0.03)
    return c + (0, 0, 0.72 * s)


def spore_puff(sc, p, seed=0):
    rng = np.random.default_rng(seed)
    """A small cloud of glowing spores puffing up out of a cracked crown: lumpy, with motes on short threads."""
    pts, q = [p], p.copy()
    for i in range(3):
        q = q + np.array([rng.uniform(-0.2, 0.2), 0.25, 0.45])
        pts.append(q.copy())
    for i, q in enumerate(pts[1:], 1):
        for _ in range(3):
            o = unit(rng.normal(0, 1, 3)) * 0.35 * i ** 0.5
            sc.sphere(q + o, 0.28 + 0.06 * i, "#e8e08a", k=0.25, mat="glow")
    sc.chain(pts, [0.2, 0.32, 0.4, 0.42], "#e8e08a", k=0.25, mat="glow")
    for q in pts[1:]:
        o = unit(rng.normal(0, 1, 3)) * 0.9
        sc.capsule(q, q + o, 0.05, None, "#e8e08a", k=0.03, mat="glow")
        sc.sphere(q + o, 0.12, fae.AMBER, k=0.03, mat="glow")


def spiky_pod(sc, c, s=1.0):
    """A conker-like seed pod: green husk with short spines."""
    sc.sphere(c, 0.55 * s, "#6a8a3a", k=0.05)
    for i in range(14):
        z = 1 - 2 * (i + 0.5) / 14
        r = np.sqrt(1 - z * z)
        n = np.array([r * np.cos(2.4 * i), r * np.sin(2.4 * i), z])
        sc.capsule(c + n * 0.45 * s, c + n * 0.85 * s, 0.07 * s, 0.02, "#8aa04a", k=0.02)


def fae_grenadier(sc):
    """Fern soldier wound up to throw a ripe puffball bomb, spores already leaking glowing from its crown; a vine
    bandolier of spiny seed pods across the chest."""
    f = fae.fern_soldier(sc, 22, THROW, drop=1.0, lean=-0.12, twist=-0.8, head_turn=0.65, head_tilt=-0.05)
    sc.material("glow", "#e8e08a")
    sh = f.J["shoulderR"]
    place_hand(f, R, sh + np.array([0.4, 2.8, 2.9]), (0, -0.3, 1), (0, -1, 0), "fist", pole=(-0.6, 1, -0.6))
    place_hand(f, L, f.J["shoulderL"] + np.array([-0.6, -5.8, 1.6]), (-0.1, -1, 0.15), (0, 0, -1), "open",
               pole=(1, 0, -1))
    g = f.J["gripR"]
    top = puffball(sc, g + (0, -0.1, 0.95), s=1.8, seed=22)
    spore_puff(sc, top, seed=22)
    fae.finish(sc, f, 22)
    for sx, y in ((-1, -0.6), (1, -0.4), (1, 0.8)):  # spiny pods hung from the belt on vine stalks
        top = f.t(sx * 2.0, y, 17.2)
        c = f.t(sx * 2.45, y - 0.3, 15.9)
        sc.capsule(top, c, 0.1, None, fae.MOSS, k=0.04)
        spiky_pod(sc, c, s=1.1)
    # extra wisps of nightgown, mostly streaming off her right side and the throwing arm
    rng = np.random.default_rng(122)
    gauze = fae.gauze
    G = (fae.GAUZE, fae.GAUZE_MD, fae.GAUZE_DK)
    back = unit(rot(f, (0.3, 1.0, -0.2)))
    wind = rot(f, (-0.2, 0.8, 0.1))
    el, wr, shR = f.J["elbowR"], f.J["wristR"], f.J["shoulderR"]
    for i, (a, b_) in enumerate(((shR, el), (el, wr))):
        for t in (0.3, 0.7):
            top = a + (b_ - a) * t
            gauze(sc, top, (0, 0, -1), unit(b_ - a), rng.uniform(2.2, 3.4), 0.45, G[(i + int(t * 3)) % 3], rng,
                  wind=wind, floor=3.4, n=3)
    for j, (x, y) in enumerate(((-2.3, -0.9), (-2.5, 0.3), (-2.1, 1.3), (-1.2, 1.9))):  # right hip, long tatters
        o = f.t(x * 2.5, y * 2.5, 17.0)
        q = sc.surface(o, unit(f.t(0, 0, 17.0) - o))
        top = (q if q is not None else f.t(x, y, 17.0)) - unit(o - f.t(0, 0, 17.0)) * 0.1
        gauze(sc, top, (0, 0, -1), unit(np.cross((0, 0, 1), o - f.t(0, 0, 17.0)) + 1e-4), rng.uniform(3.6, 5.2), 0.6,
              G[j % 3], rng, wind=back * 0.6, floor=3.4, n=4)
    for x in (-1.6, 1.4):  # a pair at the back of the shoulders
        top = f.t(x, 1.6, 23.2)
        gauze(sc, top, (0, 0, -1), rot(f, (1, 0, 0)), rng.uniform(3.0, 4.2), 0.55, G[1 if x < 0 else 0], rng,
              wind=back * 0.8, floor=3.4, n=4)
    return f


# ---------------------------------------------------------------- shotgunners
def rd_shotgunner(sc):
    """Raider firing a sawn-off double barrel one-handed, the muzzles kicking up in a blast; spare shells fanned
    between the fingers of the other hand, a tyre pauldron and a shell bandolier."""
    SKIN = "#c89a74"
    f = rd.raider(sc, 23, SKIN, legs=SQ_WIDE, build="avg", lean=0.08, twist=-0.3, head_turn=-0.1,
                  head_tilt=0.08)
    magic_materials(sc)
    f.trousers(K["LEATHER_DK"], thick=0.24)
    f.boots(K["LEATHER"], height=0.55, cuff=K["SCRAP_DK"])
    f.torso()
    f.shirt("#6a6a5a", thick=0.2, to_hips=True, noise=(0.04, 4, 0))
    rd.duster(sc, f, "#5a4632", hem=8.0)
    mantle(sc, f, "#5a4632", thick=0.24, noise=(0.05, 4, 0))  # the duster's yoke, hugging the shoulders
    rd.bandolier(sc, f, side=1, shells="#a8281e")
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.36)
    d = unit(aim_dir(f.twist, 0.2))
    up = np.array([0, 0, 1.0])
    s_ = unit(up - d * np.dot(up, d))
    place_hand(f, R, anchor(f, -0.9, -4.3, 0.1), d, np.cross(s_, d), pole=(-1, 0.4, -0.6))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-0.6, -2.4, -2.6)), (0, -0.4, 1), (-1, 0, 0), "fist",
               pole=(1, 0.2, -0.8))
    for sd in (R, L):  # duster sleeves, so the coat runs unbroken from yoke to forearm
        f.sleeve(sd, "#5a4632", thick=0.3, to=0.62, cuff="#4a3826", noise=(0.05, 4, 0))
    rd.tyre_pauldron(sc, f, R, spikes=True)
    rd.wraps(sc, f, R)
    rd.wraps(sc, f, L, K["LEATHER"])
    gr, ga = f.J["gripR"], unit(f.J["gripaxisR"])
    S = 1.5
    with sc.scaled(S, pivot=gr):
        rd.sawn_off(sc, gr, ga, d)
    v = np.cross(d, ga)
    for s2 in (-1, 1):
        muzzle_flash(sc, gr + (ga * 0.65 + d * 3.1 + v * s2 * 0.16) * S, d, 23 + s2)
    wl = f.J["gripL"]  # spare shells clutched in the fist
    for i, x in enumerate((-0.3, 0.0, 0.3)):
        p = wl + rot(f, (x, 0.0, -0.2))
        sc.capsule(p, p + (0, 0, 0.9), 0.17, None, "#a8281e", k=0.02)
        sc.cylinder(p, (0, 0, 1), 0.19, 0.12, 0.03, K["BRASS"], k=0.02)
    f.head()
    f.brows("#3a2a1a", 1.2)
    f.beard("full", "#6a4a2a")
    f.hair("short", "#6a4a2a")
    rd.goggles(sc, f, on_eyes=False)
    return f


def _bark_blunderbuss(sc, P0, d, u):
    """A blunderbuss grown rather than made: cedar stock, a bark-wrapped barrel swelling into a knotted burl
    bell with a hollow mouth, a vine wound round it with a leaf."""
    d, u, v = frame(d, u)
    sc.box(P0 - d * 2.2 - u * 0.35, (0.24, 0.6, 1.4), 0.18, fae.CEDAR, axes=(v, unit(d + u * 0.25)), k=0.1,
           noise=(0.03, 6, 1))
    sc.capsule(P0 - d * 0.7 - u * 0.1, P0 + d * 1.6, 0.36, 0.32, fae.CEDAR_LT, k=0.1)
    sc.capsule(P0 - d * 0.2 - u * 0.35, P0 - d * 0.55 - u * 1.25, 0.24, 0.2, fae.CEDAR_DK, k=0.05)
    sc.capsule(P0 + d * 1.2 + u * 0.1, P0 + d * 4.0 + u * 0.1, 0.26, 0.34, fae.BARK, k=0.08, noise=(0.05, 8, 1))
    c = P0 + d * 4.5 + u * 0.1
    sc.ellipsoid(c, (0.95, 0.95, 0.7), fae.BARK_LT, axes=(u, v), k=0.2, noise=(0.08, 5, 1))  # burl bell
    for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
        n = u * np.cos(a) + v * np.sin(a)
        sc.sphere(c + n * 0.62 - d * 0.1, 0.22, fae.BARK, k=0.1)
    sc.cylinder(c + d * 0.65, d, 0.55, 0.3, 0.05, None, op="s", k=0.05)
    pts = [P0 + d * (1.4 + 0.4 * i) + (u * np.cos(i * 1.8) + v * np.sin(i * 1.8)) * 0.36 for i in range(7)]
    sc.chain(pts, [0.08] * 7, fae.MOSS, k=0.03)
    sc.ellipsoid(pts[-1] + u * 0.3, (0.3, 0.1, 0.18), fae.FERN_LT, axes=(v, d), k=0.04)


def fae_shotgunner(sc):
    """Fern soldier lunging in, a bark-and-cedar blunderbuss fired from the hip; the blast is a spray of seeds and
    torn leaves on bright streaks."""
    f = fae.fern_soldier(sc, 23, LUNGE, drop=1.8, lean=0.2, twist=-0.6, head_tilt=0.15, build="avg")
    sc.material("glow", "#e8e08a")
    P0, d, u = hip_ready(f, pitch=0.03)
    P0 = P0 + rot(f, (0.2, 0.0, 0.8))
    P0, H = fae.big_hold(f, P0, d, u, fore=2.8, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1), shift=1.6)
    with sc.scaled(fae.HEROIC, pivot=H):
        _bark_blunderbuss(sc, P0, d, u)
    d_, u_, v_ = frame(d, u)
    tip = H + (P0 + d_ * 5.2 + u_ * 0.1 - H) * fae.HEROIC
    sc.sphere(tip, 0.7, "#fff1b8", k=0.08, mat="glow")
    sc.capsule(tip, tip + d_ * 1.8, 0.75, 0.2, "#fff1b8", k=0.2, sharp=0.6, mat="glow")
    rng = np.random.default_rng(23)
    for i in range(14):  # seeds and leaves flung out on glowing streaks
        a = i * 2 * np.pi / 14 + rng.uniform(-0.2, 0.2)
        sp = rng.uniform(0.25, 0.5)
        dr = unit(d_ + (u_ * np.cos(a) + v_ * np.sin(a)) * sp)
        if dr[2] < -0.15:
            dr = unit(dr * (1, 1, 0) + (0, 0, -0.1))
        ln = rng.uniform(1.8, 5.0)
        e = tip + dr * ln
        sc.capsule(tip + dr * 0.3, e, 0.14, 0.05, "#e8e08a", k=0.05, mat="glow")
        if i % 2:
            sc.ellipsoid(e + dr * 0.35, (0.55, 0.12, 0.32), fae.FERN_LT if i % 4 == 1 else fae.CEDAR_LT,
                         axes=(np.cross(dr, u_), dr), k=0.04)
        else:
            sc.ellipsoid(e + dr * 0.2, (0.26, 0.26, 0.38), fae.CONE, axes=perp_frame(dr), k=0.04)
    fae.finish(sc, f, 23)
    return f


# ---------------------------------------------------------------- cavalry
def mr_cavalry(sc):
    """Marine outrider on a bay in combat barding: dark ballistic plates on chest, crest and face, olive cloth
    flank panels with pouches and saddlebags; rifle propped on the thigh, the reins in the other hand."""
    mr.materials(sc); std_material(sc)
    COAT, MANE = "#5e3c24", "#1a1410"
    sc.material("satin", COAT, MANE)
    mt.mount_base(sc, "#5a5a46", "#6f6a5c", grass="#5a6a33", tufts=False)
    J = mt.horse(sc, COAT, MANE, hoof=M["BOOT"], sock="#2a1c14")
    mt.peytral(sc, J, M["ARMOR"], th=0.26)
    mt.crinet(sc, J, M["ARMOR_LT"], th=0.24)
    F = mt.chanfron(sc, J, M["ARMOR"])
    sc.box(F(0, 2.4, 1.4), (0.55, 0.7, 0.08), 0.04, M["OLIVE"], axes=(np.cross(J["hf"], J["hu"]), J["hf"]), k=0.03)
    mt.crupper(sc, J, M["ARMOR_LT"], th=0.24)
    mt.saddle(sc, J, M["BROWN"], cloth=M["OLIVE"])
    for x in (-1, 1):  # olive flank panels with pouches, saddlebags behind
        c = J["saddle"] + np.array([x * 3.8, 0.4, -4.0])
        sc.box(c, (0.14, 3.0, 1.7), 0.1, M["OLIVE"], axes=((1, 0, 0), (0, 1, 0)), k=0.1, noise=(0.02, 5, 0))
        for yy in (-1.4, 0.0):
            sc.box(c + (x * 0.3, yy, -0.2), (0.25, 0.5, 0.55), 0.12, M["WEB"], k=0.06)
            sc.box(c + (x * 0.4, yy, 0.25), (0.22, 0.52, 0.12), 0.05, M["WEB"], k=0.03)
        s = J["saddle"] + np.array([x * 3.3, 3.6, -2.6])
        sc.box(s, (0.55, 0.9, 1.0), 0.3, M["BROWN"], k=0.15)
        sc.box(s + (x * 0.25, 0, 0.6), (0.4, 0.95, 0.3), 0.15, shade(M["BROWN"], 0.85), k=0.08)
    rings = mt.bridle(sc, J, M["BLACK"], M["GUN_LT"])
    f = mt.rider(sc, J, mr.SKINS[2], M["OLIVE"], M["BOOT"], iron=M["GUN_LT"], build="muscular", head_turn=-0.25)
    f._seed = 24
    f.torso(chest=False)
    f.shirt(M["OLIVE"], thick=0.22)
    d, u = unit((-0.05, -0.35, 1.0)), np.array([0, 1.0, 0.3])
    P0 = f.J["shoulderR"] + np.array([-1.2, -3.4, -3.0])
    d_, u_ = unit(d), unit(u - d * np.dot(u, d))
    place_hand(f, R, P0 - unit(u_ - d_ * 0.25) * 0.85, d_, np.cross(unit(u_ - d_ * 0.25), d_), pole=(-1, 0.4, -0.6))
    hand = mt.rein_hand(f)
    f.foot = lambda *a, **k: None
    mr.finish(sc, f, 24, armour_kw=dict(knees=False, hips=False), web_kw=dict(pouches=2, canteen=False))
    mr.mr_rifle(sc, P0, d_, u_)
    mt.reins(sc, rings, hand, M["BLACK"])
    return f


def caparison(sc, cloth, hem_col, y0=-5.6, y1=10.6, step=0.42):
    """A cloth drape over the horse's back and flanks, built from overlapping vertical strips probed onto the body:
    each runs from the spine over the top of the barrel and then hangs straight down, so the sheet stays tight to
    the horse and falls in vertical folds. The hem drops to just above the knees and hocks at the ends and arches
    up over the belly (baring the ribs), scalloped and ragged, with slits over the legs and a dark border band."""
    ys = np.arange(y0, y1 + 1e-6, step) + mt.OY
    for i, y in enumerate(ys):
        yy = y - mt.OY
        if any(abs(yy - g) < step * 0.6 for g in (-3.4, 6.2)):
            continue  # slits
        top = sc.surface(np.array([0.0, y, 27.0]), (0, 0, -1), reach=12)
        if top is None:
            continue
        mid = np.clip((yy - 0.6) / 4.2, -1, 1)
        hem = 10.2 + 4.4 * (1 - mid ** 2) ** 0.7  # deep at the ends, arched over the belly
        hem += 0.45 * abs(np.sin(i * 1.3)) + (0.5 if i % 4 == 0 else 0.0)  # scallops and rags
        r = 0.3 if i % 2 else 0.38  # alternating radius: vertical folds
        for sx in (-1, 1):
            sh = sc.surface(np.array([sx * 2.4, y, 27.0]), (0, 0, -1), reach=12)
            sd = sc.surface(np.array([sx * 9.0, y, 15.6]), (-sx, 0, 0), reach=8)
            if sh is None or sd is None:
                continue
            out = np.array([sx, 0, 0])
            fold = out * (0.12 if i % 2 else 0.0)
            pts = [top + (0, 0, 0.15), sh + out * 0.12 + (0, 0, 0.12), sd + out * 0.28 + fold]
            if hem < sd[2] - 0.6:
                pts.append(np.array([pts[-1][0] + sx * 0.06, y, hem]))
            sc.chain(pts, [r * 0.8] + [r] * (len(pts) - 1), cloth, k=0.18, noise=(0.03, 6, 0))
            e = pts[-1]
            sc.capsule(e + (0, 0, 0.7), e + out * 0.02, r + 0.03, r + 0.03, hem_col, k=0.12)  # border band


def ct_cavalry(sc):
    """Cultist on a gaunt black horse, its ribs showing: an oxblood caparison, a bone-white face plate with a
    glowing third eye, candles burning in brass cups on the barding; a curved blade raised to cut."""
    ct.materials(sc); std_material(sc)
    COAT, MANE = "#3a302a", "#141010"  # very dark grey-brown, so the ribs read
    sc.material("satin", COAT, MANE)
    mt.mount_base(sc, "#4a4440", "#5e5650", grass="#4a4a30", tufts=False)
    J = mt.horse(sc, COAT, MANE, hoof="#151212")
    for t in np.linspace(-2.6, 3.8, 6):  # ribs, bared under the arched middle of the caparison
        for x in (-6.0, 6.0):
            q = sc.surface(np.array([x, t + mt.OY, 13.8]), (-np.sign(x), 0, 0))
            if q is not None:
                sc.capsule(q + (0, 0, 0.9), q + (0, 0.35, -1.0), 0.24, 0.22, shade(COAT, 1.2), k=0.3)
    F = mt.chanfron(sc, J, C["MASK"], eyes=C["SIGIL"])
    v = np.cross(J["hf"], J["hu"])
    sc.ellipsoid(F(0, 2.4, 1.45), (0.55, 0.32, 0.12), C["MASK_DK"], axes=(v, J["hf"]), k=0.03)
    sc.sphere(F(0, 2.4, 1.52), 0.24, C["SIGIL"], k=0.02, mat="glow")
    caparison(sc, C["ROBE"], C["ROBE_DK"])
    mt.saddle(sc, J, C["BOOT"], trim=C["BRASS"])
    cups = [np.array([x, -4.6, 20.0]) for x in (-2.3, 2.3)] + \
           [J["rump"] + np.array([x, 0.4, 1.2]) for x in (-2.2, 0.0, 2.2)]
    for p in cups:  # candles in brass cups on the barding
        q = sc.surface(p + (0, 0, 4), (0, 0, -1), reach=8)
        if q is None:
            continue
        sc.cylinder(q + (0, 0, 0.15), (0, 0, 1), 0.42, 0.22, 0.05, C["BRASS"], k=0.06)
        sc.cylinder(q + (0, 0, 0.7), (0, 0, 1), 0.2, 0.45, 0.05, C["WAX"], k=0.04)
        sc.capsule(q + (0.18, 0, 0.9), q + (0.24, 0, 0.3), 0.07, 0.04, C["WAX"], k=0.03)  # drip
        ct.candle_flame(sc, q + (0, 0, 1.15), 0.8)
    rings = mt.bridle(sc, J, C["BOOT"], C["BRASS"])
    f = mt.rider(sc, J, ct.SKINS[1], C["UNDER"], C["BOOT"], iron=C["IRON"], build="slim", head_turn=-0.15)
    f._seed = 25
    f.torso(chest=False)
    f.shirt(C["ROBE"], thick=0.26, noise=(0.04, 5, 0))
    ct.rope_belt(sc, f)
    place_hand(f, R, f.J["shoulderR"] + np.array([-1.6, -0.8, 3.4]), (0, -1, 0.3), (1, 0, 0), pole=(-1, 0.4, -0.6))
    hand = mt.rein_hand(f)
    f.foot = lambda *a, **k: None
    sword(sc, f.J["gripR"], f.J["gripaxisR"], 9.0, width=0.7, blade=C["BLADE"], hilt=C["BRASS"], grip=C["ROBE_DK"],
          curved=0.6)
    ct.finish(sc, f, flare=0.3)
    mt.reins(sc, rings, hand, C["BOOT"])
    return f


ASSAULT = {
    "mr_flamer": mr_flamer,
    "ct_flamer": ct_flamer,
    "rd_grenadier": rd_grenadier,
    "ct_grenadier": ct_grenadier,
    "fae_grenadier": fae_grenadier,
    "rd_shotgunner": rd_shotgunner,
    "fae_shotgunner": fae_shotgunner,
    "mr_cavalry": mr_cavalry,
    "ct_cavalry": ct_cavalry,
}
