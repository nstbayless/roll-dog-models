"""Core roles missing from some armies: raider sergeant, kneeling rifleman, scout and sword-and-pistol; cultist
sergeant, scout and sword-and-pistol; legion scout; squad and marine sergeants. Built from each army's own kit.
Sergeants read as NCOs (chevrons on the sleeves, a whistle or a bullhorn, waving or pointing the squad on); scouts
travel light, spotting with binoculars or a spyglass."""
import numpy as np

from body import sgn, R, L
from scene import unit
from characters2 import sword
import squad as sq
import marines as mr
import legion as lg
import cultists as ct
import raiders as rd

K = rd.K


# ---------------------------------------------------------------- shared NCO and scout kit
def chevrons(sc, f, side, colour, n=3, at=0.42, size=1.0):
    """Rank chevrons on the outer face of an upper arm, point up, each bar probed onto whatever the arm wears."""
    sh, el = f.J["shoulder" + side], f.J["elbow" + side]
    a = unit(el - sh)
    o = np.array([sgn(side), 0.0, 0.0])
    o = unit(o - a * np.dot(o, a))
    t = np.cross(o, a)
    c = sh + (el - sh) * at
    with sc.detail(0.08):
        for i in range(n):
            vtx = c + a * (i * 0.42 - 0.4) * size
            for s_ in (-1, 1):
                dr = unit(a * 0.55 + t * s_)
                p = vtx + dr * 0.3 * size
                q = sc.surface(p + o * 3.0, -o, reach=4.0)
                q = p + o * 0.9 if q is None else q
                sc.box(q, (0.4 * size, 0.07, 0.13 * size), 0.02, colour, axes=(dr, o), k=0.01)


def whistle(sc, f, metal, cord):
    """A whistle clenched in the teeth, its cord looped down to the chest."""
    hp = f.hp
    fw = unit(hp(0, -1, 0) - f.J["head"])
    m = hp(0.12, -1.5, -0.98)
    sc.capsule(m - fw * 0.1, m + fw * 0.55, 0.13, 0.15, metal, k=0.02)
    sc.sphere(m + fw * 0.6 + (0, 0, -0.05), 0.24, metal, k=0.03)
    sc.chain([m + fw * 0.6 - (0, 0, 0.2), m + fw * 0.4 + np.array([0.2, 0, -1.4]), f.t(0.5, -1.9, 21.8)],
             [0.05] * 3, cord, k=0.02)


def bullhorn(sc, f, side, body, bell, handle, length=2.6, r1=1.0, pole=None):
    """A megaphone held to the mouth by its pistol handle, bell flaring out ahead along the head's facing."""
    hp = f.hp
    hc = f.J["head"]
    fw = unit(hp(0, -1, 0) - hc)
    up = unit(hp(0, 0, 1) - hc)
    m0 = hp(0, -1.75, -0.95)
    pts = [m0 + fw * t for t in np.linspace(0, length, 6)]
    rads = [0.28 + (r1 - 0.28) * (t / length) ** 1.6 for t in np.linspace(0, length, 6)]
    sc.chain(pts, rads, body, k=0.05)
    sc.torus(pts[-1], fw, r1, 0.1, colour=bell, k=0.03)
    sc.cylinder(pts[-1] - fw * 0.05, fw, r1 - 0.1, 0.1, 0.02, "#151515", k=0.02)  # the dark mouth of the bell
    sc.cylinder(m0 + fw * 0.6, fw, 0.36, 0.12, 0.03, bell, k=0.02)
    g = m0 + fw * 1.0 - up * 0.95
    sc.capsule(m0 + fw * 0.9 - up * 0.2, g - up * 0.55, 0.17, 0.15, handle, k=0.04)  # pistol handle
    sc.box(m0 + fw * 1.45 - up * 0.4, (0.3, 0.12, 0.25), 0.05, handle, axes=(np.cross(fw, up), fw), k=0.03)
    rd.hold_shaft(f, side, g - up * 0.15, -up, fw, pole=pole)
    return g


