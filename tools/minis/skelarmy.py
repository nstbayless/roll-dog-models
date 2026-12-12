"""The skeleton army (skel_ prefix): a risen host of the dead, every one a different dead person from a different
time and walk of life, armed with whatever it grabbed on the way out of the ground (skelhost.py has most of them).

This module keeps one small band inside that host: THE HOLLOW REGIMENT, a line regiment long dead and risen again,
in the rags of rotted field-grey greatcoats with faded oxblood facings, dented steel kettle helmets and puttees,
with a verdigris gorget at the throat bearing the regiment's emblem (a coffin with a flame inside it, emblem()).
Its members: skel_officer, skel_rifleman, skel_kneeling, skel_gunner, skel_tank, and skel_heavy_gunner in
heavies.py. Plausible materials throughout: bleached and stained bone, rust, rotted cloth, tarnished metal, wood;
fire, flashes, lamps and candles are ordinary warm firelight and the sockets are dark. Nothing glows cold.

Shared pieces: materials, trooper (base, bones, skull, regimental kit; returns the figure and its Head), finish
(sleeves and headgear after the arms), emblem, gorget, puttees, webbing, greatcoat, helmet (kettle, cap, hood),
service_rifle, shoulder, ghost_flash, grave_candle; the vehicle kit (skull_prow, candle_cluster, ghost_stack, ...).
"""
import numpy as np

from body import sgn, R, L
from scene import unit, perp_frame
from characters2 import ribbon, mantle, sword as c2_sword, STEEL
from squad import place_hand, hold, cross_patch, KNEEL, KNEEL_DROP
from marines import aim_dir, rot, hip_ready, grip_on, STRIDE, BRACED, LUNGE
from specialists import frame, star_burst
import legion as lg
from skeletons import (start, bones, skull, kettle, cloak, rag_belt, bandolier, GHOST, OLD_BONE, RUST, RUST_DK)
from greenskins import tfront, onto, ortho, pistol_hand
from monsters import Frame
from skeletons import bone_skull, BONE
from specialists import thrust_rays, wisp, WISPS, sandbag_wall, heavy_mg, gun_frame, man_the_gun, EMPLACE_S
from marines import cursed_blade, on_limb, CURSE, CURSE_DK, FLESH

K = dict(COAT="#4b5247", COAT_DK="#353a33", FACING="#5c2b26", MUD="#4b3f30", PUTTEE="#57513f", VERD="#3e584b",
         VERD_DK="#2a3b33", HELM="#585a52", HELM_DK="#3b3c36", BELT="#3a2e22", BLACK="#1c1a18", LINEN="#bdb49a",
         GHOST="#ffa63a", GHOST_LT="#fff0c8", WOOD="#5a4330", BRASS="#9a7c3c", GLASS="#3a4a44")
# K["GHOST"] is the flame of every candle, lamp and lantern: ordinary warm firelight (the name is historical)
FLASH, FLASH_LT = "#ffc23a", "#fff2c4"  # muzzle flashes: ordinary yellow fire
FIRE, FIRE_DK = "#ff8a2a", "#e0461a"    # flames: orange with a hot yellow-white core
RIFLE_T = 1.85
PISTOL_S = 1.9 * 1.3  # revolvers the size of the forearm (1.6 read too big)  # the service rifle is already leg-long: heroic scale goes into its girth


def materials(sc):
    sc.material("matte", K["COAT"], K["COAT_DK"], K["FACING"], K["MUD"], K["PUTTEE"], K["LINEN"])
    sc.material("satin", K["VERD"], K["VERD_DK"], K["HELM"], K["HELM_DK"], K["WOOD"])
    sc.material("leather", K["BELT"], K["BLACK"])
    sc.material("metal", K["BRASS"])
    sc.material("gloss", K["GLASS"])
    sc.material("glow", K["GHOST"], K["GHOST_LT"], FLASH, FLASH_LT, FIRE, FIRE_DK)


# ---------------------------------------------------------------- the emblem
def coffin_shape(sc, q, n, up, s, t, colour, mat=None, noise=None, op="u"):
    """A coffin outline (narrow head, broad shoulders, narrow foot) as a slab of thickness t lying on q, normal n."""
    n = unit(n)
    up = ortho(n, up)
    x = np.cross(up, n)
    q = np.asarray(q, float)

    def side_clip(a, b, sd):  # plane along the coffin edge a->b, normal outward on side sd
        e = np.array(b) - np.array(a)
        nn = np.array([e[1], -e[0]]) * sd
        if nn[0] * sd < 0:
            nn = -nn
        nn = unit(x * nn[0] + up * nn[1])
        return nn, q + (x * a[0] + up * a[1]) * s
    for y0, y1, a0, a1 in ((0.55, 1.0, 0.5, 0.3), (-1.0, 0.55, 0.32, 0.5)):
        c = q + up * ((y0 + y1) / 2) * s + n * t / 2
        cR = side_clip((a0, y0), (a1, y1), 1)
        cL = side_clip((-a0, y0), (-a1, y1), -1)
        sc.box(c, (0.52 * s, (y1 - y0) / 2 * s + 0.02, t / 2 + 0.01), min(0.02 + t * 0.15, 0.2), colour, axes=(x, up),
               k=0.02 + t * 0.1, sharp=1.0, clip=cR, clip2=cL, mat=mat, noise=noise, op=op)
    return x, up


def emblem(sc, q, n, up=(0, 0, 1), s=1.0):
    """The regiment's emblem in low relief on surface point q (normal n): a verdigris coffin with a brass flame
    raised inside it."""
    t = 0.07
    with sc.detail(0.05):
        x, up = coffin_shape(sc, q, n, up, s, t * 2, K["VERD"])
        sc.ellipsoid(np.asarray(q, float) + up * 0.02 * s + unit(n) * (t * 2 + 0.03), (0.1 * s, 0.24 * s, 0.05),
                     K["BRASS"], axes=(x, up), k=0.01, sharp=1.0, mat="metal")


# ---------------------------------------------------------------- kit
def gorget(sc, f, s=1.0):
    """Verdigris crescent gorget hung at the throat on a leather strap, the emblem on its front."""
    fw = tfront(f, 22.8)
    lat = unit(np.cross((0, 0, 1), fw)) * -1
    up = ortho(fw, (0, 0, 1))
    q = onto(sc, f.t(0, -6, 22.7), fw)
    c = q + fw * 0.3
    pts, rad = [], []
    for a in np.linspace(-1.25, 1.25, 11):
        pts.append(c + lat * np.sin(a) * 1.3 * s + up * (1 - np.cos(a)) * 0.95 * s - fw * (1 - np.cos(a)) * 0.6 * s)
        rad.append(max(0.13, 0.36 * s * np.cos(a) ** 0.7))
    sc.chain(pts, rad, K["VERD"], k=0.08, sharp=0.97)
    nk = f.J["neck"] + rot(f, (0, 0.2, -0.3))
    for e in (0, -1):
        sc.capsule(pts[e], nk + lat * (0.4 if e else -0.4), 0.12, None, K["BELT"], k=0.04)
    qe = onto(sc, c + fw * 3.0 - up * 0.05, fw, reach=4.0)
    emblem(sc, qe, fw, up, s=0.42 * s)


