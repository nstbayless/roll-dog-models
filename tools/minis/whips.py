"""Whip fighters: one per army (<army>_whip), each cracking or lashing a whip in a moment of its own, built from that
army's own body, kit and face helpers so it reads as one of them. Every lash is a thick tapering chain of capsules
along a spline (lash()), and every long lash touches down on the base or wraps round something on it, so it prints.
  lg_whip      teamster sergeant leaning back into an overhead crack, the long mule-driver's lash rolling up behind
               him in a big S and snaking out along the ground
  sq_whip      trooper mid-crack, arm flung out, a single lash whirling round him in the air over his arm and pack
  rd_whip      biker in a deep crouch sweeping a bike chain sidearm, the chain snaking along the ground in front
  ma_whip      marine pivoting on one boot mid-backhand, a shock cable curling round in front, a small spark at the tip
  pa_whip      armoured brute stepping through a downward slam, a segmented power-chain smashed into a crater
  ct_whip      masked whip-priest lunging into the crack, a long barbed black bullwhip unrolling ahead in a tall S
  fmr_whip     fern soldier sunk in a long lunge, her thorn-vine whip wrapped round a stump and rooting into it
  orc_whip     orc wound right round in a low wind-up, a barbed knotted hide whip trailing behind him on the ground
  elf_whip     elf leaning back to yank a fallen sword away by its hilt with an elegant braided whip
  kobold_whip  kobold with a whip far too long for him: loops all round him and one caught round his own ankle
  skel_whip    dead drover cracking his old whip out sideways, the frayed lash falling across a cow's skull
Shared pieces: lash (the tapering spline lash), stock (a whip handle through the fist), stance/take from
quarterstaffs (legs by IK; fists on a shaft), hand (a free hand by IK)."""
import numpy as np

from body import R, L
from scene import unit, perp_frame
from marines import rot
from pikemen import grip
from squad import place_hand
from oddities import catmull
from quarterstaffs import stance
import squad as sq
import legion as lg
import raiders as rd
import powerarmour as pa
import cultists as ct
import greenskins as gs
import elfarmy as ea
import kobolds as kb
import druids as dr
from martial import strap

Z = np.array([0, 0, 1.0])
GROUND = 3.0


# ---------------------------------------------------------------- shared
def lash(sc, pts, r0, r1=0.38, colour=None, step=0.45, k=0.05, expo=1.0, **kw):
    """The whip's lash: a smooth Catmull-Rom spline through pts drawn as a chain of capsules tapering from r0 at the
    handle to r1 at the tip (r1 >= ~0.35 mm so it prints). Returns (points, radii) so callers can add knots, thorns
    or a cracker along it."""
    P = np.asarray(pts, float)
    Ls = np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1))
    n = max(int(Ls / step), 4)
    Q = catmull(P, n)
    s = np.linspace(0, 1, len(Q))
    rad = r1 + (r0 - r1) * (1 - s) ** expo
    sc.chain(Q, list(rad), colour, k=k, **kw)
    return Q, rad


def frame_at(Q, i):
    """Tangent and a perpendicular frame at sample i of a lash."""
    i = int(np.clip(i, 1, len(Q) - 2))
    t = unit(Q[i + 1] - Q[i - 1])
    u, v = perp_frame(t)
    return t, u, v


def stock(sc, g, h, back, fwd, r, colour, knob=None, wrap=None, **kw):
    """A whip handle along h through the fist at g: `back` below the fist, `fwd` beyond it. Returns the tip."""
    a, b = g - h * back, g + h * fwd
    sc.capsule(a, b, r, r * 0.85, colour, k=0.04, **kw)
    if knob:
        sc.sphere(a - h * 0.1, r * 1.35, knob, k=0.05)
    if wrap:
        for t in np.arange(0.15, 0.8, 0.09):
            sc.torus(a + (b - a) * t, h, r * 1.02, 0.08, colour=wrap, k=0.02)
    return b


def helix(c, axis, rad, z0, z1, turns, n=None, toward=None):
    """Points of a helix round an axis through c (for wraps round posts, stumps and hilts), starting on the side
    facing `toward` if given."""
    axis = unit(axis)
    c = np.asarray(c, float)
    u, v = perp_frame(axis)
    a0 = 0.0
    if toward is not None:
        w = np.asarray(toward, float) - c
        a0 = np.arctan2(np.dot(w, v), np.dot(w, u))
    n = n or int(turns * 10) + 2
    out = []
    for i in range(n):
        t = i / (n - 1)
        a = a0 + t * turns * 2 * np.pi
        out.append(c + axis * (z0 + (z1 - z0) * t) + (u * np.cos(a) + v * np.sin(a)) * rad)
    return out


def hand(f, side, g, fwd, palm, style="open", pole=None):
    place_hand(f, side, np.asarray(g, float), fwd, palm, style, pole=pole)


def cracker(sc, p, d, colour, size=0.5):
    """The frayed popper at the lash's tip."""
    d = unit(d)
    u, v = perp_frame(d)
    for i in range(3):
        o = unit(d + (u * np.cos(i * 2.1) + v * np.sin(i * 2.1)) * 0.5)
        sc.capsule(p, p + o * size * 2.2, 0.3, 0.2, colour, k=0.05)


