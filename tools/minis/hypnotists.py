"""Hypnotists: one mesmerist per army, a big pendulum swung mid-arc from raised fingers, the other hand splayed
toward the viewer, head tilted, eyes lit. Each keeps a regular weapon slung or holstered.
  lg_hypnotist   Legion showman-officer: a brass pocket watch on a watch chain, violet spiral; sabre and revolver
                 at his hips
  sq_hypnotist   Squad psyops trooper: a holo-emitter on a cable throwing a spinning magenta light disc; carbine
                 slung on the back, pistol on the thigh
  rd_hypnotist   raider: a skull hung on a bike chain by a spark plug screwed into its crown, violet eyes; sawn-off
                 tucked in the belt
  ma_hypnotist   marine psyops specialist: dog tags and a grenade pin on a ball chain, gold rings; rifle slung
  ct_hypnotist   cultist: a rosary ending in a staring eye-gem in a brass sunburst, magenta; blunderbuss slung
  fmr_hypnotist  fern soldier: an amber acorn swinging on a leafy vine, gold light; wood rifle slung
The pendulum, its rings and its trail are all one attached piece, hanging from the fingertips."""
import numpy as np

from body import R, L
from scene import unit, perp_frame
from squad import (P, soldier as sq_soldier, kit as sq_kit, helmet as sq_helmet, gear as sq_gear, place_hand,
                   gun as sq_gun, STAND, WIDE)
from squad import head_axes
import legion as lg
import raiders as rd
import marines as mr
import cultists as ct
import fae
from bards import skull

VIOLET, VIOLET_LT, MAGENTA = "#9a5cff", "#e2c4ff", "#e05ad0"
GOLD, GOLD_LT, AMBER = "#ffc23a", "#fff0b0", "#ff9a1a"


def rot(f, v):
    """Turn a torso-frame direction by the figure's twist."""
    c, s_ = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])


def ortho(a, b):
    a = unit(a)
    return unit(np.asarray(b, float) - a * np.dot(b, a))


# ---------------------------------------------------------------- shared pose and effects
def mesmer_pose(f, raise_=(-0.4, -3.4, 4.6), splay=(-0.2, -5.4, 0.4)):
    """Right hand raised in front, fingers pinched to hold a chain; left hand splayed palm-out at the viewer."""
    place_hand(f, R, f.J["shoulderR"] + rot(f, raise_), rot(f, (0.1, -0.5, 0.2)), (0, 0, -1), "relaxed",
               pole=(-1, 0.3, -0.6))
    place_hand(f, L, f.J["shoulderL"] + rot(f, splay), (0.1, 0, 1), rot(f, (0, -1, 0)), "open",
               pole=(1, 0.3, -1))


def swing(f, sw, Lc):
    """Chain top (just under the pinching fingers), swing direction (mid-arc, sw radians off vertical toward +x)
    and the point where the weight hangs."""
    g = f.J["gripR"]
    top = g + np.array([0, 0, -0.35])
    dn = unit(np.array([np.sin(sw), -0.12, -np.cos(sw)]))
    return top, dn, top + dn * Lc


def finger_loop(sc, f, top, colour, r=0.14):
    """The chain's end looped over the pinching fingers, joining it to the hand."""
    g = f.J["gripR"]
    sc.capsule(g + np.array([0, 0, 0.25]), top, r, None, colour, k=0.03)
    sc.torus(g, unit(f.J["gripaxisR"]), 0.42, r * 0.8, colour=colour, k=0.03)


def links(sc, top, dn, Lc, r, colour, kind="chain"):
    """The hanging line: interlocked chain links, a ball chain, a beaded rosary or a cable."""
    u, v = perp_frame(dn)
    if kind == "chain":
        n = int(Lc / (r * 1.5)) + 1
        for i in range(n):
            sc.torus(top + dn * Lc * i / (n - 1), u if i % 2 else v, r, r * 0.32, u=dn, colour=colour, k=0.03)
        sc.capsule(top, top + dn * Lc, r * 0.25, None, colour, k=0.02)  # core so the links stay joined
    elif kind == "ball":
        sc.capsule(top, top + dn * Lc, 0.05, None, colour, k=0.02)
        for t in np.arange(0, Lc, 0.32):
            sc.sphere(top + dn * t, r, colour, k=0.04)
    else:  # cable
        sc.capsule(top, top + dn * Lc, r, None, colour, k=0.04)


