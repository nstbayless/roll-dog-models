"""Engineers / tinkerers: one per army, each at work on a gadget, in its own uniform and palette.
  lg_engineer   clockwork sapper kneeling to wind a brass automaton spider with a huge spanner, oil can in the
                other hand, twin steam-valve tanks on his back, goggles on his cap, revolver holstered
  sq_engineer   field tech reading a holo display off his wrist while a repair drone hovers beside him; a servo
                multi-tool arm reaches over his shoulder from the pack; hydro-spanner in hand, pistol holstered
  rd_engineer   scrapper in a welding mask torching a junk sentry bot (an oil drum on tripod legs with a pipe
                gun and a red eye), a giant wrench over his shoulder, gas bottles on his back
  mr_engineer   combat engineer sweeping a mine detector over a half-buried mine, pressing his headset to his
                ear; a marker flag in the dirt, entrenching tool on the hip, rifle slung
  ct_engineer   reliquary-smith inside his own Rube Goldberg contraption: a kettle boiling over candles, a pipe he
                throttles round his waist to gears on his back, a push-rod lever, a clockwork eye on a gooseneck,
                a chute spiralling down round him to a bell; brass loupe on the mask, flintlock in the belt
  fae_engineer  root-wright kneeling to coax a glowing seed into a vine-trap that coils up to her palm, a
                great bark-handled billhook in the other hand, amber goggles on her helm, cedar sword on her back
Built like specialists.py / bards.py / martial.py: each army's own body and kit helpers."""
import numpy as np

from body import R, L, flight_stand, STAND_CLEAR
from scene import unit, perp_frame
from squad import (P, soldier as sq_soldier, kit as sq_kit, helmet as sq_helmet, gear as sq_gear, place_hand,
                   STAND, WIDE, KNEEL, KNEEL_DROP)
from bards import grip
import legion as lg
import raiders as rd
import marines as mr
import cultists as ct
import fae


def rot(f, v):
    c, s_ = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])


def ground(sc):
    return sc.base_top if sc.base_top is not None else 3.0


def goggles(sc, f, frame, lens, strap=None, z=1.0, r=0.46, glow=False):
    """Big engineer's goggles pushed up on the brow (or helmet/cap front): two lens cups probed onto whatever
    is there, a bridge, and a strap round the sides."""
    hd = f.J["head"]
    fwd = unit(f.hp(0, -1, 0) - hd)
    cups = []
    for s_ in (-1, 1):
        p0 = f.hp(s_ * 0.68, -4.5, z)
        q = sc.surface(p0, unit(f.hp(s_ * 0.5, 0, z) - p0), reach=5.0)
        if q is None:
            continue
        n = unit(q - f.hp(0, 0, z * 0.6))
        n = unit(n + fwd)
        sc.cylinder(q + n * 0.12, n, r, 0.26, 0.08, frame, k=0.05)
        sc.cylinder(q + n * 0.36, n, r * 0.74, 0.05, 0.03, lens, k=0.02, mat="glow" if glow else "gloss")
        cups.append(q + n * 0.2)
    if len(cups) == 2:
        sc.capsule(cups[0], cups[1], 0.13, None, frame, k=0.04)
        if strap:
            for c_, s_ in zip(cups, (-1, 1)):
                side = f.hp(s_ * 2.6, 0.3, z * 0.9)
                q = sc.surface(side, unit(f.hp(0, 0.3, z * 0.9) - side), reach=3.0)
                if q is not None:
                    sc.capsule(c_, q, 0.14, 0.12, strap, k=0.06)


def on_back(sc, f, x, z, reach=8.0):
    """Point on the figure's back (and the outward normal) at torso-space x, z."""
    p0 = f.t(x, 7.0, z)
    q = sc.surface(p0, rot(f, (0, -1, 0)), reach=reach)
    return (q if q is not None else f.t(x, 2.2, z)), rot(f, (0, 1, 0))


def tool_belt(sc, f, pouch, metal, handle, z=17.0, xs=(-1.9, 1.9), seed=0):
    """Pouches at the front hips with tool handles standing out of them."""
    rng = np.random.default_rng(seed)
    fwd = rot(f, (0, -1, 0))
    for i, x in enumerate(xs):
        p0 = f.t(x, -5.0, z - 0.7)
        q = sc.surface(p0, -fwd, reach=6.0)
        if q is None:
            continue
        c = q + fwd * 0.3
        sc.box(c, (0.55, 0.42, 0.62), 0.14, pouch, axes=(rot(f, (1, 0, 0)), fwd), k=0.1)
        sc.box(c + (0, 0, 0.5) + fwd * 0.12, (0.58, 0.46, 0.14), 0.06, pouch, axes=(rot(f, (1, 0, 0)), fwd), k=0.05)
        top = c + (0, 0, 0.55)
        tilt = rot(f, (rng.uniform(-0.3, 0.3), -0.2, 1))
        if i % 2 == 0:  # screwdriver
            sc.capsule(top, top + tilt * 1.1, 0.2, 0.18, handle, k=0.04)
            sc.capsule(top - tilt * 0.3, top - tilt * 0.6, 0.08, None, metal, k=0.02)
        else:  # hammer
            h = top + tilt * 1.3
            sc.capsule(top, h, 0.13, None, handle, k=0.04)
            ax = rot(f, (1, 0, 0))
            sc.capsule(h - ax * 0.55, h + ax * 0.55, 0.24, 0.2, metal, k=0.04)


def pipe_wheel(sc, c, n, r, colour, spokes=4):
    """A valve handwheel."""
    n = unit(n)
    a, b = perp_frame(n)
    sc.torus(c, n, r, r * 0.18, colour=colour, k=0.03)
    for i in range(spokes):
        ang = np.pi * i / spokes
        d = a * np.cos(ang) + b * np.sin(ang)
        sc.capsule(c - d * r, c + d * r, r * 0.12, None, colour, k=0.03)
    sc.sphere(c, r * 0.25, colour, k=0.03)


def spanner(sc, jaw, d, length, colour, grip_col, s=1.0, side=None):
    """An open-ended spanner: jaw at `jaw` biting round a nut, the bar running back along d."""
    d = unit(d)
    side = unit(np.cross(d, (0, 0, 1))) if side is None else unit(side)
    n = np.cross(side, d)
    sc.box(jaw + d * length / 2, (0.28 * s, length / 2, 0.16 * s), 0.08, colour, axes=(side, d), k=0.05)
    sc.cylinder(jaw, n, 0.95 * s, 0.22 * s, 0.08, colour, k=0.08)  # jaw head
    sc.box(jaw - d * 0.45 * s, (0.42 * s, 0.7 * s, 0.4 * s), 0.03, None, axes=(side, d), op="s", k=0.03)  # mouth
    sc.cylinder(jaw + d * length, n, 0.6 * s, 0.18 * s, 0.06, colour, k=0.06)  # ring end
    sc.capsule(jaw + d * (length * 0.55), jaw + d * (length * 0.9), 0.3 * s, None, grip_col, k=0.04,
               noise=(0.02, 10, 2))


# ---------------------------------------------------------------- legion: clockwork sapper
def brass_spider(sc, c, fwd, s, body, dark, eye):
    fwd = unit(fwd)
    up = np.array([0, 0, 1.0])
    side = np.cross(fwd, up)
    gz = ground(sc)
    sc.ellipsoid(c - fwd * 0.6 * s, (1.6 * s, 1.9 * s, 1.15 * s), body, axes=(side, fwd), k=0.2)
    for t in (-0.9, 0.0, 0.9):  # riveted rib bands
        sc.torus(c - fwd * (0.6 - t) * s, fwd, 1.3 * s * (1 - 0.25 * abs(t)), 0.09 * s, Rv=1.0 * s * (1 - 0.25 * abs(t)),
                 colour=dark, k=0.04)
    hd = c + fwd * 1.55 * s + up * 0.1 * s
    sc.ellipsoid(hd, (0.85 * s, 0.75 * s, 0.65 * s), dark, axes=(side, fwd), k=0.2)
    for x, z in ((-0.35, 0.25), (0.35, 0.25), (-0.18, -0.05), (0.18, -0.05)):
        sc.sphere(hd + fwd * 0.6 * s + side * x * s + up * z * s, 0.17 * s, eye, k=0.01, mat="glow")
    for i in range(4):
        for sd in (-1, 1):
            hip = c + side * sd * 0.9 * s + fwd * (0.6 - 0.65 * i) * s
            out = side * sd + fwd * (0.75 - 0.5 * i)
            knee = hip + out * 1.4 * s + up * 1.2 * s
            foot = np.array([*(hip + out * 2.7 * s)[:2], gz + 0.1])
            sc.chain([hip, knee, foot], [0.2 * s, 0.17 * s, 0.1 * s], dark, k=0.04)
            sc.sphere(knee, 0.24 * s, body, k=0.03)
    return up * 1.15 * s  # top of the body above c