# ---------------------------------------------------------------- legion: teamster's whip, overhead crack
def lg_whip(sc):
    """Transport sergeant leaning back into an overhead crack: right fist high above his cap, the long teamster's
    stock pointing up and back, the lash rolling up behind him in a big S and down to snake out along the mud;
    the left arm flung forward for balance. Cap, no helmet, rifle slung on the back."""
    C = lg.C
    drop, w = 1.0, 1.1
    legs = stance(drop, w, (((-3.0, 3.4, 4.1), (-0.6, -1, 0.1), (-0.45, -1, 0)),
                            ((2.6, -3.2, 4.1), (0.4, -1, 0.2), (0.3, -1, 0))))
    f = lg.soldier(sc, 81, legs=legs, drop=drop, lean=-0.18, twist=-0.3, head_turn=-0.15, head_tilt=-0.3, skin=1)
    lg.dress_body(sc, f, cross_strap=False)
    gR = f.J["shoulderR"] + rot(f, (-0.3, -0.6, 6.6))
    h = unit(rot(f, (-0.15, 0.75, 0.65)))
    grip(f, R, gR, h, pole=(-1, 0.3, 0.2))
    hand(f, L, f.J["shoulderL"] + rot(f, (1.2, -5.6, -1.2)), rot(f, (0.2, -1, -0.2)), (0, 0.3, -1), "open")
    lg.dress_arms(sc, f, follow=(R,))
    T = stock(sc, gR, h, 1.3, 5.2, 0.48, C["WOOD"], knob=C["BRASS"], wrap=C["LEATHER"])
    pts = [T, T + h * 1.5, (-2.8, 7.0, 32.6), (-5.0, 8.4, 28.8), (-7.6, 5.6, 25.6), (-8.4, 1.6, 22.4),
           (-6.8, -2.0, 18.6), (-8.2, -5.0, 14.6), (-8.8, -2.6, 10.0), (-7.8, 1.2, 6.2), (-6.4, 3.6, GROUND + 0.5),
           (-3.4, 6.6, GROUND + 0.4), (0.2, 8.4, GROUND + 0.4), (3.4, 7.2, GROUND + 0.4)]
    Q, rad = lash(sc, pts, 0.62, 0.4, C["LEATHER"], noise=(0.015, 10, 1))
    sc.torus(T + h * 0.2, h, 0.5, 0.12, colour=C["BRASS"], k=0.03)
    cracker(sc, Q[-1], Q[-1] - Q[-3], C["WHITE"])
    print(f"  lg lash top z {Q[:, 2].max():.1f}")
    lg.rifle(sc, f.t(0.4, 2.45, 19.8), unit(rot(f, (-0.72, 0.05, 0.7))), rot(f, (0, 1, 0)), T=lg.RIFLE_T)
    strap(sc, f, C["LEATHER"], side=-1)
    lg.cap(sc, f)
    lg.canteen(sc, f)
    return f