def mesmer_fx(sc, f, top, dn, wc, Lc, sw, glow, glow_lt, spiral_r=2.6, turns=2.4, trail=True, ring=None, spiral=True):
    """Confusion cues joined to the weight: a flat spiral in the plane facing the viewer, ghost arcs of the swing
    trailing back along its path, an optional ring on spokes; glowing light in the eyes and a swirl off the palm."""
    sc.material("glow", glow, glow_lt)
    ex, ez = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    c = wc + np.array([0, 0.35, 0])
    n = 40
    ts = np.linspace(0, turns * 2 * np.pi, n)
    sp = [c + (ex * np.cos(t) + ez * np.sin(t)) * (0.5 + (spiral_r - 0.5) * t / ts[-1]) for t in ts]
    if spiral:
        sc.chain(sp, list(np.linspace(0.16, 0.09, n)), glow, k=0.04, mat="glow")
    if ring is not None:
        sc.torus(c, (0, 1, 0), ring, 0.1, colour=glow_lt, k=0.03, mat="glow")
        for a in (0.25, 0.25 + np.pi / 2, 0.25 + np.pi, 0.25 + 1.5 * np.pi):
            e = ex * np.cos(a) + ez * np.sin(a)
            sc.capsule(c + e * 0.5, c + e * ring, 0.08, None, glow_lt, k=0.03, mat="glow")
    if trail:
        R_ = np.linalg.norm(wc - top)
        for k_, back in enumerate((1, 2)):
            a0 = sw - np.sign(sw) * 0.24 * back
            d0 = unit(np.array([np.sin(a0), -0.12, -np.cos(a0)]))
            arc = [top + unit(dn + (d0 - dn) * t) * R_ for t in np.linspace(0, 1, 6)]
            sc.chain(arc, [0.26, 0.23, 0.2, 0.16, 0.13, 0.1], glow if k_ == 0 else glow_lt, k=0.05, mat="glow")
    # swirl off the splayed palm
    g = f.J["gripL"]
    pc = (f.J["wristL"] + g) / 2 + np.array([0, -0.55, 0.35])
    sp = [pc + (ex * np.cos(t) + ez * np.sin(t)) * (0.12 + 0.26 * t) + np.array([0, -0.08 * t, 0])
          for t in np.linspace(0, 3.4 * np.pi, 30)]
    sc.chain(sp, list(np.linspace(0.17, 0.09, 30)), glow, k=0.04, mat="glow")
    sc.sphere(pc, 0.28, glow_lt, k=0.08, mat="glow")
    sc.capsule(pc, (f.J["wristL"] + g) / 2, 0.2, None, glow_lt, k=0.05, mat="glow")


def glow_eyes(sc, f, glow):
    hx, fw, hu = head_axes(f)
    with sc.dense(1.8), sc.detail(0.06):
        for s_ in (-1, 1):
            q = sc.surface(f.hp(s_ * 0.52, -4.0, 0.02), -fw, reach=6)
            if q is not None:
                sc.ellipsoid(q - fw * 0.05, (0.24, 0.12, 0.13), glow, axes=(hx, fw), k=0.02, mat="glow")


def slung(f, z=20.5):
    """Point on the back and a diagonal along it (muzzle up over the left shoulder), and 'up' away from the back."""
    return f.t(0, 2.6, z), unit(rot(f, (1, 0.1, 0.9))), unit(rot(f, (0, 1, 0)))