def lg_engineer(sc):
    """Clockwork sapper down on one knee, cranking a huge spanner on the winding key of a brass automaton
    spider, oiling it from a can; twin steam-valve tanks on his back, goggles on his cap, revolver holstered."""
    C = lg.C
    f = lg.soldier(sc, 21, legs=KNEEL, drop=KNEEL_DROP, lean=0.25, head_tilt=0.35, head_turn=-0.25, skin=1)
    lg.dress_body(sc, f, cross_strap=False)
    gz = ground(sc)
    S = np.array([-3.1, -6.5, gz + 4.2])
    top = brass_spider(sc, S, (0.15, -1, 0), 1.05, C["BRASS"], "#8a6a2a", C["ARCANE"])
    key0 = S - np.array([0, -0.4, 0]) + top - np.array([0, 0, 0.2])
    N = key0 + np.array([0, 0, 1.4])
    sc.capsule(key0, N, 0.26, None, C["STEEL"], k=0.04)  # winding shaft
    sc.box(N, (0.42, 0.42, 0.3), 0.06, C["STEEL"], k=0.03)  # the nut
    G = np.array([-4.2, -4.4, 13.0])
    d = unit(G - N)
    side = unit(np.cross(d, (0, 0, 1)))
    with sc.scaled(1.0, pivot=N):
        spanner(sc, N, d, np.linalg.norm(G - N) + 1.3, C["STEEL"], C["WOOD"], s=1.25, side=side)
    grip(f, R, G, d, (0, 0, -1), pole=(-1, 0.3, -0.5))
    # oil can in the left hand, spout over the spider
    place_hand(f, L, np.array([0.6, -5.8, 13.4]), (-0.6, -0.4, -0.2), (0, 0, -1), "grip", pole=(1, 0.3, -0.6))
    lg.dress_arms(sc, f)
    gl = f.J["gripL"]
    can = gl + np.array([0, 0, -1.45])
    sc.ellipsoid(can, (1.05, 1.05, 0.95), C["BRASS"], k=0.1)
    sc.capsule(gl + np.array([0.45, 0.3, 0.1]), can + np.array([0.6, 0.4, 0.55]), 0.17, None, C["BRASS"], k=0.04)
    sc.capsule(gl + np.array([-0.45, -0.3, 0.1]), can + np.array([-0.6, -0.4, 0.55]), 0.17, None, C["BRASS"], k=0.04)
    sc.capsule(can + np.array([-0.5, -0.3, 0.2]), can + np.array([-2.6, -1.2, -0.6]), 0.2, 0.08, C["BRASS"], k=0.04)
    sc.cylinder(can + np.array([0, 0, -0.95]), (0, 0, 1), 1.1, 0.12, 0.06, "#8a6a2a", k=0.04)
    # steam-valve pack: twin tanks, a manifold and a handwheel, a pressure gauge
    tanks = []
    for x in (-1.0, 1.0):
        q, n = on_back(sc, f, x, 20.5)
        c = q + n * 0.6
        sc.capsule(c - np.array([0, 0, 2.2]), c + np.array([0, 0, 2.2]), 0.95, None, C["BRASS"], k=0.15)
        for dz in (-1.4, 1.4):
            sc.torus(c + np.array([0, 0, dz]), (0, 0, 1), 0.95, 0.1, colour="#8a6a2a", k=0.03)
        tanks.append(c)
    m = (tanks[0] + tanks[1]) / 2 + np.array([0, 0, 3.0])
    for c in tanks:
        sc.capsule(c + np.array([0, 0, 2.6]), m, 0.24, None, C["STEEL"], k=0.06)
    pipe_wheel(sc, m + np.array([0, 0, 0.6]), (0, 0, 1), 0.75, C["RED"])
    sc.capsule(m, m + np.array([0, 0, 0.6]), 0.22, None, C["STEEL"], k=0.04)
    g_ = tanks[1] + rot(f, (0.6, 0.85, 0.6))
    sc.cylinder(g_, rot(f, (0.3, 1, 0)), 0.55, 0.14, 0.05, C["BRASS"], k=0.06)
    sc.cylinder(g_ + rot(f, (0.3, 1, 0)) * 0.15, rot(f, (0.3, 1, 0)), 0.42, 0.03, 0.02, C["WHITE"], k=0.02)
    for c in tanks:  # shoulder straps
        sc.capsule(c + np.array([0, 0, 1.6]), f.J["shoulderR" if c[0] < m[0] else "shoulderL"] + np.array([0, 0, 0.6]),
                   0.22, None, C["LEATHER"], k=0.08)
    lg.holster(sc, f)
    tool_belt(sc, f, C["LEATHER"], C["STEEL"], C["WOOD"], xs=(1.9,), seed=1)
    lg.cap(sc, f)
    goggles(sc, f, C["BRASS"], C["GLASS"], strap=C["LEATHER"], z=1.25)
    return f


# ---------------------------------------------------------------- squad: field tech
def repair_drone(sc, c, fwd, s=1.0):
    fwd = unit(fwd)
    up = np.array([0, 0, 1.0])
    side = unit(np.cross(fwd, up))
    sc.ellipsoid(c, (1.25 * s, 1.1 * s, 0.6 * s), P["ARMOR"], axes=(side, fwd), k=0.15)
    sc.box(c + up * 0.45 * s, (0.7 * s, 0.6 * s, 0.18 * s), 0.08, P["STRIPE"], axes=(side, fwd), k=0.05)
    for sx in (-1, 1):
        for fy in (-1, 1):
            arm_end = c + side * sx * 1.9 * s + fwd * fy * 1.5 * s + up * 0.15 * s
            sc.capsule(c, arm_end, 0.17 * s, None, P["GUN"], k=0.05)
            sc.torus(arm_end, up, 0.85 * s, 0.12 * s, colour=P["ARMOR_DK"], k=0.03)  # rotor guard
            sc.capsule(arm_end - side * 0.75 * s, arm_end + side * 0.75 * s, 0.08 * s, None, P["GUN_LT"], k=0.02)
            sc.sphere(arm_end, 0.2 * s, P["GUN_LT"], k=0.02)
    eye = c + fwd * 1.0 * s - up * 0.1 * s
    sc.sphere(eye, 0.36 * s, P["GUN"], k=0.04)
    sc.sphere(eye + fwd * 0.22 * s, 0.24 * s, P["LENS"], k=0.02, mat="glow")
    claw = c - up * 0.55 * s
    for sd in (-1, 1):  # manipulator claw
        sc.chain([claw, claw - up * 0.6 * s + side * sd * 0.3 * s, claw - up * 1.1 * s + side * sd * 0.1 * s],
                 [0.12 * s, 0.1 * s, 0.06 * s], P["GUN_LT"], k=0.03)


