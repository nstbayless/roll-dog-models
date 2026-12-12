"""Pikemen (batch A): one soldier per army carrying a very long pike (about 2x the figure's height), the butt
planted on the base so the shaft is held at the hands and the ground, plus a second weapon stowed (holstered,
mag-locked, belted, sheathed or slung).

sq_pike: shock lance, kneeling to receive a charge; pistol on the thigh.
pa_pike: breaching pike, braced in power armour; carbine mag-locked across the reactor pack.
rd_pike: scrap pike from welded pipe and a leaf spring, planted upright; road-sign hatchet on the belt.
ct_pike: ritual partisan with a brass eye in the blade, striding in procession; kris sheathed on the rope belt.
skel_pike: the regiment's old ash pike, braced in a lunge; the service rifle slung on the back.

Shared pieces: grip (a fist round the shaft, fingers continuing the line from the shoulder), shaft (the pole with
its butt ferrule on the base)."""
import numpy as np

from body import R, L
from scene import unit, perp_frame
from squad import place_hand, hand_size, UPPER, FORE, KNEEL, KNEEL_DROP, STAND
import squad as sq
import powerarmour as pa
import raiders as rd
import cultists as ct
import skelarmy as sk
from marines import rot, STRIDE, BRACED, LUNGE

BASE_Z = 3.0


def grip(f, side, g, h, flip=False, pole=None, style="grip"):
    """Close a hand round a shaft running along h through g. The fingers continue the line from the shoulder, the
    thumb points up the shaft (down it with flip). Warns when the grip is out of the arm's reach."""
    h = unit(h)
    hh = -h if flip else h
    s = f.J["shoulder" + side]
    v = np.asarray(g, float) - s
    fwd = unit(v - h * np.dot(v, h))
    n = np.cross(hh, fwd) if side == R else np.cross(fwd, hh)
    hs = hand_size(f)
    wr = np.asarray(g, float) - fwd * 0.95 * hs - n * 0.42 * hs
    reach = np.linalg.norm(wr - s)
    if reach > UPPER + FORE - 0.05:
        print(f"WARNING: pike grip {side} out of reach ({reach:.2f} > {UPPER + FORE})")
    place_hand(f, side, g, fwd, n, style, pole=pole)


def on_line(B, d, z):
    """The point of the line B + t d at height z."""
    return B + d * ((z - B[2]) / d[2])


def butt_from(g, d, z=BASE_Z + 0.1):
    return on_line(np.asarray(g, float), d, z)


def shaft(sc, B, d, length, r, colour, ferrule, r_top=None, **kw):
    """The pole from its butt B on the base along d; a metal ferrule caps the butt and sinks into the ground."""
    top = B + d * length
    sc.capsule(B, top, r, r_top or r, colour, k=0.04, **kw)
    sc.capsule(B - d * 0.25, B + d * 1.3, r * 1.25, r * 1.15, ferrule, k=0.05, mat="metal")
    sc.sphere(B - (0, 0, 0.1), r * 1.35, ferrule, k=0.1)
    return top


def lateral(d, toward=(0, -1, 0)):
    """The blade's width direction: across d, facing the camera (-Y) as much as possible."""
    side = unit(np.cross(d, toward))
    return side if np.linalg.norm(np.cross(d, toward)) > 1e-6 else perp_frame(d)[0]