def binoculars(sc, f, colour, lens="#2a3a40"):
    """Binoculars up at the eyes; both hands cupped round the barrels."""
    hp = f.hp
    hc = f.J["head"]
    fw = unit(hp(0, -1, 0) - hc)
    up = unit(hp(0, 0, 1) - hc)
    x = unit(hp(1, 0, 0) - hc)
    tubes = []
    for s_ in (-1, 1):
        a = hp(s_ * 0.62, -1.5, 0.12)
        b = a + fw * 2.1 + x * s_ * 0.15
        sc.capsule(a, b, 0.36, 0.5, colour, k=0.04)
        sc.torus(a + fw * 0.35, fw, 0.38, 0.08, colour="#151515", k=0.02)  # rubber eyecup ring
        sc.cylinder(b + fw * 0.08, fw, 0.44, 0.05, 0.02, lens, k=0.01, mat="gloss")
        tubes.append((a, b))
    mid = hp(0, -1.5, 0.12) + fw * 1.0
    sc.box(mid, (0.55, 0.3, 0.2), 0.06, colour, axes=(x, fw), k=0.04)  # bridge
    sc.cylinder(mid + up * 0.25, fw, 0.18, 0.3, 0.04, "#151515", k=0.02)  # focus wheel
    for side, (a, b) in zip((R, L), tubes):
        s_ = -1 if side == R else 1
        g = a + (b - a) * 0.6 + x * s_ * 0.4 - up * 0.35
        rd.hold_shaft(f, side, g, fw, -x * s_, pole=(sgn(side), 0.2, -1))
    sc.chain([tubes[0][0] - x * 0.2, f.J["neck"] + np.array([0, -1.0, -0.6]), tubes[1][0] + x * 0.2], [0.05] * 3,
             "#2a2420", k=0.02)  # neck strap


def spyglass(sc, eye, d, brass, leather, length=3.8, r0=0.22, r1=0.42):
    """A collapsing brass spyglass along d from the eye: three drawn sections, a leather grip, a sun hood."""
    d = unit(d)
    secs = ((0.0, 0.9, r0), (0.85, 2.0, (r0 + r1) / 2), (1.95, length, r1))
    for a, b, r in secs:
        sc.capsule(eye + d * a, eye + d * b, r, r, brass, k=0.03)
        sc.torus(eye + d * b, d, r + 0.03, 0.07, colour=brass, k=0.02)
    sc.cylinder(eye + d * (2.95), d, r1 + 0.05, 0.55, 0.04, leather, k=0.02)  # leather wrap
    sc.cylinder(eye + d * (length + 0.25), d, r1 + 0.04, 0.3, 0.03, brass, k=0.02)  # sun hood
    sc.cylinder(eye + d * (length + 0.5), d, r1 - 0.06, 0.06, 0.01, "#2a3a40", k=0.01, mat="gloss")


def slung_long_gun(sc, f, draw, strap, flat=None):
    """A rifle slung diagonally across the back (muzzle up over the right shoulder) on a strap.
    flat=(mid, gap): lay it flat in the plane of a (leaning) back instead, centred on the spine: `mid` is how far
    along the gun from P0 its middle lies, `gap` how far the bore sits off the back."""
    if flat is None:
        P0 = f.t(0.2, 2.75, 21.0)
        d = unit(mr.rot(f, (-0.72, 0.05, 0.68)))
        draw(P0, d, mr.rot(f, (0, 1, 0)))
    else:
        mid, gap = flat
        o = f.t(0, 0, 20.8)
        sx = unit(f.t(1, 0, 20.8) - o)
        spine = unit(f.t(0, 0, 23.0) - f.t(0, 0, 17.0))
        bk = unit(np.cross(sx, spine))
        bk = bk if np.dot(bk, f.t(0, 1, 20.8) - o) > 0 else -bk
        q = sc.surface(o + bk * 8, -bk, reach=9)
        q = q if q is not None else o + bk * 1.6
        d = unit(spine * 0.72 - sx * 0.69)  # 45 degrees, muzzle up over the right shoulder
        u = unit(np.cross(d, bk))  # stock and scope lie in the plane of the back
        draw(q + bk * gap - d * mid, d, u)
    pts = []
    for p in (f.t(-1.4, -5, 23.0), f.t(0.3, -5, 20.4), f.t(1.6, -5, 17.8)):
        q = sc.surface(p, mr.rot(f, (0, 1, 0)))
        if q is not None:
            pts.append(q - mr.rot(f, (0, 1, 0)) * 0.1)
    if len(pts) > 1:
        sc.chain(pts, [0.15] * len(pts), strap, k=0.05, sharp=1.0)