def sq_engineer(sc):
    """Field tech reading a holo display thrown up from his left vambrace while his repair drone hovers off his
    right side; a servo multi-tool arm reaches over his shoulder from the pack, a hydro-spanner in his right
    hand, sidearm holstered."""
    f = sq_soldier(sc, 22, legs=STAND, head_turn=0.45, head_tilt=0.2, twist=0.15)
    # left forearm raised across the chest, palm in: the display hangs over it
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-2.2, -5.4, -1.4)), rot(f, (-1, -0.3, 0.15)), rot(f, (0, 0, 1)),
               "relaxed", pole=(1, 0.2, -0.8))
    G = f.J["shoulderR"] + rot(f, (-0.5, -2.6, -5.8))
    place_hand(f, R, G, rot(f, (0, -0.4, -1)), (1, 0, 0), "grip", pole=(-1, 0.4, -0.4))
    sq_kit(sc, f)
    # hydro-spanner hanging from the right hand
    g, a = f.J["gripR"], unit(f.J["gripaxisR"])
    if a[2] > 0:
        a = -a
    with sc.scaled(1.5, pivot=g):
        sc.capsule(g - a * 0.9, g + a * 2.6, 0.24, 0.2, P["GUN_LT"], k=0.05)
        sc.capsule(g - a * 0.9, g + a * 0.5, 0.3, None, P["GUN"], k=0.04)
        hd = g + a * 3.0
        side = unit(np.cross(a, rot(f, (0, -1, 0))))
        sc.box(hd, (0.8, 0.35, 0.3), 0.1, P["ARMOR_DK"], axes=(side, a), k=0.05)
        for sd in (-1, 1):
            sc.capsule(hd + side * sd * 0.55, hd + side * sd * 0.45 + a * 0.9, 0.2, 0.14, P["GUN_LT"], k=0.03)
        sc.sphere(hd + a * 0.2, 0.18, P["LAMP"], k=0.02, mat="glow")
    # the holo display: an emitter on the forearm, a panel of light tilted up toward his face
    wr, el = f.J["wristL"], f.J["elbowL"]
    em = wr + (el - wr) * 0.45
    q = sc.surface(em + np.array([0, 0, 3.0]), (0, 0, -1), reach=4.0)
    em = q if q is not None else em + np.array([0, 0, 0.6])
    sc.box(em, (0.45, 0.3, 0.12), 0.06, P["GUN"], axes=(unit(wr - el), np.array([0, 0, 1.0])), k=0.04)
    sc.sphere(em + np.array([0, 0, 0.12]), 0.17, P["LENS"], k=0.02, mat="glow")
    face = f.J["head"] + rot(f, (0, -1.6, -0.5))
    pc = em + np.array([0, 0, 1.7])
    n = unit(face - pc)
    ax = unit(np.cross(n, (0, 0, 1)))
    bx = np.cross(ax, n)
    sc.box(pc, (1.35, 0.95, 0.04), 0.03, "#2a6c9a", axes=(ax, bx), k=0.02, sharp=1.0, mat="glow")
    for dz in (-0.55, -0.15, 0.25):  # lines of readout
        sc.capsule(pc + bx * dz - ax * 1.0 + n * 0.06, pc + bx * dz + ax * (0.2 + 0.6 * (dz > 0)) + n * 0.06, 0.06, None,
                   P["LENS"], k=0.01, mat="glow")
    sc.torus(pc + ax * 0.75 + bx * 0.45 + n * 0.06, n, 0.28, 0.05, colour=P["LENS"], k=0.01, mat="glow")
    for t in np.linspace(0.15, 0.85, 3):  # light rays tying the panel to the emitter
        sc.capsule(em + np.array([0, 0, 0.1]), pc - bx * 0.9 + ax * (t - 0.5) * 2.4, 0.13, 0.11, P["LENS"], k=0.02,
                   mat="glow")
    sc.capsule(em + np.array([0, 0, 0.1]), pc, 0.16, 0.12, P["LENS"], k=0.03, mat="glow")
    # servo multi-tool arm off the pack, over the right shoulder
    q, nb = on_back(sc, f, -1.3, 24.0)
    p0 = q + nb * 0.4
    p1 = f.t(-2.3, 2.9, 28.6)
    p2 = f.t(-3.7, 0.4, 29.6)
    p3 = f.t(-4.0, -2.0, 28.2)
    sc.chain([p0, p1, p2, p3], [0.42, 0.34, 0.3, 0.24], P["GUN"], k=0.06)
    for p in (p1, p2):
        sc.sphere(p, 0.48, P["ARMOR_DK"], k=0.04)
    dd = unit(p3 - p2)
    sc.capsule(p3, p3 + dd * 0.6, 0.38, None, P["ARMOR"], k=0.04)
    tp = p3 + dd * 0.8
    s1, s2 = perp_frame(dd)
    for ang in (0, 2.1, 4.2):  # three heads on a turret: driver, claw, cutter
        o = s1 * np.cos(ang) + s2 * np.sin(ang)
        sc.capsule(tp, tp + dd * 0.9 + o * 0.45, 0.12, 0.06, P["GUN_LT"], k=0.02)
    sc.sphere(tp + dd * 1.05, 0.16, P["LAMP"], k=0.02, mat="glow")
    # the repair drone hovering at head height off his right side, held up by a clear stand that curves out from
    # a clamp on the side of his pack (not down to the ground)
    dc = f.J["shoulderR"] + rot(f, (-5.0, -3.0, 2.5))
    q, nb = on_back(sc, f, -1.8, 22.5)
    mount = q + nb * 0.25
    sc.box(mount, (0.55, 0.3, 0.7), 0.1, P["GUN"], axes=(rot(f, (1, 0, 0)), nb), k=0.05)  # clamp on the pack
    sc.sphere(mount + nb * 0.3, 0.38, P["GUN_LT"], k=0.04)
    sc.material("clear", STAND_CLEAR)
    top = dc - np.array([0, 0, 0.3])
    pts = [mount + nb * 0.3, f.t(-3.6, 3.4, 24.2), f.t(-6.4, 2.6, 27.0), top + np.array([0, 0, -1.6]), top]
    sc.chain(pts, [0.42] * len(pts), STAND_CLEAR, k=0.08, sharp=1.0)
    sc.sphere(top, 0.6, STAND_CLEAR, k=0.2, sharp=1.0)
    repair_drone(sc, dc, unit(f.J["head"] - dc) * np.array([1, 1, 0]), s=1.6)
    sq_helmet(sc, f)
    goggles(sc, f, P["GUN"], P["LENS"], z=1.5, r=0.5, glow=True)
    sq_gear(sc, f, "holster", "lamp")
    return f


# ---------------------------------------------------------------- raiders: scrapper
def junk_bot(sc, base_xy, fwd, K):
    gz = ground(sc)
    fwd = unit(np.array([fwd[0], fwd[1], 0.0]))
    up = np.array([0, 0, 1.0])
    side = np.cross(fwd, up)
    x, y = base_xy
    hub = np.array([x, y, gz + 5.2])
    for ang in (0.3, 2.4, 4.4):  # tripod of exhaust pipe
        o = side * np.cos(ang) + fwd * np.sin(ang)
        knee = hub + o * 1.6 - up * 1.4
        foot = hub + o * 2.8 + up * 0
        foot[2] = gz + 0.15
        sc.chain([hub, knee, foot], [0.32, 0.28, 0.24], K["SCRAP_DK"], k=0.05, noise=(0.03, 6, 0))
        sc.sphere(foot, 0.45, K["RUBBER"], k=0.05)
    drum = hub + up * 2.4
    sc.cylinder(drum, up, 1.75, 2.3, 0.2, K["RUST"], k=0.08, noise=(0.05, 4, 0))
    for dz in (-1.3, 0.0, 1.3):
        sc.torus(drum + up * dz, up, 1.78, 0.12, colour=K["SCRAP"], k=0.03)
    sc.cylinder(drum + fwd * 1.55 + up * 0.5, fwd, 0.5, 0.2, 0.05, K["SCRAP_DK"], k=0.04)
    hd = drum + up * 3.2
    sc.ellipsoid(hd, (1.35, 1.35, 1.0), K["SCRAP"], k=0.15)  # salvaged headlamp-housing head
    sc.cylinder(hd + fwd * 1.05, fwd, 0.62, 0.22, 0.06, K["SCRAP_DK"], k=0.04)
    sc.sphere(hd + fwd * 1.3, 0.42, "#e0301e", k=0.02, mat="glow")  # the red eye
    gun = hd + side * 1.25
    sc.capsule(gun - fwd * 0.8, gun + fwd * 3.2, 0.36, 0.3, K["SCRAP_DK"], k=0.05)  # pipe gun
    sc.cylinder(gun + fwd * 3.2, fwd, 0.36, 0.2, 0.04, None, op="s", k=0.02)
    sc.capsule(hd + up * 0.9, hd + up * 2.4 - fwd * 0.3, 0.07, 0.04, K["SCRAP_DK"], k=0.02)  # whip antenna
    sc.sphere(hd + up * 2.45 - fwd * 0.3, 0.16, K["FIRE"], k=0.02, mat="glow")
    return hd - side * 1.15 + fwd * 0.1  # the seam being welded, on the far side from the gun