# ---------------------------------------------------------------- squad: shock lance
def shock_lance(sc, B, d, length=50.0):
    """Gunmetal lance with rubber grip bands, a power cell collar, a long narrow blade with glowing edges and an
    emitter spike."""
    G, GL, AD, LAMP = sq.P["GUN"], sq.P["GUN_LT"], sq.P["ARMOR_DK"], sq.P["LAMP"]
    top = shaft(sc, B, d, length, 0.32, G, GL, mat="metal")
    for t in (14.0, 17.5, 21.0, 24.5):  # grip bands where the hands go
        sc.capsule(B + d * t, B + d * (t + 2.4), 0.36, None, AD, k=0.03)
    w = lateral(d)
    n = np.cross(w, d)
    sc.cylinder(top - d * 0.6, d, 0.55, 0.9, 0.12, GL, k=0.05, mat="metal")       # power cell collar
    sc.box(top - d * 0.6 - n * 0.55, (0.3, 0.5, 0.06), 0.04, LAMP, axes=(w, d), k=0.02, mat="glow")
    sc.box(top - d * 0.6 + n * 0.55, (0.3, 0.5, 0.06), 0.04, LAMP, axes=(w, d), k=0.02, mat="glow")
    sc.cylinder(top + d * 0.55, d, 0.42, 0.3, 0.1, G, k=0.04, mat="metal")
    for s_ in (-1, 1):  # lugs
        sc.capsule(top + d * 0.6, top + d * 0.2 + w * s_ * 1.1, 0.16, 0.1, G, k=0.04, mat="metal")
    L_ = 7.5
    b0 = top + d * 0.8
    sc.box(b0 + d * (L_ / 2), (0.62, L_ / 2, 0.1), 0.05, "#9aa3ad", axes=(w, d), k=0.04, sharp=1.0,
           clip=(unit(w + d * 0.16), b0 + d * L_), clip2=(unit(-w + d * 0.16), b0 + d * L_), mat="metal")
    for s_ in (-1, 1):  # charged edges
        sc.capsule(b0 + d * 0.4 + w * s_ * 0.58, b0 + d * (L_ - 1.6) + w * s_ * 0.12, 0.08, 0.06, LAMP, k=0.02,
                   mat="glow")
    sc.capsule(b0 + d * 0.2, b0 + d * (L_ - 1.0), 0.14, 0.05, G, k=0.03)          # spine
    return b0 + d * L_


def sq_pike(sc):
    """Pikeman down on one knee to receive a charge: the shock lance's butt planted beside his heel, the shaft
    raised past his right side in both fists; sidearm holstered on the thigh."""
    f = sq.soldier(sc, 41, legs=KNEEL, drop=KNEEL_DROP, lean=0.14, twist=-0.2, head_turn=0.3, head_tilt=0.12)
    gR = f.J["shoulderR"] + rot(f, (-1.2, -1.0, -4.2))
    d = unit(rot(f, (0.12, -0.5, 1.0)))
    B = butt_from(gR, d)
    gL = gR + d * 5.2
    grip(f, R, gR, d, pole=(-1, 0.6, -0.6))
    grip(f, L, gL, d, pole=(1, -0.2, -1))
    sq.kit(sc, f)
    shock_lance(sc, B, d)
    sq.helmet(sc, f)
    sq.gear(sc, f, "holster", "grenades", "canteen")
    return f


# ---------------------------------------------------------------- power armour: breaching pike
def breach_pike(sc, B, d, length=52.0):
    """A heavy steel pike for power armour: gunmetal shaft with olive grip sleeves, an orange-trimmed collar with a
    reactor cell, a broad leaf blade with glowing channels and a hooked back spike."""
    A = pa.A
    top = shaft(sc, B, d, length, 0.36, A["GUN"], A["GUN_LT"], mat="metal")
    for t0, t1 in ((13.5, 22.0), (26.0, 31.0)):
        sc.capsule(B + d * t0, B + d * t1, 0.42, None, A["BRONZE_DK"], k=0.03, noise=(0.02, 12, 2))
    w = lateral(d)
    n = np.cross(w, d)
    sc.box(top - d * 0.4, (0.62, 1.1, 0.62), 0.15, A["GUN_LT"], axes=(w, d), k=0.05, mat="metal")   # collar
    sc.torus(top - d * 1.2, d, 0.62, 0.12, colour=A["ACC"], k=0.03)
    sc.cylinder(top - d * 0.4 - n * 0.65, n, 0.32, 0.12, 0.05, A["CORE"], k=0.02, mat="glow")      # reactor cell
    sc.capsule(top + d * 0.6, top + d * 0.2 - w * 2.0 - d * 0.6, 0.24, 0.08, A["GUN"], k=0.04, mat="metal")  # hook
    sc.capsule(top + d * 0.6, top + d * 0.8 + w * 1.2, 0.22, 0.12, A["GUN"], k=0.04, mat="metal")  # lug
    b0 = top + d * 0.7
    L_, W = 9.0, 1.15
    sc.ellipsoid(b0 + d * (L_ * 0.42), (W, L_ * 0.55, 0.13), A["BLADE"], axes=(w, d), k=0.04, sharp=1.0,
                 clip=(-d, b0 + d * 0.05), mat="metal")
    sc.capsule(b0 + d * 0.2, b0 + d * (L_ - 0.4), 0.22, 0.06, A["BLADE"], k=0.04, mat="metal")       # midrib
    for s_ in (-1, 1):
        sc.capsule(b0 + d * 0.9 + w * s_ * 0.45, b0 + d * (L_ - 2.4) + w * s_ * 0.2, 0.09, 0.06, A["CORE"], k=0.02,
                   mat="glow")
    return b0 + d * L_


