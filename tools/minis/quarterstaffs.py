"""Quarterstaff fighters: one melee fighter per army with a long two-handed staff, hands spaced along the shaft in
staff-fighting grips, each caught mid-technique in a different stance, built from that army's own body, kit and face
helpers so it reads as one of them.
  lg_quarterstaff      low sweeping strike in a deep crouch: a trench-club pole (an entrenching-tool shaft with
                       iron bands and hobnails at the striking end)
  sq_quarterstaff      backward butt strike, looking over his shoulder: a telescoping combat staff
  rd_quarterstaff      head-height horizontal swing, torso wrenched round: a scrap pipe staff with taped grips
  ma_quarterstaff      two-handed overhead block: a jointed cleaning-rod combat staff
  pa_quarterstaff      high guard, the rear gauntlet by the helm and the end aimed down at the foe: a heavy armoured
                       stave with small powered end caps
  ct_quarterstaff      rising diagonal strike swung up from the hip: a pilgrim's staff hung with ritual charms
  fmr_quarterstaff     spin with the staff passed behind her back: living wood still sprouting leaves
  orc_quarterstaff     lunging thrust with the end at face height: a crude knobbly log
  elf_quarterstaff     kneeling cross-body block: an elegant pale staff, carved and silver-ringed
  kobold_quarterstaff  vaulting off a staff comically long for him, both feet off the ground
  skel_quarterstaff    a dead shepherd stepping back behind an upright block with his old crook
Shared pieces: stance (legs by two-bone IK from ankle positions), take (both fists on one shaft)."""
import numpy as np

from body import R, L, sgn
from scene import unit, perp_frame
from marines import rot
from pikemen import grip
from squad import KNEEL, KNEEL_DROP
import squad as sq
import legion as lg
import raiders as rd
import marines as mr
import powerarmour as pa
import cultists as ct
import fae
import greenskins as gs
import elfarmy as ea
import kobolds as kb
import druids as dr
from martial import strap

THIGH, SHIN = 6.1, 6.0
Z = np.array([0, 0, 1.0])


# ---------------------------------------------------------------- shared
def _ik(a, b, l1, l2, pole):
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = b - a
    d = min(np.linalg.norm(v), l1 + l2 - 1e-3)
    x = (l1 ** 2 - l2 ** 2 + d ** 2) / (2 * d)
    h = np.sqrt(max(l1 ** 2 - x ** 2, 0.0))
    v = unit(v)
    p = np.asarray(pole, float) - v * np.dot(pole, v)
    p = unit(p) if np.linalg.norm(p) > 1e-6 else perp_frame(v)[0]
    return a + v * x + p * h


def stance(drop, w, spec, female=False):
    """Legs from ankle positions: spec = ((ankle, knee_pole, foot_dir) for R, then L). Knees by IK."""
    out = []
    for side, (an, pole, ft) in zip((R, L), spec):
        hip = np.array([sgn(side) * 1.2 * (1.06 if female else 1.0) * w * (0.92 if female else 1.0), 0.1,
                        16.3 - drop])
        kn = _ik(hip, an, THIGH, SHIN, pole)
        out.append((tuple(np.round(kn, 3)), tuple(an), ft))
    return tuple(out)


def take(f, gR, gL, poleR=None, poleL=None, flipR=False, flipL=True):
    """Both fists on one shaft through gR and gL (thumbs toward each other by default). Returns the axis R->L."""
    h = unit(np.asarray(gL, float) - gR)
    grip(f, R, gR, h, flip=flipR, pole=poleR)
    grip(f, L, gL, h, flip=flipL, pole=poleL)
    return h


def ends(gR, h, back, fwd, gL=None):
    """The staff's two ends: `back` beyond the right fist (against h), `fwd` beyond the left fist (along h)."""
    gL = gR if gL is None else gL
    return np.asarray(gR) - h * back, np.asarray(gL) + h * fwd


def _bands(sc, a, b, ts, r, colour, k=0.03, **kw):
    for t in ts:
        sc.torus(a + (b - a) * t, unit(b - a), r, 0.1, colour=colour, k=k, **kw)


# ---------------------------------------------------------------- legion: trench-club pole, low sweep
def trench_pole(sc, a, b):
    """Ash entrenching-tool shaft turned club: a brass ferrule at the butt, a leather wrist thong, and at the striking
    end (b) a riveted iron collar from the broken spade socket and two iron bands studded with hobnails."""
    C = lg.C
    d = unit(b - a)
    u, v = perp_frame(d)
    sc.capsule(a, b, 0.42, 0.46, C["WOOD"], k=0.04, noise=(0.02, 8, 1))
    sc.capsule(a - d * 0.1, a + d * 1.2, 0.5, 0.48, C["BRASS"], k=0.04)                      # ferrule
    sc.capsule(b - d * 2.6, b + d * 0.05, 0.6, 0.62, C["STEEL"], k=0.04)                    # spade socket collar
    for t in (0.6, 2.0):
        for i in range(6):
            q = b - d * t + (u * np.cos(i * 1.047) + v * np.sin(i * 1.047)) * 0.6
            sc.sphere(q, 0.14, C["BRASS"], k=0.02)                                          # rivets
    for t in (3.4, 4.6):
        c = b - d * t
        sc.torus(c, d, 0.5, 0.14, colour=C["STEEL"], k=0.03)
        for i in range(5):
            sc.sphere(c + (u * np.cos(i * 1.257 + t) + v * np.sin(i * 1.257 + t)) * 0.56, 0.16, C["STEEL"], k=0.02)
    for t in np.arange(0.18, 0.3, 0.012):                                                    # leather grip binding
        sc.torus(a + (b - a) * t, d, 0.47, 0.08, colour=C["LEATHER"], k=0.03)