def welding_bib(sc, f, K):
    """Heavy leather welding bib down the front, laid in overlapping probed panels so it follows the chest and
    belly, with a neck strap and waist ties."""
    fwd = rot(f, (0, -1, 0))
    ex = rot(f, (1, 0, 0))
    tops = []
    for i, z in enumerate(np.linspace(22.6, 13.8, 9)):
        q = sc.surface(f.t(0, -6.0, z), -fwd, reach=7.0)
        if q is None:
            continue
        w = 1.45 + 0.35 * (i / 8)
        sc.box(q + fwd * 0.12, (w, 0.16, 0.7), 0.1, K["LEATHER"], axes=(ex, fwd), k=0.25, noise=(0.02, 6, 2))
        if i == 0:
            tops = [q + fwd * 0.2 + ex * s_ * (w - 0.2) + (0, 0, 0.5) for s_ in (-1, 1)]
        if i == 5:
            for s_ in (-1, 1):  # waist ties
                side = f.t(s_ * 4.5, 0.4, z)
                qs = sc.surface(side, unit(f.t(0, 0.4, z) - side), reach=4.0)
                if qs is not None:
                    sc.capsule(q + fwd * 0.2 + ex * s_ * w, qs, 0.17, 0.15, K["LEATHER_DK"], k=0.08)
    neck = f.t(0, 0.6, 24.6)
    for t in tops:  # neck strap
        sc.capsule(t, neck + ex * np.sign(np.dot(t - neck, ex)) * 0.9, 0.18, None, K["LEATHER_DK"], k=0.08)
    with sc.detail(0.1):  # scorch marks, low contrast
        for x, z in ((-0.6, 18.0), (0.5, 16.2), (-0.2, 20.4)):
            q = sc.surface(f.t(x, -6.0, z), -fwd, reach=7.0)
            if q is not None:
                sc.ellipsoid(q, (0.45, 0.05, 0.3), "#3a2418", axes=(ex, fwd), k=0.02, sharp=1.0)


def rd_engineer(sc):
    """Scrapper with his welding mask down, torching a seam on his junk sentry bot; a giant wrench over his
    shoulder, gas bottles on his back with a hose to the torch, tool pouches on the belt."""
    K = rd.K
    f = rd.raider(sc, 23, "#b07a56", legs=WIDE, build="heavy", lean=0.2, twist=0.4, head_turn=0.25, head_tilt=0.25)
    f.trousers(K["LEATHER_DK"], thick=0.26)
    f.boots(K["LEATHER"], height=0.5, cuff=K["SCRAP"])
    f.torso()
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.3)
    f.belt(17.3, K["LEATHER_DK"], K["CHROME"], thick=0.5)
    welding_bib(sc, f, K)
    W = junk_bot(sc, (4.9, -5.4), (-0.5, -1, 0), K)
    G = np.array([0.2, -5.4, 18.6])
    d = unit(W - G)
    grip(f, R, G, d, rot(f, (0, 0, -1)), pole=(-1, 0.3, -0.5))
    gw = f.J["shoulderL"] + rot(f, (2.3, -2.6, -4.3))  # wrench held out from the body, its shaft clear of the
    gd = unit(rot(f, (0.4, 0.35, 0.85)))                 # shoulder and pauldron, head up and out to the left
    grip(f, L, gw, gd, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.6))
    for sd in (R, L):
        rd.wraps(sc, f, sd, K["LEATHER"])
    rd.tyre_pauldron(sc, f, L)
    # welding torch and flame
    g = f.J["gripR"]
    with sc.scaled(1.4, pivot=g):
        sc.capsule(g - d * 0.9, g + d * 0.7, 0.3, 0.28, K["BRASS"], k=0.04)
        sc.capsule(g + d * 0.7, g + d * 2.4 + rot(f, (0, 0, -0.2)), 0.14, 0.1, K["CHROME"], k=0.03)
        tip = g + d * 2.4 + rot(f, (0, 0, -0.2))
        sc.cylinder(g + d * 0.1 + rot(f, (0, 0, 0.42)), rot(f, (0, 0, 1)), 0.22, 0.1, 0.04, K["RUST"], k=0.03)
    tip = g + (tip - g) * 1.4
    sc.capsule(tip, W, 0.22, 0.32, "#8ad8ff", k=0.06, sharp=0.8, mat="glow")  # the blue cutting flame
    sc.sphere(W, 0.6, "#fff3cf", k=0.1, mat="glow")
    for i, ang in enumerate(np.linspace(0, 2 * np.pi, 7, endpoint=False)):  # spray of sparks
        o = np.array([np.cos(ang), np.sin(ang) * 0.6, -0.4 - 0.3 * np.sin(ang * 2)])
        sc.capsule(W, W + o * (1.2 + 0.25 * (i % 3)), 0.1, 0.03, K["FIRE"], k=0.02, mat="glow")
    # gas bottles and the hose
    bottles = []
    for x in (-1.0, 1.0):
        q, n = on_back(sc, f, x, 21.0)
        c = q + n * 0.65
        sc.capsule(c - np.array([0, 0, 2.3]), c + np.array([0, 0, 2.0]), 0.9, None, K["RUST"] if x < 0 else "#3e5a3a",
                   k=0.12)
        sc.cylinder(c + np.array([0, 0, 3.0]), (0, 0, 1), 0.4, 0.3, 0.05, K["BRASS"], k=0.04)
        bottles.append(c)
    sc.chain([bottles[0] - np.array([0, 0, 2.6]), f.t(-2.4, 1.6, 16.4), f.t(-2.9, -1.4, 16.2),
              f.J["gripR"] - d * 1.3], [0.2, 0.2, 0.2, 0.2], K["RUBBER"], k=0.08)
    for c in bottles:
        sc.capsule(c + np.array([0, 0, 1.0]), c + rot(f, (0, -2.0, 0.6)), 0.24, None, K["LEATHER_DK"], k=0.06)
    rd.wrench(sc, f.J["gripL"], unit(f.J["gripaxisL"]) if np.dot(f.J["gripaxisL"], gd) > 0 else -unit(f.J["gripaxisL"]),
              size=1.6)
    tool_belt(sc, f, K["LEATHER"], K["SCRAP"], K["WOOD"], xs=(-1.9, 1.9), seed=3)
    f.head()
    rd.mohawk(sc, f, "#c06a1e", 1.0)
    # welding mask flipped down: a dark plate with a green glass slit
    hd = f.J["head"]
    fwd = unit(f.hp(0, -1, 0) - hd)
    upv = unit(f.hp(0, 0, 1) - hd)
    sd = np.cross(fwd, upv)
    q = sc.surface(f.hp(0, -4.5, -0.3), -fwd, reach=5.0)
    mc = hd + fwd * 2.0 - upv * 0.3
    sc.ellipsoid(hd + fwd * 0.05 - upv * 0.2, (1.72, 2.0, 2.0), K["SCRAP_DK"], axes=(sd, fwd), shell=0.13, k=0.15,
                 clip=(-fwd, hd + fwd * 0.45), clipk=0.05, noise=(0.02, 5, 0))  # mask shell hugging the face
    sc.box(mc + fwd * 0.38 + upv * 0.45, (0.85, 0.12, 0.3), 0.06, K["GLASS"], axes=(sd, fwd), k=0.03, mat="gloss")
    sc.box(mc + fwd * 0.3 + upv * 0.45, (1.0, 0.12, 0.42), 0.06, K["SCRAP"], axes=(sd, fwd), k=0.03)  # lens frame
    sc.torus(f.hp(0, 0.1, 0.35), unit(upv + fwd * 0.15), 1.62, 0.13, Rv=1.78, colour=K["LEATHER_DK"], k=0.05)
    crown = [hd + (fwd * np.cos(t) + upv * np.sin(t)) * 1.68 for t in np.linspace(0.55, 2.4, 6)]
    sc.chain(crown, [0.13] * 6, K["LEATHER_DK"], k=0.05)  # strap over the crown
    for s_ in (-1, 1):
        sc.sphere(f.hp(s_ * 1.6, 0.1, 0.3), 0.26, K["SCRAP"], k=0.03)  # pivot bolts
    return f