def pa_pike(sc):
    """Pike-armour braced to take a charge, the breaching pike planted beside the rear boot and slanting out past the
    right shoulder; the carbine stays mag-locked across the reactor pack."""
    with pa.suit(sc, 21, BRACED, drop=0.9, lean=0.1, twist=-0.25, head_turn=0.15, head_tilt=0.05) as f:
        gR = f.J["shoulderR"] + rot(f, (-0.6, -1.9, -5.2))
        d = unit(rot(f, (0.1, -0.45, 1.0)))
        B = butt_from(gR, d)
        gL = gR + d * 4.6
        grip(f, R, gR, d, pole=(-1, 0.5, -0.5))
        grip(f, L, gL, d, pole=(1, -0.3, -1))
        breach_pike(sc, B, d)
        pa.finish(sc, f, marks=1)
        pa.mag_lock(sc, f)
    return f


# ---------------------------------------------------------------- raiders: scrap pike
def scrap_pike(sc, B, d, length=52.0):
    """Lengths of water pipe joined by couplings, taped and rag-bound, topped with a sharpened leaf spring bolted
    into a split end; a hubcap guard and a dangling chain."""
    K = rd.K
    top = shaft(sc, B, d, length, 0.3, K["SCRAP_DK"], K["RUST"], mat="metal")
    for t in (11.0, 30.0, 44.0):  # pipe couplings
        sc.cylinder(B + d * t, d, 0.44, 0.7, 0.1, K["RUST"], k=0.04, noise=(0.03, 6, 0))
    for t0, t1 in ((16.0, 20.0), (23.0, 27.5)):  # taped grips
        sc.capsule(B + d * t0, B + d * t1, 0.36, None, K["RUBBER"], k=0.03, noise=(0.02, 10, 2))
    sc.capsule(B + d * 35.0, B + d * 37.0, 0.36, None, K["CLOTH"], k=0.03, noise=(0.03, 10, 2))
    w = lateral(d)
    n = np.cross(w, d)
    sc.cylinder(top - d * 4.5, d, 1.05, 0.12, 0.08, K["CHROME"], k=0.04, mat="metal")   # hubcap guard
    sc.sphere(top - d * 4.5 - n * 0.15, 0.3, K["CHROME"], k=0.04)
    pts = [top - d * 4.6 + w * 0.95, top - d * 5.6 + w * 1.25 - n * 0.2, top - d * 6.6 + w * 1.15,
           top - d * 7.5 + w * 0.6]  # a length of chain back to the shaft
    sc.chain(pts, [0.12] * 4, K["SCRAP"], k=0.03, mat="metal")
    sc.capsule(top - d * 0.8, top + d * 0.6, 0.42, 0.42, K["SCRAP_DK"], k=0.04)    # split end, clamped
    for t in (-0.4, 0.3):
        sc.sphere(top + d * t + n * 0.45, 0.14, K["CHROME"], k=0.02)
    b0 = top + d * 0.3
    L_ = 8.5
    pts = [b0 + d * (L_ * t) + w * 0.5 * np.sin(t * 2.6) * (1 - t) for t in np.linspace(0, 1, 8)]
    for p, wd in zip(pts, np.linspace(0.62, 0.12, 8)):  # leaf spring blade, slightly swept, tapering
        sc.box(p, (wd, 0.75, 0.11), 0.05, K["SCRAP"], axes=(w, d), k=0.08, sharp=1.0, mat="metal")
    sc.capsule(pts[1] - w * 0.55, pts[-1] + d * 0.3, 0.08, 0.04, K["CHROME"], k=0.02, mat="metal")  # ground edge
    return pts[-1]