# ---------------------------------------------------------------- legion: pocket watch
def lg_hypnotist(sc):
    """Legion showman-officer, leaning in with his head cocked: a big brass pocket watch on a watch chain swung
    mid-arc from his raised fingers, his other hand spread at the viewer, a violet spiral turning round the watch.
    Sabre scabbarded at the left hip, revolver holstered on the right."""
    C = lg.C
    f = lg.soldier(sc, 31, legs=STAND, head_turn=0.12, head_tilt=0.18, skin=1, lean=0.1)
    lg.dress_body(sc, f, cross_strap=True)
    mesmer_pose(f)
    lg.dress_arms(sc, f)
    sw, Lc = 0.5, 6.6
    top, dn, wc = swing(f, sw, Lc)
    finger_loop(sc, f, top, C["BRASS"])
    links(sc, top, dn, Lc - 1.55, 0.2, C["BRASS"])
    n = unit(np.array([0, -1, 0]) - dn * np.dot((0, -1, 0), dn))
    side = np.cross(n, -dn)
    wcen = wc + dn * 0.2
    sc.cylinder(wcen, n, 1.45, 0.38, 0.2, C["BRASS"], k=0.05)                              # case
    sc.torus(wcen + n * 0.36, n, 1.3, 0.13, colour=C["BRASS"], k=0.03)                     # bezel
    sc.cylinder(wcen + n * 0.3, n, 1.2, 0.1, 0.05, "#efe6cc", k=0.02)                     # dial
    with sc.detail(0.05):
        for i in range(12):  # hour marks
            a = i * np.pi / 6
            sc.sphere(wcen + n * 0.42 + (side * np.cos(a) - dn * np.sin(a)) * 0.95, 0.07, "#2a2018", k=0.01)
        sc.capsule(wcen + n * 0.44, wcen + n * 0.44 - dn * 0.8 + side * 0.15, 0.07, None, "#2a2018", k=0.01)
        sc.capsule(wcen + n * 0.44, wcen + n * 0.44 + side * 0.55 + dn * 0.2, 0.08, None, "#2a2018", k=0.01)
        sc.sphere(wcen + n * 0.46, 0.11, C["BRASS"], k=0.01)
    sc.cylinder(wcen - dn * 1.6, dn, 0.28, 0.22, 0.08, C["BRASS"], k=0.03)                 # crown
    sc.torus(wcen - dn * 2.0, side, 0.42, 0.11, colour=C["BRASS"], k=0.03)                # bow
    sc.capsule(wcen - dn * 2.4, top + dn * (Lc - 1.6), 0.12, None, C["BRASS"], k=0.03)
    mesmer_fx(sc, f, top, dn, wcen, Lc, sw, VIOLET, VIOLET_LT, spiral_r=2.8)
    sc.material("glow", MAGENTA)
    lg.holster(sc, f)
    hip = f.J["hipL"]  # sabre scabbard slung from the left hip, hilt forward
    a, b = hip + rot(f, (0.9, -1.4, 0.4)), hip + rot(f, (1.4, 2.8, -6.5))
    sc.capsule(a, b, 0.3, 0.24, C["LEATHER"], k=0.05)
    sc.cylinder(b + unit(b - a) * 0.1, unit(b - a), 0.3, 0.25, 0.1, C["BRASS"], k=0.03)
    sc.torus(a - unit(b - a) * 0.15, unit(b - a), 0.45, 0.1, colour=C["BRASS"], k=0.03)  # guard
    sc.capsule(a - unit(b - a) * 0.2, a - unit(b - a) * 1.4, 0.2, 0.18, C["LEATHER"], k=0.04)  # grip
    sc.sphere(a - unit(b - a) * 1.5, 0.24, C["BRASS"], k=0.03)
    lg.cap(sc, f)
    glow_eyes(sc, f, VIOLET)
    return f