# ---------------------------------------------------------------- marines: combat engineer
def mr_engineer(sc):
    """Combat engineer sweeping a mine detector over a half-buried mine, his free hand pressing the headset to
    his ear; a red marker flag stuck in the dirt beside it, entrenching tool on the hip, rifle slung."""
    M = mr.M
    f = mr.marine(sc, 24, mr.STRIDE, drop=0.8, lean=0.15, twist=-0.2, head_turn=-0.1, head_tilt=0.3)
    gz = ground(sc)
    G = np.array([-3.4, -3.6, 17.0])
    D = np.array([-1.6, -8.4, gz + 1.3])
    d = unit(D - G)
    grip(f, R, G, d, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.4))
    ear = f.hp(1.95, 0.0, -0.1)
    place_hand(f, L, ear + rot(f, (0.45, 0, 0)), (0, 0, 1), rot(f, (-1, 0, 0)), "open", pole=(1, 0.0, -1))
    mr.finish(sc, f, 24, web_kw=dict(pouches=2, canteen=False))
    g = f.J["gripR"]
    # the detector: armrest cuff, handle, shaft, control box, search head
    side = unit(np.cross(d, (0, 0, 1)))
    sc.capsule(g - d * 1.8, D - d * 1.1, 0.2, 0.18, M["GUN_LT"], k=0.04)
    sc.capsule(g - d * 0.7, g + d * 0.7, 0.3, None, M["BLACK"], k=0.04, noise=(0.02, 10, 2))
    sc.box(g - d * 2.3 + np.array([0, 0, 0.3]), (0.55, 0.85, 0.5), 0.12, M["POLY"], axes=(side, d), k=0.08)
    sc.sphere(g - d * 2.0 + np.array([0, 0, 0.82]), 0.18, M["GLOW"], k=0.02, mat="glow")
    sc.capsule(D - d * 1.1, D + np.array([0, 0, 0.25]), 0.2, None, M["POLY"], k=0.04)
    sc.ellipsoid(D, (1.75, 1.45, 0.24), M["POLY"], k=0.08)
    sc.torus(D, (0, 0, 1), 1.6, 0.14, colour=M["BLACK"], k=0.03)
    # the mine, half buried, and a marker flag in the dirt
    mn = np.array([-0.6, -9.1, gz])
    sc.cylinder(mn + np.array([0, 0, 0.15]), (0, 0, 1), 1.25, 0.45, 0.25, M["OLIVE"], k=0.1)
    sc.cylinder(mn + np.array([0, 0, 0.72]), (0, 0, 1), 0.38, 0.18, 0.06, M["GUN_LT"], k=0.03)
    fl = np.array([-4.8, -7.5, gz])
    sc.capsule(fl - np.array([0, 0, 0.3]), fl + np.array([0, 0, 5.2]), 0.11, None, M["GUN_LT"], k=0.03)
    for i in range(5):
        t = i / 4
        sc.box(fl + np.array([-0.95 - 0.1 * np.sin(t * 3), 0.1 * np.sin(t * 4), 4.6 - t * 1.4]),
               (1.0, 0.05, 0.2), 0.04, "#a8322a", k=0.12)
    # headset: cups on both ears, cable down to the control box
    hd = f.J["head"]
    cups = []
    for s_ in (-1, 1):
        p0 = f.hp(s_ * 3.5, 0.0, -0.1)
        q = sc.surface(p0, unit(hd - p0), reach=4.0)
        if q is not None:
            n = unit(q - hd)
            sc.cylinder(q + n * 0.2, n, 0.62, 0.28, 0.1, M["BLACK"], k=0.06)
            cups.append(q + n * 0.25)
    if cups:
        sc.chain([cups[0], cups[0] + rot(f, (-0.4, 0.6, -2.5)), f.t(-3.1, 0.6, 19.0), g - d * 2.3],
                 [0.1, 0.1, 0.1, 0.1], M["BLACK"], k=0.04)
    # rifle slung on the back, entrenching tool on the left hip
    P0 = f.t(0.2, 2.75, 21.0)
    mr.mr_rifle(sc, P0, unit(rot(f, (0.72, 0.05, -0.68))), rot(f, (0, 1, 0)))
    sc.capsule(f.J["shoulderR"] + (0, 0, 0.3), f.t(1.8, -1.8, 16.8), 0.2, None, M["WEB"], k=0.06)
    hp = f.J["hipL"] + rot(f, (1.2, 0.9, 0.6))
    dn = unit(rot(f, (0.15, 0.3, -1)))
    ax = rot(f, (1, 0, 0))
    sc.capsule(hp + dn * 0.2, hp - dn * 2.8, 0.22, None, M["BROWN"], k=0.05)
    sc.box(hp + dn * 1.6, (0.95, 0.12, 1.2), 0.12, M["GUN_LT"], axes=(rot(f, (0, 1, 0)), dn), k=0.05)
    sc.box(hp + dn * 1.5, (1.05, 0.2, 1.35), 0.14, M["WEB"], axes=(rot(f, (0, 1, 0)), dn), k=0.05)
    sc.torus(hp - dn * 2.8, ax, 0.4, 0.09, colour=M["GUN_LT"], k=0.03)
    engineer_gadgets(sc, f, gz)
    engineer_gadgets2(sc, f, gz)
    goggles(sc, f, M["BLACK"], "#3a4a4e", strap=M["OLIVE"], z=1.55, r=0.5)
    return f


def engineer_gadgets(sc, f, gz):
    """mr_engineer's kit: demolition charges and a multitool on the vest, a hammer and pliers on the belt, a
    detonator box with a spool of firing wire, and a mine-probe pushed into the dirt by the mine."""
    M = mr.M
    fw = unit(rot(f, (0, -1, 0)))
    sd = unit(rot(f, (1, 0, 0)))
    up = np.array([0, 0, 1.0])
    CHG, TAPE = "#8a7d52", "#2e2f2a"

    def on_front(x, z, reach=5):
        o = f.t(x, 0, z)
        q = sc.surface(o - fw * reach, fw, reach=reach + 1)
        return None if q is None or np.linalg.norm(q - o) > 3.0 else q

    # demolition charge pack: three taped blocks strapped across the left chest, a det-cord loop on top
    q = on_front(1.15, 21.6)
    if q is not None:
        for i in range(3):
            c = q - fw * 0.38 + up * (0.75 - 0.72 * i)
            sc.box(c, (0.7, 0.36, 0.32), 0.07, CHG, axes=(sd, -fw), k=0.05)
            sc.box(c - fw * 0.02, (0.72, 0.38, 0.06), 0.02, TAPE, axes=(sd, -fw), k=0.02)
        top = q - fw * 0.4 + up * 1.15
        sc.chain([top - sd * 0.5, top + up * 0.5 - fw * 0.2, top + sd * 0.5], [0.08] * 3, "#c23a2a", k=0.04)
    # multitool clipped on the right side of the vest: closed handles and plier jaws
    q = on_front(-1.25, 21.9)
    if q is not None:
        c = q - fw * 0.2
        sc.box(c, (0.24, 0.16, 0.55), 0.06, M["GUN_LT"], axes=(sd, -fw), k=0.04, mat="metal")
        for s_ in (-1, 1):
            sc.capsule(c + up * 0.55 + sd * s_ * 0.08, c + up * 1.0 + sd * s_ * 0.03, 0.07, 0.04, M["GUN_LT"],
                       k=0.03, mat="metal")
        sc.capsule(c + sd * 0.22, c + sd * 0.22 - up * 0.4, 0.05, None, M["BLACK"], k=0.02)  # clip
    # tools hung on the belt front-right: a claw hammer and pliers
    belt = f.t(-1.9, 0, 17.2)
    q = sc.surface(belt - fw * 5, fw, reach=6)
    if q is not None and np.linalg.norm(q - belt) > 3.0:
        q = None
    if q is not None:
        h0 = q - fw * 0.25
        sc.capsule(h0, h0 - up * 2.4 + sd * -0.25, 0.16, 0.14, M["BROWN"], k=0.04)  # hammer handle
        hh = h0 - up * 2.55 + sd * -0.27
        sc.box(hh, (0.65, 0.2, 0.2), 0.06, M["GUN"], axes=(sd, -fw), k=0.04, mat="metal")
        sc.capsule(hh - sd * 0.65, hh - sd * 1.0 + up * 0.3, 0.1, 0.05, M["GUN"], k=0.03, mat="metal")  # claw
        p0 = q - fw * 0.22 + sd * 0.55
        for s_ in (-1, 1):  # pliers
            sc.capsule(p0, p0 - up * 1.5 + sd * s_ * 0.18, 0.08, 0.07, "#a8322a", k=0.03)
        sc.capsule(p0, p0 + up * 0.5, 0.1, 0.06, M["GUN_LT"], k=0.03, mat="metal")
    # detonator box on the left hip, plunger handle up, a spool of firing wire beside it
    q = sc.surface(f.t(2.2, 0, 16.8) - fw * 5, fw, reach=6)
    if q is not None and np.linalg.norm(q - f.t(2.2, 0, 16.8)) > 3.0:
        q = None
    if q is not None:
        db = q - fw * 0.5 - up * 0.3
        sc.box(db, (0.55, 0.45, 0.5), 0.08, M["OLIVE"], axes=(sd, -fw), k=0.05)
        sc.capsule(db + up * 0.5, db + up * 1.2, 0.08, None, M["GUN_LT"], k=0.02, mat="metal")  # plunger rod
        sc.capsule(db + up * 1.2 - sd * 0.4, db + up * 1.2 + sd * 0.4, 0.12, None, M["BLACK"], k=0.03)  # T-handle
        for s_ in (-1, 1):
            sc.sphere(db - fw * 0.46 + sd * s_ * 0.25 + up * 0.15, 0.1, M["BRASS"], k=0.02, mat="metal")  # terminals
        sp = db + sd * 0.95 - up * 0.1
        sc.cylinder(sp, sd, 0.5, 0.28, 0.05, M["GUN"], k=0.03)  # spool flanges and drum
        sc.cylinder(sp, sd, 0.38, 0.3, 0.06, "#c23a2a", k=0.03)
        sc.capsule(db - sd * 0.0, sp, 0.1, None, M["GUN"], k=0.03)  # axle into the box side
        wire = [sp - fw * 0.38 - up * 0.1, sp - fw * 0.6 - up * 1.4, sp - fw * 0.5 + sd * 0.3 - up * 3.0]
        sc.chain(wire, [0.07] * 3, "#c23a2a", k=0.03)  # a loose end of firing wire
    # mine-probe pushed into the dirt beside the mine, T-handle up
    pb = np.array([1.4, -8.2, gz - 0.4])
    pt = pb + unit((0.25, 0.35, 1)) * 4.6
    sc.capsule(pb, pt, 0.09, None, M["GUN_LT"], k=0.02, mat="metal")
    hx = unit(np.cross(pt - pb, (0, 1, 0)))
    sc.capsule(pt - hx * 0.55, pt + hx * 0.55, 0.17, None, M["POLY"], k=0.03)
    sc.capsule(pt - unit(pt - pb) * 0.9, pt, 0.16, 0.18, M["POLY"], k=0.03)  # grip