def _pistol_hand(f, side, at, fwd, pole):
    """Hand gripping a pistol whose barrel points along fwd (the lg_officer hold)."""
    fwd = unit(fwd)
    s_ = unit(np.array([0, 0, 1.0]) - fwd * fwd[2])
    palm = np.cross(s_, fwd) if side == R else -np.cross(s_, fwd)
    sq.place_hand(f, side, at, fwd, palm, pole=pole)
    return fwd


# ---------------------------------------------------------------- the squad: sergeant
def sq_sergeant(sc):
    """Squad sergeant turned half back to the line, left arm swept up overhead waving the squad forward, carbine
    in the right fist at the low ready, whistle clenched in his teeth; triple chevrons on both pauldrons."""
    P = sq.P
    f = sq.soldier(sc, 21, legs=sq.WIDE, head_turn=0.45, head_tilt=-0.05, twist=-0.15, eye="#1c140e")
    P0, d, u = sq.low_ready(f, turn=0.12)
    sq.hold(f, P0, d, u, left=False, scale=sq.GUN_SCALE["carbine"])
    sq.place_hand(f, L, f.J["shoulderL"] + np.array([0.9, -2.6, 4.8]), unit((-0.1, -0.85, 0.6)), (0, -0.3, -1),
                  "open", pole=(1, 0.4, -0.3))
    sq.kit(sc, f, stripe=True, marks=2)
    sq.gun(sc, P0, d, u)
    sq.gear(sc, f, "grenades", "knife", "canteen", "holster")
    sq.bare_head(sc, f, "#a8764e", "#16100c", "short")
    whistle(sc, f, "#c8ccd2", P["STRIPE"])
    for sd in (R, L):
        chevrons(sc, f, sd, P["STRIPE"], at=0.62, size=1.15)
    return f


# ---------------------------------------------------------------- the marines: sergeant
def mr_sergeant(sc):
    """Gunnery sergeant braced wide, bellowing orders through a bullhorn in his left hand, rifle propped muzzle-up
    on his right hip; chevrons on both sleeves, patrol cap."""
    M = mr.M
    f = mr.marine(sc, 21, mr.BRACED, drop=0.8, lean=0.02, twist=0.3, head_turn=-0.15, head_tilt=-0.05)
    d = unit(mr.rot(f, (-0.25, -0.5, 1.0)))
    u = unit(mr.rot(f, (0, 1, 0.3)))
    P0 = f.J["shoulderR"] + mr.rot(f, (0.2, -2.0, -2.6))
    sq.hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.8))
    mr.mr_rifle(sc, P0, d, u)
    bullhorn(sc, f, L, M["OLIVE"], M["ARMOR"], M["BLACK"], length=3.4, r1=1.45, pole=(1, -0.2, -1))
    mr.finish(sc, f, 21, cap="patrol", web_kw=dict(pouches=2, grenades=2))
    for sd in (R, L):
        chevrons(sc, f, sd, "#d8c890", at=0.5, size=1.1)
    return f


# ---------------------------------------------------------------- the legion: scout
def lg_scout(sc):
    """Legion scout in a low crouch, field glasses up at the eyes, rifle slung across his back; soft cap, no
    pack, a map case on the hip."""
    C = lg.C
    f = lg.soldier(sc, 22, legs=mr.CROUCH, drop=3.2, lean=0.28, head_tilt=0.08, head_turn=0.15, skin=2)
    lg.dress_body(sc, f, pouches=False)
    binoculars(sc, f, "#2e2a24")
    lg.dress_arms(sc, f)
    slung_long_gun(sc, f, lambda P0, d, u: lg.rifle(sc, P0, d, u, T=lg.RIFLE_T), C["LEATHER"])
    lg.cap(sc, f)
    mc = f.t(2.4, -0.4, 16.2)  # leather map case on the left hip
    sc.box(mc, (0.25, 1.0, 0.8), 0.1, C["LEATHER"], axes=(mr.rot(f, (1, 0, 0)), mr.rot(f, (0, 1, 0))), k=0.06)
    lg.canteen(sc, f)
    return f


# ---------------------------------------------------------------- the raiders
def _raider_legs(sc, f, colour):
    f.trousers(colour, thick=0.24)
    rd.boots(f, K["LEATHER_DK"], height=0.5, cuff=K["CHROME"])