def rd_pike(sc):
    """Road-gang standard bearer of a pike: the scrap pike planted upright at his right, his right fist raised high on
    the shaft as he bellows; a road-sign hatchet hooked through the belt."""
    SKIN = "#9a6a48"
    f = rd.raider(sc, 21, SKIN, legs=STAND, build="muscular", lean=0.12, twist=-0.4, drop=0.4, head_turn=-0.2,
                  head_tilt=-0.15, roll=0.1)
    f.trousers(rd.K["CLOTH"], thick=0.24)
    f.boots(rd.K["LEATHER_DK"], height=0.45)
    f.torso(chest=False)
    rd.bare_chest(sc, f)
    rd.biker_cut(sc, f, rd.K["LEATHER"], open_=1.0, patch=False)
    f.belt(17.4, rd.K["LEATHER_DK"], rd.K["CHROME"], thick=0.4)
    d = unit((-0.12, -0.12, 1.0))
    gL = f.J["shoulderL"] + rot(f, (-5.6, -2.8, -2.6))
    B = butt_from(gL, d)
    gR = on_line(B, d, f.J["shoulderR"][2] + 4.2)
    grip(f, R, gR, d, pole=(-1, 0.6, 0.0))
    grip(f, L, gL, d, pole=(1, -0.3, -1))
    f.wraps(R, rd.K["LEATHER_DK"], 0.55)
    f.wraps(L, rd.K["LEATHER_DK"], 0.55)
    rd.tyre_pauldron(sc, f, L, spikes=True)
    scrap_pike(sc, B, d)
    hp_ = f.J["hipL"] + rot(f, (0.9, -0.9, 0.6))  # hatchet hooked through the belt, head up, haft down the thigh
    with sc.scaled(1.4, pivot=hp_):
        rd.scrap_hatchet(sc, hp_ - np.array([0, 0, 1.6]), unit(rot(f, (0.15, -0.1, 1))), rot(f, (1, -0.4, 0)),
                         length=3.4)
    f.head()
    rd.knit_brows(sc, f, "#2a1810", 1.1)
    rd.war_paint(sc, f, "#d8d0c0")
    rd.manic_eyes(sc, f, "#3a2a1a")
    rd.bared_teeth(sc, f, gape=0.55)
    rd.mohawk(sc, f, "#b02a1a", 1.2)
    return f