# ---------------------------------------------------------------- squad: holo-emitter
def sq_hypnotist(sc):
    """Squad psyops trooper, head cocked, leaning in: a holo-emitter on a cable dangling from his raised fingers,
    throwing a spinning magenta light disc ringed with bands; other hand splayed at the viewer. Carbine slung
    on his back, pistol holstered on the thigh."""
    G, GL, A, AD = P["GUN"], P["GUN_LT"], P["ARMOR"], P["ARMOR_DK"]
    f = sq_soldier(sc, 33, legs=WIDE, lean=0.1, twist=0.2, head_tilt=0.2, head_turn=-0.15)
    mesmer_pose(f)
    sq_kit(sc, f)
    sw, Lc = -0.45, 6.4
    top, dn, wc = swing(f, sw, Lc)
    finger_loop(sc, f, top, G)
    links(sc, top, dn, Lc - 1.0, 0.14, G, kind="cable")
    for t in (0.25, 0.55, 0.85):
        sc.cylinder(top + dn * (Lc - 1.0) * t, dn, 0.22, 0.1, 0.04, GL, k=0.02)
    u, v = perp_frame(dn)
    sc.capsule(wc - dn * 1.0, wc + dn * 0.2, 0.5, 0.55, AD, k=0.06, sharp=0.95)            # emitter body
    sc.cylinder(wc - dn * 0.6, dn, 0.62, 0.12, 0.05, GL, k=0.02)
    sc.capsule(wc + dn * 0.2, wc + dn * 0.9, 0.55, 0.2, G, k=0.05)                          # emitter nose
    sc.material("glow", MAGENTA, "#ffc0f0")
    sc.sphere(wc + dn * 0.95, 0.24, "#ffc0f0", k=0.03, mat="glow")                          # lens
    # the spinning light disc, tilted toward the viewer, banded, pierced through by the emitter
    ax = unit(dn * 0.45 + np.array([0, -1, 0]))
    dc = wc + dn * 0.1
    sc.cylinder(dc, ax, 2.4, 0.06, 0.04, MAGENTA, k=0.03, mat="glow")
    for r_, col in ((1.0, "#ffc0f0"), (1.7, "#ffc0f0"), (2.4, MAGENTA)):
        sc.torus(dc, ax, r_, 0.1, colour=col, k=0.03, mat="glow")
    a1 = ortho(ax, (1, 0, 0))
    a2 = np.cross(ax, a1)
    for i in range(6):  # spin streaks across the disc
        th = i * np.pi / 3
        e = a1 * np.cos(th) + a2 * np.sin(th)
        sc.capsule(dc + e * 0.6, dc + (e * np.cos(0.5) + np.cross(ax, e) * np.sin(0.5)) * 2.3, 0.08, None,
                   "#ffc0f0", k=0.02, mat="glow")
    mesmer_fx(sc, f, top, dn, wc + dn * 0.1, Lc, sw, MAGENTA, "#ffc0f0", spiral=False)
    b, d, up = slung(f)
    sq_gun(sc, b - d * 0.5, d, up, "carbine")
    sc.capsule(f.t(1.6, -1.4, 23.4), f.t(-1.8, -1.3, 18.2), 0.13, None, AD, k=0.04)  # sling
    sq_helmet(sc, f)
    sq_gear(sc, f, "holster")
    glow_eyes(sc, f, MAGENTA)
    return f


# ---------------------------------------------------------------- raiders: skull on a bike chain
def bike_chain(sc, top, dn, Lc, colour, roller):
    u, v = perp_frame(dn)
    n = int(Lc / 0.55)
    for i in range(n):
        a = top + dn * (i * 0.55)
        side = u if i % 2 else u * 0.75
        for s_ in (-1, 1):
            sc.box(a + dn * 0.275 + side * s_ * 0.22, (0.07, 0.4, 0.22), 0.06, colour, axes=(u, dn), k=0.02)
        sc.cylinder(a, u, 0.17, 0.26, 0.04, roller, k=0.02)
    sc.cylinder(top + dn * n * 0.55, u, 0.13, 0.2, 0.04, roller, k=0.02)