def lg_quarterstaff(sc):
    """Legionary dropped into a deep crouch, sweeping his trench-club pole round at ankle height: the right leg
    stretched out behind, the left knee deep, torso wound round to his left and pitched over the strike; the club
    end skims the mud. Helmet on, rifle slung across his back."""
    C = lg.C
    drop, w = 5.4, 1.14
    legs = stance(drop, w, (((-5.6, 5.8, 4.1), (-1, -0.4, 0.2), (-0.5, -1, 0)),
                            ((4.0, -4.2, 4.1), (0.5, -1, 0.3), (0.5, -1, 0))))
    f = lg.soldier(sc, 61, legs=legs, drop=drop, lean=0.38, twist=0.55, head_turn=-0.05, head_tilt=0.15, skin=3)
    lg.dress_body(sc, f, cross_strap=False)
    gR = f.J["shoulderR"] + rot(f, (2.2, -2.6, -3.4))
    h = unit(rot(f, (0.5, -0.62, -0.55)))
    gL = gR + h * 4.0
    take(f, gR, gL, poleR=(-1, 0.4, -0.6), poleL=(1, -0.2, -1))
    a = gR - h * 9.5
    b = gL + h * min((gL[2] - 3.7) / -h[2], 16.0)
    lg.dress_arms(sc, f)
    trench_pole(sc, a, b)
    print(f"  lg staff: {np.linalg.norm(b - a):.1f} long, tip {np.round(b, 1)}")
    P0 = f.t(0.4, 2.45, 19.8)  # rifle slung across the back
    lg.rifle(sc, P0, unit(rot(f, (-0.72, 0.05, 0.7))), rot(f, (0, 1, 0)), T=lg.RIFLE_T)
    strap(sc, f, C["LEATHER"], side=-1)
    lg.helmet(sc, f)
    lg.canteen(sc, f)
    return f


# ---------------------------------------------------------------- squad: telescoping staff, rear butt strike
def tele_staff(sc, a, b):
    """Gunmetal telescoping combat staff: a thick centre tube with rubber grip sleeves, stepped thinner sections out
    to each end, locking collars at every step and heavy end caps."""
    G, GL, AD = sq.P["GUN"], sq.P["GUN_LT"], sq.P["ARMOR_DK"]
    d = unit(b - a)
    Ls = np.linalg.norm(b - a)
    m0, m1 = a + d * Ls * 0.3, a + d * Ls * 0.7
    sc.capsule(m0, m1, 0.5, None, G, k=0.03, mat="metal")
    for e, m in ((a, m0), (b, m1)):
        dd = unit(e - m)
        q = m + dd * (np.linalg.norm(e - m) * 0.5)
        sc.capsule(m, q, 0.42, None, G, k=0.03, mat="metal")
        sc.capsule(q, e, 0.36, None, G, k=0.03, mat="metal")
        sc.cylinder(m, dd, 0.56, 0.3, 0.08, GL, k=0.03, mat="metal")                     # locking collars
        sc.cylinder(q, dd, 0.48, 0.25, 0.08, GL, k=0.03, mat="metal")
        sc.capsule(e - dd * 0.9, e + dd * 0.1, 0.5, 0.48, GL, k=0.04, mat="metal")         # end cap
        sc.torus(e - dd * 0.5, dd, 0.5, 0.1, colour=AD, k=0.02)
    for t0, t1 in ((0.33, 0.45), (0.55, 0.67)):                                            # rubber grip sleeves
        sc.capsule(a + d * Ls * t0, a + d * Ls * t1, 0.56, None, AD, k=0.03, noise=(0.02, 12, 2))


def sq_quarterstaff(sc):
    """Trooper stepping back and driving the butt of his telescoping staff straight back past his right hip into
    whoever is behind him, glaring back over his shoulder; the left fist forward on the shaft guides the stroke."""
    drop = 2.6
    legs = stance(drop, 1.14, (((-3.6, 5.6, 4.1), (-0.5, -1, 0.1), (-0.5, -1, 0)),
                               ((2.8, -3.8, 4.1), (0.3, -1, 0.3), (0.2, -1, 0))))
    f = sq.soldier(sc, 62, legs=legs, drop=drop, lean=-0.18, twist=-0.7, head_turn=-0.9, head_tilt=0.1)
    hb = unit(rot(f, (-0.25, 1.0, -0.45)))  # toward the striking butt, behind him
    gR = f.J["shoulderR"] + rot(f, (0.8, -0.2, -4.8))
    gL = gR - hb * 4.4
    h = take(f, gR, gL, poleR=(-1, 0.6, -0.3), poleL=(1, -0.3, -1))
    a, b = ends(gR, h, 8.5, 17.0, gL)
    sq.kit(sc, f)
    tele_staff(sc, a, b)
    sq.helmet(sc, f)
    sq.gear(sc, f, "holster", "grenades")
    return f