def puttees(sc, f, sides=(R, L)):
    """Wound puttees from ankle to below the knee, a little grave-mud caked on the turns."""
    for sd in sides:
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        a = unit(an - kn)
        for i, t in enumerate(np.linspace(0.3, 0.92, 6)):
            sc.torus(kn + (an - kn) * t, a, 0.34 + 0.02 * i, 0.13, colour=K["PUTTEE"] if i < 4 else K["MUD"], k=0.05,
                     noise=(0.02, 9, 2))


def webbing(sc, f, pouches=True, strap=True, flip=False):
    """Belt round the hips with two ammunition pouches and a verdigris buckle bearing the emblem; a cross strap."""
    c = rag_belt(sc, f, K["BELT"], front=(), back=(), knot=False)
    fw = np.array([0, -1.0, 0])
    q = c + np.array([0, -1.25, 0])
    sc.box(q, (0.5, 0.14, 0.42), 0.08, K["VERD"], k=0.04)
    emblem(sc, q + fw * 0.14, fw, (0, 0, 1), s=0.32)
    if pouches:
        for x in (-1.05, 1.05):
            p = c + np.array([x, -1.15 * np.sqrt(max(0.0, 1 - (x / 1.6) ** 2)) - 0.2, -0.2])
            sc.box(p, (0.42, 0.3, 0.48), 0.12, K["BELT"], k=0.06)
            sc.box(p + (0, -0.05, 0.42), (0.46, 0.34, 0.1), 0.06, K["BELT"], k=0.04)
            sc.sphere(p + (0, -0.36, 0.22), 0.1, K["VERD"], k=0.02)
    if strap:
        bandolier(sc, f, K["BELT"], z=21.0, flip=flip)
    return c


def greatcoat(sc, f, z0=7.6, sweep=0.0, seed=0, r0=3.9, lapels=True):
    """The rotted greatcoat: hanging open at the front over the ribs, a shoulder cape, an oxblood collar, lapels
    with a row of verdigris buttons, tattered skirts behind."""
    cloak(sc, f, K["COAT"], z0=z0, r0=r0, seed=seed, tatters=5, sweep=sweep)
    mantle(sc, f, K["COAT"], thick=0.22, noise=(0.04, 5, 0))
    sc.torus(f.J["neck"] + rot(f, (0, 0.3, -0.55)), unit(rot(f, (0, 0.35, 1))), 1.5, 0.34, Rv=1.35,
             colour=K["FACING"], k=0.12, noise=(0.03, 6, 0))
    if lapels:
        for s_ in (-1, 1):
            pts = ribbon(sc, f, [(s_ * 1.35, 23.4), (s_ * 1.7, 21.6), (s_ * 1.95, 19.4), (s_ * 2.0, 17.6)], 0.7,
                         K["COAT"], thick=0.12)
            for p in (pts or [])[1:]:
                sc.sphere(p + tfront(f, p[2] + f.drop) * 0.1 + rot(f, (-s_ * 0.2, 0, 0)), 0.17, K["VERD"], k=0.03)


def coat_sleeves(sc, f, sides=(R, L), to=0.82):
    for sd in sides:
        f.sleeve(sd, K["COAT"], thick=0.3, to=to, cuff=K["FACING"], noise=(0.03, 6, 0))


def helmet(sc, H, kind="kettle", dent=True):
    """Headgear: kettle (dented steel helmet with the badge), cap (officer's peaked cap), hood (rotted shroud)."""
    if kind == "kettle":
        kettle(sc, H, colour=K["HELM"], brim=0.6, dent=dent, rim=K["HELM_DK"])
        q = onto(sc, H.p(0, -3.5, 1.15), H.fw, reach=4.0)
        emblem(sc, q, H.fw, H.up, s=0.75)
    elif kind == "cap":
        sc.cylinder(H.p(0, 0.1, 0.8), H.up, 1.58, 0.36, 0.1, K["FACING"], k=0.06)
        sc.ellipsoid(H.p(0, 0.25, 1.3), (1.8, 2.0, 0.62), K["COAT_DK"], k=0.12, sharp=0.95)
        fwd_down = unit(H.fw - H.up * 0.35)
        sc.ellipsoid(H.p(0, -1.55, 0.5), (1.3, 0.85, 0.08), K["BLACK"], axes=(H.x, fwd_down), k=0.05, sharp=0.97)
        sc.capsule(H.p(-1.3, -1.25, 0.78), H.p(1.3, -1.25, 0.78), 0.1, None, K["VERD"], k=0.03)  # chin cord
        q = onto(sc, H.p(0, -3.5, 1.35), H.fw, reach=4.0)
        emblem(sc, q, H.fw, H.up, s=0.75)
    elif kind == "hood":
        opening = unit(H.p(0, -1, -0.55) - H.c)
        sc.ellipsoid(H.p(0, 0.25, 0.4), (1.72, 2.05, 1.95), K["COAT_DK"], shell=0.16, k=0.25, sharp=0.95,
                     clip=(opening, H.p(0, -0.75, 0.35)), clip2=((0, 0, -1), H.p(0, 0, -1.35)), clipk=0.15,
                     noise=(0.05, 4, 0))
        sc.ellipsoid(H.p(0, 0.75, 0.45), (1.55, 1.3, 1.6), K["COAT_DK"], k=0.2)
        sc.capsule(H.p(0, 1.7, 0.6), H.p(0.2, 2.7, -1.6), 0.55, 0.15, K["COAT_DK"], k=0.4)


def grave_candle(sc, x, y, h=1.4, flame=None):
    """A stub of grave candle on the base, burning with a ghost-flame (flame: (outer, core) colours for a cold
    flame; default ordinary warm fire)."""
    with sc.part("base"):
        z = 3.0
        sc.cylinder((x, y, z + h / 2), (0, 0, 1), 0.42, h / 2, 0.12, OLD_BONE, k=0.08)
        sc.ellipsoid((x + 0.3, y, z + 0.25), (0.35, 0.3, 0.3), OLD_BONE, k=0.1)  # wax run off it
        sc.capsule((x, y, z + h), (x, y, z + h + 0.3), 0.06, None, K["BLACK"], k=0.02)
        if flame:  # a pale core inside a taller tinted tongue
            sc.ellipsoid((x, y, z + h + 0.62), (0.22, 0.22, 0.5), flame[0], k=0.03, mat="glow")
            sc.ellipsoid((x, y, z + h + 0.45), (0.11, 0.11, 0.22), flame[1], k=0.02, mat="glow")
        else:
            sc.ellipsoid((x, y, z + h + 0.55), (0.2, 0.2, 0.42), K["GHOST"], k=0.03, mat="glow")


# ---------------------------------------------------------------- weapons
def service_rifle(sc, P0, d, u, bayonet=True, scope=False):
    lg.rifle(sc, P0, d, u, bayonet=bayonet, scope=scope, T=RIFLE_T)