def rd_sergeant(sc):
    """The road boss's sergeant: bawling into a rusty scrap bullhorn, a big revolver flung out at arm's length to
    point the gang at the target; studded cut over a bare chest, painted chevrons on both arms, spiked tyre pauldron,
    spiked collar, beard and goggles."""
    SKIN = "#b0805c"
    f = rd.raider(sc, 31, SKIN, legs=sq.WIDE, build="muscular", head_turn=-0.1, head_tilt=-0.05, twist=0.25)
    _raider_legs(sc, f, K["LEATHER_DK"])
    f.torso(chest=False)
    rd.bare_chest(sc, f)
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.6, lapel=rd.CLUB)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.38)
    rd.chain(sc, f.t(-2.0, -1.4, 17.0), f.t(1.2, -1.9, 15.9), 0.2, K["CHROME"])
    pt = unit(rd.rot(f, (-0.35, -1, 0.12)))
    fwd = _pistol_hand(f, R, f.J["shoulderR"] + pt * 6.0, pt, pole=(-1, 0.2, -0.6))
    bullhorn(sc, f, L, K["RUST"], K["CHROME"], K["RUBBER"], length=3.4, r1=1.5, pole=(1, -0.2, -1))
    lg.revolver(sc, f.J["gripR"], unit(f.J["gripaxisR"]), fwd, s=1.9)
    rd.tyre_pauldron(sc, f, L, spikes=True)
    rd.spiked_band(sc, f, R, at=0.3, n=5)
    rd.wraps(sc, f, L, K["LEATHER"])
    for sd in (R, L):
        chevrons(sc, f, sd, rd.CLUB_LT, at=0.5)
    rd.spiked_collar(sc, f, spikes=8)
    f.head()
    f.brows("#2a1a12", 1.2)
    f.beard("full", "#3a2418")
    rd.war_paint(sc, f, "#8a1a14")
    rd.goggles(sc, f, on_eyes=False)
    rd.scar(sc, f.hp(-0.7, -1.4, 1.0), f.hp(-0.2, -1.6, -0.3), unit(f.hp(0, -1, 0) - f.J["head"]), r=0.07, seed=31)
    return f


def rd_kneeling(sc):
    """Raider rifleman down on one knee firing a scrap-built bolt rifle; a bandana over her face, goggles down, a
    road-sign pauldron, a sleeveless club cut over a patched shirt, tyre-rubber knee pad."""
    SKIN = "#8a5a3c"
    f = rd.raider(sc, 32, SKIN, legs=sq.KNEEL, drop=sq.KNEEL_DROP, female=True, head_tilt=0.3, lean=0.06,
                  head_turn=0.0)
    sc.ellipsoid(np.array(sq.KNEEL[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), K["CLOTH"], k=0.4)
    _raider_legs(sc, f, K["CLOTH"])
    kn = f.J["kneeR"]
    sc.ellipsoid(kn + (0, -0.35, 0.05), (0.85, 0.6, 0.7), K["RUBBER"], k=0.15)  # tyre knee pad on the ground knee
    f.torso(chest=False)
    f.shirt("#6a5a48", thick=0.2, noise=(0.06, 4, 0))
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.2, lapel=rd.CLUB)
    f.belt(17.4, K["LEATHER_DK"], K["SCRAP"], thick=0.34)
    P0, d, u = sq.aimed(f)
    sq.hold(f, P0, d, u, fore=2.8, poleR=(-1, 0.3, -0.3), poleL=(0.3, 0, -1))
    for sd in (R, L):
        f.sleeve(sd, "#6a5a48", thick=0.2, to=0.5, noise=(0.06, 4, 0))
    with sc.scaled(1.3, pivot=f.J["gripR"].copy()):
        rd.long_rifle(sc, P0, d, u, length=7.6, stock=3.1, scope=False)
    mr.muzzle_flash(sc, f.J["gripR"] + (P0 + d * 8.3 - f.J["gripR"]) * 1.3, d, 32)
    rd.sign_pauldron(sc, f, L)
    rd.bandolier(sc, f, side=-1)
    rd.spiked_band(sc, f, R, at=0.3, n=4)
    f.head()
    f.brows("#1a1210", 0.9)
    f.hair("ponytail", "#1a1210")
    rd.bandana(sc, f, "#8a3a2a", over_face=True)
    rd.goggles(sc, f, on_eyes=True)
    return f