def rd_hypnotist(sc):
    """Raider hypnotist, bug-eyed and leering, leaning in: a skull swung on a length of bike chain, hung by a spark
    plug screwed into its crown, violet light in its sockets and a violet spiral round it; his other hand
    clawed out at the viewer. Sawn-off shoved through his belt."""
    K = rd.K
    SKIN = "#c08a62"
    f = rd.raider(sc, 35, SKIN, legs=WIDE, build="muscular", lean=0.12, twist=-0.15, head_tilt=0.22, head_turn=0.12)
    f.trousers(K["LEATHER_DK"], thick=0.26)
    f.boots(K["LEATHER"], height=0.5, cuff=K["SCRAP"])
    f.torso()
    rd.scrap_plate(sc, f, colour=K["SCRAP"])
    f.belt(17.3, K["LEATHER_DK"], K["CHROME"], thick=0.45)
    mesmer_pose(f)
    rd.tyre_pauldron(sc, f, L)
    rd.wraps(sc, f, R, K["LEATHER"])
    rd.wraps(sc, f, L, K["LEATHER"])
    sw, Lc = -0.5, 6.0
    top, dn, wc = swing(f, sw, Lc)
    finger_loop(sc, f, top, K["CHROME"])
    bike_chain(sc, top, dn, Lc - 0.5, K["CHROME"], K["SCRAP_DK"])
    pt = top + dn * (Lc - 0.3)  # spark plug: terminal, ceramic, hex, thread into the skull's crown
    sc.capsule(pt - dn * 0.3, pt + dn * 0.3, 0.14, None, K["CHROME"], k=0.02)
    sc.capsule(pt + dn * 0.3, pt + dn * 1.5, 0.3, 0.26, "#ece6da", k=0.04)
    for t in (0.55, 0.8, 1.05):
        sc.torus(pt + dn * t, dn, 0.3, 0.05, colour="#ece6da", k=0.02)
    u, v = perp_frame(dn)
    sc.cylinder(pt + dn * 1.75, dn, 0.48, 0.2, 0.03, K["CHROME"], k=0.02)
    sc.capsule(pt + dn * 1.9, pt + dn * 2.4, 0.26, None, K["SCRAP"], k=0.02)
    sc_c = pt + dn * 3.2
    fwd = unit(np.array([0, -1, 0]) - dn * np.dot((0, -1, 0), dn))
    skull(sc, sc_c, fwd, -dn, 1.35)
    side = np.cross(fwd, -dn)
    for x in (-1, 1):  # violet light in its sockets
        sc.sphere(sc_c + fwd * 0.9 * 1.35 + side * x * 0.36 * 1.35, 0.2, VIOLET, k=0.03, mat="glow")
    mesmer_fx(sc, f, top, dn, sc_c, Lc, sw, VIOLET, VIOLET_LT, spiral_r=3.0, ring=3.0)
    # sawn-off shoved through the front of his belt on the left, grip up, barrels down along the thigh
    q = sc.surface(f.t(1.5, -7, 17.6), rot(f, (0, 1, 0)), reach=9)
    g = (q if q is not None else f.t(1.5, -2.0, 17.6)) + rot(f, (0, 0.15, 0.7))
    gd = unit(rot(f, (-0.35, -0.5, 0.8)))
    rd.sawn_off(sc, g, gd, ortho(gd, rot(f, (0.3, 0.2, -1))))
    f.head()
    f.brows("#1a1210", 1.3)
    rd.war_paint(sc, f)
    sc.ellipsoid(f.hp(0, -1.55, -1.0), (0.42, 0.2, 0.18), "#3a1210", k=0.05)  # leering grin
    rd.mohawk(sc, f, "#8a3ad8", 1.25)
    rd.goggles(sc, f, on_eyes=False)
    rd.manic_eyes(sc, f, iris=VIOLET, glow=True)
    return f