# ---------------------------------------------------------------- cultists: ritual partisan
def partisan(sc, B, d, length=50.0):
    """Black-stained shaft spiral-wound with an oxblood ribbon, brass collars, a broad partisan blade with two
    crescent flukes and a glowing eye sigil, a red tassel."""
    C = ct.C
    WOOD = "#2a1e18"
    top = shaft(sc, B, d, length, 0.3, WOOD, C["BRASS_DK"], noise=(0.02, 6, 1))
    w = lateral(d)
    n = np.cross(w, d)
    for t in np.arange(30.0, length - 2.0, 1.1):  # ribbon spiral up the top of the shaft
        a = t * 1.9
        sc.sphere(B + d * t + (w * np.cos(a) + n * np.sin(a)) * 0.24, 0.17, C["ROBE"], k=0.12)
    for t in (12.5, 29.6):
        sc.torus(B + d * t, d, 0.36, 0.11, colour=C["BRASS"], k=0.03, mat="metal")
    sc.cylinder(top - d * 0.5, d, 0.45, 0.8, 0.1, C["BRASS"], k=0.04, mat="metal")       # socket
    for k_, t in enumerate((-0.9, 0.0)):
        sc.torus(top + d * t, d, 0.5, 0.09, colour=C["BRASS_DK"], k=0.02)
    tas = top - d * 1.2 - n * 0.4  # tassel on a cord
    sc.capsule(tas, tas - (0, 0, 1.2) - n * 0.25, 0.08, None, C["SIGIL"], k=0.03)
    sc.ellipsoid(tas - (0, 0, 1.9) - n * 0.3, (0.3, 0.3, 0.75), "#7a1418", k=0.05, noise=(0.03, 10, 1))
    b0 = top + d * 0.4
    for s_ in (-1, 1):  # crescent flukes curling up
        pts = [b0 + w * s_ * 0.3, b0 + w * s_ * 1.3 - d * 0.1, b0 + w * s_ * 2.0 + d * 0.5, b0 + w * s_ * 2.1 + d * 1.3]
        sc.chain(pts, [0.32, 0.26, 0.17, 0.07], C["BLADE"], k=0.06, sharp=1.0, mat="metal")
    L_ = 8.6
    sc.box(b0 + d * (L_ / 2), (1.05, L_ / 2, 0.12), 0.05, C["BLADE"], axes=(w, d), k=0.04, sharp=1.0,
           clip=(unit(w + d * 0.3), b0 + d * L_), clip2=(unit(-w + d * 0.3), b0 + d * L_), mat="metal")
    sc.capsule(b0 + d * 0.2, b0 + d * (L_ - 0.8), 0.2, 0.05, C["BLADE"], k=0.03)          # midrib
    ec = b0 + d * 2.6  # the eye of the Ninth Eye, in brass on both faces
    for s_ in (-1, 1):
        sc.ellipsoid(ec + n * s_ * 0.1, (0.62, 0.38, 0.06), C["BRASS"], axes=(w, d), k=0.02, sharp=1.0, mat="metal")
        sc.sphere(ec + n * s_ * 0.15, 0.17, C["SIGIL"], k=0.02, sharp=1.0, mat="glow")
    return b0 + d * L_


def ct_pike(sc):
    """Processional halberdier of the Ninth Eye striding forward, the partisan's butt planted beside the left foot and
    leant forward, the right hand crossing high on the shaft; a kris sheathed at the rope belt."""
    f = ct.cultist(sc, 21, STRIDE, drop=0.8, lean=0.12, twist=0.35, head_turn=-0.15, head_tilt=0.05)
    gL = f.J["shoulderL"] + rot(f, (1.0, -1.2, -6.4))
    d = unit(rot(f, (-0.1, -0.34, 1.0)))
    B = butt_from(gL, d)
    gR = gL + d * 5.4
    grip(f, L, gL, d, pole=(1, 0.5, -0.5))
    grip(f, R, gR, d, pole=(-1, -0.3, -1))
    partisan(sc, B, d)
    ct.finish(sc, f)
    h = f.J["hipR"] + rot(f, (-1.6, -0.9, 0.0))  # kris in a leather sheath through the rope belt, hilt up
    dk = unit(rot(f, (-0.25, -0.2, -1)))
    sc.box(h + dk * 1.6, (0.38, 1.6, 0.18), 0.12, ct.C["BOOT"], axes=(unit(rot(f, (0, -1, 0))), dk), k=0.08)
    sc.sphere(h + dk * 3.2, 0.24, ct.C["BRASS_DK"], k=0.04)
    sc.capsule(h, h - dk * 1.1, 0.2, 0.18, ct.C["BRASS_DK"], k=0.03)
    sc.box(h + dk * 0.05, (0.55, 0.1, 0.14), 0.04, ct.C["BRASS"], axes=(unit(rot(f, (0, -1, 0))), dk), k=0.02)
    sc.sphere(h - dk * 1.25, 0.24, ct.C["BRASS"], k=0.03)
    return f