def rd_scout(sc):
    """Wasteland outrider in a low crouch, a long brass spyglass screwed to one eye, scrap SMG held low in the other
    fist; light kit only: a rag shirt, the club cut, a scarf, a water bottle and a coil of rope."""
    SKIN = "#c89a74"
    f = rd.raider(sc, 33, SKIN, legs=mr.CROUCH, drop=3.2, build="slim", lean=0.3, head_tilt=0.05, head_turn=-0.1,
                  twist=0.1)
    _raider_legs(sc, f, "#5a5040")
    f.torso(chest=False)
    f.shirt("#8a7a5a", thick=0.2, noise=(0.07, 4, 0))
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.1)
    f.belt(17.3, K["LEATHER_DK"], K["SCRAP"], thick=0.3)
    hp = f.hp
    hc = f.J["head"]
    fw = unit(hp(0, -1, 0) - hc)
    x = unit(hp(1, 0, 0) - hc)
    eye = hp(-0.5, -1.45, 0.12)
    g1 = eye + fw * 2.4 + x * 0.0 - unit(hp(0, 0, 1) - hc) * 0.4
    rd.hold_shaft(f, L, g1, fw, np.array([0, 0, -1.0]), pole=(1, 0.0, -1))
    P0, d, u = sq.low_ready(f, turn=-0.1)
    sq.hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.8))
    with sc.scaled(1.5, pivot=f.J["gripR"].copy()):
        rd.scrap_smg(sc, P0, d, u)
    for sd in (R, L):
        f.sleeve(sd, "#8a7a5a", thick=0.18, to=0.45, noise=(0.07, 4, 0))
    rd.wraps(sc, f, R)
    rd.spiked_band(sc, f, L, at=0.3, n=4)
    sc.capsule(f.t(1.6, 1.8, 16.4), f.t(2.0, 1.4, 14.8), 0.42, 0.4, "#5a6a5a", k=0.06)  # water bottle
    sc.torus(f.t(-2.3, 0.6, 15.6), unit(rd.rot(f, (1, 0.2, 0.2))), 1.0, 0.24, colour="#a89060", k=0.05,
             noise=(0.03, 10, 2))  # coil of rope
    f.head()
    f.brows("#3a2a1a", 1.0)
    rd.bandana(sc, f, "#a8842a")
    rd.bandana(sc, f, "#6a5a48", over_face=True)
    rd.goggles(sc, f, on_eyes=False)
    spyglass(sc, eye, fw, K["BRASS"], K["LEATHER"])
    return f


def rd_sword_pistol(sc):
    """Raider duellist lunging in: a huge rusted road-sign machete hacked down backhand in the right fist, the big
    revolver in the left fired point-blank; studded cut over a bare chest, tyre pauldron, mohawk, bared teeth."""
    SKIN = "#9a6648"
    f = rd.raider(sc, 34, SKIN, legs=mr.LUNGE, drop=1.8, build="muscular", lean=0.22, twist=0.35, head_turn=-0.25,
                  head_tilt=0.05)
    _raider_legs(sc, f, K["LEATHER_DK"])
    f.torso(chest=False)
    rd.bare_chest(sc, f)
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.8, lapel=rd.CLUB)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.4)
    # machete wound up high behind the right shoulder; revolver thrust forward in the left
    gR = f.J["shoulderR"] + rd.rot(f, (-1.2, 1.0, 4.0))
    sB = unit(rd.rot(f, (-0.4, 0.75, 0.55)))
    rd.hold_shaft(f, R, gR, sB, rd.rot(f, (0.2, -1, 0)), pole=(-1, 0.5, -0.3))
    pt = unit(rd.rot(f, (0.2, -1, 0.05)))
    fwd = _pistol_hand(f, L, f.J["shoulderL"] + pt * 5.8, pt, pole=(1, 0.2, -0.6))
    with sc.scaled(1.35, pivot=f.J["gripR"].copy()):
        sword(sc, f.J["gripR"], sB, 6.2, width=0.62, blade=K["RUST"], hilt=K["SCRAP_DK"], grip=K["RUBBER"],
              guard=0.9, curved=0.12, face=rd.rot(f, (0, -1, 0.3)), thick=0.08)
    tip = f.J["gripR"] + sB * 1.35 * 4.2
    with sc.detail(0.08):  # road-sign stripes painted along the flat
        for t in (2.0, 3.0, 4.0, 5.0):
            q = f.J["gripR"] + sB * 1.35 * t
            n_ = unit(rd.rot(f, (0, -1, 0.3)) - sB * np.dot(rd.rot(f, (0, -1, 0.3)), sB))
            sc.box(q + n_ * 0.02, (0.18, 0.6, 0.11), 0.02, "#d8c02a", axes=(sB, np.cross(sB, n_)), k=0.01)
    del tip
    lg.revolver(sc, f.J["gripL"], unit(f.J["gripaxisL"]), fwd, s=1.9)
    gax = unit(f.J["gripaxisL"])
    mr.muzzle_flash(sc, f.J["gripL"] + (gax * 0.75 + fwd * 1.9) * 1.9, fwd, 34)
    rd.tyre_pauldron(sc, f, L, spikes=True)
    rd.spiked_band(sc, f, R, at=0.3, n=5)
    rd.wraps(sc, f, L, K["LEATHER"])
    f.head()
    rd.knit_brows(sc, f, "#2a1a12", 1.1)
    rd.bared_teeth(sc, f, gape=0.3)
    rd.mohawk(sc, f, "#c83a1e", 1.2)
    rd.war_paint(sc, f)
    return f