# ---------------------------------------------------------------- raiders: scrap pipe staff, horizontal swing
def pipe_staff(sc, a, b):
    """Two lengths of water pipe on a coupling, a true 90-degree elbow and capped nipple on one end and a capped T
    on the other, grips bound in black tape and rag, a length of chain wound round near the T."""
    K = rd.K
    d = unit(b - a)
    Ls = np.linalg.norm(b - a)
    u, v = perp_frame(d)
    sc.capsule(a, b, 0.42, None, K["SCRAP_DK"], k=0.03, mat="metal", noise=(0.02, 6, 0))
    sc.cylinder(a + d * Ls * 0.5, d, 0.58, 0.8, 0.1, K["RUST"], k=0.04, noise=(0.03, 6, 0))   # coupling
    # a 90-degree elbow fitting: a true quarter bend of constant bore about a centre one bend-radius off the pipe,
    # socket collars at both mouths, a short nipple out of it ending in a screwed-on cap
    Rb = 0.8
    C = a + u * Rb
    arc = [C - u * Rb * np.cos(t) - d * Rb * np.sin(t) for t in np.linspace(0, np.pi / 2, 9)]
    sc.chain(arc, [0.5] * len(arc), K["RUST"], k=0.04, noise=(0.02, 6, 0))
    E = arc[-1]
    sc.cylinder(a + d * 0.15, d, 0.58, 0.28, 0.06, K["RUST"], k=0.03)                          # socket collars
    sc.cylinder(E + u * 0.15, u, 0.58, 0.28, 0.06, K["RUST"], k=0.03)
    sc.capsule(E, E + u * 0.95, 0.42, None, K["SCRAP_DK"], k=0.03, mat="metal")                # nipple
    sc.cylinder(E + u * 1.05, u, 0.56, 0.24, 0.08, K["SCRAP"], k=0.03)                         # end cap
    e2 = b - d * 0.3
    sc.capsule(e2 - v * 1.2, e2 + v * 1.2, 0.48, None, K["SCRAP"], k=0.05, mat="metal")       # T fitting
    for s_ in (-1, 1):
        sc.cylinder(e2 + v * s_ * 1.25, v, 0.56, 0.2, 0.08, K["RUST"], k=0.03)
    for t0, t1, col in ((0.2, 0.34, K["RUBBER"]), (0.42, 0.47, K["CLOTH"]), (0.58, 0.72, K["RUBBER"])):
        sc.capsule(a + d * Ls * t0, a + d * Ls * t1, 0.5, None, col, k=0.03, noise=(0.025, 10, 2))
    pts = [b - d * (2.0 + 0.35 * i) + (u * np.cos(i * 1.3) + v * np.sin(i * 1.3)) * 0.5 for i in range(9)]
    sc.chain(pts, [0.15] * 9, K["CHROME"], k=0.03, mat="metal")


def rd_quarterstaff(sc):
    """Road-gang brawler mid-swing, wrenched round from the hips to whip his pipe staff across at head height, the
    back heel spun off the ground, roaring after it; goggles pushed up, bike chain on his shoulder pad."""
    K = rd.K
    drop = 2.4
    legs = stance(drop, 1.14, (((-4.9, 2.4, 4.1), (-0.8, -1, 0.1), (0.25, -1, 0)),
                               ((4.4, -2.6, 4.1), (0.8, -1, 0.1), (0.75, -0.65, 0))))
    f = rd.raider(sc, 63, "#b07850", legs=legs, build="muscular", lean=0.28, twist=1.0, drop=drop, head_turn=0.05,
                  head_tilt=0.0, roll=-0.1)
    f.trousers(K["CLOTH"], thick=0.24)
    rd.boots(f, K["LEATHER_DK"], height=0.5, cuff=K["SCRAP"])
    f.torso(chest=False)
    rd.bare_chest(sc, f)
    rd.biker_cut(sc, f, K["LEATHER"], open_=1.0, patch=False)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.45)
    h0 = unit(rot(f, (1.0, -0.3, 0.3)))
    gR = f.J["shoulderR"] + rot(f, (2.6, -3.4, -1.8))
    gL = gR + h0 * 4.8
    h = take(f, gR, gL, poleR=(-1, -0.2, -1), poleL=(1, 0.3, -1))
    a, b = ends(gR, h, 8.0, 15.0, gL)
    for sd in (R, L):
        f.wraps(sd, K["RUBBER"], 0.5)
    rd.tyre_pauldron(sc, f, L, spikes=True)
    pipe_staff(sc, a, b)
    f.head()
    rd.knit_brows(sc, f, "#2a1810", 1.1)
    rd.bared_teeth(sc, f, gape=0.6)
    rd.goggles(sc, f, on_eyes=False)
    rd.mohawk(sc, f, "#2a1a12", 0.8)
    return f


# ---------------------------------------------------------------- marines: cleaning-rod staff, overhead block
def rod_staff(sc, a, b):
    """Black jointed combat staff after a rifle cleaning rod: knurled sections screwed together at grey threaded
    joints, a slotted jag at one end and a swivel T-cap at the other."""
    M = mr.M
    d = unit(b - a)
    Ls = np.linalg.norm(b - a)
    u, _ = perp_frame(d)
    sc.capsule(a, b, 0.4, None, M["BLACK"], k=0.03, mat="metal")
    for t in np.linspace(0, 1, 6)[1:-1]:
        sc.cylinder(a + d * Ls * t, d, 0.5, 0.35, 0.08, M["GUN_LT"], k=0.03, mat="metal")
    for t0, t1 in ((0.3, 0.42), (0.58, 0.7)):                                             # knurled grip sections
        for t in np.arange(t0, t1, 0.012):
            sc.torus(a + d * Ls * t, d, 0.42, 0.07, colour=M["POLY"], k=0.02)
    sc.capsule(b - d * 1.6, b, 0.5, 0.36, M["GUN_LT"], k=0.04, mat="metal")                # jag
    sc.box(b - d * 0.4, (0.12, 0.6, 0.7), 0.04, None, axes=(u, d), op="s")
    sc.cylinder(a + d * 0.5, d, 0.52, 0.5, 0.12, M["GUN_LT"], k=0.04, mat="metal")          # T-cap
    sc.capsule(a - u * 0.9, a + u * 0.9, 0.3, None, M["GUN_LT"], k=0.04, mat="metal")