def engineer_gadgets2(sc, f, gz):
    """More of mr_engineer's kit: a scout drone docked on his left shoulder pad, a data pad strapped to his left
    forearm, a cutting torch on his right thigh, a coil of det-cord on his right hip and a sensor beacon on a
    tripod planted by the mine."""
    M = mr.M
    up = np.array([0, 0, 1.0])
    SCREEN, CORD = "#7affc8", "#8a7d52"
    sc.material("glow", SCREEN)
    # scout drone clamped on top of the left shoulder pad: a flat body, four rotor rings and a lens
    sh = f.J["shoulderL"]
    q = sc.surface(sh + np.array([0.2, 0.2, 4.0]), (0, 0, -1), reach=5)
    if q is not None:
        c = q + up * 0.45
        xr, yb = unit(rot(f, (1, 0, 0))), unit(rot(f, (0, 1, 0)))
        sc.capsule(q - up * 0.1, c, 0.16, None, M["GUN_LT"], k=0.03)                                  # dock clamp
        sc.box(c, (0.5, 0.42, 0.16), 0.08, M["ARMOR"], axes=(xr, yb), k=0.04, sharp=0.97)
        for sx in (-1, 1):
            for sy in (-1, 1):
                r_ = c + xr * sx * 0.75 + yb * sy * 0.68
                sc.capsule(c, r_, 0.08, None, M["ARMOR_LT"], k=0.02)
                sc.torus(r_ + up * 0.06, up, 0.36, 0.07, colour=M["ARMOR_LT"], k=0.02)
                sc.sphere(r_ + up * 0.06, 0.1, M["GUN"], k=0.01)                                      # rotor hub
        sc.sphere(c - yb * 0.44, 0.13, M["LENS"], k=0.01, sharp=1.0, mat="glow")
    # data pad strapped to the outside of the left forearm, its screen lit
    el, wr = f.J["elbowL"], f.J["wristL"]
    a = unit(wr - el)
    mid = el + (wr - el) * 0.45
    n = mr._perp(a, mid - f.J["chest"])
    if np.linalg.norm(n) > 0.3:
        n = unit(n)
        q = mr._on_limb(sc, mid, n, reach=2.0, near=1.5)
        if q is not None:
            lat = unit(np.cross(a, n))
            c = q + n * 0.22
            sc.box(c, (0.5, 0.12, 0.7), 0.06, M["POLY"], axes=(lat, n), k=0.03, sharp=0.97)
            with sc.detail(0.06):
                sc.box(c + n * 0.1, (0.38, 0.04, 0.52), 0.03, SCREEN, axes=(lat, n), k=0.01, sharp=1.0, mat="glow")
            for t_ in (-0.45, 0.45):
                sc.box(c + a * t_ - n * 0.15, (0.62, 0.32, 0.1), 0.05, M["WEB"], axes=(lat, n), k=0.03)
    # cutting torch strapped to the outside of the right thigh: fuel bottle, hose and nozzle
    hip, kn = f.J["hipR"], f.J["kneeR"]
    a = unit(kn - hip)
    n = unit(mr._perp(a, (-1, 0.15, 0)))
    q = mr._on_limb(sc, hip + (kn - hip) * 0.55, n)
    if q is not None:
        c = q + n * 0.45
        sc.capsule(c - a * 0.8, c + a * 0.8, 0.4, None, "#a8322a", k=0.04)                            # fuel bottle
        sc.cylinder(c - a * 1.25, -a, 0.2, 0.15, 0.04, M["GUN_LT"], k=0.02, mat="metal")              # valve
        tip = c - a * 0.6 + n * 0.55 + unit(np.cross(a, n)) * 0.3
        sc.chain([c - a * 1.35, c - a * 1.6 + n * 0.3, tip], [0.09] * 3, M["BLACK"], k=0.03)          # hose
        sc.capsule(tip, tip + a * 1.1, 0.12, 0.08, M["GUN_LT"], k=0.02, mat="metal")                  # nozzle
        for t_ in (-0.5, 0.5):
            sc.torus(c + a * t_, a, 0.42, 0.07, colour=M["WEB"], k=0.02)
    # coil of det-cord hung on the right hip, behind the holster line
    o = f.t(-2.0, 1.1, 16.3)
    q = sc.surface(o + rot(f, (-4, 0, 0)), rot(f, (1, 0, 0)), reach=5)
    if q is not None:
        xr = unit(rot(f, (1, 0, 0)))
        sc.torus(q - xr * 0.2, xr, 0.68, 0.17, colour=CORD, k=0.05)
        sc.torus(q - xr * 0.3, xr, 0.55, 0.13, colour=CORD, k=0.05)
    # sensor beacon on a tripod by the mine: legs in the dirt, a sensor head, a whip antenna and a lamp
    b = np.array([3.6, -6.4, gz])
    hd = b + up * 2.6
    for ang in (0.3, 2.4, 4.5):
        ft = b + np.array([np.cos(ang), np.sin(ang), 0]) * 1.4 - up * 0.2
        sc.capsule(ft, hd - up * 0.3, 0.1, None, M["GUN_LT"], k=0.03)
    sc.box(hd, (0.45, 0.45, 0.35), 0.1, M["ARMOR"], k=0.04, sharp=0.97)
    sc.capsule(hd + up * 0.3, hd + up * 2.2 + np.array([0.2, 0.1, 0]), 0.11, 0.09, M["BLACK"], k=0.02)
    sc.sphere(hd + np.array([0, -0.46, 0.05]), 0.14, M["GLOW"], k=0.01, sharp=1.0, mat="glow")


# ---------------------------------------------------------------- cultists: reliquary-smith
def gear(sc, c, n, r, colour, teeth=None, hub=None, th=0.16):
    """A toothed brass gear wheel facing n: rim, spokes, hub, square teeth."""
    n = unit(n)
    a, b = perp_frame(n)
    sc.torus(c, n, r * 0.82, max(0.14, r * 0.13), colour=colour, k=0.03)
    for k_ in range(3 if r < 1.2 else 4):
        ang = np.pi * k_ / (3 if r < 1.2 else 4)
        dv = a * np.cos(ang) + b * np.sin(ang)
        sc.capsule(c - dv * r * 0.8, c + dv * r * 0.8, max(0.1, r * 0.08), None, colour, k=0.03)
    sc.cylinder(c, n, r * 0.22, th * 1.6, 0.04, hub or colour, k=0.03)
    for ang in np.linspace(0, 2 * np.pi, int(8 + r * 7) if teeth is None else teeth, endpoint=False):
        dv = a * np.cos(ang) + b * np.sin(ang)
        sc.box(c + dv * (r * 0.82 + max(0.14, r * 0.13) + 0.08), (0.14, 0.16, th), 0.03, colour,
               axes=(dv, np.cross(n, dv)), k=0.02)