# ---------------------------------------------------------------- skeletons: the regiment's ash pike
def ash_pike(sc, B, d, length=52.0):
    """Long grey ash pike with verdigris langets and a long square spike, a rotted regimental pennant (oxblood on
    field-grey, the coffin emblem) nailed under the head."""
    K = sk.K
    top = shaft(sc, B, d, length, 0.31, K["WOOD"], K["VERD_DK"], noise=(0.025, 7, 1))
    w = lateral(d)
    n = np.cross(w, d)
    for s_ in (-1, 1):  # langets nailed down the shaft
        sc.box(top - d * 2.0 + n * s_ * 0.3, (0.14, 2.2, 0.06), 0.03, K["VERD"], axes=(w, d), k=0.03, mat="metal")
    sc.cylinder(top, d, 0.42, 0.6, 0.08, K["VERD"], k=0.04)
    sc.sphere(top + d * 0.8, 0.5, K["VERD_DK"], k=0.08)
    b0 = top + d * 1.1
    L_ = 7.2
    sc.box(b0 + d * (L_ / 2), (0.34, L_ / 2, 0.34), 0.05, sk.STEEL, axes=(w, d), k=0.03, sharp=1.0,
           clip=(unit(d + w * 0.09), b0 + d * L_), clip2=(unit(d - w * 0.09), b0 + d * L_))
    # the pennant: a flat swallowtail from the shaft, hanging off to the pike's right and slightly down
    p0 = top - d * 4.6
    fl = unit(-w - d * 0.15)
    for i, t in enumerate(np.linspace(0, 1, 6)):
        c = p0 - d * 1.3 + fl * (0.4 + 3.0 * t) - d * 0.25 * t
        sc.box(c, (0.36, 1.45 - 0.35 * t, 0.07), 0.04, K["FACING"] if i % 5 else K["COAT"], axes=(fl, d), k=0.1,
               noise=(0.04, 4, 0))
    sc.capsule(p0, p0 - d * 2.8, 0.36, None, K["FACING"], k=0.04)                     # sleeve round the shaft
    sk.emblem(sc, p0 - d * 1.3 + fl * 1.5 - n * 0.1, -n, d, s=0.7)
    return b0 + d * L_