def ma_quarterstaff(sc):
    """Marine taking a hammer blow on his staff held flat above his head in both fists, knees bent to soak it,
    staggered stance, face tipped up at the strike; rifle slung on his back."""
    drop = 3.3
    legs = stance(drop, 1.14, (((-4.0, 3.0, 4.1), (-1, -0.5, 0.1), (-0.5, -1, 0)),
                               ((3.9, -2.7, 4.1), (1, -0.6, 0.1), (0.45, -1, 0))))
    f = mr.marine(sc, 64, legs, drop=drop, lean=-0.1, twist=-0.25, head_turn=0.15, head_tilt=-0.25)
    gR = f.J["shoulderR"] + rot(f, (-0.4, -2.2, 6.9))
    gL = f.J["shoulderL"] + rot(f, (0.9, -2.5, 6.3))
    h = take(f, gR, gL, poleR=(-1, 0.3, -0.4), poleL=(1, 0.3, -0.4), flipR=True, flipL=False)
    a, b = ends(gR, h, 9.5, 9.0, gL)
    mr.finish(sc, f, 64, web_kw=dict(pouches=2, canteen=False))
    rod_staff(sc, a, b)
    mr.mr_rifle(sc, f.t(0.2, 2.75, 21.0), unit(rot(f, (0.72, 0.05, -0.68))), rot(f, (0, 1, 0)))
    strap(sc, f, mr.M["WEB"], side=1)
    return f


# ---------------------------------------------------------------- power armour: armoured stave, high guard
def armour_stave(sc, a, b):
    """A heavy steel stave: gunmetal core, olive armour sleeves between ribbed grip bands, orange trim, and at each
    end a squat powered cap with a small cyan field ring."""
    A = pa.A
    d = unit(b - a)
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.5, None, A["GUN"], k=0.03, mat="metal")
    for t0, t1 in ((0.1, 0.26), (0.74, 0.9)):
        sc.capsule(a + d * Ls * t0, a + d * Ls * t1, 0.68, 0.68, A["PLATE"], k=0.05)
        sc.torus(a + d * Ls * t0, d, 0.68, 0.12, colour=A["ACC"], k=0.03)
        sc.torus(a + d * Ls * t1, d, 0.68, 0.12, colour=A["ACC"], k=0.03)
    for t0, t1 in ((0.3, 0.44), (0.56, 0.7)):
        for t in np.arange(t0, t1, 0.014):
            sc.torus(a + d * Ls * t, d, 0.53, 0.08, colour=A["BRONZE_DK"], k=0.02)
    for e, dd in ((a, -d), (b, d)):
        sc.cylinder(e - dd * 0.6, dd, 0.82, 0.7, 0.2, A["GUN_LT"], k=0.05, mat="metal")
        sc.torus(e - dd * 0.65, dd, 0.84, 0.1, colour=A["CORE"], k=0.02, mat="glow")
        sc.capsule(e, e + dd * 0.5, 0.55, 0.35, A["PLATE_DK"], k=0.05)


def pa_quarterstaff(sc):
    """Armoured stave-fighter set in a high guard: rear gauntlet up beside the helm, the stave slanting down past
    the visor so its powered end points at the foe's knees, weight sunk on the back leg."""
    drop = 1.3
    legs = stance(drop, 1.22, (((-3.2, 3.0, 4.1), (-0.5, -1, 0.1), (-0.5, -1, 0)),
                               ((3.0, -3.0, 4.1), (0.3, -1, 0.3), (0.2, -1, 0))))
    with pa.suit(sc, 65, legs, drop=drop, lean=0.08, twist=0.4, head_turn=-0.25, head_tilt=0.12) as f:
        gR = f.J["shoulderR"] + rot(f, (-0.7, -1.3, 3.6))
        h0 = unit(rot(f, (0.42, -0.72, -0.56)))
        gL = gR + h0 * 5.4
        h = take(f, gR, gL, poleR=(-1, 0.6, 0.2), poleL=(1, -0.2, -1))
        a, b = ends(gR, h, 8.0, 12.5, gL)
        armour_stave(sc, a, b)
        pa.finish(sc, f, marks=1)
        pa.mag_lock(sc, f)
    return f