def blade(sc, g, h, face, length=10.5):
    """Officer's sword: a long, gently curved blade with a verdigris basket hilt."""
    c2_sword(sc, g, unit(h), length=length, width=0.55, blade=STEEL, hilt=K["VERD"], grip=K["BLACK"], guard=1.7,
             curved=0.07, face=unit(face), thick=0.13)


def shoulder(f, pitch=0.02, twist_aim=None):
    """Service rifle into the right shoulder: returns (P0, d, u), the butt plate in the shoulder pocket."""
    d = aim_dir(f.twist if twist_aim is None else twist_aim, pitch)
    u = np.array([0, 0, 1.0])
    butt = f.J["shoulderR"] + rot(f, (0.45, -0.75, -0.45))
    return butt + d * 4.1 + u * 0.9, d, u


def muzzle(P0, d, u, t=8.6):
    d, u, _ = frame(d, u)
    return P0 + d * t


def ghost_flash(sc, tip, d, seed=0, s=1.0):
    d = unit(d)
    star_burst(sc, tip + d * 0.6 * s, FLASH, count=10, r_in=0.2, r_out=1.6 * s, rad=0.13, seed=seed, min_z=-1.0)
    sc.sphere(tip + d * 0.5 * s, 0.45 * s, FLASH_LT, k=0.05, mat="glow")


SCARF = "#a89c80"


def flat_strip(sc, pts, w, colour, up=(0, 0, 1), th=0.1):
    """A flat cloth strip (scarf tail, ribbon) through pts, w half-wide across `up`."""
    pts = [np.asarray(p, float) for p in pts]
    for a, b in zip(pts[:-1], pts[1:]):
        d = unit(b - a)
        lat = ortho(d, up)
        sc.box((a + b) / 2, (w, np.linalg.norm(b - a) / 2 + 0.12, th), 0.05, colour, axes=(lat, d), k=0.12)


def free_foot(f, lifted):
    """Override the figure's foot so the lifted leg's bone foot hangs off its ankle (skeleton_body plants feet)."""
    from body import Figure

    def foot(side, colour, scale=1.0):
        if side not in (lifted if isinstance(lifted, (tuple, list)) else (lifted,)):
            return Figure.foot(f, side, colour, scale)
        an, fd = f.J["ankle" + side], unit(f.J["foot" + side])
        s_ = 1.12 * scale
        sx = unit(np.cross(fd, (0, 0, 1)))
        f.sc.ellipsoid(an + fd * 0.75 * s_, (0.55 * s_, 1.3 * s_, 0.42 * s_), colour, axes=(sx, fd), k=0.3)
        f.sc.sphere(an - fd * 0.1, 0.45 * s_, colour, k=0.3)
    f.foot = foot


# ---------------------------------------------------------------- the body
def trooper(sc, seed, pose, coat="full", stone=None, rocks=(), nbones=3, skull_frag=False, roll=0.0, candle=None,
            sweep=0.0, z0=7.6, strap=True, pouches=True, lifted=None, legs_kit=True, eye=None, gorget_=True, **fk):
    """Grave base, bones, skull and the regimental kit worn before the arms are posed. Returns (f, H)."""
    f = start(sc, seed, pose, ground="#463d33", rocks=rocks, stone=stone, bones=nbones, skull_frag=skull_frag, **fk)
    materials(sc)
    if lifted:
        free_foot(f, lifted)
    bones(sc, f, pose, kit=False)
    H = skull(sc, f, roll=roll, eye=eye)
    if legs_kit:
        puttees(sc, f)
    webbing(sc, f, pouches=pouches, strap=strap)
    if gorget_:
        gorget(sc, f)
    if coat == "full":
        greatcoat(sc, f, z0=z0, sweep=sweep, seed=seed)
    elif coat == "short":
        greatcoat(sc, f, z0=max(z0, 13.0), sweep=sweep, seed=seed, r0=3.0)
    if candle:
        grave_candle(sc, *candle)
    f._coat = coat
    return f, H


def finish(sc, f, H, helm="kettle", sleeves=(R, L), dent=True):
    if f._coat and sleeves:
        coat_sleeves(sc, f, sleeves)
    if helm:
        helmet(sc, H, helm, dent=dent)


# ---------------------------------------------------------------- 1. officer
def skel_officer(sc):
    """The colonel of the dead: long greatcoat swirling, peaked cap with the coffin badge, a sabre swept up and
    pointing the regiment forward, a revolver levelled in the other fist; verdigris epaulettes and a faded sash."""
    f, H = trooper(sc, 31, STRIDE, stone=(-5.6, 5.0, 0.4, 4.8), drop=1.0, lean=0.05, twist=-0.3, head_turn=0.35,
                   head_tilt=-0.12, sweep=2.4, z0=6.2, pouches=False, candle=(6.4, -4.6))
    sc.torus(f.t(0, 0.2, 20.8), unit(rot(f, (-0.6, 0.02, 0.8))), 2.5, 0.3, Rv=1.6, u=rot(f, (1, 0, 0.75)),
             colour=K["FACING"], k=0.08, noise=(0.03, 6, 0))  # sash
    h = unit(rot(f, (-0.25, -0.75, 0.62)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.9, -3.3, 2.6)), h, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.6))
    ad = unit(rot(f, (0.35, -1, 0.02)))
    gax = pistol_hand(f, L, f.J["shoulderL"] + rot(f, (0.9, -5.2, -1.0)), ad, pole=(1, 0.2, -0.6))
    blade(sc, f.J["gripR"], h, rot(f, (0, 0, 1)))
    from skeletons import fine_revolver
    fine_revolver(sc, f.J["gripL"], gax, ad, s=PISTOL_S * 0.9, brass=K["BRASS"])
    finish(sc, f, H, helm="cap")
    for sd in (R, L):  # epaulettes: a verdigris boss with a fringe
        sh = f.J["shoulder" + sd]
        o = unit(rot(f, (sgn(sd), 0, 0)))
        c = sh + o * 0.5 + np.array([0, 0, 1.05])
        sc.ellipsoid(c, (0.95, 1.05, 0.25), K["VERD"], axes=(o, rot(f, (0, 1, 0))), k=0.1)
        for t in np.linspace(-0.7, 0.7, 5):
            p = c + o * 0.8 + rot(f, (0, t, 0))
            sc.capsule(p, p + o * 0.2 - np.array([0, 0, 0.6]), 0.11, 0.1, K["VERD_DK"], k=0.03)
    if sc.scheme == "pyre":  # layout branch (paint only): a glowing brand burnt into the brow, a V over a bar
        with sc.tag("insignia"):
            for pts in (((-0.55, 1.05), (0.0, 0.45), (0.55, 1.05)), ((-0.5, 1.35), (0.5, 1.35))):
                sc.daub([H.p(x, -4, z) for x, z in pts], -H.fw, "#ff6a1e", width=0.16, spacing=0.05, mat="glow",
                        reach=5)
    return f