# ---------------------------------------------------------------- marines: dog tags and a grenade pin
def ma_hypnotist(sc):
    """Marine psyops specialist leaning in, head cocked: his dog tags and a grenade pin swung on a ball chain from
    raised fingers, gold rings spinning off them, his other hand spread at the viewer. Rifle slung on his back."""
    M = mr.M
    f = mr.marine(sc, 37, mr.BRACED, drop=0.7, lean=0.12, twist=0.25, head_tilt=0.2, head_turn=-0.12)
    mesmer_pose(f)
    mr.finish(sc, f, 37, cap="patrol", web_kw=dict(pouches=2, grenades=2))
    STEEL = "#a8acae"
    sc.material("metal", STEEL)
    sw, Lc = -0.5, 6.4
    top, dn, wc = swing(f, sw, Lc)
    finger_loop(sc, f, top, STEEL)
    links(sc, top, dn, Lc - 1.2, 0.13, STEEL, kind="ball")
    fwd = unit(np.array([0, -1, 0]) - dn * np.dot((0, -1, 0), dn))
    side = np.cross(fwd, -dn)
    ring_c = top + dn * (Lc - 1.0)
    sc.torus(ring_c, side, 0.5, 0.12, colour=M["GUN_LT"], k=0.03)                          # grenade pin ring
    sc.capsule(ring_c + dn * 0.45, ring_c + dn * 1.3 + side * 0.5, 0.09, None, M["GUN_LT"], k=0.02)  # bent pin
    # tags about 60% of their old size, hung from the same point so the chain keeps its length
    tc = wc + dn * 0.6
    sc.box(tc, (0.75, 0.1, 1.1), 0.32, STEEL, axes=(side, fwd), k=0.03)                      # front tag
    sc.box(tc + side * 0.42 + fwd * -0.18 + dn * 0.22, (0.75, 0.1, 1.1), 0.32, STEEL,
           axes=(unit(side + fwd * 0.3), unit(fwd - side * 0.3)), k=0.03)                                       # second tag, behind
    sc.torus(tc - dn * 0.95, fwd, 0.16, 0.06, colour=STEEL, k=0.02)
    sc.capsule(ring_c + dn * 0.4, tc - dn * 0.95, 0.08, None, STEEL, k=0.02)
    with sc.detail(0.04):  # stamped lines
        for i, ln in enumerate((0.95, 0.75, 0.85, 0.6)):
            for x in np.linspace(-ln / 2, ln / 2, int(ln / 0.08)):
                q = sc.surface(tc + fwd * 1.5 + side * x + dn * (-0.5 + 0.3 * i), -fwd, reach=3)
                if q is not None:
                    sc.point(q, "#4a4e50")
    mesmer_fx(sc, f, top, dn, tc, Lc, sw, GOLD, GOLD_LT, spiral_r=3.0, turns=2.0)
    b, d, up = slung(f)
    mr.mr_rifle(sc, b - d * 0.8, d, up)
    sc.capsule(f.t(1.6, -1.5, 23.4), f.t(-1.8, -1.4, 18.4), 0.13, None, M["BROWN"], k=0.04)  # sling
    glow_eyes(sc, f, GOLD)
    return f


# ---------------------------------------------------------------- cultists: eye-gem rosary
def ct_hypnotist(sc):
    """Cultist mesmerist, hooded head tipped sideways: a rosary of bone and iron beads swung from raised fingers,
    ending in a staring eye-gem set in a brass sunburst, magenta light spiralling off it; other hand spread at
    the viewer. Blunderbuss slung on the back."""
    C = ct.C
    f = ct.cultist(sc, 39, mr.STRIDE, drop=0.7, lean=0.12, twist=-0.2, head_turn=0.15, head_tilt=0.24, skirt=False)
    ct.robe_skirt(sc, f, C["ROBE"], shift=(-0.8, 1.3))  # the tails hang back over the trailing right leg
    mesmer_pose(f)
    ct.finish(sc, f)
    BONE = "#ddd2b8"
    sw, Lc = -0.5, 6.6
    top, dn, wc = swing(f, sw, Lc)
    finger_loop(sc, f, top, C["IRON"])
    sc.capsule(top, top + dn * (Lc - 1.3), 0.07, None, C["IRON"], k=0.02)
    for i, t in enumerate(np.arange(0.3, Lc - 1.4, 0.55)):
        big = i % 5 == 4
        sc.sphere(top + dn * t, 0.34 if big else 0.24, C["IRON"] if big else BONE, k=0.03)
    fwd = unit(np.array([0, -1, 0]) - dn * np.dot((0, -1, 0), dn))
    side = np.cross(fwd, -dn)
    ec = wc + dn * 0.5
    sc.torus(ec, fwd, 1.2, 0.24, colour=C["BRASS"], k=0.04)                                  # setting
    for i in range(10):  # sunburst rays
        a = i * np.pi / 5 + np.pi / 10
        e = side * np.cos(a) + dn * np.sin(a)
        ln = 2.3 if i % 2 else 1.85
        sc.capsule(ec + e * 1.2, ec + e * ln, 0.16, 0.05, C["BRASS"], k=0.03)
    sc.capsule(ec - dn * 1.2, top + dn * (Lc - 1.3), 0.12, None, C["BRASS"], k=0.03)
    sc.sphere(ec, 1.05, "#f1ead8", k=0.05, mat="gloss")                                    # the eye
    sc.material("glow", MAGENTA, "#ffc0f0")
    sc.ellipsoid(ec + fwd * 0.85, (0.62, 0.62, 0.3), MAGENTA, axes=(side, -dn), k=0.03, mat="glow")
    sc.ellipsoid(ec + fwd * 1.05, (0.28, 0.28, 0.14), "#1a0a14", axes=(side, -dn), k=0.02)  # pupil
    mesmer_fx(sc, f, top, dn, ec, Lc, sw, MAGENTA, "#ffc0f0", spiral_r=3.0)
    b, d, up = slung(f, 20.0)
    ct.blunderbuss(sc, b - d * 1.0, d, up)
    sc.capsule(f.t(1.6, -1.6, 23.2), f.t(-1.8, -1.5, 18.2), 0.13, None, lg.C["LEATHER"], k=0.04)  # sling
    glow_eyes(sc, f, MAGENTA)
    return f