# ---------------------------------------------------------------- cultists: pilgrim's staff, rising strike
def pilgrim_staff(sc, a, b, rng):
    """Black-stained pilgrim's staff, rope-wound grips, a forked head (at b) bound with brass wire, hung with ritual
    charms on cords: bone discs, a brass eye, finger bones and red tassels."""
    C = ct.C
    WOOD = "#2a1e18"
    d = unit(b - a)
    Ls = np.linalg.norm(b - a)
    u, v = perp_frame(d)
    sc.capsule(a, b - d * 1.8, 0.4, 0.46, WOOD, k=0.04, noise=(0.02, 7, 1))
    fk = b - d * 1.8
    for s_ in (-1, 1):  # the fork
        sc.chain([fk, fk + d * 1.0 + u * s_ * 0.6, fk + d * 2.2 + u * s_ * 0.8], [0.4, 0.3, 0.2], WOOD, k=0.08)
    for t in np.arange(0.4, 1.4, 0.18):
        sc.torus(fk - d * t, d, 0.47, 0.06, colour=C["BRASS"], k=0.02)
    sc.capsule(a - d * 0.1, a + d * 0.9, 0.48, 0.44, C["IRON"], k=0.04)                       # iron shoe
    for t0, t1 in ((0.28, 0.4), (0.55, 0.66)):
        for t in np.arange(t0, t1, 0.014):
            sc.torus(a + d * Ls * t, d, 0.45, 0.08, colour=C["ROPE"], k=0.03)
    # charms hanging from a cord ring under the fork
    ring = fk - d * 1.6
    sc.torus(ring, d, 0.5, 0.11, colour=C["ROPE"], k=0.03)
    kinds = ("disc", "eye", "bones", "tassel", "disc")
    for i, kd in enumerate(kinds):
        a0 = i * 2 * np.pi / len(kinds) + rng.uniform(-0.3, 0.3)
        top = ring + (u * np.cos(a0) + v * np.sin(a0)) * 0.55
        ln = rng.uniform(1.4, 2.4)
        end = top - Z * ln + (u * np.cos(a0) + v * np.sin(a0)) * 0.3
        sc.capsule(top, end, 0.08, None, C["ROPE"], k=0.03)
        if kd == "disc":
            sc.cylinder(end - Z * 0.4, unit(u * np.cos(a0) + v * np.sin(a0)), 0.45, 0.08, 0.04, C["MASK"], k=0.03)
        elif kd == "eye":
            sc.ellipsoid(end - Z * 0.35, (0.5, 0.15, 0.32), C["BRASS"], k=0.03, mat="metal")
            sc.sphere(end - Z * 0.35 + perp_frame(Z)[1] * -0.12, 0.13, C["SEAL"], k=0.02)
        elif kd == "bones":
            for j in (-1, 1):
                sc.capsule(end, end - Z * 0.9 + u * j * 0.25, 0.1, 0.08, C["MASK_DK"], k=0.03)
        else:
            sc.ellipsoid(end - Z * 0.55, (0.25, 0.25, 0.6), C["SEAL"], k=0.05, noise=(0.03, 10, 1))


def ct_quarterstaff(sc):
    """Masked pilgrim of the Ninth Eye lunging in, swinging his staff up from the left hip in a rising strike, the
    forked, charm-hung head whipping up toward the chin; robes flaring."""
    drop = 2.6
    legs = stance(drop, 1.0, (((-2.4, -5.4, 4.1), (-0.2, -1, 0.3), (-0.15, -1, 0)),
                              ((3.0, 4.6, 4.1), (0.4, -1, 0.1), (0.35, -1, 0))))
    f = ct.cultist(sc, 66, legs, drop=drop, lean=0.2, twist=-0.5, head_turn=0.3, head_tilt=-0.1)
    gL = f.J["shoulderL"] + rot(f, (-1.2, -1.6, -5.2))
    h0 = unit(rot(f, (-0.4, -0.5, 0.85)))
    gR = gL + h0 * 5.2
    h = take(f, gR, gL, poleR=(-1, 0.2, -1), poleL=(1, 0.6, -0.4), flipR=True, flipL=False)
    a, b = gL + h * 7.0, gR - h * 15.0  # the head (b) leads the swing
    pilgrim_staff(sc, a, b, np.random.default_rng(66))
    ct.finish(sc, f)
    return f


# ---------------------------------------------------------------- fae: living staff, spin behind the back
def living_staff(sc, a, b, rng):
    """A staff of living wood: bark-grained, knotted, moss rings at the grips, twigs and leaves still sprouting along
    it and a leafy crown at one end."""
    d = unit(b - a)
    Ls = np.linalg.norm(b - a)
    u, v = perp_frame(d)
    pts = [a + d * Ls * t + (u * np.sin(t * 7.0) + v * np.cos(t * 5.0)) * 0.12 for t in np.linspace(0, 1, 9)]
    sc.chain(pts, list(np.linspace(0.46, 0.4, 9)), fae.BARK, k=0.04, noise=(0.03, 7, 1))
    for t in (0.2, 0.55, 0.83):  # knots
        o = unit(u * np.cos(t * 9) + v * np.sin(t * 9))
        sc.ellipsoid(a + d * Ls * t + o * 0.3, (0.35, 0.55, 0.3), fae.BARK_LT, axes=(o, d), k=0.15)
    for t0 in (0.36, 0.62):
        for t in np.arange(t0, t0 + 0.05, 0.016):
            sc.torus(a + d * Ls * t, d, 0.46, 0.1, colour=fae.MOSS, k=0.04, noise=(0.03, 9, 0))
    for i, t in enumerate((0.1, 0.27, 0.47, 0.75, 0.92)):  # sprouts
        o = unit(u * np.cos(i * 2.3) + v * np.sin(i * 2.3))
        p = a + d * Ls * t + o * 0.35
        tip = p + unit(o + d * 0.7) * 1.1
        sc.capsule(p, tip, 0.13, 0.08, fae.BARK_LT, k=0.04)
        for j in range(3):
            oo = unit(o + d * 0.5 + (u * np.cos(j * 2.1) + v * np.sin(j * 2.1)) * 0.8)
            dr.leaf(sc, tip - oo * 0.25, oo, np.cross(oo, d), 1.0 + 0.2 * rng.uniform(),
                    (fae.LEAF, fae.FERN, fae.FERN_LT)[j], k=0.08)
    for j in range(6):  # leafy crown at b
        oo = unit(d * 0.9 + (u * np.cos(j * 1.05) + v * np.sin(j * 1.05)) * 0.9)
        dr.leaf(sc, b - d * 0.4 - oo * 0.2, oo, np.cross(oo, d), 1.4, (fae.FERN, fae.LEAF, fae.FERN_LT)[j % 3], k=0.08)