# ---------------------------------------------------------------- 3. rifleman
def skel_rifleman(sc):
    """Rifleman advancing at the slow march, rifle shouldered and firing, a gout of flame from the muzzle."""
    f, H = trooper(sc, 33, STRIDE, stone=(5.8, 5.0, -0.5, 4.0), drop=1.0, lean=0.1, twist=-0.35, head_turn=0.25,
                   head_tilt=0.12, roll=0.12, candle=(-6.6, -3.6))
    P0, d, u = shoulder(f, pitch=0.03, twist_aim=-0.1)
    hold(f, P0, d, u, fore=3.0, poleR=(-1, 0.3, -0.5), poleL=(0.6, -0.1, -1), girth=0.2)
    service_rifle(sc, P0, d, u, bayonet=False)
    ghost_flash(sc, muzzle(P0, d, u), d, seed=33)
    finish(sc, f, H, helm="kettle")
    return f


# ---------------------------------------------------------------- 4. kneeling
def skel_kneeling(sc):
    """Down on one knee in the grave-dirt, rifle and long bayonet shouldered and laid on target."""
    f, H = trooper(sc, 34, KNEEL, rocks=[(-6.8, 4.8, 1.4, 1.1, 0.6)], drop=KNEEL_DROP, lean=0.12, twist=0.2,
                   head_tilt=0.15, head_turn=-0.15, roll=0.2, z0=5.0, candle=(6.0, -4.8))
    P0, d, u = shoulder(f, pitch=0.0, twist_aim=0.1)
    hold(f, P0, d, u, fore=3.0, poleR=(-1, 0.3, -0.4), poleL=(0.3, 0, -1), girth=0.2)
    service_rifle(sc, P0, d, u, bayonet=True)
    finish(sc, f, H, helm="kettle", dent=False)
    return f


# ---------------------------------------------------------------- 5. gunner
def skel_gunner(sc):
    """Machine-gunner braced against the recoil, a big pan-fed gun at the hip spitting fire, spare pans on
    his back and spent cases tumbling."""
    f, H = trooper(sc, 35, BRACED, rocks=[(6.4, -5.0, 1.3, 1.0, 0.5)], drop=0.9, lean=-0.12, twist=-0.25,
                   head_tilt=-0.05, coat="short", strap=False, candle=(-6.4, 4.8))
    s = lg.LMG_S * 1.25
    P0, d, u = hip_ready(f, pitch=0.05)
    P0 = P0 + rot(f, (-1.6, -1.2, 0.9))
    hold(f, P0, d, u, fore=2.0, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1), scale=s)
    lg.lmg(sc, P0, d, u, s=s)
    G = P0 - unit(u - d * 0.25) * 0.85
    ghost_flash(sc, G + (P0 + d * 6.7 - G) * s, d, seed=35, s=1.2)
    bk = unit(rot(f, (0, 1, 0)))
    q = onto(sc, f.t(0, 7, 20.6), bk)
    for i in range(2):
        sc.cylinder(q + bk * (0.2 + 0.36 * i), bk, 1.15, 0.2, 0.06, "#3c3f44", k=0.05)
    sc.capsule(f.J["shoulderL"] + (0, 0.3, 0.2), q + rot(f, (-1.2, 0.3, -1.0)), 0.14, None, K["BELT"], k=0.05)
    for i in range(5):  # spent cases
        p = P0 + rot(f, (1.2 + 0.3 * i, 0.4 * i, -0.8 - 0.9 * i))
        sc.capsule(p, p + (0.3, 0.1, -0.2), 0.13, None, K["BRASS"], k=0.02)
    finish(sc, f, H, helm="kettle")
    return f


# ---------------------------------------------------------------- 9. radio
def radio_pack(sc, f, c, ex, ey):
    """Field set on the back: a wooden case strapped on, brass dials, a crank, warm-glowing valves, the emblem on
    its flank. Returns the aerial base."""
    ez = np.cross(ex, ey)
    sc.box(c, (1.9, 1.15, 2.3), 0.25, K["WOOD"], axes=(ex, ey), k=0.15, noise=(0.03, 6, 1))
    for z in (-1.7, 1.7):
        sc.box(c + ez * z, (1.98, 1.22, 0.12), 0.04, K["HELM_DK"], axes=(ex, ey), k=0.03)
    for i, xx in enumerate((-0.9, 0.0, 0.9)):
        sc.cylinder(c + ey * 1.2 + ex * xx + ez * 0.9, ey, 0.34, 0.12, 0.04, K["BRASS"], k=0.03)
    for xx in (-1.0, -0.4):
        sc.cylinder(c + ez * 2.55 + ex * xx, ez, 0.26, 0.4, 0.12, K["GHOST"], k=0.03, mat="glow")
        sc.torus(c + ez * 2.35 + ex * xx, ez, 0.3, 0.08, colour=K["HELM_DK"], k=0.02)
    cr = c + ex * 2.0 - ez * 0.6  # crank handle on the side
    sc.capsule(cr, cr + ex * 0.5, 0.12, None, K["HELM_DK"], k=0.02)
    sc.capsule(cr + ex * 0.5, cr + ex * 0.5 - ez * 0.9, 0.12, None, K["HELM_DK"], k=0.02)
    sc.capsule(cr + ex * 0.5 - ez * 0.9, cr + ex * 1.0 - ez * 0.9, 0.18, None, K["WOOD"], k=0.03)
    emblem(sc, onto(sc, c - ex * 5 + ez * 0.6, -ex), -ex, ez, s=1.2)
    for s_ in (-1, 1):
        pts = [c + (ex * s_ * 1.3 + ez * 2.0) - ey * 1.0, f.t(s_ * 1.4, 0.6, 25.1), f.t(s_ * 1.6, -1.7, 22.6),
               f.t(s_ * 1.8, -1.4, 19.6), f.t(s_ * 2.0, -0.4, 17.6)]
        pts[2:] = [onto(sc, p + tfront(f, 21.0) * 3, tfront(f, 21.0), off=0.15) for p in pts[2:]]
        sc.chain(pts, [0.2] * 5, K["BELT"], k=0.08)
    return c + ez * 2.3 + ex * 1.4


# ---------------------------------------------------------------- shared props for the second wave
GHOST_DK = "#ff7a22"  # the deeper flame tone
SMOKE = "#6b7670"
MOSS = ("#4a5e2a", "#5d7034", "#3e4e24")
DIM = "#2e6e5c"


def ghost_gout(sc, tip, d, u, length=6.5, r1=1.8, seed=0):
    """A jet of fire from a nozzle: a white-hot core opening into a ragged sheaf of curling orange tongues."""
    rng = np.random.default_rng(seed)
    d, u, v = frame(d, u)
    for i in range(6):  # the core, thin then swelling
        t = i / 5
        p = tip + d * length * 0.6 * t + u * 0.3 * t * t
        sc.sphere(p, 0.25 + (r1 * 0.55 - 0.25) * t, K["GHOST_LT"] if i < 3 else K["GHOST"], k=0.25, sharp=0.6,
                  mat="glow", noise=(0.1, 4, 1))
    for j in range(9):  # tongues licking forward and curling up
        a = rng.uniform(0, 2 * np.pi)
        o = v * np.cos(a) + u * np.sin(a)
        p0 = tip + d * length * rng.uniform(0.2, 0.5)
        ln = length * rng.uniform(0.45, 0.75)
        pts = [p0, p0 + d * ln * 0.4 + o * r1 * 0.5, p0 + d * ln * 0.75 + o * r1 * 0.8 + u * 0.6,
               p0 + d * ln + o * r1 * 0.7 + u * rng.uniform(1.0, 2.2)]
        r0 = r1 * rng.uniform(0.3, 0.45)
        sc.chain(pts, [r0, r0 * 0.8, r0 * 0.5, 0.06], (K["GHOST"], GHOST_DK)[j % 2], k=0.15, sharp=0.6, mat="glow",
                 noise=(0.06, 5, 1))