# ---------------------------------------------------------------- the cult
def bone_horn(sc, f, side, bone, band, pole=None):
    """A long curved war horn blown through the mask's mouth: bone banded in brass, sweeping forward and up."""
    hp = f.hp
    hc = f.J["head"]
    fw = unit(hp(0, -1, 0) - hc)
    up = unit(hp(0, 0, 1) - hc)
    m0 = hp(0, -1.95, -1.05)
    x = unit(np.cross(fw, up)) * (1 if side == L else -1)  # sweep out to the horn hand's side
    pts = [m0, m0 + fw * 1.1 - up * 0.45 + x * 0.3, m0 + fw * 2.1 - up * 0.35 + x * 1.3,
           m0 + fw * 2.6 + up * 0.4 + x * 2.6, m0 + fw * 2.5 + up * 1.8 + x * 3.3]
    sc.chain(pts, [0.14, 0.22, 0.34, 0.5, 0.7], bone, k=0.06, sharp=0.95)
    for i in (1, 2, 3):
        sc.torus(pts[i], unit(pts[i + 1] - pts[i - 1]), [0.26, 0.38, 0.55][i - 1], 0.08, colour=band, k=0.03)
    end = pts[-1]
    sc.cylinder(end, unit(pts[-1] - pts[-2]), 0.6, 0.08, 0.02, "#1a1210", k=0.02)
    g = pts[1] + (pts[2] - pts[1]) * 0.5 - up * 0.3
    rd.hold_shaft(f, side, g, unit(pts[2] - pts[1]), -up, pole=pole)


def ct_sergeant(sc):
    """Cult sergeant planted wide at the head of the line, chest out and chin up: a big flintlock thrust forward to
    point the faithful on, a great brass hand bell swung high in the other fist to rally them; brass chevrons on
    both sleeves."""
    C = ct.C
    f = ct.cultist(sc, 21, mr.BRACED, drop=0.8, lean=-0.06, twist=-0.35, head_turn=0.3, head_tilt=-0.2,
                   build="muscular")
    pt = unit(mr.rot(f, (-0.3, -1, 0.12)))
    fwd = _pistol_hand(f, R, f.J["shoulderR"] + pt * 6.0, pt, pole=(-1, 0.2, -0.6))
    s = unit(mr.rot(f, (-0.45, 0.15, 1)))  # bell handle, tipped in over the fist mid-swing
    g = f.J["shoulderL"] + mr.rot(f, (2.4, -0.4, 4.4))
    ct.grip_on(f, L, g, s, mr.rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.5))
    ct.finish(sc, f)
    ct.flintlock(sc, f.J["gripR"], fwd, s=1.7)
    g = f.J["gripL"]
    sc.capsule(g - s * 0.8, g + s * 0.9, 0.26, 0.24, lg.C["WOOD"], k=0.04)  # the handle
    sc.sphere(g + s * 1.05, 0.34, C["BRASS"], k=0.04)
    neck, mouth = g - s * 1.0, g - s * 3.4
    sc.capsule(neck, mouth, 0.5, 1.25, C["BRASS"], k=0.08, mat="metal")  # the bell, flaring to the mouth
    sc.cylinder(mouth - s * 0.25, s, 1.0, 0.75, 0.1, None, op="s", k=0.1)  # hollow it
    sc.torus(mouth + s * 0.25, s, 1.2, 0.17, colour=C["BRASS_DK"], k=0.05, mat="metal")  # rolled lip
    sc.torus(neck - s * 0.35, s, 0.62, 0.1, colour=C["BRASS_DK"], k=0.03, mat="metal")
    cl = mouth + s * 0.05 + mr.rot(f, (0.3, 0, 0))
    sc.capsule(mouth + s * 0.8, cl, 0.12, None, C["IRON"], k=0.03)
    sc.sphere(cl, 0.36, C["IRON"], k=0.06)  # the clapper, swinging
    for sd in (R, L):
        chevrons(sc, f, sd, C["BRASS"], at=0.45, size=1.1)
    return f