def fmr_quarterstaff(sc):
    """Fern soldier mid-spin, her living staff passed behind her back: right fist up by her ear, left fist down behind
    the hip, the staff slanting across her shoulders, turning on the ball of her front foot and looking back over
    her left shoulder at where the staff will land."""
    drop = 1.8
    legs = stance(drop, 0.88, (((-1.6, -3.6, 4.1), (-0.3, -1, 0.3), (0.55, -0.85, 0)),
                               ((3.4, 3.0, 4.1), (0.6, -1, 0.1), (0.6, -0.7, 0))), female=True)
    f = fae.fern_soldier(sc, 67, legs, drop=drop, lean=0.14, twist=0.75, head_turn=0.5, head_tilt=0.05)
    gR = f.t(-3.0, 2.7, 27.4)
    gL = f.t(2.7, 3.4, 17.4)
    h = take(f, gR, gL, poleR=(-1, -0.6, 0.4), poleL=(1, 0.4, -0.6), flipR=True, flipL=False)
    a, b = ends(gR, h, 9.5, 8.0, gL)
    fae.finish(sc, f, 67, fruit=False)
    living_staff(sc, b, a, np.random.default_rng(67))
    return f


# ---------------------------------------------------------------- orcs: knobbly log, thrust
def log_staff(sc, a, b, rng):
    """A crude knobbly log: lumpy, crooked, knots and stubs of lopped branches, rag-bound where the fists go, a
    fat burl at the striking end (b)."""
    d = unit(b - a)
    Ls = np.linalg.norm(b - a)
    u, v = perp_frame(d)
    pts = [a + d * Ls * t + (u * rng.uniform(-0.2, 0.2) + v * rng.uniform(-0.2, 0.2)) for t in np.linspace(0, 1, 7)]
    sc.chain(pts, [0.55, 0.5, 0.52, 0.5, 0.55, 0.6, 0.7], gs.G["WOOD"], k=0.15, noise=(0.05, 5, 0))
    for i in range(7):
        t = rng.uniform(0.08, 0.92)
        o = unit(u * np.cos(i * 2.6) + v * np.sin(i * 2.6))
        p = a + d * Ls * t
        if i % 2:
            sc.sphere(p + o * 0.45, rng.uniform(0.3, 0.42), gs.G["WOOD_DK"], k=0.15)        # knots
        else:
            sc.capsule(p + o * 0.3, p + o * 1.0 + d * 0.3, 0.22, 0.17, gs.G["WOOD_DK"], k=0.08)  # lopped stubs
    sc.ellipsoid(b - d * 0.6, (1.0, 1.0, 1.3), gs.G["WOOD_DK"], axes=(u, d), k=0.3, noise=(0.07, 5, 0))  # burl
    for t0, t1 in ((0.2, 0.33), (0.48, 0.58)):
        sc.capsule(a + d * Ls * t0, a + d * Ls * t1, 0.64, None, gs.G["RAG"], k=0.05, noise=(0.03, 10, 2))


def orc_quarterstaff(sc):
    """Orc lunging in to ram the burled end of his log straight into a face: rear fist driving from the hip, lead fist
    guiding it out front, back leg locked, roaring down the shaft."""
    drop = 2.3
    legs = stance(drop, 1.14, (((-4.8, 3.4, 4.1), (-0.5, -1, 0.1), (-0.1, -1, 0)),
                               ((4.4, -3.6, 4.1), (0.6, -1, 0.4), (0.75, -0.6, 0))))
    f = gs.orc_body(sc, 68, legs, drop=drop, lean=0.3, twist=0.85, head_tilt=0.05, head_turn=-0.15)
    gs.orc_kit(sc, f)
    h0 = unit(rot(f, (0.22, -1.0, 0.32)))
    gR = f.J["shoulderR"] + rot(f, (1.3, -1.2, -4.3))
    gL = gR + h0 * 4.3
    h = take(f, gR, gL, poleR=(-1, 0.6, -0.4), poleL=(1, 0.1, -1), flipR=True, flipL=False)
    a, b = ends(gR, h, 8.0, 13.0, gL)
    gs.orc_arms(sc, f)
    log_staff(sc, a, b, np.random.default_rng(68))
    gs.orc_face(sc, f, hair="topknot", paint="eyes", mouth="roar", tusk=1.15)
    return f