def coffin_lantern(sc, c, h, s=1.0):
    """A coffin-shaped lantern: verdigris frame and lid round a block of candle-light, a ring on top. c: bottom
    centre, h: its up axis. Returns the ring top."""
    h = unit(h)
    x, _ = perp_frame(h)
    y = np.cross(h, x)
    mid = c + h * 1.25 * s
    coffin_shape(sc, mid - y * 0.45 * s, y, h, 1.2 * s, 0.9 * s, K["GHOST"], mat="glow")
    for e in (-1, 1):  # verdigris frame: lid and base slabs, corner posts
        coffin_shape(sc, mid - y * (0.55 * s if e < 0 else -0.45 * s) - y * 0.05, y, h, 1.3 * s, 0.14 * s, K["VERD_DK"])
    for ex in (-1, 1):
        for ey in (-1, 1):
            sc.capsule(mid + x * ex * 0.55 * s + y * ey * 0.5 * s - h * 1.15 * s,
                       mid + x * ex * 0.55 * s + y * ey * 0.5 * s + h * 0.6 * s, 0.09 * s, None, K["VERD"], k=0.03)
    sc.capsule(c, c + h * 0.15 * s, 0.4 * s, None, K["VERD_DK"], k=0.05)
    top = mid + h * 1.45 * s
    sc.capsule(mid + h * 1.1 * s, top, 0.28 * s, 0.12 * s, K["VERD"], k=0.05)
    sc.torus(top + h * 0.3 * s, x, 0.32 * s, 0.08 * s, colour=K["VERD"], k=0.02)
    return top + h * 0.6 * s