def ct_scout(sc):
    """Cult scout crouched low on a rock, a brass spyglass held to the mask's eye-slit in both hands, long rifle
    slung across the back; short robe, no candles but one."""
    C = ct.C
    f = ct.cultist(sc, 22, mr.CROUCH, drop=3.2, lean=0.3, head_tilt=0.08, head_turn=0.1, female=True,
                   skirt=False, build="avg")
    ct.robe_skirt(sc, f, C["ROBE"], hem=10.5, split=True)
    hp = f.hp
    hc = f.J["head"]
    fw = unit(hp(0, -1, 0) - hc)
    up = unit(hp(0, 0, 1) - hc)
    eye = hp(0.6, -2.0, 0.1)
    rd.hold_shaft(f, R, eye + fw * 0.9 - up * 0.35, fw, np.array([0, 0, -1.0]), pole=(-1, 0.0, -1))
    rd.hold_shaft(f, L, eye + fw * 2.6 - up * 0.45, fw, np.array([0, 0, -1.0]), pole=(1, 0.0, -1))
    ct.finish(sc, f, flare=0.2)
    spyglass(sc, eye, fw, C["BRASS"], C["ROBE_DK"], length=4.6, r0=0.26, r1=0.55)
    slung_long_gun(sc, f, lambda P0, d, u: ct.long_rifle(sc, P0, d, u), C["ROPE"], flat=(3.6, 0.45))
    return f


def ct_sword_pistol(sc):
    """Cult duellist in a lunge: a great wavy-bladed ritual sword driven forward in a thrust, the flintlock held up
    and cocked beside the hood."""
    C = ct.C
    f = ct.cultist(sc, 23, mr.LUNGE, drop=1.8, lean=0.25, twist=0.4, head_turn=-0.3, head_tilt=0.05, female=True)
    dB = unit(mr.rot(f, (0.05, -1, 0.08)))
    gR = f.J["shoulderR"] + mr.rot(f, (-0.2, -4.6, -0.4))
    rd.hold_shaft(f, R, gR, dB, np.array([0, 0, -1.0]), pole=(-1, 0.4, -0.6))
    pu = unit(mr.rot(f, (0.15, -0.35, 1.0)))
    fwd = _pistol_hand(f, L, f.J["shoulderL"] + mr.rot(f, (0.9, 0.2, 3.4)), pu, pole=(1, 0.3, -0.4))
    ct.finish(sc, f)
    g = f.J["gripR"]
    S = 1.3
    with sc.scaled(S, pivot=g.copy()):
        sword(sc, g, dB, 6.4, width=0.4, blade="#b8b2a6", hilt=C["BRASS"], grip=C["ROBE_DK"], guard=1.4,
              face=(0, 0, 1), thick=0.08)
        w = unit(np.cross(dB, (0, 0, 1)))
        for i in range(9):  # the flamberge waves: alternating swells down both edges
            t = 1.6 + i * 0.55
            sc.sphere(g + dB * t + w * (0.3 if i % 2 else -0.3), 0.2, "#b8b2a6", k=0.12)
    ct.flintlock(sc, f.J["gripL"], fwd, s=1.6)
    return f


FILLERS = {"rd_sergeant": rd_sergeant, "rd_kneeling": rd_kneeling, "rd_scout": rd_scout,
           "rd_sword_pistol": rd_sword_pistol, "ct_sergeant": ct_sergeant, "ct_scout": ct_scout,
           "ct_sword_pistol": ct_sword_pistol, "lg_scout": lg_scout, "sq_sergeant": sq_sergeant,
           "mr_sergeant": mr_sergeant}