# ---------------------------------------------------------------- elves: carved staff, kneeling block
def elf_staff(sc, a, b):
    """Pale carved staff: a long spiral groove, silver rings, ivory leaf-bud finials capped in silver."""
    E = ea.E
    d = unit(b - a)
    Ls = np.linalg.norm(b - a)
    u, v = perp_frame(d)
    sc.capsule(a, b, 0.38, None, E["WOOD"], k=0.03, noise=(0.012, 9, 1))
    n = int(Ls / 0.45)
    pts = [a + d * (Ls * i / n) + (u * np.cos(i * 0.7) + v * np.sin(i * 0.7)) * 0.36 for i in range(n + 1)]
    sc.chain(pts, [0.07] * (n + 1), E["WOOD_DK"], k=0.02)                                    # carved spiral
    for t in (0.12, 0.16, 0.42, 0.58, 0.84, 0.88):
        sc.torus(a + d * Ls * t, d, 0.4, 0.1, colour=E["SILVER"], k=0.02, mat="metal")
    for e, dd in ((a, -d), (b, d)):
        sc.capsule(e - dd * 0.8, e, 0.44, 0.3, E["SILVER"], k=0.04, mat="metal")
        for j in range(3):
            o = unit(dd * 0.6 + (u * np.cos(j * 2.09) + v * np.sin(j * 2.09)) * 0.8)
            dr.leaf(sc, e - dd * 0.5, o, np.cross(o, dd), 0.9, E["IVORY"])
        sc.octa(e + dd * 0.35, 0.3, 1.0, E["SILVER"], k=0.03)


def elf_quarterstaff(sc):
    """Elven staff-dancer dropped to one knee under a blow, the staff thrown across her body on a long diagonal
    from beside the knee to high over the left shoulder, head up behind it."""
    seed = 69
    f = ea.elf(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.05, twist=-0.3, head_turn=0.25, head_tilt=-0.12,
               female=True, build="slim", hem=7.0)
    gR = f.J["shoulderR"] + rot(f, (0.4, -3.4, -4.6))
    h0 = unit(rot(f, (1.0, -0.1, 0.75)))
    gL = gR + h0 * 6.2
    h = take(f, gR, gL, poleR=(-1, 0.3, -0.8), poleL=(1, 0.2, -1), flipR=True, flipL=False)
    a, b = ends(gR, h, 9.0, 9.0, gL)
    print(f"  elf staff low end z {a[2]:.1f}")
    ea.finish(sc, f, seed, head="bare", cloak_="short", plume=None)
    elf_staff(sc, a, b)
    return f


# ---------------------------------------------------------------- kobolds: the very long staff, vault
def kobold_staff(sc, B, top, K):
    """A staff far too long for its owner: two poles spliced with rope, iron-shod where it bites the ground, a rag
    pennant knotted near the top."""
    d = unit(top - B)
    Ls = np.linalg.norm(top - B)
    u, v = perp_frame(d)
    sc.capsule(B, top, 0.8, 0.62, K["WOOD"], k=0.04, noise=(0.025, 7, 1))
    sc.capsule(B - d * 0.3, B + d * 1.6, 0.9, 0.84, K["IRON"], k=0.04)                      # iron shoe in the ground
    sc.sphere(B - Z * 0.2, 0.8, K["IRON_DK"], k=0.2)
    m = B + d * Ls * 0.55
    sc.capsule(m - d * 3.0, m + d * 3.0, 0.82, None, K["WOOD_DK"], k=0.05)                  # splice
    for t in np.arange(-2.6, 2.8, 0.38):
        sc.torus(m + d * t, d, 0.86, 0.12, colour=K["ROPE"], k=0.03)
    p = top - d * 3.0
    for i, t in enumerate(np.linspace(0, 1, 5)):
        c = p + v * (0.6 + 3.2 * t) - Z * (1.2 * t) - d * 0.8
        sc.box(c, (0.4, 1.0 - 0.3 * t, 0.08), 0.04, K["RAG"], axes=(v, d), k=0.1, noise=(0.04, 4, 0))
    sc.torus(p - d * 0.8, d, 0.6, 0.14, colour=K["ROPE"], k=0.03)


def kobold_quarterstaff(sc):
    """Kobold launching a vault off a staff twice his height and then some: the iron-shod end jammed in the ground
    ahead, both claws high on the pole, both feet swung up off the ground and kicked forward, tail streaming, mouth wide."""
    seed = 70
    K = kb.K
    kb.kb_base(sc, seed)
    drop = -5.0  # the whole body swung up off the ground
    legs = (((-1.5, -5.4, 20.4), (-1.8, -9.4, 17.0), (0.05, -1, 0.3)),
            ((1.6, -4.8, 19.6), (2.0, -8.6, 15.8), (0.05, -1, 0.2)))
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, legs, drop=drop, lean=0.35, twist=0.25, turn=0.3, tilt=-0.2, build="muscular",
                      grounded=False, kit=dict(pouches=2, rope=False), tail_dir=(0.2, 1, -0.9))
        for sd in (R, L):
            kb.free_foot(sc, f, sd)
        B = np.array([-4.2, -15.0, 3.3])
        gR = f.J["shoulderR"] + rot(f, (0.3, -2.2, 3.6))
        d = unit(gR - B)
        gL = gR - d * 3.8
        grip(f, R, gR, d, flip=True, pole=(-1, 0.2, 0.3))
        grip(f, L, gL, d, flip=True, pole=(1, -0.3, -0.6))
        top = gR + d * 26.0
        hc = f.J["neck"] + kb.KH * (f.J["head"] - f.J["neck"])
        t = np.clip(np.dot(hc - B, d), 0, 1e3)
        print(f"  kobold staff: head clearance {np.linalg.norm(B + d * t - hc):.1f} (rig), length "
              f"{np.linalg.norm(top - B) * kb.KS:.1f} mm")
        kobold_staff(sc, B, top, K)
        kb.uniform(sc, f)
        kb.cap(sc, f, "candle", seed=seed, mouth="open")
    return kb.finish(sc, f)