# ---------------------------------------------------------------- squad: a single lash whirled round in the air
def sq_whip(sc):
    """Trooper mid-crack: stepping through on the left foot, the right arm flung out ahead at shoulder height with the
    whip's stock, and the single long lash whirling round him in the air,
    dipping low across his front, rising to skim over his outstretched left forearm and sweeping on round behind him.
    Nothing touches the ground: the lash leaves the fist and rests on the left forearm, so it prints."""
    P = sq.P
    drop = 2.0
    legs = stance(drop, 1.14, (((-3.4, 2.2, 4.1), (-0.8, -1, 0.1), (-0.2, -1, 0)),
                               ((3.0, -3.2, 4.1), (0.5, -1, 0.3), (0.45, -1, 0))))
    f = sq.soldier(sc, 82, legs=legs, drop=drop, lean=0.12, twist=-0.4, head_turn=-0.25, head_tilt=0.05)
    gR = f.J["shoulderR"] + rot(f, (-1.6, -5.7, 0.5))           # the whip arm flung out ahead at shoulder height
    h = unit(rot(f, (-0.4, -0.88, 0.12)))                        # the stock pointing on along the throw
    grip(f, R, gR, h, pole=rot(f, (-0.4, 0.2, -1)))
    gL = f.J["shoulderL"] + rot(f, (5.2, -0.6, -1.3))            # the left arm out to the side for balance
    hand(f, L, gL, rot(f, (1, -0.1, -0.15)), (0, 0, -1), "open", pole=rot(f, (0.2, 0.6, -1)))
    sq.kit(sc, f)
    sq.helmet(sc, f)
    sq.gear(sc, f, "holster", "knife")
    LASH, GRIPC, WRAP = P["GUN"], P["ARMOR_DK"], P["GUN_LT"]
    T = stock(sc, gR, h, 1.1, 2.3, 0.42, GRIPC, knob=WRAP, wrap=WRAP)
    sc.torus(T, h, 0.5, 0.13, colour=WRAP, k=0.03, mat="metal")
    # the whirl: keyframes (angle round the body, radius, height); it dips low across his front, rises to rest on the
    # outstretched left forearm and sweeps on round behind him at a wide radius
    c = f.J["pelvis"].copy()
    ang = lambda p: np.arctan2(p[1] - c[1], p[0] - c[0])
    rad_ = lambda p: np.hypot(p[0] - c[0], p[1] - c[1])
    fa = (f.J["elbowL"] + f.J["wristL"] * 2) / 3                 # on top of the left forearm
    rest1 = fa + Z * 0.8
    P1 = T + h * 1.0
    keys = [(ang(P1), rad_(P1), P1[2])]
    a1 = ang(rest1)
    while a1 < keys[-1][0] + 0.3:
        a1 += 2 * np.pi
    am = (keys[0][0] + a1) / 2
    keys += [(am, 9.0, 16.8), (a1 - 0.35, rad_(rest1) + 0.3, rest1[2] - 0.2), (a1, rad_(rest1), rest1[2]),
             (a1 + 1.2, 8.2, rest1[2] - 0.9), (a1 + 2.0, 7.6, rest1[2] - 1.8)]
    K_ = np.array(keys)
    pts = [T, P1]
    for a in np.arange(K_[0, 0] + 0.45, K_[-1, 0] + 1e-6, 0.3):
        r_, z_ = np.interp(a, K_[:, 0], K_[:, 1]), np.interp(a, K_[:, 0], K_[:, 2])
        pts.append(np.array([c[0] + r_ * np.cos(a), c[1] + r_ * np.sin(a), z_]))
    k_ = int(np.argmin([np.linalg.norm(p_ - rest1) for p_ in pts[2:]])) + 2  # pass exactly over the forearm
    pts[k_] = rest1
    Q, rad = lash(sc, pts, 0.46, 0.34, LASH, step=0.35, expo=1.3, mat="satin")
    cracker(sc, Q[-1], Q[-1] - Q[-3], WRAP, size=0.5)
    gap = min(np.linalg.norm(Q - rest1, axis=1))
    near = min(np.linalg.norm((Q - c)[:, :2], axis=1)[len(Q) // 5:])
    print(f"  sq whip lash {len(Q)} pts, low z {Q[:, 2].min():.1f}, rest gap {gap:.2f}, nearest to body axis "
          f"{near:.1f}, rest {np.round(rest1, 1)} tip {np.round(Q[-1], 1)}")
    return f


# ---------------------------------------------------------------- raiders: bike chain, low sidearm sweep
def bike_chain(sc, Q, K, link=0.85):
    """Roller-chain links along a path: side plates as flattened rings, alternating, on a thin core."""
    sc.chain(Q, [0.26] * len(Q), K["SCRAP_DK"], k=0.03)
    seg = np.linalg.norm(np.diff(Q, axis=0), axis=1)
    acc = np.concatenate([[0], np.cumsum(seg)])
    for j, s in enumerate(np.arange(0.2, acc[-1] - 0.2, link)):
        i = int(np.searchsorted(acc, s))
        i = min(max(i, 1), len(Q) - 2)
        t, u, v = frame_at(Q, i)
        n = u if j % 2 else v
        col = K["CHROME"] if j % 2 else K["SCRAP"]
        sc.torus(Q[i], n, 0.6, 0.18, Rv=0.34, u=t, colour=col, k=0.03, mat="metal")


def snarl(sc, f, gape=0.5, width=0.5):
    """A snarling open mouth probed onto the actual face (rd.bared_teeth places by fixed offsets, which on this head
    left tooth paint smeared over the lips and chin): a carved cavity, a dark throat, and two rows of teeth set
    just inside the lips so their paint stays in the mouth."""
    x, fw, up = rd._head_axes(f)
    m = sc.surface(f.hp(0, -4.0, -1.0 - gape * 0.3), -fw)
    if m is None:
        return
    h = 0.2 + gape * 0.3
    with sc.dense(1.8), sc.detail(0.05):
        sc.ellipsoid(m + fw * 0.1, (width + 0.12, 0.6, h + 0.08), None, axes=(x, fw), op="s", k=0.05)
        sc.ellipsoid(m - fw * 0.65, (width, 0.3, h), rd.GUM, axes=(x, fw), k=0.03, sharp=1.0)
        for sz in (1, -1):  # teeth well back inside the cavity, narrower than the lips
            c = m - fw * 0.42 + up * sz * (h - 0.12)
            sc.box(c, (width * 0.6, 0.09, 0.07), 0.03, rd.TEETH, axes=(x, fw), k=0.02, sharp=1.0)


def rd_whip(sc):
    """Biker with his weight dropped onto his bent right leg, the left leg flung out straight behind to the side,
    torso twisted hard into the sweep: a length of bike chain lashed out sidearm off his right fist, snaking along
    the ground across the front of the base. Left fist up by the jaw, snarling; bare chested under a spiked tyre
    pauldron, goggles down, mohawk."""
    K = rd.K
    drop = 3.0
    legs = stance(drop, 1.18, (((-3.4, -1.2, 4.1), (-0.6, -1, 0.2), (-0.5, -1, 0)),
                               ((5.6, 3.0, 4.1), (0.3, -1, 0.3), (0.6, -0.6, 0))))
    f = rd.raider(sc, 83, "#8a5a3c", legs=legs, build="muscular", lean=0.35, twist=-0.7, drop=drop, head_turn=-0.15,
                  head_tilt=0.15, roll=0.12)
    f.trousers(K["CLOTH"], thick=0.24)
    rd.boots(f, K["LEATHER_DK"], height=0.5, cuff=K["SCRAP"])
    f.torso(chest=False)
    rd.bare_chest(sc, f)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.45)
    gR = f.J["shoulderR"] + rot(f, (-2.6, -5.0, -2.4))
    h = unit(rot(f, (-0.5, -0.7, -0.45)))
    grip(f, R, gR, h, pole=(-0.5, 1, -0.3))
    hand(f, L, f.J["shoulderL"] + rot(f, (-1.2, -2.6, 2.2)), rot(f, (-0.4, 0, 1)), rot(f, (-1, -0.3, 0)), "fist",
         pole=(1, 0.3, -1))
    for sd in (R, L):
        f.wraps(sd, K["RUBBER"], 0.5)
    T = stock(sc, gR, h, 1.0, 1.6, 0.5, K["CLOTH"], noise=(0.03, 10, 2))
    pts = [T, T + h * 1.2 + (0, 0, -1.2), (-8.0, -5.2, 6.5), (-8.4, -5.6, GROUND + 0.5), (-5.6, -7.6, GROUND + 0.45),
           (-2.0, -6.6, GROUND + 0.45), (1.4, -8.6, GROUND + 0.45), (4.6, -7.4, GROUND + 0.45),
           (6.8, -5.0, GROUND + 0.45)]
    Q = catmull(np.asarray(pts, float), 70)
    bike_chain(sc, Q, K)
    rd.tyre_pauldron(sc, f, L, spikes=True)
    f.head()
    rd.knit_brows(sc, f, "#1a1210", 1.1)
    snarl(sc, f, gape=0.5)
    rd.goggles(sc, f, on_eyes=True)
    rd.mohawk(sc, f, "#b8b0a0", 0.9)
    return f


# ---------------------------------------------------------------- marines: shock-cable whip, pivoting backhand
def ma_whip(sc):
    """Marine braced wide and pivoting through the hips, both boots planted (the back one turned out on its
    toes), mid-backhand: the right fist flung high across to his left, a shock cable curling out round in front of him and down to the ground at his right, a small
    blue spark at the tip. Left hand thrown back for balance; helmet on, rifle slung."""
    import marines as ma
    M = ma.M
    drop = 1.3
    legs = stance(drop, 1.1, (((-3.2, 3.4, 4.1), (-0.6, -1, 0.1), (-0.75, -0.7, 0)),
                              ((2.2, -2.8, 4.1), (0.5, -1, 0.25), (0.5, -1, 0))))
    f = ma.marine(sc, 84, legs, drop=drop, lean=0.12, twist=0.65, head_turn=-0.85, head_tilt=0.2)
    gR = f.J["shoulderR"] + rot(f, (4.8, -3.6, 1.0))
    h = unit(rot(f, (0.7, -0.35, 0.6)))
    grip(f, R, gR, h, pole=(-1, -0.2, -0.6))
    hand(f, L, f.J["shoulderL"] + rot(f, (2.6, 4.4, -2.2)), rot(f, (0.5, 1, -0.4)), (0, 0, -1), "open",
         pole=(1, 0.6, 0))
    ma.finish(sc, f, 84, web_kw=dict(pouches=2, canteen=False))
    T = stock(sc, gR, h, 1.1, 2.0, 0.5, M["POLY"], knob=M["GUN_LT"], mat="satin")
    pts = [T, T + h * 1.4, (7.4, -4.2, 26.0), (8.2, -6.8, 21.0), (5.6, -8.4, 15.5), (1.6, -7.6, 11.0),
           (-1.8, -8.4, 6.6), (-3.8, -7.4, GROUND + 0.5), (-6.4, -5.8, GROUND + 0.45), (-7.6, -2.6, GROUND + 0.45)]
    Q, _ = lash(sc, pts, 0.55, 0.4, M["BLACK"], mat="satin")
    for i in range(6, len(Q) - 4, 7):                                  # insulating sleeves
        t, _, _ = frame_at(Q, i)
        sc.torus(Q[i], t, 0.5, 0.1, colour=M["GUN_LT"], k=0.02)
    t, u, v = frame_at(Q, len(Q) - 2)
    tip = Q[-1]
    sc.capsule(tip - t * 0.8, tip + t * 0.4, 0.5, 0.45, M["GUN_LT"], k=0.04, mat="metal")
    sc.sphere(tip + t * 0.55, 0.36, "#7fdcff", k=0.04, mat="glow")
    for i in range(3):
        o = unit(t + (u * np.cos(i * 2.1) + v * np.sin(i * 2.1)) * 1.2)
        sc.capsule(tip + t * 0.5, tip + t * 0.5 + o * 0.8 + Z * 0.15 * i, 0.12, 0.1, "#7fdcff", k=0.03, mat="glow")
    ma.mr_rifle(sc, f.t(0.2, 2.75, 21.0), unit(rot(f, (0.72, 0.05, -0.68))), rot(f, (0, 1, 0)))
    strap(sc, f, M["WEB"], side=1)
    return f


# ---------------------------------------------------------------- power armour: segmented power-chain, slam
def power_chain(sc, Q, A, every=4):
    """Heavy segmented chain: fat armoured links, a cyan field node every few links."""
    seg = np.linalg.norm(np.diff(Q, axis=0), axis=1)
    acc = np.concatenate([[0], np.cumsum(seg)])
    sc.chain(Q, [0.34] * len(Q), A["GUN"], k=0.03, mat="metal")
    for j, s in enumerate(np.arange(0.4, acc[-1] - 0.3, 1.1)):
        i = min(max(int(np.searchsorted(acc, s)), 1), len(Q) - 2)
        t, u, v = frame_at(Q, i)
        n = u if j % 2 else v
        sc.torus(Q[i], n, 0.72, 0.24, Rv=0.44, u=t, colour=A["PLATE_DK"] if j % 2 else A["GUN_LT"], k=0.03,
                 mat="metal")
        if j % every == 2:
            sc.cylinder(Q[i] + t * 0.55, t, 0.4, 0.12, 0.04, A["CORE"], k=0.02, mat="glow")


def crater(sc, c, rng, A):
    """A small impact crater: a ring of heaved-up slab chunks."""
    c = np.asarray(c, float)
    for i in range(8):
        a = i * 2 * np.pi / 8 + rng.uniform(-0.3, 0.3)
        o = np.array([np.cos(a), np.sin(a), 0])
        p = c + o * rng.uniform(1.7, 2.3) + Z * 0.45
        sc.box(p, (rng.uniform(0.6, 0.9), rng.uniform(0.4, 0.6), rng.uniform(0.35, 0.55)), 0.08,
               (A["PLATE_DK"], A["GRIME"])[i % 2], axes=(o + Z * 0.8, np.cross(Z, o)), k=0.04)
    for i in range(5):  # cracks radiating out
        a = i * 1.26 + 0.4
        o = np.array([np.cos(a), np.sin(a), 0])
        sc.capsule(c + o * 2.4 + Z * 0.05, c + o * 3.6 + np.cross(Z, o) * 0.4 + Z * 0.05, 0.14, 0.08, A["BAND"],
                   k=0.02)


def pa_whip(sc):
    """Armoured brute stepping through a downward slam: the right gauntlet driven forward and down, a heavy
    segmented power-chain arcing from it into a small crater it has smashed in the deck, the rest of the chain
    lying where it bounced; left fist chambered back at the hip."""
    A = pa.A
    drop = 2.0
    legs = stance(drop, 1.22, (((-2.6, 4.2, 4.1), (-0.4, -1, 0.1), (-0.4, -1, 0)),
                               ((2.6, -3.4, 4.1), (0.4, -1, 0.3), (0.3, -1, 0))))
    with pa.suit(sc, 85, legs, drop=drop, lean=0.3, twist=0.5, head_turn=-0.4, head_tilt=0.25) as f:
        gR = f.J["shoulderR"] + rot(f, (0.2, -5.6, -1.6))
        h = unit(rot(f, (-0.1, -0.7, -0.7)))
        grip(f, R, gR, h, pole=(-1, 0.3, -0.6))
        hand(f, L, f.J["shoulderL"] + rot(f, (0.6, 1.8, -5.2)), rot(f, (0, -1, 0)), rot(f, (-1, 0, 0)), "fist",
             pole=(1, 0.4, -0.2))
        T = stock(sc, gR, h, 1.1, 2.4, 0.6, A["GUN_LT"], knob=A["PLATE"], mat="metal")
        sc.torus(gR + h * 1.4, h, 0.62, 0.14, colour=A["ACC"], k=0.03)
        cc = np.array([-4.6, -5.8, GROUND])
        pts = [T, T + h * 1.0, (-0.4, -8.6, 15.6), (-3.4, -8.8, 12.6), (-2.8, -8.2, 8.4), (-4.8, -6.4, GROUND + 0.6),
               (-6.6, -4.0, GROUND + 0.55), (-6.8, -1.0, GROUND + 0.55), (-5.0, 1.2, GROUND + 0.55)]
        Q = catmull(np.asarray(pts, float), 55)
        power_chain(sc, Q, A)
        crater(sc, cc, np.random.default_rng(85), A)
        pa.finish(sc, f, marks=2)
    return f


# ---------------------------------------------------------------- cultists: black bullwhip, mid-crack
def ct_whip(sc):
    """Masked whip-priest lunging into the crack: right fist flung high and forward over his head, the long black
    bullwhip's travelling loop rolling over out in front of him, the rest sweeping round his right side and behind
    him to lie across the floor right round the base, studded with iron barbs along the fall, an oxblood braid
    down the thick thong; the left hand clawing out at whoever is next."""
    C = ct.C
    drop = 1.8
    legs = stance(drop, 1.0, (((-2.6, 3.8, 4.1), (-0.4, -1, 0.1), (-0.35, -1, 0)),
                              ((2.0, -4.2, 4.1), (0.3, -1, 0.3), (0.25, -1, 0))))
    f = ct.cultist(sc, 86, legs, drop=drop, lean=0.2, twist=-0.35, head_turn=0.2, head_tilt=0.1)
    gR = f.J["shoulderR"] + rot(f, (-1.2, -3.0, 5.0))
    h = unit(np.array([-0.15, -0.75, 0.65]))           # the stock flung up and forward
    grip(f, R, gR, h, pole=(-1, 0.4, -0.3))
    hand(f, L, f.J["shoulderL"] + rot(f, (0.6, -5.4, -0.4)), rot(f, (0.1, -1, 0.3)), rot(f, (0, -1, 0.2)), "open",
         pole=(1, 0.2, -1))
    ct.finish(sc, f)
    LASH, BRAID, BARB = C["BOOT"], C["ROBE_DK"], C["IRON"]
    T = stock(sc, gR, h, 1.4, 2.4, 0.46, LASH, knob=C["BRASS"], wrap=BRAID)
    sc.torus(T, h, 0.56, 0.15, colour=C["BRASS"], k=0.03)
    # the travelling loop of the crack rolls over out in front of him; the rest of the lash sweeps out round his right
    # side and behind him, settles on the floor and runs right round the base to the popper at his front left
    G = GROUND
    pts = [T, T + h * 1.5, (-5.6, -7.4, 32.4), (-5.6, -9.2, 30.0), (-6.0, -9.0, 26.6), (-5.6, -6.8, 25.6),
           (-8.2, -5.6, 22.2), (-9.5, -1.6, 17.6), (-8.6, 3.2, 12.6), (-5.6, 7.2, 8.0), (-1.0, 9.0, G + 0.6),
           (3.8, 8.2, G + 0.4), (7.6, 4.4, G + 0.4), (8.8, -0.6, G + 0.4), (7.4, -5.4, G + 0.4), (3.8, -8.3, G + 0.45),
           (0.8, -9.0, G + 0.5)]
    Q, rad = lash(sc, pts, 0.64, 0.36, LASH, step=0.35, expo=1.7, noise=(0.012, 12, 1))
    n = len(Q)
    for i in range(1, int(n * 0.45)):                   # the oxblood braid strand spiralling down the thong
        t, u, v = frame_at(Q, i)
        a = i * 1.15
        sc.point(Q[i] + (u * np.cos(a) + v * np.sin(a)) * rad[i], BRAID)
        sc.point(Q[i] + (u * np.cos(a + np.pi) + v * np.sin(a + np.pi)) * rad[i], BRAID)
    for i in range(int(n * 0.04), int(n * 0.4), 9):     # braided knots down the thong
        t, u, v = frame_at(Q, i)
        sc.torus(Q[i], t, rad[i] * 0.95, 0.12, colour=BRAID, k=0.03)
    for j, i in enumerate(range(int(n * 0.5), n - 6, 5)):   # hooked iron barbs along the fall
        t, u, v = frame_at(Q, i)
        o = unit(u * np.cos(j * 2.4) + v * np.sin(j * 2.4))
        base_ = Q[i] + o * rad[i] * 0.5
        mid = Q[i] + o * (rad[i] + 0.4) + t * 0.08
        sc.capsule(base_, mid, 0.2, 0.15, BARB, k=0.02)
        sc.capsule(mid, mid - t * 0.35 + o * 0.12, 0.15, 0.1, BARB, k=0.02)   # hooked back up the lash
    sc.sphere(Q[-5], rad[-5] + 0.14, BRAID, k=0.03)                          # the knot where the fall begins
    cracker(sc, Q[-1], Q[-1] - Q[-3], C["ROPE"], size=0.55)
    print(f"  ct lash top z {Q[:, 2].max():.1f}, tip {Q[-1].round(1)}, hand {np.round(gR, 1)}")
    return f


# ---------------------------------------------------------------- misremembered: thorn-vine whip round a stump
def stump(sc, c, top, rng):
    import fae as fm
    c = np.asarray(c, float)
    sc.capsule(c + Z * 3.0, c + Z * top, 1.5, 1.25, fm.BARK, k=0.2, noise=(0.05, 7, 1))
    for i in range(4):
        a = i * 1.57 + rng.uniform(-0.3, 0.3)
        o = np.array([np.cos(a), np.sin(a), 0])
        sc.capsule(c + Z * 4.2, c + o * 2.4 + Z * 3.2, 0.6, 0.35, fm.BARK, k=0.2)   # roots
    sc.cylinder(c + Z * top, Z, 1.2, 0.08, 0.05, fm.BARK_LT, k=0.08)
    sc.ellipsoid(c + Z * (top - 0.4) + (0.8, 0.4, 0), (0.7, 0.6, 0.35), fm.MOSS, k=0.15, noise=(0.04, 9, 0))


def fmr_whip(sc):
    """Fern soldier sunk in a long lunge, whip arm driven straight out ahead: her living thorn-vine whip has
    snapped round a stump and the tip is already rooting into it; the free arm swept up behind her."""
    import fae as fm
    drop = 3.6
    legs = stance(drop, 0.92, (((-2.4, 5.2, 4.1), (-0.3, -1, 0.2), (-0.3, -1, 0)),
                               ((2.4, -4.6, 4.1), (0.3, -1, 0.4), (0.15, -1, 0))), female=True)
    f = fm.fern_soldier(sc, 87, legs, drop=drop, lean=0.35, twist=0.35, head_turn=-0.45, head_tilt=0.15)
    rng = np.random.default_rng(87)
    S = np.array([-5.6, -6.0, 0.0])
    stump(sc, S, 6.4, rng)
    gR = f.J["shoulderR"] + rot(f, (-0.4, -6.4, -0.8))
    h = unit(rot(f, (-0.2, -0.9, -0.15)))
    grip(f, R, gR, h, pole=(-1, 0.3, -0.8))
    hand(f, L, f.J["shoulderL"] + rot(f, (1.6, 3.6, 4.2)), rot(f, (0.3, 0.6, 1)), rot(f, (1, -0.4, 0)), "open",
         pole=(1, 0.6, -0.4))
    fm.finish(sc, f, 87, fruit=False)
    T = stock(sc, gR, h, 1.1, 1.8, 0.5, fm.BARK_LT, knob=fm.BARK, noise=(0.03, 8, 1))
    wrap = helix(S, Z, 1.85, 6.0, 4.2, 1.6, toward=gR)
    pts = [T, T + h * 1.4, (-3.0, -8.6, 17.0), (-6.8, -8.4, 14.6), (-4.4, -8.2, 11.0), (-7.4, -7.0, 8.2)] + wrap
    Q, rad = lash(sc, pts, 0.55, 0.4, fm.BRAMBLE, noise=(0.03, 8, 1))
    end = Q[-1]
    for i in range(3):  # rootlets into the stump and ground
        a = i * 2.2
        o = np.array([np.cos(a), np.sin(a), -1.2])
        lash(sc, [end, end + o * 0.7, end + o * 1.3 + Z * 0.2 - Z * 0.4], 0.38, 0.36, fm.BRAMBLE)
    W = []                                     # a second, thinner bramble cane twisting round the main vine
    for i in range(2, len(Q) - 3):
        t, u, v = frame_at(Q, i)
        a = i * 0.55
        W.append(Q[i] + (u * np.cos(a) + v * np.sin(a)) * (rad[i] + 0.3))
    sc.chain(np.array(W), [0.27] * len(W), fm.BRAMBLE, k=0.03, noise=(0.03, 9, 1))
    for i in range(3, len(W) - 1, 3):          # its own thorns
        t, u, v = frame_at(Q, i + 2)
        o = unit(W[i] - Q[i + 2])
        sc.capsule(W[i] + o * 0.15, W[i] + o * 0.7 - t * 0.2, 0.15, 0.09, fm.THORN, k=0.02)
    for j, i in enumerate((len(Q) // 4, int(len(Q) * 0.45), int(len(Q) * 0.66))):   # short side shoots
        t, u, v = frame_at(Q, i)
        o = unit(u * np.cos(j * 2.6 + 0.5) + v * np.sin(j * 2.6 + 0.5))
        a0 = Q[i] + o * rad[i] * 0.5
        sp = [a0, a0 + o * 0.9 + t * 0.4, a0 + o * 1.7 + t * 1.1 - Z * 0.2]
        S_, _ = lash(sc, sp, 0.3, 0.2, fm.BRAMBLE, step=0.2, k=0.04)
        sc.capsule(S_[len(S_) // 2], S_[len(S_) // 2] + unit(np.cross(t, o)) * 0.5, 0.13, 0.08, fm.THORN, k=0.02)
        dr.leaf(sc, S_[-1], unit(S_[-1] - S_[-3]), unit(np.cross(t, o)), 1.1, fm.FERN, k=0.05)
    for i in range(3, len(Q) - 2, 2):  # thorns, dense and hooked back toward the handle
        t, u, v = frame_at(Q, i)
        o = unit(u * np.cos(i * 1.9) + v * np.sin(i * 1.9))
        ln = 0.55 + 0.2 * ((i * 7) % 3) / 2
        sc.capsule(Q[i] + o * rad[i] * 0.6, Q[i] + o * (rad[i] + ln) - t * 0.25, 0.18, 0.1, fm.THORN, k=0.02)
    for j, i in enumerate((len(Q) // 6, len(Q) // 4, len(Q) // 3, int(len(Q) * 0.42), len(Q) // 2,
                           int(len(Q) * 0.62))):
        t, u, v = frame_at(Q, i)
        o = unit(u * np.cos(j * 2.3) + v * np.sin(j * 2.3))
        dr.leaf(sc, Q[i] + o * rad[i] * 0.9, unit(o + t * 0.5), np.cross(t, o), 1.25 + 0.2 * (j % 2), fm.FERN,
                k=0.06)
    for j, i in enumerate((len(Q) // 5, int(len(Q) * 0.38), int(len(Q) * 0.55))):   # curling tendrils
        t, u, v = frame_at(Q, i)
        o = unit(u * np.cos(j * 2.0 + 1) + v * np.sin(j * 2.0 + 1))
        w = np.cross(t, o)
        c0 = Q[i] + o * rad[i] * 0.6
        curl = [c0 + (o * np.sin(a) + t * (1 - np.cos(a))) * 0.7 * (1 - a / (4 * np.pi)) + w * 0.06 * a
                for a in np.linspace(0, 1.6 * np.pi, 9)]
        sc.chain(np.array(curl), list(np.linspace(0.2, 0.14, 9)), fm.FERN, k=0.03)
    return f


# ---------------------------------------------------------------- orcs: barbed hide whip, low wind-up
def orc_whip(sc):
    """Orc wound right round in a low wind-up, crouched wide, whip arm cocked back low behind him; the knotted,
    barbed hide whip trails out along the ground behind, ready to come over. The left fist punched up at the foe,
    roaring."""
    G = gs.G
    drop = 3.0
    legs = stance(drop, 1.2, (((-4.2, 1.6, 4.1), (-1, -0.4, 0.1), (-0.6, -1, 0)),
                              ((3.6, -2.2, 4.1), (1, -0.6, 0.2), (0.5, -1, 0))))
    f = gs.orc_body(sc, 88, legs, drop=drop, lean=0.22, twist=-0.95, head_tilt=0.0, head_turn=0.9)
    gs.orc_kit(sc, f)
    gR = f.J["shoulderR"] + rot(f, (-2.2, 4.4, -3.6))
    h = unit(rot(f, (-0.3, 0.75, -0.6)))
    grip(f, R, gR, h, pole=(-1, -0.4, -0.6))
    hand(f, L, f.J["shoulderL"] + rot(f, (1.8, -4.4, 2.6)), rot(f, (0.2, -0.3, 1)), rot(f, (-1, 0, 0)), "fist",
         pole=(1, 0.2, -1))
    gs.orc_arms(sc, f)
    T = stock(sc, gR, h, 1.2, 2.6, 0.62, G["WOOD_DK"], knob=G["BONE"], wrap=G["LEATHER_DK"])
    pts = [T, T + h * 1.2, T + h * 2.0 - Z * 2.5, (-6.4, 6.4, GROUND + 0.6), (-3.2, 8.4, GROUND + 0.55),
           (0.4, 7.0, GROUND + 0.55), (3.6, 8.6, GROUND + 0.55), (6.6, 6.6, GROUND + 0.55)]
    Q, rad = lash(sc, pts, 0.68, 0.45, G["LEATHER"], noise=(0.03, 8, 0))
    for i in range(5, len(Q) - 1, 6):  # knots
        sc.sphere(Q[i], rad[i] * 1.45, G["LEATHER_DK"], k=0.06)
    for i in range(8, len(Q) - 1, 6):  # barbs: bone and iron hooks bound in
        t, u, v = frame_at(Q, i)
        o = unit(Z * 0.8 + u * np.cos(i) * 0.6)
        sc.capsule(Q[i], Q[i] + o * (rad[i] + 0.7) - t * 0.4, 0.22, 0.1, (G["BONE"], G["IRON_LT"])[i % 2], k=0.03)
    cracker(sc, Q[-1], Q[-1] - Q[-3], G["LEATHER_DK"], 0.6)
    gs.orc_face(sc, f, hair="topknot", paint="claw", mouth="roar", tusk=1.1)
    return f


# ---------------------------------------------------------------- elves: braided whip, disarming yank
def fallen_sword(sc, c, d, E):
    """A crude iron sword knocked to the ground, lying on its side (the foe's, now being whipped away)."""
    d = unit(d)
    s = unit(np.cross(Z, d))
    c = np.asarray(c, float)
    sc.box(c + d * 3.0, (0.18, 3.4, 0.55), 0.08, E["STEEL"], axes=(Z, d), k=0.03, mat="metal")
    sc.capsule(c - s * 1.3, c + s * 1.3, 0.3, None, "#3a3632", k=0.03, mat="metal")       # crossguard
    sc.capsule(c, c - d * 2.2, 0.36, 0.36, E["LEATHER"], k=0.03)                          # hilt
    sc.sphere(c - d * 2.5, 0.48, "#3a3632", k=0.04, mat="metal")
    return c - d * 1.1


def elf_whip(sc):
    """Elven duellist leaning back on her rear leg, whip arm drawn up high behind her head in a hard yank: the
    braided lash runs down in a long, slack curve to a fallen sword and is wrapped twice round its hilt, pulling
    it away; the left hand reaches out ahead, open and poised."""
    E = ea.E
    seed = 89
    drop = 1.4
    legs = stance(drop, 0.9, (((-2.2, 4.2, 4.1), (-0.5, -1, 0.1), (-0.5, -1, 0)),
                              ((1.8, -3.2, 4.1), (0.3, -1, 0.2), (0.2, -1, 0))), female=True)
    f = ea.elf(sc, seed, legs, drop=drop, lean=-0.22, twist=-0.45, head_turn=0.35, head_tilt=-0.1,
               female=True, build="slim", hem=7.0)
    gR = f.J["shoulderR"] + rot(f, (-1.2, 2.4, 5.4))
    h = unit(rot(f, (0.2, -0.6, 0.75)))
    grip(f, R, gR, h, pole=(-1, 0.6, -0.2))
    hand(f, L, f.J["shoulderL"] + rot(f, (0.8, -5.4, 0.6)), rot(f, (0.15, -1, 0.1)), (0, 0, -1), "open",
         pole=(1, 0.2, -1))
    ea.finish(sc, f, seed, head="bare", cloak_="short", plume=None)
    T = stock(sc, gR, h, 1.0, 2.4, 0.42, E["LEATHER"], knob=E["SILVER"], mat="satin")
    for t in (-0.6, 1.6, 2.2):
        sc.torus(gR + h * t, h, 0.44, 0.11, colour=E["SILVER"], k=0.02, mat="metal")
    hilt = fallen_sword(sc, np.array([3.4, -5.8, GROUND + 0.4]), (0.55, -0.8, 0), E)
    sd = unit(np.array([0.55, -0.8, 0]))
    wrap = helix(hilt, sd, 0.85, -0.7, 0.7, 2.0, toward=hilt + Z)
    pts = [T, T + h * 1.4, (2.0, -5.0, 30.0), (4.0, -8.6, 27.0), (4.8, -5.6, 22.5), (3.2, -8.8, 18.0),
           (5.2, -5.8, 13.5), (3.4, -8.2, 9.0), (4.4, -6.6, GROUND + 1.6)] + wrap
    Q, rad = lash(sc, pts, 0.42, 0.36, E["LEATHER"], step=0.4)
    for i in range(0, len(Q) - 6, 2):  # the braid: offset beads spiralling down the lash
        t, u, v = frame_at(Q, i)
        o = u * np.cos(i * 1.4) + v * np.sin(i * 1.4)
        sc.sphere(Q[i] + o * rad[i] * 0.3, rad[i] * 0.62, E["LEATHER"] if i % 4 else "#4a3c36", k=0.03)
    cracker(sc, Q[-1], Q[-1] - Q[-3], E["IVORY"], 0.4)
    print(f"  elf lash lowest free z {Q[:, 2].min():.1f}")
    return f


# ---------------------------------------------------------------- kobolds: a whip far too long, caught on himself
def kobold_whip(sc):
    """A kobold cracking a whip several times his own length: fist high overhead, the lash loops round him in
    great coils on the ground and one turn has caught his own right ankle, yanking that foot up off the floor;
    he hops on the other foot, tail flung out, mouth wide."""
    K = kb.K
    seed = 90
    kb.kb_base(sc, seed)
    drop = 0.6
    with sc.scaled(kb.KS):
        legs = stance(drop, 1.0, (((-2.6, -1.2, 9.0), (-0.6, -1, 0.2), (-0.3, -0.4, -1)),
                                  ((1.4, 0.6, 4.1), (0.3, -1, 0.2), (0.3, -1, 0))))
        f = kb.kobold(sc, seed, legs, drop=drop, lean=-0.15, twist=-0.3, turn=0.4, tilt=0.25, build="avg",
                      lifted=R, kit=dict(pouches=1, rope=False), tail_dir=(0.8, 0.6, -0.1))
        gR = f.J["shoulderR"] + rot(f, (-0.4, 0.2, 6.8))
        h = unit(rot(f, (-0.3, 0.3, 1.0)))
        grip(f, R, gR, h, pole=(-1, 0.3, 0.3))
        hand(f, L, f.J["shoulderL"] + rot(f, (4.4, -1.6, 2.6)), rot(f, (1, -0.2, 0.4)), (0, 0, -1), "open",
             pole=(1, 0.3, -1))
        T = stock(sc, gR, h, 1.4, 2.8, 0.7, K["WOOD"], knob=K["IRON"], wrap=K["LEATHER_DK"])
        an = f.J["ankleR"]
        aw = helix(an + (0, 0, 0.6), unit(f.J["kneeR"] - an), 1.1, -0.3, 0.9, 1.2, toward=an + (0, -3, 0))
        rr = 0.6
        pts = [T, T + h * 2.0, (-5.0, 3.5, 37.0), (-9.5, 1.0, 34.0), (-12.5, -3.5, 28.0), (-10.5, -6.0, 22.0),
               (-13.5, -8.5, 15.0), (-11.0, -12.0, 6.0),
               (-6.0, -14.0, GROUND + rr), (2.0, -14.5, GROUND + rr), (10.0, -11.0, GROUND + rr),
               (14.5, -3.0, GROUND + rr), (12.5, 7.0, GROUND + rr), (4.0, 13.0, GROUND + rr), (-6.0, 12.0, GROUND + rr),
               (-12.0, 5.0, GROUND + rr), (-9.0, -2.0, GROUND + rr), (-6.0, -4.0, 3.0 + 2.5)] + aw
        Q, rad = lash(sc, pts, 0.85, 0.6, K["LEATHER"], step=0.6, expo=2.0)
        for i in range(10, len(Q) - 5, 14):
            t, _, _ = frame_at(Q, i)
            sc.torus(Q[i], t, rad[i] * 1.05, 0.16, colour=K["ROPE"], k=0.03)  # splices: it's several whips knotted
        kb.uniform(sc, f)
        kb.cap(sc, f, "candle", seed=seed, mouth="open")
        print(f"  kobold lash length {np.sum(np.linalg.norm(np.diff(Q, axis=0), axis=1)) * kb.KS:.0f} mm, "
              f"max r {np.max(np.linalg.norm(Q[:, :2], axis=1)) * kb.KS:.1f}")
    return kb.finish(sc, f)


# ---------------------------------------------------------------- skeletons: old drover's whip, side crack
def cow_skull(sc, c, yaw, bone):
    c = np.asarray(c, float)
    d = np.array([np.cos(yaw), np.sin(yaw), 0])
    s = np.cross(Z, d)
    sc.ellipsoid(c + Z * 0.7, (0.9, 1.8, 0.7), bone, axes=(s, d), k=0.2)
    sc.ellipsoid(c + d * 1.9 + Z * 0.5, (0.6, 0.8, 0.5), bone, axes=(s, d), k=0.2)
    for sg in (-1, 1):
        sc.sphere(c + s * sg * 0.55 + d * 0.2 + Z * 1.1, 0.32, None, op="s")
        sc.chain([c - d * 1.2 + Z * 1.0 + s * sg * 0.6, c - d * 1.4 + Z * 1.3 + s * sg * 2.0,
                  c - d * 0.9 + Z * 2.0 + s * sg * 2.8], [0.42, 0.32, 0.2], bone, k=0.1)


def skel_whip(sc):
    """A dead drover cracking his old whip out sideways: standing tall, weight rolled onto the right leg, the right
    arm flung straight out at shoulder height; the frayed lash rolls out to his right in an S and falls across an
    old cow's skull on the ground. Left fist on the hip, wide hat, a long coat gone to rags."""
    import skelhost as sh
    from skeletons import cloak, rag_belt, OLD_BONE
    C = sh.C
    drop = 1.7
    legs = stance(drop, 0.92, (((-3.8, -1.6, 4.1), (-1, -0.6, 0.1), (-0.8, -0.6, 0)),
                               ((2.4, 2.6, 4.1), (0.4, -1, 0.1), (0.3, -1, 0))))
    f, H = sh.dead(sc, 91, legs, rocks=[(5.6, 5.6, 1.1, 0.8, 0.5)], drop=drop, lean=0.22, twist=0.4,
                   head_turn=-0.8, head_tilt=0.15, roll=-0.15, candle=(6.0, -4.6))
    gR = f.J["shoulderR"] + rot(f, (-5.6, 1.6, 1.2))
    h = unit(rot(f, (-0.9, 0.3, 0.35)))
    grip(f, R, gR, h, pole=(-0.2, 1, -0.5))
    hand(f, L, f.t(2.6, 0.0, 17.6), (0.3, 1, -0.6), (1, 0, 0), "fist", pole=(1, 0.3, 0))
    T = stock(sc, gR, h, 1.1, 3.2, 0.45, C["WOOD"], knob=C["IRON"], wrap=C["LEATHER_DK"])
    sk = np.array([-6.6, -5.0, GROUND])
    cow_skull(sc, sk, 2.0, OLD_BONE)
    pts = [T, T + h * 1.4, (-10.2, -1.0, 21.8), (-8.4, -2.6, 17.0), (-9.8, -3.8, 12.0), (-7.6, -4.8, 7.2),
           (-6.6, -5.0, GROUND + 1.9), (-5.2, -6.4, GROUND + 0.5), (-2.4, -7.4, GROUND + 0.45),
           (0.6, -6.8, GROUND + 0.45)]
    Q, rad = lash(sc, pts, 0.52, 0.4, C["LEATHER"], noise=(0.03, 8, 0))
    for i in range(len(Q) - 10, len(Q) - 1, 3):  # frayed, split end
        t, u, v = frame_at(Q, i)
        sc.capsule(Q[i] + u * 0.25, Q[i] + u * 0.6 + t * 0.6, 0.16, 0.12, C["STRAW"], k=0.03)
    cracker(sc, Q[-1], Q[-1] - Q[-3], C["STRAW"], 0.5)
    cloak(sc, f, C["BROWN"], z0=7.0, r0=3.8, seed=91, tatters=7, sweep=1.0)
    rag_belt(sc, f, C["CRIMSON"], front=(0.6,), back=(), seed=91, knot=True, length=2.6)
    sh.sleeves(f, C["LINEN"], to=0.75, thick=0.3, flare=0.1)
    sh.boots(sc, f, C["LEATHER_DK"], top=0.6)
    sh.wide_hat(sc, H, C["LEATHER"], brim=2.8, band=C["CRIMSON"], holes=1)
    return f


WHIPS = {"lg_whip": lg_whip, "sq_whip": sq_whip, "rd_whip": rd_whip, "ma_whip": ma_whip, "pa_whip": pa_whip,
         "ct_whip": ct_whip, "fmr_whip": fmr_whip, "orc_whip": orc_whip, "elf_whip": elf_whip,
         "kobold_whip": kobold_whip, "skel_whip": skel_whip}