def ct_engineer(sc):
    """Reliquary-smith inside his own Rube Goldberg contraption: a brass kettle boiling over a cluster of
    candles feeds a pipe he throttles at a valve wheel, the pipe wrapping round his waist to a train of gears
    strapped to his back; a push-rod over his shoulder works the lever in his right hand, a clockwork eye on a
    gooseneck peers over his hood, and a chute spirals down round him, rolling bone balls to ring a bell."""
    C = ct.C
    B, BD, BR = C["BRASS"], C["BRASS_DK"], "#9a5a32"  # brass, dark brass, copper pipe
    f = ct.cultist(sc, 25, STAND, drop=0.6, lean=0.1, head_turn=0.25, head_tilt=0.15)
    gz = ground(sc)
    up = np.array([0, 0, 1.0])
    # the candle-powered kettle on its tripod, front left
    K = np.array([4.5, -4.9, gz])
    kc = K + up * 7.4
    for a in np.linspace(0.4, 2 * np.pi + 0.4, 3, endpoint=False):
        o = np.array([np.cos(a), np.sin(a), 0])
        sc.capsule(K + o * 1.9 + up * 0.1, kc - up * 0.9 + o * 1.0, 0.16, None, C["IRON"], k=0.04)
    sc.ellipsoid(kc, (1.45, 1.45, 1.2), B, k=0.15)
    sc.torus(kc, up, 1.42, 0.1, colour=BD, k=0.03)
    sc.capsule(kc + np.array([-1.0, -0.6, 0.3]), kc + np.array([-1.9, -1.2, 1.0]), 0.22, 0.12, B, k=0.04)  # spout
    sc.sphere(kc + up * 1.25, 0.3, BD, k=0.04)
    for j, a in enumerate(np.linspace(0, 2 * np.pi, 5, endpoint=False)):  # candles burning under it
        q = K + np.array([np.cos(a), np.sin(a), 0]) * (0.75 if j else 0.0)
        hh = 0.7 + 0.25 * (j % 3)
        sc.cylinder(q + up * (0.1 + hh), up, 0.3, hh, 0.07, C["WAX"], k=0.08)
        ct.candle_flame(sc, q + up * (0.15 + 2 * hh), 0.8)
    sc.ellipsoid(K + up * 0.1, (1.5, 1.4, 0.22), C["WAX"], k=0.2)
    # hands: right on the lever, left on the valve wheel
    V = np.array([3.3, -3.6, 17.4])
    P = np.array([-4.9, -3.0, gz + 8.0])  # lever pivot on its post
    G = np.array([-4.2, -3.7, 17.2])
    ld = unit(G - P)
    grip(f, R, G, ld, (1, 0, 0), pole=(-1, 0.4, -0.4))
    vn = unit(np.array([0.3, -1.0, 0.1]))
    grip_pt = V + np.array([0, 0, 0.95])
    grip(f, L, grip_pt, np.cross(vn, up), (0, 0, -1), pole=(1, 0.2, -0.8))
    ct.finish(sc, f, kind="eye")
    # the lever and its post
    sc.capsule(np.array([P[0], P[1], gz]), P, 0.32, 0.26, C["IRON"], k=0.05)
    sc.sphere(P, 0.45, BD, k=0.04)
    sc.capsule(P, G + ld * 1.0, 0.2, 0.18, B, k=0.04)
    sc.sphere(G + ld * 1.15, 0.38, C["MASK"], k=0.04)  # bone knob
    # the steam pipe: kettle up to the valve, round the waist, up the back
    sc.chain([kc + up * 1.1, kc + up * 3.0 + np.array([-0.3, 0.3, 0]), V + np.array([0.5, -0.3, -2.0]), V],
             [0.3, 0.3, 0.3, 0.3], BR, k=0.08)
    gear(sc, V, vn, 0.85, BD, teeth=0)  # the valve handwheel
    sc.sphere(V, 0.3, B, k=0.04)
    # backplate and gear train on the back
    q, ob = on_back(sc, f, 0.0, 20.8)
    bp = q + ob * 0.3
    ex = rot(f, (1, 0, 0))
    sc.box(bp, (1.9, 0.28, 2.3), 0.12, BD, axes=(ex, ob), k=0.1)
    for sx in (-1, 1):  # harness straps
        sc.capsule(bp + ex * sx * 1.4 + up * 2.0, f.J["shoulder" + ("L" if sx > 0 else "R")] + up * 0.7, 0.22, None,
                   "#4a2e22", k=0.08)
    pipe_ring = []
    cz = 18.6
    for t in np.linspace(0, 1, 9):  # round the left side of the waist and behind
        a = -0.75 + t * 2.2
        pipe_ring.append(f.t(3.75 * np.sin(a + 0.95), -3.0 * np.cos(a + 0.95), cz + 1.6 * t))
    sc.chain([V, V + np.array([0.6, 0.5, 0.4])] + pipe_ring[2:] + [bp + ex * 1.2 + ob * 0.4 - up * 1.4],
             [0.3] * (len(pipe_ring) + 1), BR, k=0.08)
    g1 = bp + ob * 0.55 - up * 0.2
    gear(sc, g1, ob, 1.8, B)
    g2 = g1 + ex * -2.1 + up * 2.0
    gear(sc, g2, ob, 1.0, BD)
    g3 = g1 + ex * 1.9 + up * 2.3
    gear(sc, g3, ob, 0.85, B)
    for gg in (g2, g3):
        sc.capsule(bp + (gg - bp) * 0.3, gg - ob * 0.1, 0.22, None, BD, k=0.04)  # axle brackets
    sc.sphere(g1 + ob * 0.3, 0.35, C["SIGIL"], k=0.02, mat="glow")
    # push-rod from the small gear over the right shoulder down to the lever
    lm = P + (G - P) * 0.45
    sh = f.J["shoulderR"]
    sc.chain([g2 + ob * 0.3, sh + np.array([-1.3, 1.2, 2.2]), sh + np.array([-2.4, -1.2, 0.6]), lm],
             [0.17, 0.17, 0.17, 0.17], C["IRON"], k=0.04)
    for p_ in (g2 + ob * 0.3, lm):
        sc.sphere(p_, 0.3, BD, k=0.03)
    # the clockwork eye on a gooseneck from the top gear, peering over his hood at the work
    e = f.hp(1.6, -2.6, 2.6)
    neck = [g3 + ob * 0.2, g3 + up * 2.6 + ob * 0.3, f.hp(1.9, 0.9, 3.6), f.hp(1.9, -1.4, 3.6), e + up * 0.6]
    sc.chain(neck, [0.2, 0.2, 0.18, 0.16, 0.16], BD, k=0.05)
    for t_ in np.linspace(0.1, 0.9, 7):
        i = int(t_ * 4)
        sc.torus(neck[i] + (neck[i + 1] - neck[i]) * (t_ * 4 - i), unit(neck[i + 1] - neck[i]), 0.22, 0.06, colour=B,
                 k=0.02)
    sc.sphere(e, 0.75, B, k=0.05)
    look = unit(np.array([0.2, -1.0, -1.0]))
    sc.sphere(e + look * 0.45, 0.45, C["MASK"], k=0.03)
    sc.sphere(e + look * 0.72, 0.24, C["SIGIL"], k=0.02, mat="glow")
    sc.torus(e + look * 0.35, look, 0.68, 0.1, colour=BD, k=0.02)
    # the chute: a rail spiralling down round him from the back plate to a bell on the base
    rail = []
    for t in np.linspace(0, 1, 40):
        a = np.pi / 2 + 0.35 - t * 2 * np.pi * 0.95
        rr = 3.1 + 1.0 * t
        rail.append(np.array([rr * np.cos(a), 0.2 + rr * np.sin(a), (bp[2] - 2.3) + (gz + 0.9 - bp[2] + 2.3) * t]))
    rail[0] = bp - up * 2.0 + ob * 0.2
    sc.chain(rail, [0.2] * len(rail), BD, k=0.05)
    for i in (6, 16, 27):  # bone balls rolling down it
        sc.sphere(rail[i] + up * 0.55, 0.48, C["MASK"], k=0.03)
    for i in (12, 24, 34):  # stays down to the ground
        sc.capsule(rail[i], np.array([rail[i][0], rail[i][1], gz]), 0.12, None, C["IRON"], k=0.03)
    end = rail[-1]
    bell = end + np.array([np.cos(np.pi / 2 + 0.35 - 2 * np.pi * 0.95), 0.0, 0]) * 0.0 + up * 1.6
    sc.capsule(np.array([end[0], end[1], gz]), bell + up * 1.0, 0.15, None, C["IRON"], k=0.03)
    sc.cone(bell[0], bell[1], bell[2] - 0.6, bell[2] + 0.7, 0.85, 0.4, B, folds=1, famp=0.0, expo=1.6, k=0.08,
            shell=0.12)
    # a flintlock tucked through the rope belt on the right hip
    ct.flintlock(sc, f.J["hipR"] + rot(f, (-1.7, -0.7, 0.9)), unit(rot(f, (0.1, -0.15, -1)) + rot(f, (0, -0.4, 0))))
    # brass loupe screwed into the mask over one eye slit
    hdf = f.J["head"]
    p0 = f.hp(0.55, -4.5, 0.1)
    q = sc.surface(p0, unit(f.hp(0.55, 0, 0.1) - p0), reach=5.0)
    if q is not None:
        n = unit(f.hp(0, -1, 0) - hdf)
        sc.cylinder(q + n * 0.35, n, 0.48, 0.42, 0.06, B, k=0.05)
        sc.cylinder(q + n * 0.8, n, 0.38, 0.04, 0.02, C["SIGIL"], k=0.02, mat="glow")
        sc.torus(q + n * 0.5, n, 0.5, 0.08, colour=BD, k=0.02)
    return f