# ---------------------------------------------------------------- skeletons: the shepherd's crook, upright block
def crook(sc, a, b, C, OLD_BONE):
    """An old shepherd's crook: a crooked ash staff, worn smooth, a hooked head (at b), a twist of rotted cord and a
    horn grip ring; iron-shod foot."""
    d = unit(b - a)
    Ls = np.linalg.norm(b - a)
    u, v = perp_frame(d)
    side = unit(np.cross(d, (0, 1, 0))) if abs(d[1]) < 0.9 else u
    pts = [a + d * Ls * t + side * 0.18 * np.sin(t * 9) for t in np.linspace(0, 1, 8)]
    sc.chain(pts, [0.4, 0.4, 0.38, 0.38, 0.37, 0.36, 0.36, 0.36], C["WOOD"], k=0.06, noise=(0.025, 7, 1))
    hk = [b + d * 0.8 + side * 0.4, b + d * 1.9 + side * 1.4, b + d * 1.9 + side * 2.6, b + d * 0.9 + side * 3.0,
          b - d * 0.3 + side * 2.6]
    sc.chain([b] + hk, [0.36, 0.35, 0.34, 0.33, 0.32, 0.3], C["WOOD"], k=0.06, noise=(0.025, 7, 1))
    sc.sphere(hk[-1], 0.36, C["WOOD"], k=0.05)
    sc.capsule(a - d * 0.1, a + d * 0.9, 0.46, 0.42, C["IRON"], k=0.04)
    sc.torus(b - d * 2.0, d, 0.46, 0.15, colour=OLD_BONE, k=0.03)
    for t in np.arange(2.3, 3.6, 0.22):
        sc.torus(b - d * t, d, 0.42, 0.08, colour=C["STRAW"], k=0.03, noise=(0.02, 8, 2))
    p = b - d * 3.5 + side * 0.4  # a dried gourd on a cord
    sc.capsule(p, p - Z * 1.4, 0.08, None, C["STRAW"], k=0.03)
    sc.ellipsoid(p - Z * 2.1, (0.6, 0.6, 0.75), C["OCHRE"], k=0.1)
    sc.sphere(p - Z * 1.4, 0.35, C["OCHRE"], k=0.08)


def skel_quarterstaff(sc):
    """A dead shepherd giving ground: stepping back on bent knees, leaning away, his old crook held upright before
    him in both bony hands, low hand at the belly and high hand before the face, to take a blow on the shaft. A
    rotted smock and a sheepskin over the shoulders, a broad hat gone to holes."""
    import skelhost as sh
    from skeletons import cloak, rag_belt, OLD_BONE
    C = sh.C
    drop = 2.2
    legs = stance(drop, 0.88, (((-2.8, 5.0, 4.1), (-0.5, -1, 0.1), (-0.45, -1, 0)),
                               ((2.3, -3.1, 4.1), (0.2, -1, 0.3), (0.3, -1, 0))))
    f, H = sh.dead(sc, 71, legs, rocks=[(6.4, 4.6, 1.2, 0.9, 0.5)], drop=drop, lean=-0.22, twist=-0.3,
                   head_turn=0.45, head_tilt=-0.05, roll=0.25, candle=(-6.2, -4.2))
    gR = f.J["chest"] + rot(f, (-2.6, -5.0, -3.2))
    h0 = unit(rot(f, (0.62, -0.1, 1.0)))
    gL = gR + h0 * 7.2
    h = take(f, gR, gL, poleR=(-1, 0.3, -0.8), poleL=(1, 0.3, -0.6), flipR=True, flipL=False)
    a, b = ends(gR, h, 9.0, 8.5, gL)
    crook(sc, a, b, C, OLD_BONE)
    cloak(sc, f, C["BROWN"], z0=8.0, r0=3.6, seed=71, tatters=6)
    sh.mantle(sc, f, C["FUR"], thick=0.32, noise=(0.06, 8, 0))
    rag_belt(sc, f, C["STRAW"], front=(0.5,), back=(), seed=71, knot=True, length=3.0)
    sh.sleeves(f, C["LINEN"], to=0.75, thick=0.3, flare=0.15)
    sh.boots(sc, f, C["LEATHER_DK"], top=0.45)
    sh.wide_hat(sc, H, C["BROWN"], brim=2.7, band=C["STRAW"], holes=2)
    return f


QUARTERSTAFFS = {"lg_quarterstaff": lg_quarterstaff, "sq_quarterstaff": sq_quarterstaff,
                 "rd_quarterstaff": rd_quarterstaff, "ma_quarterstaff": ma_quarterstaff,
                 "pa_quarterstaff": pa_quarterstaff, "ct_quarterstaff": ct_quarterstaff,
                 "fmr_quarterstaff": fmr_quarterstaff, "orc_quarterstaff": orc_quarterstaff,
                 "elf_quarterstaff": elf_quarterstaff, "kobold_quarterstaff": kobold_quarterstaff,
                 "skel_quarterstaff": skel_quarterstaff}