def skel_pike(sc):
    """A dead landsknecht lunging to meet the charge, the pike's butt rammed into the grave-mud behind his heel and
    the point raised past his right shoulder. Everything a mercenary of his day wore to be noticed, gone to rot: a
    great slashed beret with a drooping plume, puffed and slashed sleeves in crimson and ochre, a striped doublet,
    a rusty half-moon of breastplate, a short cat-gutting sword at the hip, and a codpiece of heroic size."""
    import skelhost as sh
    C = sh.C
    f, H = sh.dead(sc, 41, LUNGE, rocks=[(6.4, 4.6, 1.2, 0.9, 0.5)], drop=1.6, lean=0.2, twist=-0.3,
                   head_turn=0.3, head_tilt=-0.05, candle=(6.4, -4.0))
    gR = f.J["shoulderR"] + rot(f, (-1.2, -1.2, -5.2))
    d = unit(rot(f, (0.08, -0.55, 1.0)))
    B = butt_from(gR, d)
    gL = gR + d * 5.0
    grip(f, R, gR, d, pole=(-1, 0.6, -0.6))
    grip(f, L, gL, d, pole=(1, -0.2, -1))
    # the pike: long ash, a rusty leaf head on iron langets, no colours left to fly
    top = shaft(sc, B, d, 52.0, 0.31, sk.K["WOOD"], sh.RUST_DK, noise=(0.025, 7, 1))
    w = lateral(d)
    n = np.cross(w, d)
    for s_ in (-1, 1):
        sc.box(top - d * 2.0 + n * s_ * 0.3, (0.14, 2.2, 0.06), 0.03, sh.RUST, axes=(w, d), k=0.03)
    sc.cylinder(top, d, 0.42, 0.6, 0.08, sh.RUST_DK, k=0.04)
    b0 = top + d * 0.6
    sc.ellipsoid(b0 + d * 3.2, (1.0, 3.4, 0.2), sh.STEEL, axes=(w, d), k=0.05, sharp=0.95)
    sc.capsule(b0 + d * 0.4, b0 + d * 6.2, 0.22, 0.05, sh.STEEL, k=0.03)  # the midrib
    # doublet, slashed sleeves, breastplate
    sh.vest(sc, f, C["OCHRE"], buttons=C["GILT"], z=(22.8, 16.4), w=0.9)
    sh.mantle(sc, f, C["CRIMSON"], thick=0.22, noise=(0.04, 5, 0))
    sh.sleeves(f, C["CRIMSON"], to=0.62, thick=0.5, flare=0.2)
    for sd in (R, L):
        sh_, el = f.J["shoulder" + sd], f.J["elbow" + sd]
        ax = unit(el - sh_)
        for k_ in range(4):  # the slashes: ochre puffs pulled through
            a = 2 * np.pi * k_ / 4 + 0.4
            o = unit(np.cross(ax, (0, 0, 1)) * np.cos(a) + np.cross(ax, np.cross(ax, (0, 0, 1))) * np.sin(a))
            sc.capsule(sh_ + (el - sh_) * 0.25 + o * 0.62, sh_ + (el - sh_) * 0.7 + o * 0.62, 0.2, None,
                       C["OCHRE"], k=0.1)
        sc.torus(el, ax, 0.62, 0.18, colour=C["CRIMSON"], k=0.08)
    fw = unit(rot(f, (0, -1, 0)))
    q = f.J["chest"] + fw * 1.1 - np.array([0, 0, 0.6])
    sc.ellipsoid(q, (2.1, 1.1, 1.7), sh.RUST, axes=(unit(rot(f, (1, 0, 0))), fw), k=0.3, sharp=0.92,
                 noise=(0.04, 5, 0), clip=((0, 0, -1), q - np.array([0, 0, 0.9])))
    sc.sphere(q + fw * 0.6 + np.array([0, 0, 0.6]), 0.16, sh.RUST_DK, k=0.03)
    # belt, sword and codpiece
    sc.torus(f.t(0, 0, 15.2), (0, 0, 1), 2.2, 0.2, Rv=1.7, u=rot(f, (1, 0, 0)), colour=C["LEATHER"], k=0.06)
    hip = f.t(-2.0, 0.4, 14.6)
    sd_ = unit(rot(f, (-0.25, 0.7, -0.66)))
    sc.capsule(hip, hip + sd_ * 6.0, 0.36, 0.2, C["LEATHER_DK"], k=0.04)                       # scabbard
    sc.capsule(hip, hip - sd_ * 1.6, 0.22, None, C["LEATHER_DK"], k=0.03)                     # grip
    sc.torus(hip - sd_ * 0.05, sd_, 0.8, 0.13, Rv=0.4, u=rot(f, (0, 1, 0)), colour=sh.RUST, k=0.03)  # S-guard
    cq = f.J["pelvis"] + fw * 0.9 - np.array([0, 0, 1.0])
    sc.ellipsoid(cq + fw * 0.35, (0.7, 0.75, 0.95), C["CRIMSON"], axes=(unit(rot(f, (1, 0, 0))), fw), k=0.15)
    sc.torus(cq + fw * 0.35 + np.array([0, 0, 0.2]), fw, 0.58, 0.14, colour=C["OCHRE"], k=0.05)
    sh.boots(sc, f, C["LEATHER_DK"], top=0.55)
    sh.beret(sc, H, C["CRIMSON"], band=C["OCHRE"], plume=C["LINEN"], side=1)
    return f


PIKEMEN = {"sq_pike": sq_pike, "pa_pike": pa_pike, "rd_pike": rd_pike, "ct_pike": ct_pike, "skel_pike": skel_pike}