def links(sc, a, b, colour, r=0.24, t=0.07, sag=0.0):
    """A chain of alternating links from a to b, sagging by sag."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L_ = np.linalg.norm(b - a)
    n_ = max(2, int(L_ / (r * 1.7)))
    dl = unit(b - a)
    side = unit(np.cross(dl, (0, 0, 1))) if abs(dl[2]) < 0.95 else np.array([1.0, 0, 0])
    for i in range(n_):
        tt = (i + 0.5) / n_
        p = a + (b - a) * tt - np.array([0, 0, sag * np.sin(np.pi * tt)])
        nrm = side if i % 2 else unit(np.cross(dl, side))
        sc.torus(p, nrm, r, t, u=dl, Rv=r * 0.75, colour=colour, k=0.02, sharp=1.0)


def bugle(sc, m, d, up, s=1.0):
    """Brass bugle from the mouthpiece m: forward, back, forward again into a flared bell along d. Returns the bell
    mouth."""
    d, up = unit(d), ortho(d, up)
    B = K["BRASS"]
    r = 0.15 * s
    sc.capsule(m - d * 0.2 * s, m + d * 0.4 * s, 0.22 * s, r, B, k=0.03)
    pts = [m, m + d * 3.6 * s, m + d * 4.2 * s - up * 0.4 * s, m + d * 3.6 * s - up * 0.8 * s, m + d * 0.9 * s - up * 0.8 * s,
           m + d * 0.3 * s - up * 1.2 * s, m + d * 0.9 * s - up * 1.6 * s, m + d * 3.4 * s - up * 1.6 * s]
    sc.chain(pts, [r] * len(pts), B, k=0.05, mat="metal")
    b0 = pts[-1]
    sc.capsule(b0, b0 + d * 1.5 * s, r, 0.45 * s, B, k=0.05, mat="metal")
    mouth = b0 + d * 2.1 * s
    sc.cylinder(mouth - d * 0.2 * s, d, 1.0 * s, 0.25 * s, 0.08, B, k=0.1, mat="metal")
    sc.cylinder(mouth, d, 0.8 * s, 0.25 * s, 0.05, None, op="s", k=0.05)
    return mouth


def loose_helmet(sc, c, up, s=1.0, colour=None):
    """A kettle helmet on its own (knocked off, floating, dropped): dome, brim, rim."""
    up = unit(up)
    x, _ = perp_frame(up)
    y = np.cross(up, x)
    col = colour or K["HELM"]
    sc.ellipsoid(c, (1.5 * s, 1.68 * s, 1.15 * s), col, axes=(x, y), shell=0.14, k=0.1, sharp=0.95,
                 clip=(-up, c + up * 0.02), clipk=0.03)
    sc.ellipsoid(c, (2.05 * s, 2.25 * s, 0.1), col, axes=(x, y), k=0.08, sharp=0.95)
    sc.torus(c, up, 2.05 * s, 0.1, Rv=2.25 * s, u=x, colour=K["HELM_DK"], k=0.04)
    return c + up * 1.15 * s


def sling(sc, f, side=1):
    """The service rifle slung muzzle-up across the back."""
    bk = unit(rot(f, (0, 1, 0)))
    ex = unit(rot(f, (1, 0, 0)))
    d = unit(ex * side * -0.45 + np.array([0, 0, 1.0]))
    c = onto(sc, f.t(side * 0.6, 6, 20.0), bk, off=0.75)
    P0 = c - d * 2.0
    service_rifle(sc, P0, d, bk, bayonet=False)
    sc.capsule(f.J["shoulder" + ("L" if side > 0 else "R")] + np.array([0, 0.2, 0.3]),
               onto(sc, f.t(-side * 1.2, -6, 18.4), tfront(f, 18.4), off=0.15), 0.15, None, K["BELT"], k=0.05)


def shade_(c, k):
    from scene import shade
    return shade(c, k)


# ---------------------------------------------------------------- bases for the big ones
def big_base(sc, seed, radius=14.5, rocks=(), nbones=4):
    """Grave base at a bigger radius (prone, mounted and riding figures), with the skeleton materials."""
    from characters2 import std_material
    from body import base
    from skeletons import grave, STONE
    std_material(sc)
    sc.material("satin", BONE, OLD_BONE, STONE)
    sc.material("metal", RUST, RUST_DK)
    base(sc, ground="#463d33", rim="#201d1a", rocks=rocks, rock="#5f5a52", radius=radius)
    grave(sc, seed, None, nbones, False)
    materials(sc)


def skel_body(sc, f, pose, lifted=(R, L), coat="short", z0=13.0, sweep=0.0, seed=0, eye=None, r0=3.0):
    """Bones, skull and regimental kit for a figure built outside trooper() (mounted, laid): returns H."""
    free_foot(f, lifted)
    bones(sc, f, pose, kit=False)
    H = skull(sc, f, eye=eye)
    puttees(sc, f)
    webbing(sc, f, pouches=False)
    gorget(sc, f)
    if coat:
        greatcoat(sc, f, z0=z0, sweep=sweep, seed=seed, r0=r0)
    f._coat = coat
    return H


# ---------------------------------------------------------------- 24. cavalry: the bone horse
def bone_horse(sc):
    """A horse long dead and still walking: bare bones over the horse rig's stance, a ribcage barrel, a long skull
    with dark sockets, a ragged mane and tail of rotted horsehair. Returns the mount joints (saddle, poll, muzzle, hf, hu,
    chest, rump, withers, head, neck)."""
    from creatures import HorseXf
    import mounts as mt
    P = HorseXf(1.0, mt.OY)
    B, OB, HOOF = BONE, OLD_BONE, "#6e6450"
    J = {}

    def knobbed(a, b, r, col=B):
        sc.capsule(a, b, r * 0.75, r * 0.65, col, k=0.1)
        d = unit(b - a)
        sc.sphere(a + d * r * 0.5, r * 1.1, col, k=0.1)
        sc.sphere(b - d * r * 0.4, r, col, k=0.1)
    spine = [P(0, 11.4, 17.6), P(0, 9.0, 19.6), P(0, 6.0, 20.0), P(0, 2.0, 19.6), P(0, -1.5, 19.4), P(0, -5.2, 20.2),
             P(0, -7.6, 18.8)]
    neck = [P(0, -7.6, 18.8), P(0, -9.6, 21.6), P(0, -11.4, 24.2), P(0, -12.4, 25.4)]
    for pts, r in ((spine, 0.5), (neck, 0.55)):
        sc.chain(pts, [r] * len(pts), B, k=0.2)
        for a, b in zip(pts[:-1], pts[1:]):
            for t in np.linspace(0.0, 0.8, 3):
                c = a + (b - a) * t
                sc.sphere(c, r * 1.35, B, k=0.15)
                sc.capsule(c, c + np.array([0, 0, 0.9]) - unit(b - a) * 0.3, 0.2, 0.12, B, k=0.08)  # spinous process
    for i, y in enumerate(np.linspace(-6.2, 3.2, 9)):  # ribcage barrel
        Rr = 2.9 - 0.05 * abs(y + 1.5) ** 1.4
        sc.torus(P(0, y, 16.1), unit((0, 1, 0.2)), Rr, 0.2, Rv=Rr * 1.18, u=(1, 0, 0), colour=B, k=0.06)
    sc.capsule(P(0, -6.6, 12.6), P(0, 2.6, 12.8), 0.45, 0.35, B, k=0.15)  # sternum
    for x in (-1, 1):
        sc.ellipsoid(P(x * 2.7, -6.2, 17.2), (0.25, 1.5, 2.4), B, axes=((1, 0, 0), unit((0, 0.4, 1))), k=0.15)  # scapula
        sc.ellipsoid(P(x * 1.9, 7.2, 18.2), (0.45, 2.6, 1.4), B, axes=((1, 0, 0), unit((0, 1, 0.3))), k=0.2)  # ilium
        sc.capsule(P(x * 1.9, 7.6, 17.4), P(x * 1.4, 10.6, 16.6), 0.4, 0.3, B, k=0.15)                      # ischium
        sc.capsule(P(x * 1.0, 6.0, 18.8), P(0, 6.0, 19.8), 0.35, None, B, k=0.15)
    stand = {
        "fR": [(-2.4, -6.6, 15.2), (-1.9, -7.2, 11.4), (-1.8, -7.6, 7.6), (-1.8, -7.8, 4.4), (-1.8, -8.2, 3.5)],
        "fL": [(2.4, -6.6, 15.2), (1.9, -7.2, 11.4), (1.8, -7.6, 7.6), (1.8, -7.8, 4.4), (1.8, -8.2, 3.5)],
        "rR": [(-2.2, 7.6, 16.4), (-2.4, 5.6, 11.4), (-2.1, 9.0, 8.0), (-1.9, 8.4, 4.4), (-1.9, 8.0, 3.5)],
        "rL": [(2.2, 7.6, 16.4), (2.4, 5.6, 11.4), (2.1, 9.0, 8.0), (1.9, 8.4, 4.4), (1.9, 8.0, 3.5)],
    }
    stand["fR"] = [(-2.4, -6.6, 15.2), (-1.9, -8.4, 11.2), (-1.9, -11.0, 9.0), (-1.9, -9.6, 6.6), (-1.9, -9.6, 5.6)]
    for key, pts in stand.items():
        Q = [P(*p) for p in pts]
        knobbed(Q[0], Q[1], 0.62)
        knobbed(Q[1], Q[2], 0.48)
        sc.sphere(Q[2], 0.6, B, k=0.1)
        knobbed(Q[2], Q[3], 0.38)
        sc.capsule(Q[3], Q[4], 0.35, 0.4, B, k=0.1)
        up = unit(Q[3] - Q[4])
        sc.cylinder(Q[4] - up * 0.05, up, 0.72, 0.42, 0.12, HOOF, k=0.1)
        J[key] = Q[4]
    # the skull
    poll, muzzle = P(0, -13.0, 26.0), P(0, -16.6, 21.9)
    hf = unit(muzzle - poll)
    hu = unit(np.cross(np.cross(hf, (0, 0, 1)), hf) * -1)
    F = Frame(poll, hf, hu, 1.0)
    with sc.dense(1.6):
        sc.ellipsoid(F(0, 0.7, 0.1), (1.25, 1.5, 1.1), B, axes=(F.d(1, 0, 0), hf), k=0.3)              # cranium
        sc.capsule(F(0, 1.2, 0.1), F(0, 5.0, -0.2), 0.95, 0.55, B, k=0.3)                              # face
        sc.capsule(F(0, 1.2, -1.0), F(0, 4.8, -0.95), 0.55, 0.35, B, k=0.2)                            # jaw
        sc.ellipsoid(F(0, 0.9, -1.2), (0.6, 0.9, 1.0), B, axes=(F.d(1, 0, 0), hf), k=0.2)
        for x in (-1, 1):
            sc.capsule(F(x * 0.95, 1.5, 0.0), F(x * 0.7, 3.2, -0.4), 0.3, 0.2, B, k=0.15)             # cheek ridge
            sc.sphere(F(x * 1.0, 1.7, 0.45), 0.55, None, op="s", k=0.1)                                # sockets
            sc.sphere(F(x * 0.85, 1.7, 0.4), 0.33, "#17130f", k=0.03, mat="matte")
            sc.capsule(F(x * 0.55, 0.1, 0.9), F(x * 0.7, -0.4, 1.9), 0.3, 0.1, B, k=0.1)              # ear stubs
        sc.ellipsoid(F(0, 4.2, 0.45), (0.35, 0.9, 0.3), None, axes=(F.d(1, 0, 0), hf), op="s", k=0.05)  # nasal
        for t in np.linspace(3.0, 4.9, 6):  # teeth
            for x in (-0.3, 0.3):
                sc.sphere(F(x, t, -0.6), 0.15, OB, k=0.03)
    J.update(saddle=P(0, -1.5, 19.9), withers=P(0, -5.2, 20.6), chest=P(0, -8.8, 17.0), rump=P(0, 7.4, 20.6),
             poll=poll, muzzle=muzzle, hf=hf, hu=hu, head=F(0, 1.8, 0), neck=neck)
    # rotted horsehair mane and tail, matted and hanging in hanks
    HAIR, HAIR_DK = "#4a3e30", "#2e2620"
    rng = np.random.default_rng(54)
    for i, t in enumerate(np.linspace(0.05, 0.95, 9)):
        k_ = min(int(t * 3), 2)
        a, b = neck[k_], neck[k_ + 1]
        c = a + (b - a) * (t * 3 - k_) + np.array([0, 0, 0.6])
        sd = (-1, 1)[i % 2]
        tip = c + np.array([sd * (0.7 + rng.uniform(0, 0.4)), 0.5 + rng.uniform(0, 0.5), -1.2 - rng.uniform(0, 0.9)])
        sc.chain([c, (c + tip) / 2 + np.array([sd * 0.3, 0.1, 0.4]), tip], [0.5, 0.36, 0.14], (HAIR, HAIR_DK)[i % 2],
                 k=0.15, sharp=0.6, noise=(0.05, 6, 1))
    tl = [P(0, 11.4, 17.6), P(0, 13.2, 16.6), P(0.4, 14.6, 14.6), P(0.8, 15.6, 12.0)]
    sc.chain(tl, [0.6, 0.75, 0.6, 0.2], HAIR, k=0.2, sharp=0.6, noise=(0.08, 4, 1))
    for i in range(4):
        a = tl[1 + i % 2] + np.array([0, 0.2, 0])
        sc.chain([a, a + np.array([rng.uniform(-0.8, 0.8), 1.2, -1.6]), a + np.array([rng.uniform(-1, 1), 1.8, -3.4])],
                 [0.4, 0.25, 0.12], HAIR_DK, k=0.15, noise=(0.05, 6, 1))
    return J


def Figure_(sc, **kw):
    from body import Figure
    return Figure(sc, BONE, build="slim", **kw)


# ---------------------------------------------------------------- 25. dispatch rider
def wheel(sc, c, r, w, n=(1, 0, 0), spokes=10):
    """A spoked motorcycle wheel: worn tyre, rusted rim, wire spokes, hub."""
    n = unit(n)
    sc.torus(c, n, r - 0.6, 0.65, colour="#1f1d1b", k=0.08, noise=(0.03, 12, 2))
    sc.torus(c, n, r - 0.95, 0.12, colour=RUST_DK, k=0.03)
    a, b = perp_frame(n)
    for i in range(spokes):
        t = 2 * np.pi * i / spokes
        sc.capsule(c + n * (0.18 if i % 2 else -0.18), c + (a * np.cos(t) + b * np.sin(t)) * (r - 0.95), 0.05, None,
                   K["HELM_DK"], k=0.01)
    sc.cylinder(c, n, 0.45, 0.35, 0.08, K["HELM_DK"], k=0.04)


def ghost_lamp(sc, c, d, r=0.8):
    """Headlamp: a rusted bowl, the glass a disc of warm lamplight, a short beam."""
    d = unit(d)
    sc.sphere(c - d * 0.3, r, RUST_DK, k=0.08)
    sc.cylinder(c + d * 0.3, d, r * 0.95, 0.18, 0.06, K["HELM_DK"], k=0.04)
    sc.cylinder(c + d * 0.45, d, r * 0.78, 0.06, 0.03, K["GHOST_LT"], k=0.02, mat="glow")
    thrust_rays(sc, c + d * 0.3, d, K["GHOST"], count=6, length=2.4, spread=0.35, rad=0.13, seed=3, r_in=0.0)


# ---------------------------------------------------------------- vehicles (no bases; front faces -Y, ground z = 0)
# Built like the vehicles in vehicles.py at their drawing scale, then lifted by _mk (SCALE 1.7). Identity: hulls
# of black coffin-wood planking with verdigris fittings, bone for struts, rails and ribs, a great skull on every
# prow with dark sockets, clusters of grave-candles for lamps, cold sooty exhausts,
# oxblood drapes and the coffin emblem on the flanks.
from vehicles import tyre, wheel_z, running_gear, track, body_box, aim, ground_cut, _mk
from vehicles import materials as v_materials
from characters2 import _beast_fig

SKS = dict(body="#45382b", dark="#2a2420", trim=K["VERD"], metal="#4e4b44", glass=K["GLASS"], tyre="#1d1b19",
           accent=K["BRASS"], mark=K["FACING"], light=K["GHOST"], spokes=True)
ZUP = np.array([0, 0, 1.0])
XV = np.array([1.0, 0, 0])


def sv_materials(sc):
    v_materials(sc, SKS)
    materials(sc)
    sc.material("satin", BONE, OLD_BONE)
    sc.material("matte", SMOKE, SMOKE_LT, "#17130f")


def v_emblem(sc, p, n, s=2.0, up=(0, 0, 1)):
    n = unit(n)
    emblem(sc, onto(sc, np.asarray(p, float) + n * 3.0, n, reach=6.0), n, up, s=s)


def skull_prow(sc, c, fw, up, s=2.5, jaw=0.08):
    """A great bone skull on a prow, its sockets dark."""
    F = Frame(np.asarray(c, float), unit(fw), ortho(fw, up), s)
    with sc.dense(1.4):
        bone_skull(sc, F, BONE, gape=jaw)
    for x in (-1, 1):  # dark sockets
        sc.sphere(F(x * 0.36, 0.5, 0.04), 0.2 * s, "#17130f", k=0.03, mat="matte")
    return F


def candle_cluster(sc, c, n=4, h=1.4, seed=0, sconce=True):
    """Grave-candles of different heights in a verdigris dish, each with a ghost-flame: the vehicles' lamps."""
    rng = np.random.default_rng(seed)
    c = np.asarray(c, float)
    if sconce:
        sc.cylinder(c - ZUP * 0.15, ZUP, 1.25, 0.2, 0.1, K["VERD"], k=0.05)
    for i in range(n):
        a = 2 * np.pi * i / n + rng.uniform(-0.3, 0.3)
        p = c + np.array([np.cos(a), np.sin(a), 0]) * (0.55 if n > 1 else 0)
        hh = h * rng.uniform(0.6, 1.2)
        sc.cylinder(p + ZUP * hh / 2, ZUP, 0.36, hh / 2, 0.1, OLD_BONE, k=0.08)
        sc.ellipsoid(p + ZUP * (hh * 0.7) + np.array([0.3, 0, 0]), (0.2, 0.2, 0.4), OLD_BONE, k=0.1)  # a wax run
        sc.capsule(p + ZUP * hh, p + ZUP * (hh + 0.25), 0.06, None, K["BLACK"], k=0.02)
        sc.ellipsoid(p + ZUP * (hh + 0.55), (0.22, 0.22, 0.48), K["GHOST"], k=0.03, mat="glow")