# ---------------------------------------------------------------- fae: amber acorn on a vine
def fmr_hypnotist(sc):
    """Fern-soldier mesmerist, helm tipped, leaning in: an amber acorn glowing from within, swinging on a leafy
    vine from raised twig fingers, gold light curling round it; other hand spread at the viewer. Wood rifle
    slung on the back."""
    f = fae.fern_soldier(sc, 41, mr.STRIDE, drop=0.7, lean=0.1, twist=0.25, head_turn=-0.15, head_tilt=0.22)
    mesmer_pose(f)
    fae.finish(sc, f, 41)
    sw, Lc = -0.5, 6.4
    top, dn, wc = swing(f, sw, Lc)
    finger_loop(sc, f, top, fae.MOSS)
    u, v = perp_frame(dn)
    vine = [top + dn * t + u * 0.18 * np.sin(t * 2.2) + v * 0.12 * np.cos(t * 2.2) for t in np.linspace(0, Lc - 1.2, 14)]
    sc.chain(vine, list(np.linspace(0.2, 0.15, 14)), fae.MOSS, k=0.06)
    for i, t in enumerate((1.2, 2.6, 3.9)):  # leaves along the vine
        p = top + dn * t
        s_ = 1 if i % 2 else -1
        e = unit(u * s_ + dn * 0.5)
        sc.ellipsoid(p + e * 0.6, (0.55, 0.3, 0.06), fae.FERN, axes=(e, v), k=0.06)
    fwd = unit(np.array([0, -1, 0]) - dn * np.dot((0, -1, 0), dn))
    side = np.cross(fwd, -dn)
    sc.material("glow", AMBER, GOLD_LT)
    capc = top + dn * (Lc - 0.6)
    sc.capsule(top + dn * (Lc - 1.3), capc, 0.17, 0.2, fae.BARK, k=0.04)                   # stalk
    sc.ellipsoid(capc + dn * 0.35, (1.15, 1.15, 0.75), fae.BARK, axes=(side, fwd), k=0.08)  # cup
    with sc.detail(0.06):  # scaly cup
        for i in range(18):
            a = i * 2 * np.pi / 18
            for h, rr in ((0.15, 1.05), (0.55, 0.95)):
                e = side * np.cos(a) + fwd * np.sin(a)
                sc.sphere(capc + dn * h + e * rr * (1 - 0.15 * h), 0.14, fae.CEDAR, k=0.03)
    nc = capc + dn * 1.55
    sc.ellipsoid(nc, (0.95, 0.95, 1.4), AMBER, axes=(side, fwd), k=0.1, mat="glow")         # amber nut
    sc.capsule(nc + dn * 1.2, nc + dn * 1.6, 0.14, 0.06, fae.BARK, k=0.03)                 # tip
    mesmer_fx(sc, f, top, dn, nc, Lc, sw, GOLD, GOLD_LT, spiral_r=2.8)
    b, d, up = slung(f)
    fae.wood_rifle(sc, b - d * 0.8, d, up)
    sc.capsule(f.t(1.6, -1.6, 23.2), f.t(-1.8, -1.5, 18.2), 0.13, None, fae.MOSS, k=0.04)  # vine sling
    glow_eyes(sc, f, GOLD)
    return f


HYPNOTISTS = {
    "lg_hypnotist": lg_hypnotist, "sq_hypnotist": sq_hypnotist, "rd_hypnotist": rd_hypnotist,
    "ma_hypnotist": ma_hypnotist, "ct_hypnotist": ct_hypnotist, "fmr_hypnotist": fmr_hypnotist,
}