# ---------------------------------------------------------------- the misremembered: root-wright
def vine_trap(sc, xy, top, rng):
    gz = ground(sc)
    x, y = xy
    root = np.array([x, y, gz])
    sc.ellipsoid(root + np.array([0, 0, 0.25]), (1.6, 1.4, 0.5), fae.BARK, k=0.2, noise=(0.05, 5, 1))
    stem_top = root + np.array([0.0, -0.3, 5.0])
    sc.chain([root, root + np.array([0.4, 0.2, 2.5]), stem_top], [0.5, 0.4, 0.34], fae.FERN, k=0.1,
             noise=(0.03, 6, 1))
    # the snapping jaw: two leaf lobes hinged open, toothed with thorns
    hinge = stem_top + np.array([0, 0, 0.4])
    with sc.scaled(1.6, pivot=stem_top):
        jaw(sc, hinge)
    return _tendrils(sc, hinge, top, root)


def jaw(sc, hinge):
    for sd in (-1, 1):
        o = np.array([sd * 0.55, -0.8, 0.9])
        c = hinge + o
        ax = unit(np.array([sd * 0.9, -0.5, 0.6]))
        sc.ellipsoid(c, (1.25, 0.28, 1.0), fae.FERN_LT, axes=(np.array([0, -1.0, 0]), ax), k=0.15)
        sc.ellipsoid(c + ax * 0.12, (1.1, 0.12, 0.85), fae.BERRY, axes=(np.array([0, -1.0, 0]), ax), k=0.1)
        for t in np.linspace(-0.9, 0.9, 6):  # rim thorns
            p = c + np.array([0, -1.0, 0]) * t * 1.15 + ax * 0.15 + np.array([0, 0, 0.75 * np.sqrt(1 - t * t)])
            sc.capsule(p, p + np.array([0, 0, 0.6]) - ax * 0.2, 0.09, 0.02, fae.THORN, k=0.02)


def _tendrils(sc, hinge, top, root):
    # tendrils corkscrewing up from the jaw to the seed under her palm
    for k_, ph in enumerate((0.0, 2.1, 4.2)):
        pts = []
        for t in np.linspace(0, 1, 9):
            r_ = 0.9 * (1 - t) + 0.3
            c = hinge + (top - hinge) * t
            pts.append(c + np.array([np.cos(ph + t * 7) * r_, np.sin(ph + t * 7) * r_, 0]))
        pts[-1] = top + np.array([np.cos(ph), np.sin(ph), 0]) * 0.25
        sc.chain(pts, list(np.linspace(0.2, 0.09, 9)), fae.FERN if k_ % 2 else fae.FERN_LT, k=0.05)
        for p in pts[2:7:2]:
            sc.ellipsoid(p, (0.32, 0.18, 0.06), fae.LEAF_LT, axes=(np.array([1.0, 0, 0.3]), np.array([0, 1.0, 0])),
                         k=0.03)
    for sd in (-1, 1):  # roots across the base
        sc.chain([root, root + np.array([sd * 1.6, 0.6, 0.15]), root + np.array([sd * 2.8, 0.2, 0.05])],
                 [0.3, 0.2, 0.1], fae.BARK_LT, k=0.08)


def fae_engineer(sc):
    """Root-wright down on one knee, palm held over a glowing seed that a vine-trap coils up to meet; a great
    bark-handled billhook upright in the other hand, amber goggles on her helm, cedar sword on her back."""
    f = fae.fern_soldier(sc, 26, KNEEL, drop=KNEEL_DROP, lean=0.2, head_turn=0.35, head_tilt=0.3)
    rng = np.random.default_rng(26)
    hand = f.J["shoulderL"] + np.array([0.9, -5.6, -3.0])
    place_hand(f, L, hand, (0.1, -1, -0.1), (0, 0, -1), "open", pole=(1, 0.3, -0.5))
    G = f.J["shoulderR"] + np.array([-1.0, -3.4, -4.6])
    grip(f, R, G, (0.05, -0.15, 1), (1, 0, 0), pole=(-1, 0.3, -0.6))
    fae.finish(sc, f, 26, fruit=False)
    palm = f.J["gripL"]
    seed = palm + np.array([0, 0, -0.75])
    sc.ellipsoid(seed, (0.45, 0.45, 0.6), fae.AMBER, k=0.08, mat="glow")
    sc.capsule(palm, seed, 0.2, None, fae.AMBER, k=0.1, mat="glow")
    vine_trap(sc, (seed[0] - 0.2, seed[1] - 0.4), seed + np.array([0, 0, -0.4]), rng)
    for ang in np.linspace(0, 2 * np.pi, 6, endpoint=False):  # a halo of spores
        p = seed + np.array([np.cos(ang), np.sin(ang), -0.1]) * 1.0
        sc.capsule(seed, p, 0.06, 0.04, fae.AMBER, k=0.02, mat="glow")
        sc.sphere(p, 0.12, fae.AMBER, k=0.02, mat="glow")
    # the billhook, heroic: cedar haft wrapped in moss, a curved bronze blade
    g = f.J["gripR"]
    a = unit(f.J["gripaxisR"])
    if a[2] < 0:
        a = -a
    with sc.scaled(1.5, pivot=g):
        sc.capsule(g - a * 1.6, g + a * 2.6, 0.26, 0.24, fae.BARK, k=0.05, noise=(0.03, 7, 1))
        for t in (-1.2, 1.4):
            sc.torus(g + a * t, a, 0.28, 0.08, colour=fae.MOSS, k=0.03)
        fw = unit(np.cross(a, (1, 0, 0)))
        if fw[1] > 0:
            fw = -fw
        b0 = g + a * 2.4
        pts = [b0, b0 + a * 1.4 + fw * 0.1, b0 + a * 2.3 + fw * 0.6, b0 + a * 2.5 + fw * 1.4, b0 + a * 2.0 + fw * 1.8]
        sc.chain(pts, [0.42, 0.4, 0.36, 0.24, 0.08], fae.BRONZE, k=0.06)
        sc.chain([p - fw * 0.3 for p in pts[:3]], [0.16, 0.14, 0.12], fae.BRONZE_DK, k=0.04)
    # cedar sword sheathed on the back, hilt over the left shoulder
    d = unit(rot(f, (-0.38, 0.06, -0.92)))
    top = f.t(1.45, 2.05, 24.4)
    sc.capsule(top, top + d * 8.0, 0.6, 0.45, fae.BARK, k=0.06, noise=(0.03, 7, 1))
    for t in (0.6, 3.5, 6.6):
        sc.torus(top + d * t, d, 0.62, 0.11, colour=fae.MOSS, k=0.03)
    fae.cedar_sword(sc, top - d * 1.25, d, rot(f, (0, 1, 0)), L=6.0)
    sc.capsule(f.J["shoulderL"] + (0, 0, 0.3), f.t(-1.8, -1.7, 16.6), 0.17, None, fae.MOSS, k=0.06)
    # seed pouches at the hip
    tool_belt(sc, f, fae.BARK_LT, fae.BRONZE, fae.CEDAR, xs=(-1.8,), seed=7, z=17.2)
    goggles(sc, f, fae.BRONZE, fae.AMBER, strap=fae.BARK, z=1.35, r=0.5)
    return f


ENGINEERS = {"lg_engineer": lg_engineer, "sq_engineer": sq_engineer, "rd_engineer": rd_engineer,
             "mr_engineer": mr_engineer, "ct_engineer": ct_engineer, "fae_engineer": fae_engineer}