SMOKE_LT = "#8a8680"


def ghost_stack(sc, base, h, r, lean=(0, 0.2, 1), seed=0):
    """Rusted exhaust stack with a verdigris lip, its mouth black with soot (cold: no plume)."""
    base = np.asarray(base, float)
    d = unit(lean)
    top = base + d * h
    sc.capsule(base, top, r, r * 0.9, SKS["metal"], k=0.05)
    sc.cylinder(top, d, r * 1.3, 0.2, 0.05, K["VERD"], k=0.03)
    sc.cylinder(top + d * 0.15, d, r * 0.85, 0.3, 0.03, None, op="s", k=0.03)
    sc.capsule(top - d * 0.6, top, r * 0.95, r * 1.0, "#17130f", k=0.03)


def plank_seams(sc, a, b, lat, n, gap, colour=None):
    """Dark seams between coffin-wood planks: n lines parallel to a->b, stepped along lat."""
    a, b, lat = np.asarray(a, float), np.asarray(b, float), unit(lat)
    for i in range(n):
        o = lat * (i - (n - 1) / 2) * gap
        sc.capsule(a + o, b + o, 0.08, None, colour or SKS["dark"], k=0.02)


def bone_rail(sc, a, b, r=0.38):
    """A long bone used as a rail or strut: shaft and knobbed ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    sc.capsule(a, b, r, r * 0.9, BONE, k=0.1)
    for p, e in ((a, 1), (b, -1)):
        side = unit(np.cross(d, ZUP)) if abs(d[2]) < 0.9 else XV
        for s_ in (-1, 1):
            sc.sphere(p + d * e * r * 0.5 + side * s_ * r * 0.6, r * 1.05, BONE, k=0.1)


def drape(sc, c, lat, n, w, h, seed=0):
    """An oxblood funeral drape hung on a flank, ragged hem, the emblem on it."""
    lat, n = unit(lat), unit(n)
    rng = np.random.default_rng(seed)
    c = np.asarray(c, float)
    sc.box(c, (w, h, 0.14), 0.1, K["FACING"], axes=(lat, ZUP), k=0.3, noise=(0.05, 3, 0))
    for i, x in enumerate(np.linspace(-w + 0.5, w - 0.5, 5)):
        p = c + lat * x - ZUP * (h - 0.3)
        sc.capsule(p, p - ZUP * rng.uniform(0.9, 1.6), 0.45, 0.08, K["FACING"], k=0.25)
    sc.capsule(c + ZUP * h - lat * w, c + ZUP * h + lat * w, 0.22, None, K["BRASS"], k=0.04)
    emblem(sc, c + n * 0.15, n, ZUP, s=min(w, h) * 0.75)


def skel_tank_v(sc):
    """Hollow Regiment tank: a hull built as a great iron-shod coffin of black planking on rusted tracks, a giant
    skull for a prow with dark empty sockets, a coffin-lid turret carrying a long cannon ringed with vertebrae,
    clusters of grave-candles for headlamps, oxblood drapes with the coffin emblem on the flanks and cold sooty
    stacks."""
    S = SKS
    sv_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.3, 3.4
    for x in (-8.6, 8.6):
        track(sc, x, -13.5, 14.5, r, w, S, n=6)
    # the coffin hull, lying head-forward
    hq = np.array([0, 0.4, 4.0])
    coffin_shape(sc, hq, ZUP, (0, -1, 0), 15.5, 5.0, A, noise=(0.03, 4, 0))
    coffin_shape(sc, hq + ZUP * 5.0, ZUP, (0, -1, 0), 15.0, 0.5, D)  # lid
    for x in (-3.6, -1.2, 1.2, 3.6):
        sc.capsule((x, -11.0, 9.6), (x, 13.5, 9.6), 0.08, None, A, k=0.02)  # lid planks
    for s in (-1, 1):  # verdigris corner bands and handles down the flanks
        for y in (-7.0, 0.5, 8.0):
            q = sc.surface(np.array([s * 12, y, 6.5]), (-s, 0, 0), reach=8)
            if q is not None:
                sc.box(q, (0.15, 0.5, 2.6), 0.06, K["VERD"], k=0.04)
                sc.torus(q + np.array([s * 0.35, 0, 0]), (0, 1, 0), 0.7, 0.16, colour=K["VERD"], k=0.03)
        drape(sc, np.array([s * 8.25, 3.8, 6.2]), (0, 1, 0), (s, 0, 0), 2.6, 1.7, seed=3 + s)
        ghost_stack(sc, (s * 4.2, 13.4, 9.2), 3.4, 0.55, lean=(s * 0.1, 0.35, 1), seed=5 + s)
    skull_prow(sc, (0, -17.2, 7.2), (0, -1, 0.05), ZUP, s=3.4)
    for s in (-1, 1):  # grave-candle headlamps on the front corners
        candle_cluster(sc, (s * 5.6, -12.6, 9.1), n=4, h=1.6, seed=7 + s)
    # coffin-lid turret
    tc = np.array([0, 2.0, 9.6])
    coffin_shape(sc, tc, ZUP, (0, -1, 0), 6.4, 3.6, D, noise=(0.03, 4, 0))
    coffin_shape(sc, tc + ZUP * 3.6, ZUP, (0, -1, 0), 6.1, 0.4, A)
    for s in (-1, 1):
        v_emblem(sc, tc + np.array([s * 3.4, 0.6, 1.8]), (s, 0, 0), s=2.2)
    d = aim(0.45, 0.06)
    v = np.cross(d, ZUP)
    m = tc + np.array([0, -2.2, 1.9]) + d * 3.5
    sc.box(m, (1.9, 1.2, 1.5), 0.35, D, axes=(v, d), k=0.12)
    sc.capsule(m, m + d * 14.0, 0.95, 0.85, S["metal"], k=0.05, sharp=1.0)
    for t in np.linspace(2.5, 12.0, 7):  # vertebrae rings up the barrel
        sc.torus(m + d * t, d, 1.0, 0.32, colour=BONE, k=0.05)
        sc.capsule(m + d * t + ZUP * 1.0, m + d * (t - 0.4) + ZUP * 1.9, 0.26, 0.1, BONE, k=0.05)
    sc.cylinder(m + d * 14.4, d, 1.35, 0.6, 0.15, K["VERD"], k=0.06)
    sc.cylinder(m + d * 15.0, d, 0.6, 0.5, 0.03, None, op="s", k=0.02)
    candle_cluster(sc, tc + np.array([2.4, 3.2, 4.0]), n=3, h=1.3, seed=11)
    # a bone hatch rail on the turret lid
    bone_rail(sc, tc + np.array([-2.0, 3.6, 4.3]), tc + np.array([-2.0, 0.0, 4.3]), r=0.32)
    ground_cut(sc)
    return _beast_fig({"head": m + d * 3.0})


SKEL_VEHICLES = {"skel_tank": _mk(skel_tank_v)}


SKELARMY = {  # THE HOLLOW REGIMENT; skel_heavy_gunner is in heavies.py
    "skel_officer": skel_officer, "skel_rifleman": skel_rifleman, "skel_kneeling": skel_kneeling,
    "skel_gunner": skel_gunner,
}
SKELARMY.update(SKEL_VEHICLES)

from skelhost import SKELHOST  # noqa: E402  (the rest of the host; it imports this module's helpers)
SKELARMY.update(SKELHOST)
