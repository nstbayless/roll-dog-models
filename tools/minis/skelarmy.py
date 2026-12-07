"""THE HOLLOW REGIMENT: a line regiment long dead and risen again, the skeleton army (skel_ prefix).

Identity: bone soldiers in the rags of rotted field-grey greatcoats with faded oxblood facings, dented steel
kettle helmets, puttees caked in grave-mud, and ghost-green witch-lights burning in every eye socket. The recurring
kit detail is the verdigris gorget at the throat, and on it the regiment's emblem: a coffin with a ghost-flame
burning inside it (emblem()), raised on gorgets, helmets, buckles, colours and vehicles. Their weapons are the
old service bolt rifle with a long bayonet, revolvers and sabres for the officers, and they fire ghost-fire: every
muzzle flash, flame and lamp is the same witch-light green.

Shared pieces: materials, trooper (base, bones, skull, regimental kit; returns the figure and its Head), finish
(sleeves and headgear after the arms), emblem, gorget, puttees, webbing, greatcoat, helmet (kettle, cap, hood),
service_rifle, shoulder, ghost_flash, grave_candle. The nine first skeletons (skeletons.py) wear the gorget and
puttees too.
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
         GHOST=GHOST, GHOST_LT="#d8fff0", WOOD="#5a4330", BRASS="#9a7c3c", GLASS="#3a4a44")
FLASH, FLASH_LT = "#ffc23a", "#fff2c4"  # muzzle flashes stay ordinary yellow fire
RIFLE_T = 1.85
PISTOL_S = 1.9 * 1.3  # revolvers the size of the forearm (1.6 read too big)  # the service rifle is already leg-long: heroic scale goes into its girth


def materials(sc):
    sc.material("matte", K["COAT"], K["COAT_DK"], K["FACING"], K["MUD"], K["PUTTEE"], K["LINEN"])
    sc.material("satin", K["VERD"], K["VERD_DK"], K["HELM"], K["HELM_DK"], K["WOOD"])
    sc.material("leather", K["BELT"], K["BLACK"])
    sc.material("metal", K["BRASS"])
    sc.material("gloss", K["GLASS"])
    sc.material("glow", K["GHOST"], K["GHOST_LT"], FLASH, FLASH_LT)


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
    """The regiment's emblem in low relief on surface point q (normal n): a verdigris coffin with a ghost-flame
    burning inside it."""
    t = 0.07
    with sc.detail(0.05):
        x, up = coffin_shape(sc, q, n, up, s, t * 2, K["VERD"])
        sc.ellipsoid(np.asarray(q, float) + up * 0.02 * s + unit(n) * (t * 2 + 0.03), (0.1 * s, 0.24 * s, 0.05),
                     K["GHOST"], axes=(x, up), k=0.01, sharp=1.0, mat="glow")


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


def grave_candle(sc, x, y, h=1.4):
    """A stub of grave candle on the base, burning with a ghost-flame."""
    with sc.part("base"):
        z = 3.0
        sc.cylinder((x, y, z + h / 2), (0, 0, 1), 0.42, h / 2, 0.12, OLD_BONE, k=0.08)
        sc.ellipsoid((x + 0.3, y, z + 0.25), (0.35, 0.3, 0.3), OLD_BONE, k=0.1)  # wax run off it
        sc.capsule((x, y, z + h), (x, y, z + h + 0.3), 0.06, None, K["BLACK"], k=0.02)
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
            sweep=0.0, z0=7.6, strap=True, pouches=True, lifted=None, legs_kit=True, eye=GHOST, gorget_=True, **fk):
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
    lg.revolver(sc, f.J["gripL"], gax, ad, s=PISTOL_S)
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


# ---------------------------------------------------------------- 2. sergeant
def skel_sergeant(sc):
    """Sergeant half turned to wave the dead on, rifle and bayonet carried low in one fist, a brass whistle
    clenched in the teeth on its chain; verdigris chevrons on the sleeve."""
    f, H = trooper(sc, 32, STRIDE, rocks=[(6.6, 4.8, 1.3, 1.0, 0.5)], drop=1.0, lean=0.12, twist=0.45,
                   head_turn=0.7, head_tilt=-0.1, candle=(-6.2, -4.4), sweep=1.4)
    d = unit(rot(f, (-0.15, -1, -0.32)))
    u = unit(rot(f, (0, 0.15, 1)))
    G = f.J["shoulderR"] + rot(f, (-0.9, -1.4, -4.8))
    dd, uu, vv = frame(d, u)
    g = unit(uu - dd * 0.25)
    P0 = G + g * 0.85
    place_hand(f, R, G, dd, np.cross(g, dd), pole=(-1, 0.4, -0.6))
    service_rifle(sc, P0, dd, uu)
    place_hand(f, L, f.J["shoulderL"] + rot(f, (2.4, 1.6, 3.4)), rot(f, (0.4, 0.6, 1)), rot(f, (0, -1, 0.2)), "open",
               pole=(1, -0.3, -0.6))
    finish(sc, f, H, helm="kettle")
    F = H.F  # whistle in the teeth, chain down to the gorget
    w0 = F(0, 1.2, -0.75)
    sc.capsule(w0, w0 + H.fw * 0.9 - H.x * 0.4, 0.2, 0.22, K["BRASS"], k=0.04)
    sc.sphere(w0 + H.fw * 0.95 - H.x * 0.45, 0.32, K["BRASS"], k=0.04)
    sc.chain([w0 + H.fw * 0.9 - H.x * 0.45, w0 + H.fw * 0.6 - H.x * 0.6 - H.up * 1.4,
              onto(sc, f.t(-0.8, -6, 22.4), tfront(f, 22.4), off=0.1)], [0.1, 0.1, 0.1], K["BRASS"], k=0.03)
    sh, el = f.J["shoulderL"], f.J["elbowL"]  # chevrons on the left sleeve
    a = unit(el - sh)
    o = unit(np.cross(a, rot(f, (0, 1, 0))))
    o = o if np.dot(o, rot(f, (1, 0, 0))) > 0 else -o
    for i in range(3):
        c = sh + a * (1.6 + 0.42 * i)
        q = sc.surface(c + o * 3, -o, reach=3.5)
        if q is not None:
            for e in (-1, 1):
                sc.capsule(q + o * 0.05 + np.cross(a, o) * e * 0.55 + a * 0.3, q + o * 0.08, 0.11, None, K["VERD"],
                           k=0.02)
    return f


# ---------------------------------------------------------------- 3. rifleman
def skel_rifleman(sc):
    """Rifleman advancing at the slow march, rifle shouldered and firing, a gout of ghost-fire from the muzzle."""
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
    """Machine-gunner braced against the recoil, a big pan-fed gun at the hip spitting ghost-fire, spare pans on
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


# ---------------------------------------------------------------- 6. sniper
def skel_sniper(sc):
    """Sniper hunched on one knee under a shroud hood, cheekbone on the stock of a scoped rifle, a mud-stained
    shroud thrown over the shoulders."""
    f, H = trooper(sc, 36, KNEEL, stone=(-5.6, 4.6, 0.3, 4.2), drop=KNEEL_DROP + 0.3, lean=0.3, twist=0.25,
                   head_tilt=0.3, head_turn=-0.1, roll=0.3, coat=None, candle=(6.2, -4.0))
    cloak(sc, f, K["MUD"], z0=4.6, r0=3.4, seed=36, tatters=7)
    mantle(sc, f, K["COAT_DK"], thick=0.22, noise=(0.05, 4, 0))
    P0, d, u = shoulder(f, pitch=-0.02, twist_aim=0.2)
    hold(f, P0, d, u, fore=3.0, poleR=(-1, 0.3, -0.4), poleL=(0.3, 0, -1), girth=0.2)
    service_rifle(sc, P0, d, u, bayonet=False, scope=True)
    for t in (5.0, 6.6):  # rag strips wound round the barrel
        sc.torus(P0 + d * t, d, 0.42, 0.15, colour=K["MUD"], k=0.05, noise=(0.03, 8, 2))
    f._coat = "short"
    finish(sc, f, H, helm="hood", sleeves=(R, L))
    return f


# ---------------------------------------------------------------- 7. scout
def skel_scout(sc):
    """Scout loping flat out over the graves, carbine in one fist, the other arm pointing the way; field
    glasses bouncing on the chest, a long scarf streaming back."""
    RUN = (((-2.0, 2.6, 10.4), (-2.3, 6.2, 7.6), (-0.2, -0.4, -1)), ((2.1, -3.6, 10.4), (2.4, -4.4, 4.1), (0.2, -1, 0)))
    f, H = trooper(sc, 37, RUN, rocks=[(-6.6, -4.8, 1.2, 1.0, 0.5)], drop=0.7, lean=0.35, twist=-0.3,
                   head_turn=0.2, head_tilt=-0.1, coat="short", lifted=R, legs_kit=False, candle=(6.2, 5.0))
    puttees(sc, f, sides=(L,))
    for sd in (R,):
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        for t in np.linspace(0.3, 0.9, 5):
            sc.torus(kn + (an - kn) * t, an - kn, 0.36, 0.13, colour=K["PUTTEE"], k=0.05, noise=(0.02, 9, 2))
    fw = tfront(f, 22.0)
    gq = onto(sc, f.t(0.3, -6, 20.8), fw, off=0.3)  # field glasses on the chest
    ex = unit(rot(f, (1, 0, 0)))
    for e in (-1, 1):
        sc.capsule(gq + ex * e * 0.42, gq + ex * e * 0.42 - np.array([0, 0, 1.1]), 0.34, 0.38, K["BLACK"], k=0.05)
    sc.capsule(gq + ex * 0.42, gq - ex * 0.42, 0.2, None, K["BLACK"], k=0.05)
    for e in (-1, 1):
        sc.capsule(gq + ex * e * 0.45 + np.array([0, 0, 0.3]), f.J["neck"] + rot(f, (e * 0.5, 0.1, -0.2)), 0.08, None,
                   K["BELT"], k=0.02)
    d = unit(rot(f, (0.05, -1, 0.2)))
    u = unit(rot(f, (0.2, 0, 1)))
    dd, uu, _ = frame(d, u)
    g = unit(uu - dd * 0.25)
    G = f.J["shoulderR"] + rot(f, (-0.7, -2.6, -2.6))
    place_hand(f, R, G, dd, np.cross(g, dd), pole=(-1, 0.3, -0.7))
    lg.rifle(sc, G + g * 0.85, dd, uu, bayonet=False, T=1.7)
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.3, -6.0, 1.4)), rot(f, (-0.05, -1, 0.15)), (0, 0, -1), "open",
               pole=(1, 0.3, -0.8))
    finish(sc, f, H, helm="kettle")
    SC = SCARF
    nk = f.J["neck"] + rot(f, (0, 0.1, -0.1))
    sc.torus(nk, unit(rot(f, (0, -0.25, 1))), 0.85, 0.42, colour=SC, k=0.1, noise=(0.03, 8, 1))  # wound twice
    sc.torus(nk + np.array([0, 0, 0.55]), unit(rot(f, (0, 0.2, 1))), 0.75, 0.36, colour=SC, k=0.1)
    kn_ = nk + rot(f, (0.7, 0.8, 0.1))
    sc.sphere(kn_, 0.5, SC, k=0.1, noise=(0.04, 6, 0))
    back = unit(rot(f, (0.15, 1, -0.05)))
    for o, ln in ((0.0, 6.2), (0.7, 4.6)):  # two long flat tails flying out behind
        pts = [kn_ + back * ln * t + rot(f, (0.4 * t + o * t, 0, 0.5 * np.sin(t * 7 + o) * t)) for t in np.linspace(0, 1, 7)]
        flat_strip(sc, pts, 0.55, SC, up=rot(f, (0.3, 0, 1)))
        for x in (-0.4, 0.0, 0.4):  # fringe
            sc.capsule(pts[-1] + unit(rot(f, (0.3, 0, 1))) * x, pts[-1] + back * 0.6 + unit(rot(f, (0.3, 0, 1))) * x,
                       0.07, 0.05, SC, k=0.02)
    return f


# ---------------------------------------------------------------- 8. medic
def skel_medic(sc):
    """Bone-setter of the regiment: a stained linen apron and a satchel, a big glass jar of glowing green
    embalming ichor held up to the light in one hand, a spare thighbone tucked under the other arm, a
    needle-and-gut thread through his fingers; the cross brassard on his arm."""
    f, H = trooper(sc, 38, (((-2.6, 0.2, 9.8), (-3.2, 1.0, 4.1), (-0.5, -1, 0)), ((2.4, -1.8, 9.8), (2.9, -2.4, 4.1),
                                                                                  (0.45, -1, 0))),
                   rocks=[(6.4, 4.6, 1.3, 1.0, 0.5)], drop=0.9, lean=0.18, twist=0.25, head_turn=-0.35,
                   head_tilt=-0.25, roll=-0.2, coat="short", strap=False, candle=(-6.0, -4.8))
    fw = tfront(f, 19.0)
    ex = unit(rot(f, (1, 0, 0)))
    top, bot = onto(sc, f.t(0, -6, 22.0), tfront(f, 22.0), off=0.25), f.t(0, -1.9, 10.6)
    sc.box((top + bot) / 2, (1.9, np.linalg.norm(top - bot) / 2, 0.13), 0.12, K["LINEN"],
           axes=(ex, unit(top - bot)), k=0.15, noise=(0.04, 4, 0))
    for i, (x, z) in enumerate(((-0.6, 16.5), (0.7, 14.0), (0.1, 12.0))):  # ichor stains
        q = onto(sc, f.t(x, -6, z), fw, reach=8)
        sc.ellipsoid(q, (0.45, 0.35, 0.05), "#5a6a3a", axes=(ex, (0, 0, 1)), k=0.02)
    for s_ in (-1, 1):
        sc.capsule(top + ex * s_ * 1.5, f.J["neck"] + rot(f, (s_ * 0.4, 0.1, -0.2)), 0.12, None, K["BELT"], k=0.04)
    sat = f.J["hipL"] + rot(f, (1.9, 0.6, -0.4))
    sc.box(sat, (0.85, 1.5, 1.2), 0.3, K["BELT"], k=0.1)
    sc.box(sat + (0, 0, 1.2), (0.95, 1.6, 0.18), 0.1, K["BLACK"], k=0.05)
    cross_patch(sc, sat + rot(f, (0.95, 0, 0.1)), rot(f, (1, 0, 0)), size=0.8, white=K["LINEN"])
    sc.capsule(sat + (0, 0, 1.3), f.t(-1.4, -0.4, 24.4), 0.14, None, K["BELT"], k=0.04)
    # right hand raises the jar
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.6, -2.8, 2.6)), (0, -0.2, 1), (1, 0, 0), "grip",
               pole=(-1, 0.4, -0.6))
    g = f.J["gripR"]
    jc = g + np.array([0, 0, 1.6])
    sc.capsule(jc - (0, 0, 1.2), jc + (0, 0, 0.9), 0.95, 0.95, K["GHOST"], k=0.06, mat="glow")
    sc.cylinder(jc + (0, 0, 1.25), (0, 0, 1), 0.85, 0.28, 0.08, K["VERD"], k=0.04)
    sc.torus(jc + (0, 0, 0.95), (0, 0, 1), 0.95, 0.12, colour=K["VERD_DK"], k=0.03)
    for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):  # wire cage round the glass
        o = np.array([np.cos(a), np.sin(a), 0])
        sc.capsule(jc + o * 0.97 - (0, 0, 1.1), jc + o * 0.97 + (0, 0, 0.9), 0.1, None, K["VERD_DK"], k=0.02)
    # a spare thighbone under the left arm, needle and thread in the hand
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.9, -3.4, -1.6)), rot(f, (-0.6, -0.6, 0.3)), rot(f, (-0.3, 0, 1)),
               "relaxed", pole=(1, 0.2, -0.6))
    el, wr = f.J["elbowL"], f.J["wristL"]
    a = unit(wr - el)
    b0 = el + (wr - el) * 0.4 - np.array([0, 0, 0.45]) - a * 2.2
    b1 = b0 + a * 5.0 + rot(f, (0, -0.4, 0))
    sc.capsule(b0, b1, 0.28, 0.26, OLD_BONE, k=0.05)
    for e in (b0, b1):
        sc.sphere(e, 0.46, OLD_BONE, k=0.08)
    gL = f.J["gripL"]
    sc.capsule(gL + a * 0.2, gL + a * 1.2 + np.array([0, 0, 0.2]), 0.1, 0.1, "#c8ccd0", k=0.02)
    sc.chain([gL + a * 0.2, gL - np.array([0, 0, 0.8]) + a * 0.3, gL - np.array([0, 0, 1.6]) + a * 0.8],
             [0.1, 0.1, 0.1], K["LINEN"], k=0.02)
    finish(sc, f, H, helm="kettle", dent=False)
    sh, el = f.J["shoulderR"], f.J["elbowR"]  # brassard
    sc.torus(sh + (el - sh) * 0.55, el - sh, 1.08, 0.3, colour=K["LINEN"], k=0.06)
    q = onto(sc, sh + (el - sh) * 0.55 + rot(f, (-3, -0.5, 0)), rot(f, (-1, -0.2, 0)), reach=4)
    cross_patch(sc, q, rot(f, (-1, -0.2, 0)), size=0.45, white=K["LINEN"])
    return f


# ---------------------------------------------------------------- 9. radio
def radio_pack(sc, f, c, ex, ey):
    """Field set on the back: a wooden case strapped on, brass dials, a crank, green-glowing valves, the emblem on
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


def skel_radio(sc):
    """Signaller under a wooden field set, baffled by it: he tried to talk into the handset and has its cord wound
    round his jaw, the handset dangling useless under his chin, one hand scratching at his helmet and a nail-banded
    trench club in the other; a whip aerial flying an oxblood pennant with the coffin."""
    f, H = trooper(sc, 39, BRACED, rocks=[(-6.6, 4.8, 1.3, 1.0, 0.5)], drop=0.9, lean=0.1, twist=-0.3,
                   head_turn=-0.2, head_tilt=0.0, roll=-0.15, coat="short", strap=False, candle=(6.4, -4.4))
    ex, ey = rot(f, (1, 0, 0)), unit(rot(f, (0, 1, f.lean)))
    ez = np.cross(ex, ey)
    a0 = radio_pack(sc, f, f.t(0, 2.9, 21.0), ex, ey)
    tip = a0 + ez * 11.5 + ey * 2.4
    sc.chain([a0, a0 + ez * 3.8 + ey * 0.3, a0 + ez * 7.6 + ey * 1.1, tip], [0.32, 0.27, 0.22, 0.18], K["HELM_DK"],
             k=0.03)
    sc.sphere(tip, 0.3, K["VERD"], k=0.03)
    pc = tip - ez * 1.9 + ey * 2.0
    sc.box(pc, (0.13, 2.0, 1.5), 0.06, K["FACING"], axes=(ex, ey), k=0.05, noise=(0.03, 6, 1))
    emblem(sc, pc + ex * 0.15, ex, ez, s=1.6)
    # he tried to talk into it and can't: the handset cord wound round his jaw, the handset dangling useless
    F = H.F
    jc = F(0, 0.42, -0.78)
    for tilt in (0.0, 0.35):
        n = unit(H.up + H.fw * tilt)
        sc.torus(jc, n, 0.95, 0.11, Rv=0.85, u=H.x, colour=K["BLACK"], k=0.03)
    kn_ = jc - H.x * 0.95
    sc.sphere(kn_, 0.24, K["BLACK"], k=0.03)
    hd = kn_ + np.array([0.0, 0, -2.6]) + H.fw * 0.6
    sc.chain([kn_, kn_ + np.array([0, 0, -1.2]) + H.fw * 0.4, hd + np.array([0, 0, 1.0])], [0.1] * 3, K["BLACK"], k=0.03)
    sc.capsule(hd + np.array([0, 0, 1.0]), hd - np.array([0, 0, 1.0]), 0.3, 0.3, K["BLACK"], k=0.05)  # the handset
    for e in (-1, 1):
        sc.cylinder(hd + np.array([0, 0, e * 1.0]) + H.fw * 0.2, H.fw, 0.42, 0.14, 0.06, K["BLACK"], k=0.04)
    sc.chain([hd - np.array([0, 0, 1.0]), hd + np.array([-0.4, 0.4, -2.0]), f.t(-2.6, 1.0, 17.6), f.t(-2.0, 2.4, 19.6)],
             [0.1] * 4, K["BLACK"], k=0.05)
    place_hand(f, R, H.p(-1.85, 0.3, 1.0), H.up, H.x, "open", pole=(-1, 0.3, -1))  # scratching the helmet
    h = unit(rot(f, (0.15, 0.25, 1)))  # a trench club in the other fist
    grip_on(f, L, f.J["shoulderL"] + rot(f, (1.6, -3.0, 0.8)), h, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.8))
    g = f.J["gripL"]
    sc.capsule(g - h * 1.0, g + h * 4.6, 0.32, 0.6, K["WOOD"], k=0.05, noise=(0.03, 6, 1))
    for t in (2.6, 3.6, 4.4):
        sc.torus(g + h * t, h, 0.56 + 0.05 * t, 0.12, colour=K["HELM_DK"], k=0.02)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        o = unit(np.cross(h, (np.cos(a), np.sin(a), 0.3)))
        sc.capsule(g + h * 3.1 + o * 0.6, g + h * 3.1 + o * 1.0, 0.1, 0.04, K["HELM_DK"], k=0.02)
    sc.sphere(g - h * 1.1, 0.38, K["WOOD"], k=0.05)
    finish(sc, f, H, helm="kettle")
    return f


# ---------------------------------------------------------------- 10. sword and pistol
def skel_sword_pistol(sc):
    """Lieutenant charging over the top: sabre raised high to cut, revolver punched out and firing ghost-fire;
    greatcoat flying behind."""
    f, H = trooper(sc, 40, LUNGE, stone=(5.6, 5.2, -0.4, 4.4), drop=1.6, lean=0.22, twist=0.4, head_turn=-0.35,
                   head_tilt=-0.05, sweep=3.0, z0=6.0, pouches=False, candle=(-6.2, 4.6))
    hs = unit(rot(f, (0.3, 0.55, 0.75)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (0.2, 0.4, 4.4)), hs, rot(f, (1, 0, 0)), pole=(-1, 0.5, 0.2))
    ad = unit(rot(f, (0.0, -1, 0.05)))
    gax = pistol_hand(f, L, f.J["shoulderL"] + rot(f, (0.3, -5.8, 0.4)), ad, pole=(1, 0.3, -0.6))
    blade(sc, f.J["gripR"], hs, rot(f, (0, -1, 0)))
    s = PISTOL_S
    lg.revolver(sc, f.J["gripL"], gax, ad, s=s)
    ghost_flash(sc, f.J["gripL"] + (gax * 0.75 + ad * 2.0) * s, ad, seed=40, s=0.9)
    finish(sc, f, H, helm="cap")
    return f


# ---------------------------------------------------------------- shared props for the second wave
GHOST_DK = "#2bcf98"
SMOKE = "#6b7670"
MOSS = ("#4a5e2a", "#5d7034", "#3e4e24")
DIM = "#2e6e5c"


def ghost_gout(sc, tip, d, u, length=6.5, r1=1.8, seed=0):
    """A jet of ghost-fire from a nozzle: a white-hot core opening into a ragged sheaf of curling green tongues."""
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
    """A coffin-shaped lantern: verdigris frame and lid round a block of ghost-light, a ring on top. c: bottom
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


# ---------------------------------------------------------------- 11. cursed blade
def skel_cursed_blade(sc):
    """Low side-lunge, wound round for the next cut: a living blade has grown into what is left of his blood, rising
    from the bone fist, black-red veins creeping up the radius and ulna into the ribs, tendrils into the fleshy hilt,
    the blade dripping on the grave-dirt."""
    SIDE = (((-4.6, -3.4, 9.0), (-5.4, -1.6, 4.1), (-0.5, -1, 0)), ((4.9, 0.8, 8.2), (8.6, 1.4, 4.0), (0.3, -1, 0)))
    f, H = trooper(sc, 41, SIDE, rocks=[(6.4, 5.2, 1.2, 1.0, 0.5)], drop=3.4, lean=0.32, twist=0.5, head_turn=-0.55,
                   head_tilt=0.05, coat="short", sweep=1.6, candle=(-6.0, 5.4))
    sc.material("gloss", CURSE, CURSE_DK)
    sc.material("matte", FLESH)
    h = unit(rot(f, (-0.45, 0.4, 0.8)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-4.0, 1.6, 0.6)), h, rot(f, (0, -0.6, -0.4)), pole=(-0.4, 0.6, -1))
    g = f.J["gripR"]
    BS = 1.35
    with sc.scaled(BS, pivot=g):
        gc, s_ = cursed_blade(sc, g, h, rot(f, (0, -1, -0.3)), L=7.4)
    gc = g + (gc - g) * BS
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.6, -4.6, 0.2)), rot(f, (0.2, -1, 0.1)), (0, 0, -1), "open",
               pole=(1, 0.4, -1))
    finish(sc, f, H, helm="kettle", sleeves=(L,))
    el, wr, sh = f.J["elbowR"], f.J["wristR"], f.J["shoulderR"]
    ends = []
    for k_, a0 in enumerate((-1.2, 0.0, 1.2)):  # veins creeping up the forearm bones
        path = [(t, a0 + 0.3 * np.sin(t * 9 + k_)) for t in np.linspace(0.0, 0.9, 7)]
        q = on_limb(sc, el, wr, path, CURSE_DK, [0.13] * 7, sink=0.03)
        if q:
            ends.append(q[-1])
    on_limb(sc, sh, el, [(t, 0.4 * np.sin(t * 7)) for t in np.linspace(0.1, 1.0, 6)], CURSE_DK, [0.12] * 6, sink=0.03)
    top = unit(np.array([0, 0, 1.0]) - unit(wr - el) * unit(wr - el)[2])
    for i, q in enumerate(ends):
        tgt = (g - h * 0.8, gc, gc + s_ * 0.25)[i % 3]
        sc.chain([q, (q + tgt) / 2 + top * 0.8, tgt], [0.16, 0.15, 0.14], CURSE, k=0.05, mat="gloss")
    low = np.array([0, 0, -1.0])
    bb = unit(rot(f, (0, -1, -0.3)) - h * np.dot(rot(f, (0, -1, -0.3)), h))
    e = bb if bb[2] < 0 else -bb
    for t in (1.6, 3.4, 5.2):
        p = g + (h * t + e * (1.0 - 0.07 * t)) * BS
        sc.chain([p, p + low * 0.5, p + low * 0.95], [0.17, 0.13, 0.17], CURSE, k=0.05, mat="gloss")
    with sc.part("base"):
        rng = np.random.default_rng(41)
        cx, cy = g[0] + h[0] * 4, g[1] + h[1] * 4
        for i in range(8):
            x, y = cx + rng.uniform(-2.0, 2.0), cy + rng.uniform(-2.0, 2.0)
            if np.hypot(x, y) < 9.5:
                r = rng.uniform(0.3, 0.8)
                sc.ellipsoid((x, y, 3.15), (r, r * 0.7, 0.1), CURSE, k=0.05, mat="gloss")
    return f


# ---------------------------------------------------------------- 12. psycho
def skel_psycho(sc):
    """Psychic: the skull split along a glowing crack, blue light where the green should be; one hand clamped to
    the temple, the other thrust out palm-first. Electric-blue wisps lift his own helmet off his head and whip a
    skull, a thighbone and a broken headstone up off the grave."""
    f, H = trooper(sc, 42, BRACED, rocks=[(-6.6, 4.8, 1.3, 1.0, 0.5)], drop=0.9, lean=-0.12, twist=0.25,
                   head_tilt=-0.25, head_turn=0.25, roll=-0.2, eye=WISPS[2], sweep=1.6, candle=(6.2, 5.0))
    sc.material("glow", *WISPS)
    F = H.F
    c0 = F(0, -0.12, 0.16)
    crack = []
    for x, y, z in ((0.3, 0.62, 0.5), (0.5, 0.4, 0.82), (0.32, 0.1, 1.0), (0.55, -0.25, 0.96), (0.38, -0.6, 0.82),
                    (0.5, -0.95, 0.5)):
        dr = unit(F(x, y, z) - c0)
        q = sc.surface(c0 + dr * 4, -dr, reach=4)
        if q is not None:
            crack.append(q - dr * 0.05)
    sc.chain(crack, [0.16, 0.18, 0.14, 0.17, 0.13, 0.1][:len(crack)], WISPS[3], k=0.03, sharp=1.0, mat="glow")
    place_hand(f, R, H.p(-1.85, 0.1, 0.35), H.up, H.x, "open", pole=(-1, 0.3, -1))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.6, -4.8, 2.4)), rot(f, (0.15, -0.4, 1)), rot(f, (0.1, -1, 0.2)),
               "open", pole=(1, 0.3, -1))
    finish(sc, f, H, helm=None)
    src = crack[len(crack) // 2] if crack else H.p(0, 0, 1.5)
    hc = H.p(0.6, 0.6, 4.4)  # his helmet lifted off, tumbling
    loose_helmet(sc, hc, unit(H.up + H.x * 0.5 - H.fw * 0.2))
    for i in range(3):
        wisp(sc, src, hc + H.x * (i - 1) * 1.2 - H.up * 0.2, WISPS[i % 5], seed=i, curl=0.5, r0=0.17, r1=0.1)
    for i in range(3):
        a = 2 * np.pi * i / 3 + 0.8
        wisp(sc, src, src + np.array([np.cos(a) * 1.8, np.sin(a) * 1.8, 2.6 + i * 0.5]), WISPS[(i + 2) % 5],
             seed=5 + i, curl=0.6, r0=0.16, r1=0.06)
    palm = f.J["gripL"]
    out = unit(rot(f, (0.2, -1, 0.35)))
    up_ = np.array([0, 0, 1.0])
    junk = [palm + out * 3.6 + up_ * 2.4 + rot(f, (-1.6, 0, 0)), palm + out * 4.2 + up_ * 0.2 + rot(f, (1.8, 0, 0)),
            palm + out * 2.6 + up_ * 4.4 + rot(f, (0.9, 0, 0))]
    for i, j in enumerate(junk):
        for k_ in range(2):
            wisp(sc, palm + out * 0.3, j, WISPS[(i + k_ * 2) % 5], seed=10 + i * 3 + k_, curl=0.55 + 0.2 * k_,
                 r0=0.2, r1=0.13)
    with sc.dense(1.6):
        bone_skull(sc, Frame(junk[0], unit(-out + rot(f, (0.4, 0, 0))), unit((0.3, 0, 1)), 1.1), OLD_BONE)
    ax_ = unit(np.cross(out, up_))
    fb = unit(ax_ + up_ * 0.5)
    sc.capsule(junk[1] - fb * 2.0, junk[1] + fb * 2.0, 0.3, 0.28, OLD_BONE, k=0.08)  # thighbone
    for e in (-1, 1):
        sc.sphere(junk[1] + fb * e * 2.1, 0.5, OLD_BONE, k=0.1)
    st = junk[2] + rot(f, (0.6, 0, 1.2))  # a broken headstone, round-topped
    sn = unit(out + up_ * 0.4)
    sc.box(st, (1.0, 0.28, 0.8), 0.1, "#6a665e", axes=(ax_, sn), k=0.1, noise=(0.05, 4, 0))
    sc.cylinder(st + np.cross(sn, ax_) * 0.8, sn, 1.0, 0.28, 0.1, "#6a665e", k=0.1, noise=(0.05, 4, 0))
    wisp(sc, palm + out * 0.3, st, WISPS[1], seed=19, curl=0.5, r0=0.2, r1=0.13)
    star_burst(sc, palm + out * 0.4, WISPS[3], count=10, r_in=0.3, r_out=1.4, rad=0.1, seed=42, min_z=-0.8)
    return f


# ---------------------------------------------------------------- 13. arcanist
def skel_arcanist(sc):
    """Regimental necromancer: an open grimoire bound in oxblood leather on one bony palm, ghost-lit sigils lifting
    off the pages; the other hand thrust out, a jagged sheaf of ghost-fire bolting from the fingers."""
    f, H = trooper(sc, 43, STRIDE, stone=(5.8, 5.0, -0.4, 4.6), drop=1.0, lean=0.05, twist=-0.25, head_turn=0.3,
                   head_tilt=0.15, roll=0.1, sweep=1.8, pouches=False, candle=(-6.4, -4.2))
    mantle(sc, f, K["COAT_DK"], thick=0.24, noise=(0.05, 4, 0))
    hd = unit(rot(f, (0.1, -1, 0.05)))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.6, -6.6, 0.8)), hd, rot(f, (0, 0, -1)), "open",
               pole=(-1, 0.3, -0.6))
    bp = f.J["shoulderL"] + rot(f, (-0.4, -4.4, -3.2))
    place_hand(f, L, bp, rot(f, (-0.5, -1, 0)), (0, 0, 1), "open", pole=(1, 0.3, -0.8))
    finish(sc, f, H, helm="cap")
    g = f.J["gripL"] + np.array([0, 0, 0.45])
    ex = unit(rot(f, (1, 0, 0)))
    fy = unit(rot(f, (0, -1, 0)))
    for e in (-1, 1):  # two open leaves rising into a V from the spine
        n = unit(np.array([0, 0, 1.0]) - ex * e * 0.3 + fy * 0.25)
        lat = unit(ex * e + np.array([0, 0, 0.3]))
        c = g + lat * 1.25
        sc.box(c, (1.25, 1.65, 0.1), 0.06, K["FACING"], axes=(lat, fy), k=0.04)
        sc.box(c + n * 0.22, (1.15, 1.55, 0.14), 0.05, K["LINEN"], axes=(lat, fy), k=0.03)
        for i in range(3):  # sigil lines
            a = c + n * 0.38 + fy * (0.9 - 0.7 * i) - lat * 0.7
            sc.capsule(a, a + lat * (1.2 - 0.25 * i), 0.07, None, K["GHOST"], k=0.01, mat="glow")
    sc.capsule(g - fy * 1.65, g + fy * 1.65, 0.25, None, K["FACING"], k=0.04)
    rng = np.random.default_rng(43)
    for i in range(5):  # sigils lifting off the pages
        p = g + np.array([rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4), 1.2 + 0.8 * i])
        sc.torus(p, unit(rng.normal(size=3)), 0.32 - 0.03 * i, 0.06, colour=K["GHOST"], k=0.01, mat="glow")
    wr = f.J["gripR"]
    thrust_rays(sc, wr + hd * 0.6, hd, K["GHOST"], count=9, length=5.5, spread=0.5, rad=0.18, seed=43)
    sc.sphere(wr + hd * 0.5, 0.55, K["GHOST_LT"], k=0.08, mat="glow")
    return f


# ---------------------------------------------------------------- 14. chaplain
def skel_chaplain(sc):
    """The regiment's chaplain in a shroud hood and oxblood stole, a tall staff crowned with a coffin-lantern of
    ghost-light held high, a verdigris censer swinging from the other fist and breathing grave-smoke."""
    f, H = trooper(sc, 44, STRIDE, rocks=[(6.6, -4.8, 1.2, 1.0, 0.5)], drop=1.0, lean=0.0, twist=0.25,
                   head_tilt=-0.2, head_turn=-0.15, sweep=1.2, pouches=False, candle=(-6.4, 4.6))
    mantle(sc, f, K["COAT_DK"], thick=0.24, noise=(0.05, 4, 0))
    for e in (-1, 1):  # stole down the front
        pts = []
        for z in np.linspace(23.6, 14.6, 8):  # hangs straight down the open coat front, clear of the ribs
            x = e * (1.0 + 0.1 * (23.6 - z) / 9)
            q = sc.surface(f.t(x, -7, z), tfront(f, z), reach=9)
            y_ = -1.3 if q is None else min(-1.3, -float(np.dot(q - f.t(0, 0, z), tfront(f, z))) - 0.15)
            pts.append(f.t(x, y_, z))
        for i in range(1, len(pts)):  # never fall back in under a bulge
            fwv = tfront(f, 20)
            if np.dot(pts[i] - pts[i - 1], fwv) < 0:
                pts[i] = pts[i] + fwv * -np.dot(pts[i] - pts[i - 1], fwv)
        sc.chain(pts, [0.36] * len(pts), K["FACING"], k=0.06)
        sc.box(pts[-1] - np.array([0, 0, 0.6]), (0.45, 0.1, 0.5), 0.05, K["FACING"], axes=(rot(f, (1, 0, 0)), tfront(f, 14)),
               k=0.05)
        emblem(sc, pts[-2] + tfront(f, 15) * 0.32, tfront(f, 15), (0, 0, 1), s=0.5)
    h = unit(rot(f, (-0.12, -0.12, 1)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.9, -1.4, 4.4)), h, rot(f, (1, 0, 0)), pole=(-1, 0.4, -0.4))
    g = f.J["gripR"]
    lo, hi = g - h * 8.0, g + h * 6.0
    sc.capsule(lo, hi, 0.3, 0.26, K["WOOD"], k=0.04, noise=(0.03, 7, 1))
    for t in (-1.4, 1.4):
        sc.torus(g + h * t, h, 0.34, 0.1, colour=K["VERD"], k=0.02)
    coffin_lantern(sc, hi, h, s=1.3)
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.4, -3.2, -2.2)), rot(f, (0, -0.4, -1)), rot(f, (-1, 0, 0)), "fist",
               pole=(1, 0.3, -0.6))
    gL = f.J["gripL"]
    cw = gL + rot(f, (0.6, -0.8, -3.4))
    for e in (-1, 1):
        sc.capsule(gL - np.array([0, 0, 0.3]), cw + rot(f, (e * 0.6, 0, 0.6)), 0.06, None, K["VERD_DK"], k=0.02)
    sc.ellipsoid(cw, (0.85, 0.85, 0.75), K["VERD"], k=0.08, noise=(0.02, 6, 0))
    sc.ellipsoid(cw + np.array([0, 0, 0.55]), (0.6, 0.6, 0.35), K["VERD_DK"], k=0.06)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):  # vents glowing
        sc.sphere(cw + np.array([np.cos(a) * 0.82, np.sin(a) * 0.82, 0.05]), 0.16, K["GHOST"], k=0.02, mat="glow")
    rng = np.random.default_rng(44)
    pts = [cw + (0, 0, 0.8)]
    for i in range(6):
        pts.append(pts[-1] + np.array([rng.uniform(-0.2, 0.5), rng.uniform(0.0, 0.5), 0.85]))
    sc.chain(pts, [0.3, 0.42, 0.52, 0.58, 0.55, 0.45, 0.32], SMOKE, k=0.25, noise=(0.08, 4, 0))
    finish(sc, f, H, helm="hood")
    return f


# ---------------------------------------------------------------- 15. bard
def skel_bard(sc):
    """Bugler sounding the call that raises the dead: chin up, a battered brass bugle at the teeth hung with an
    oxblood bugle-banner, ghost-light curling out of the bell; the other fist on the hip."""
    f, H = trooper(sc, 45, BRACED, rocks=[(6.4, 5.0, 1.3, 1.0, 0.5)], drop=0.8, lean=-0.12, twist=-0.2,
                   head_tilt=-0.38, head_turn=0.1, coat="short", candle=(-6.2, -4.6))
    F = H.F
    m = F(0, 1.25, -0.72)
    d = unit(H.fw + H.up * 0.25 - H.x * 0.15)
    mouth = bugle(sc, m, d, H.up, s=1.25)
    grip_on(f, R, m + d * 2.3 * 1.25 - ortho(d, H.up) * 1.0 * 1.25, d, -ortho(d, H.up), pole=(-1, 0.3, -1))
    place_hand(f, L, f.t(2.6, -0.3, 17.6), (0, 0, -1), rot(f, (-1, 0, 0)), "fist", pole=(1, 0.6, 0.2))
    finish(sc, f, H, helm="kettle", dent=False)
    up = ortho(d, H.up)
    side = np.cross(d, up)
    bc = m + d * 2.4 * 1.25 - up * 3.4
    sc.box(bc, (0.1, 1.4, 1.2), 0.05, K["FACING"], axes=(side, d), k=0.05, noise=(0.03, 6, 1))
    for e in (-1, 1):
        sc.capsule(bc + d * e * 1.3 + up * 1.15, m + d * (2.4 + e * 1.3) * 1.25 - up * 2.0, 0.07, None, K["BRASS"], k=0.02)
    for x_ in np.linspace(-1.2, 1.2, 5):  # fringe
        p = bc + d * x_ - up * 1.2
        sc.capsule(p, p - up * 0.5, 0.08, 0.06, K["BRASS"], k=0.02)
    emblem(sc, bc + side * 0.12, side, up, s=1.0)
    emblem(sc, bc - side * 0.12, -side, up, s=1.0)
    for i in range(3):  # the call, as ghost-light
        a = 2 * np.pi * i / 3
        wisp(sc, mouth, mouth + d * (4.5 + i) + up * (1.5 + 1.2 * i) + side * np.cos(a) * 1.6, K["GHOST"], seed=45 + i,
             curl=0.7, r0=0.22, r1=0.08)
    return f


# ---------------------------------------------------------------- 16. druid
def skel_druid(sc):
    """Long in the ground and the ground has taken him back: a sapling grown up through the ribcage and out past
    the collarbone, moss on the shoulders, ivy up the bones, roots from the feet, a flower in one eye socket and
    toadstools on the helmet. He leans on a grave-cross gone green and lets ghost-light spores off his palm."""
    rng = np.random.default_rng(46)
    f, H = trooper(sc, 46, STRIDE, stone=(-5.8, 5.0, 0.4, 4.0), drop=1.4, lean=0.22, twist=0.2, head_tilt=0.12,
                   head_turn=-0.2, roll=0.15, coat=None, pouches=False)
    sc.material("matte", *MOSS)
    sc.material("satin", "#c8b36a", "#a89a74", "#8a4a3a")
    cloak(sc, f, K["COAT"], z0=10.5, r0=3.4, seed=46, tatters=7)
    with sc.tag("moss"):  # foliage is tagged so colour schemes keep it apart from the drab greens of the cloth
        sc.torus(f.t(0, 0.4, 24.0), (0, 0.3 - f.lean, 1), 2.1, 0.55, Rv=1.7, colour=MOSS[0], k=0.45,
                 noise=(0.18, 4, 1))
    # sapling: up out of the ribcage, past the right collarbone, branching above the shoulder
    tr = [f.t(0.2, 0.3, 19.2), f.t(-0.4, 0.2, 21.8), f.t(-1.3, 0.3, 24.6), f.t(-2.2, 0.6, 28.0), f.t(-2.6, 1.0, 31.4)]
    sc.chain(tr, [0.42, 0.38, 0.32, 0.24, 0.14], K["WOOD"], k=0.12, noise=(0.03, 7, 1))
    tips = []
    for i, (a, b, ln) in enumerate(((2, -1, 2.6), (3, 1, 2.4), (3, -1, 2.0), (4, 1, 1.6), (4, -1, 1.8))):
        o = unit(rot(f, (b * 0.9 - 0.3, rng.uniform(-0.6, 0.6), 0.7)))
        e = tr[a] + o * ln
        sc.chain([tr[a], (tr[a] + e) / 2 + np.array([0, 0, 0.3]), e], [0.18, 0.13, 0.07], K["WOOD"], k=0.06)
        tips.append(e)
    tips.append(tr[-1])
    with sc.tag("leaves"):
        for t_ in tips:  # leaf clusters
            for j in range(5):
                p = t_ + rng.normal(size=3) * 0.35
                sc.ellipsoid(p, (0.55, 0.4, 0.14), MOSS[(j + 1) % 3],
                             axes=(unit(rng.normal(size=3)), unit(rng.normal(size=3))), k=0.06)
    with sc.tag("moss"):
        for _ in range(18):  # moss down the back and on the shoulders
            x, z = rng.uniform(-2.4, 2.4), rng.uniform(18.5, 25.0)
            q = sc.surface(f.t(x, 7, z), rot(f, (0, -1, 0)), reach=9)
            if q is not None:
                sc.ellipsoid(q, (rng.uniform(0.5, 0.9), rng.uniform(0.5, 0.9), 0.25), MOSS[rng.integers(3)], k=0.25,
                             noise=(0.08, 6, 1))
    for sd in (R, L):  # roots out of the feet into the dirt
        an = f.J["ankle" + sd]
        for i in range(3):
            a = rng.uniform(0, 2 * np.pi)
            p0 = an + np.array([np.cos(a) * 0.4, np.sin(a) * 0.4, -0.3])
            p2 = np.array([an[0] + np.cos(a) * 2.4, an[1] + np.sin(a) * 2.4, 3.05])
            sc.chain([p0, (p0 + p2) / 2 + np.array([0, 0, 0.3]), p2], [0.22, 0.16, 0.08], K["WOOD"], k=0.1)
    # grave-cross staff in the left hand, planted
    hS = unit(rot(f, (0.05, -0.15, 1)))
    grip_on(f, L, f.J["shoulderL"] + rot(f, (1.4, -2.6, -0.6)), hS, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.6))
    g = f.J["gripL"]
    t0 = (g[2] - 3.1) / hS[2]
    bot, top = g - hS * t0, g + hS * 5.0
    sc.box((bot + top) / 2, (0.32, 0.32, np.linalg.norm(top - bot) / 2), 0.1, K["WOOD"],
           axes=(rot(f, (1, 0, 0)), np.cross(hS, rot(f, (1, 0, 0)))), k=0.05, noise=(0.03, 6, 1))
    cb = top - hS * 1.6
    ex = unit(rot(f, (1, 0, 0)))
    sc.box(cb, (1.8, 0.3, 0.3), 0.1, K["WOOD"], axes=(ex, rot(f, (0, 1, 0))), k=0.05, noise=(0.03, 6, 1))
    with sc.tag("leaves"):
        for i in range(8):  # ivy up the cross
            p = bot + (top - bot) * (0.25 + 0.09 * i) + ex * 0.3 * np.sin(i * 1.7)
            sc.ellipsoid(p, (0.42, 0.3, 0.12), MOSS[i % 3], axes=(unit(rng.normal(size=3)), unit(rng.normal(size=3))),
                         k=0.05)
    # right palm up, spores of ghost-light rising
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-1.6, -3.8, -0.8)), rot(f, (-0.3, -1, 0)), (0, 0, 1), "open",
               pole=(-1, 0.3, -0.8))
    finish(sc, f, H, helm="kettle", sleeves=())
    for sd in (R, L):  # ivy up the arm bones
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        with sc.tag("leaves"):
            on_limb(sc, sh, el, [(t, 3.0 * t) for t in np.linspace(0.1, 1.0, 7)], MOSS[2], [0.12] * 7, sink=0.03)
            for kn, an in ((f.J["hip" + sd], f.J["knee" + sd]), (f.J["knee" + sd], f.J["ankle" + sd])):
                on_limb(sc, kn, an, [(t, 2.8 * t + 1.0) for t in np.linspace(0.05, 0.9, 6)], MOSS[2], [0.12] * 6,
                        sink=0.08)
    pR = f.J["gripR"] - np.array([0, 0, 0.25])
    pts = [pR]
    for i in range(5):
        pts.append(pts[-1] + np.array([rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 0.8]))
    for p in pts[1:]:
        sc.sphere(p, 0.2, K["GHOST"], k=0.05, mat="glow")
    sc.chain(pts, [0.1, 0.09, 0.08, 0.07, 0.06, 0.05], K["GHOST"], k=0.05, mat="glow")
    fc = H.p(0.56, -1.1, 0.06)  # a flower in the left socket
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        o = H.x * np.cos(a) + H.up * np.sin(a)
        sc.ellipsoid(fc + o * 0.35 - H.fw * 0.1, (0.28, 0.16, 0.06), "#c8b36a", axes=(o, np.cross(H.fw, o)), k=0.03)
    sc.sphere(fc - H.fw * 0.15, 0.17, "#8a4a3a", k=0.02)
    for x, y, sz in ((0.9, 0.3, 0.55), (-0.6, 0.9, 0.42), (0.2, -0.4, 0.36)):  # toadstools on the helmet
        b = H.p(x, y, 1.5)
        q = sc.surface(b + H.up * 3, -H.up, reach=4)
        b = q if q is not None else b
        sc.capsule(b, b + H.up * sz * 1.6, 0.14 * sz / 0.5, None, "#a89a74", k=0.05)
        sc.ellipsoid(b + H.up * sz * 1.7, (sz * 1.1, sz * 1.1, sz * 0.45), "#8a4a3a", k=0.06)
    for _ in range(6):
        q = sc.surface(H.p(rng.uniform(-1.5, 1.5), rng.uniform(-1.2, 1.5), 4), -H.up, reach=5)
        if q is not None:
            with sc.tag("moss"):
                sc.ellipsoid(q, (0.5, 0.5, 0.2), MOSS[rng.integers(3)], k=0.2, noise=(0.06, 6, 1))
    return f


# ---------------------------------------------------------------- 17. bearer
def skel_bearer(sc):
    """Colour-bearer striding with the regimental colour: a tall pole held two-handed, a great oxblood colour with a
    dark border and brass fringe, the coffin emblem huge across it, battle-honour streamers from the bar and a
    coffin-lantern of ghost-light for a finial."""
    f, H = trooper(sc, 47, STRIDE, stone=(6.0, 4.8, -0.3, 4.2), drop=1.0, lean=0.08, twist=0.25, head_turn=-0.3,
                   head_tilt=-0.2, sweep=1.4, candle=(-6.4, -4.0))
    h = unit(rot(f, (-0.06, 0.05, 1)))
    A = f.J["shoulderR"] + rot(f, (-0.6, -2.6, -3.4))
    grip_on(f, R, A, h, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.6))
    gR = f.J["gripR"]
    grip_on(f, L, gR + h * 5.6 + rot(f, (0, -0.1, 0)), h, rot(f, (1, 0, 0)), pole=(1, 0.2, -0.6))
    finish(sc, f, H, helm="kettle")
    bot = gR - h * ((gR[2] - 3.3) / h[2])
    tp = gR + h * ((46.5 - gR[2]) / h[2])
    sc.capsule(bot, tp, 0.36, 0.32, K["WOOD"], k=0.04, noise=(0.02, 7, 1))
    sc.capsule(bot, bot + h * 1.2, 0.42, 0.38, K["VERD_DK"], k=0.03)
    ex = unit(rot(f, (1, 0.12, 0)))
    fw = unit(np.cross((0, 0, 1), ex))
    if np.dot(fw, rot(f, (0, -1, 0))) < 0:
        fw = -fw
    cb = gR + h * ((45.4 - gR[2]) / h[2])
    W, Htop, Hbot = 5.6, 45.0, 31.0
    sc.capsule(cb - ex * (W + 0.6), cb + ex * (W + 0.6), 0.3, None, K["WOOD"], k=0.05)
    for e in (-1, 1):
        sc.sphere(cb + ex * e * (W + 0.7), 0.45, K["VERD"], k=0.05)
    cc = cb + fw * 0.55
    with sc.tag("banner"):  # tagged: colour schemes give the colour its own field, apart from the coat facings
        for i, x in enumerate(np.linspace(-W + 1.0, W - 1.0, 5)):
            c = cc + ex * x + fw * (0.3 * np.sin(i * 1.7) if i in (0, 4) else 0.0)
            c[2] = (Htop + Hbot) / 2
            sc.box(c, (1.35, 0.14, (Htop - Hbot) / 2), 0.08, K["FACING"], axes=(ex, fw), k=0.5, noise=(0.05, 3, 0))
        for i, x in enumerate(np.linspace(-W + 0.6, W - 0.6, 7)):  # ragged hem
            p = cc + ex * x + fw * 0.28 * np.sin(i * 1.3)
            p[2] = Hbot + 0.6
            sc.capsule(p, p - np.array([0, 0, 1.4 + 0.6 * (i % 2)]), 0.5, 0.08, K["FACING"], k=0.3)
    for z in (Htop - 0.7, Hbot + 0.9):  # dark border bands
        p = cc + fw * 0.05
        p[2] = z
        sc.box(p, (W - 0.3, 0.2, 0.35), 0.08, K["COAT_DK"], axes=(ex, fw), k=0.3, noise=(0.03, 4, 0))
    for x in np.linspace(-W + 0.8, W - 0.8, 12):  # brass fringe along the bar
        p = cc + ex * x + fw * 0.2
        p[2] = Htop + 0.15
        sc.capsule(p, p - np.array([0, 0, 0.8]), 0.1, 0.08, K["BRASS"], k=0.02)
    gq = cc + fw * 0.4
    gq[2] = (Htop + Hbot) / 2 + 0.4
    q = sc.surface(gq + fw * 3, -fw, reach=5)
    emblem(sc, q if q is not None else gq, fw, (0, 0, 1), s=5.0)
    for e, col in ((-1, K["LINEN"]), (1, K["VERD_DK"])):  # battle-honour streamers
        a0 = cb + ex * e * (W + 0.4)
        sc.chain([a0, a0 + fw * 0.3 - np.array([0, 0, 2.5]) + ex * e * 0.3, a0 + fw * 0.1 - np.array([0, 0, 5.0])],
                 [0.32, 0.3, 0.22], col, k=0.1, noise=(0.03, 6, 1))
    coffin_lantern(sc, tp + h * 0.1, h, s=1.2)
    return f


# ---------------------------------------------------------------- 18. flamer
def skel_flamer(sc):
    """Flame-trooper braced into a roaring gout of ghost-fire from a heavy projector at the hip, twin tanks on his
    back feeding it through a ribbed hose."""
    f, H = trooper(sc, 48, BRACED, rocks=[(-6.4, 5.0, 1.3, 1.0, 0.5)], drop=1.0, lean=0.1, twist=-0.4,
                   head_tilt=0.05, coat="short", strap=False, candle=(6.4, 4.4))
    d = unit(rot(f, (0.15, -1, -0.05)))
    u = np.array([0, 0, 1.0])
    P0 = f.J["shoulderR"] + rot(f, (1.0, -3.6, -3.2))
    hold(f, P0, d, u, left=False, poleR=(-1, 0.5, -0.5))
    _, uu, vv = frame(d, u)
    place_hand(f, L, P0 + d * 3.0 - uu * 1.15, d, np.cross(d, uu), pole=(0.6, -0.3, -1))
    lg.flamer(sc, f, P0, d, u)
    sc.sphere(P0 + d * 6.6 - uu * 0.7, 0.42, K["GHOST"], k=0.05, mat="glow")  # pilot flame, ghost-fire
    sc.capsule(P0 + d * 6.6 - uu * 0.7, P0 + d * 7.3 - uu * 0.1, 0.28, 0.06, K["GHOST"], k=0.05, mat="glow")
    ghost_gout(sc, P0 + d * 6.9, d, uu, length=7.5, r1=2.0, seed=48)
    finish(sc, f, H, helm="kettle")
    bk = unit(rot(f, (0, 1, 0)))
    emblem(sc, onto(sc, f.t(0.95, 7, 21.4), bk), bk, (0, 0, 1), s=0.9)
    return f


# ---------------------------------------------------------------- 19. emplacement
def skel_emplacement(sc):
    """Machine-gun post: hunkered on one knee behind grave-mud sandbags and a coffin lid propped as a shield, both
    bone fists on the spade grips of a water-cooled gun on its tripod, ghost-fire spitting from the muzzle."""
    f, H = trooper(sc, 49, KNEEL, drop=KNEEL_DROP, lean=0.22, head_tilt=0.25, coat="short", z0=5.0)
    top = sandbag_wall(sc, -8.9, 11, K["MUD"], seed=49)
    P0, d, u = gun_frame(f, top)
    man_the_gun(f, P0, d, u)
    heavy_mg(sc, P0, d, u, top)
    dd, uu, vv = frame(d, u)
    ghost_flash(sc, P0 + dd * 9.2 * EMPLACE_S, dd, seed=49, s=1.2)
    finish(sc, f, H, helm="kettle")
    for x, yaw in ((-5.4, 0.35), (5.6, -0.4)):  # coffin lids propped against the bags
        n = unit((np.sin(yaw), -1, 0.35))
        c = np.array([x, -9.9 + 0.06 * x * x, 6.25])
        with sc.part("base"):
            xx, up = coffin_shape(sc, c, n, (0, 0, 1), 3.4, 0.4, K["WOOD"], noise=(0.03, 6, 1))
            for t in (-1.6, 1.6):
                sc.capsule(c + up * t + n * 0.4 - xx * 1.2, c + up * t + n * 0.4 + xx * 1.2, 0.1, None, K["HELM_DK"],
                           k=0.03)
    n = unit((np.sin(0.35), -1, 0.35))
    with sc.part("base"):
        emblem(sc, onto(sc, np.array([-5.4, -9.9 + 0.06 * 29, 6.9]) + n * 3, n, reach=5), n, (0, 0, 1), s=1.4)
    return f


# ---------------------------------------------------------------- 20. hypnotist
def skel_hypnotist(sc):
    """Hypnotist under a shroud hood, violet light in the sockets: an officer's verdigris pocket-watch swung on its
    chain from a raised fist, its face glowing and spiral rings turning round it; the other bony hand splayed at
    the viewer with a spiral of light curling off the palm."""
    from greenskins import HYP
    f, H = trooper(sc, 50, BRACED, rocks=[(6.4, -5.0, 1.2, 1.0, 0.5)], drop=1.0, lean=0.1, twist=0.2, head_tilt=0.1,
                   head_turn=0.1, eye=HYP[0], sweep=1.2, pouches=False, candle=(-6.2, 4.6))
    sc.material("glow", *HYP)
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-2.6, -3.2, 3.8)), rot(f, (-0.2, -0.25, 1)), rot(f, (1, 0, 0)),
               "fist", pole=(-1, 0.3, -1))
    pv = f.J["shoulderL"] + rot(f, (1.6, -5.4, -0.4))
    place_hand(f, L, pv, rot(f, (0.15, -0.1, 1)), rot(f, (0.1, -1, 0.05)), "open", pole=(1, 0.3, -1))
    finish(sc, f, H, helm="hood")
    g = f.J["gripR"]
    top = g - np.array([0, 0, 0.5])
    sw = unit((-0.6, -0.2, -1.0))
    n_l, sp = 12, 0.4
    cd = unit(np.cross(sw, (0, 1, 0)))
    for i in range(n_l):
        sc.torus(top + sw * sp * i, cd if i % 2 else unit(np.cross(sw, cd)), 0.2, 0.065, colour=K["BRASS"], k=0.02,
                 sharp=1.0)
    sc.capsule(top - sw * 0.1, top + sw * sp * (n_l - 1), 0.05, None, K["BRASS"], k=0.02)
    vf = unit(rot(f, (0.1, -1, 0)))
    wc = top + sw * (sp * n_l + 1.3)
    sx = unit(np.cross(vf, -sw))
    sc.cylinder(wc, vf, 1.3, 0.3, 0.12, K["VERD"], k=0.06)  # the watch case
    sc.cylinder(wc + vf * 0.32, vf, 1.05, 0.06, 0.03, K["GHOST_LT"], k=0.02, mat="glow")
    sc.capsule(wc - sw * 1.2, top + sw * sp * (n_l - 1), 0.14, None, K["VERD"], k=0.03)
    sc.torus(wc - sw * 1.35, sx, 0.25, 0.08, colour=K["VERD"], k=0.02)
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):  # hour marks and hands
        sc.sphere(wc + vf * 0.38 + (sx * np.cos(a) - sw * np.sin(a)) * 0.85, 0.07, K["BLACK"], k=0.01)
    sc.capsule(wc + vf * 0.4, wc + vf * 0.4 - sw * 0.7, 0.06, None, K["BLACK"], k=0.01)
    sc.capsule(wc + vf * 0.4, wc + vf * 0.4 + sx * 0.5, 0.06, None, K["BLACK"], k=0.01)
    for i, (r_, col) in enumerate(((2.2, HYP[3]), (2.9, HYP[1]))):
        pts = [wc + (sx * np.cos(a) + sw * np.sin(a)) * (r_ * (0.55 + 0.45 * a / (2 * np.pi)))
               for a in np.linspace(0, 2 * np.pi * 1.1, 26)]
        pts = [wc + sx * 1.3] + pts[3:]
        sc.chain(pts, list(np.linspace(0.16, 0.08, len(pts))), col, k=0.04, sharp=1.0, mat="glow")
    arc = [wc - sx * 0.6 + np.array([0, 0, 0.3])]
    for t in np.linspace(0.15, 0.6, 5):
        a = np.arctan2(sw[0], -sw[2]) * (1 - t)
        arc.append(top + np.array([np.sin(a), sw[1] * (1 - t), -np.cos(a)]) * (sp * n_l + 1.3))
    sc.chain(arc, list(np.linspace(0.2, 0.05, len(arc))), HYP[2], k=0.04, sharp=1.0, mat="glow")
    palm = f.J["gripL"] - vf * 0.2
    ux = unit(np.cross((0, 0, 1), vf))
    pts = [palm + (ux * np.cos(a) + np.array([0, 0, 1]) * np.sin(a)) * (0.15 + 0.32 * a) + vf * (0.12 * a)
           for a in np.linspace(0, 4.6 * np.pi / 2, 30)]
    sc.chain(pts, list(np.linspace(0.18, 0.07, 30)), HYP[1], k=0.04, sharp=1.0, mat="glow")
    sc.sphere(palm, 0.5, HYP[2], k=0.1, mat="glow")
    return f


# ---------------------------------------------------------------- 21. engineer
def skel_engineer(sc):
    """Sapper bent over a plunger detonator set on a coffin, both bony hands on the T-handle and about to push; the
    wire runs off across the grave-dirt to a bundle of charges with a ghost-lit fuse. A shovel on his back, a coil
    of wire at his hip."""
    CR = (((-2.5, -2.2, 9.2), (-2.7, 1.0, 4.1), (-0.3, -1, 0)), ((2.5, -3.4, 9.8), (2.7, -1.2, 4.1), (0.3, -1, 0)))
    f, H = trooper(sc, 51, CR, drop=2.6, lean=0.55, twist=0.05, head_tilt=0.2, head_turn=0.25, coat="short",
                   rocks=[(6.6, 5.0, 1.2, 1.0, 0.5)])
    cy = -6.4
    with sc.part("base"):
        sc.box((0.4, cy, 3.9), (3.0, 1.25, 0.9), 0.2, K["WOOD"], k=0.08, noise=(0.03, 6, 1))  # coffin, lid down
        sc.box((0.4, cy, 4.85), (3.1, 1.35, 0.12), 0.08, shade_(K["WOOD"], 0.8), k=0.04)
    bx = np.array([0.4, cy, 5.95])
    sc.box(bx, (1.2, 0.9, 0.95), 0.12, "#40382c", k=0.06)
    emblem(sc, bx + np.array([0, -0.92, 0]), (0, -1, 0), (0, 0, 1), s=0.8)
    for e in (-1, 1):
        sc.cylinder(bx + np.array([e * 0.8, 0.3, 1.0]), (0, 0, 1), 0.18, 0.14, 0.04, K["BRASS"], k=0.02)
    tb = bx + np.array([0, 0, 6.0])
    sc.capsule(bx + np.array([0, 0, 0.9]), tb, 0.22, None, K["HELM_DK"], k=0.03)
    ex = np.array([1.0, 0, 0])
    sc.capsule(tb - ex * 1.5, tb + ex * 1.5, 0.3, None, K["WOOD"], k=0.04)
    for sd, e in ((R, -1), (L, 1)):
        grip_on(f, sd, tb + ex * e * 0.95, ex, (0, 0.3, -1), pole=(e, 0.2, 0.4))
    finish(sc, f, H, helm="kettle")
    ch = np.array([-6.0, 4.8, 3.6])  # the charge: three sticks bound, fuse lit
    for i, o in enumerate(((0, 0), (0.6, 0.2), (0.3, -0.5))):
        sc.capsule(ch + (o[0], o[1], -0.4), ch + (o[0] + 0.3, o[1] - 0.2, 1.6), 0.36, None, "#6e3a2a", k=0.05)
    sc.torus(ch + (0.35, -0.1, 0.6), (0.15, -0.1, 1), 0.85, 0.12, colour=K["BELT"], k=0.03)
    for e in (-1, 1):
        a = bx + np.array([e * 0.8, 0.3, 1.05])
        mid = np.array([-2.8 + e * 0.3, -0.5, 3.15])
        sc.chain([a, a + np.array([e * 0.6, 0.6, -0.2]), bx + np.array([-1.4, 1.0, -0.9]), mid, ch + (0.4, -0.2, 1.2)],
                 [0.08] * 5, K["BLACK"], k=0.05)
    sc.sphere(ch + (0.6, -0.4, 1.9), 0.3, K["GHOST"], k=0.04, mat="glow")
    star_burst(sc, ch + (0.6, -0.4, 1.9), K["GHOST"], count=7, r_in=0.2, r_out=0.9, rad=0.07, seed=51)
    bk = unit(rot(f, (0, 1, 0)))
    q = onto(sc, f.t(1.2, 7, 20.0), bk, off=0.35)
    hd = unit(rot(f, (-0.4, 0, 1)))
    sc.capsule(q - hd * 4.0, q + hd * 3.0, 0.2, None, K["WOOD"], k=0.03)
    sc.box(q - hd * 5.0, (0.8, 1.05, 0.1), 0.1, K["HELM"], axes=(rot(f, (1, 0, 0.4)), hd), k=0.05)
    sc.capsule(q + hd * 3.0 - rot(f, (0.5, 0, 0)), q + hd * 3.0 + rot(f, (0.5, 0, 0)), 0.17, None, K["WOOD"], k=0.03)
    hip = onto(sc, f.t(2.4, 0, 17.0), rot(f, (1, 0, 0)), off=0.4)
    sc.torus(hip, rot(f, (1, 0, 0)), 0.9, 0.3, colour="#5a4a30", k=0.06, noise=(0.03, 10, 2))  # coil of wire
    return f


def shade_(c, k):
    from scene import shade
    return shade(c, k)


# ---------------------------------------------------------------- 22. hostage
def skel_hostage(sc):
    """Taken by the enemy: forced down on both knees, the gorget torn off and thrown in the dirt, wrists manacled
    behind on a chain run to an iron stake, the skull locked in a rusted gibbet cage. The witch-light in the sockets
    has burned down low."""
    KN2 = (((-1.9, -1.6, 3.9), (-1.9, 3.6, 4.1), (0, 1, -0.2)), ((1.9, -1.4, 3.9), (1.9, 3.8, 4.1), (0, 1, -0.2)))
    f, H = trooper(sc, 52, KN2, drop=6.0, lean=0.12, twist=0.1, head_tilt=0.35, head_turn=-0.2, roll=0.25, eye=DIM,
                   coat="short", z0=6.0, gorget_=False, strap=False, pouches=False, candle=(6.0, -4.8))
    sc.material("glow", DIM)
    for sd in (R, L):
        x = sgn(sd)
        place_hand(f, sd, f.t(x * 0.55, 3.4, 15.9 + 0.3 * x), rot(f, (-x * 0.3, 0.2, -1)), rot(f, (-x, 0, 0)), "fist",
                   pole=(x, 1.0, 0.1))
    finish(sc, f, H, helm=None, sleeves=())
    I, IL = RUST_DK, RUST
    cuffs = []
    for sd in (R, L):
        w, e = f.J["wrist" + sd], f.J["elbow" + sd]
        ax = unit(w - e)
        c = w - ax * 0.15
        sc.torus(c, ax, 0.5, 0.22, colour=I, k=0.04)
        cuffs.append(c + np.array([0, 0, -0.55]))
    links(sc, cuffs[0], cuffs[1], IL, r=0.22, t=0.07, sag=0.3)
    stake = np.array([0.4, 7.4, 3.0])
    sc.capsule(stake - np.array([0, 0, 0.6]), stake + np.array([0, 0, 5.0]), 0.32, 0.26, I, k=0.04)
    sc.torus(stake + np.array([0, 0, 4.6]), (1, 0, 0), 0.4, 0.12, colour=IL, k=0.02)
    mid = (cuffs[0] + cuffs[1]) / 2 + np.array([0, 0, -0.3])
    links(sc, mid, stake + np.array([0, -0.2, 4.4]), IL, r=0.24, t=0.08, sag=0.9)
    # the gibbet cage on the skull
    c = H.p(0, 0.15, 0.15)
    for nrm, R_, Rv in ((H.x, 1.95, 2.25), (H.fw, 1.75, 2.25)):
        sc.torus(c, nrm, R_, 0.13, Rv=Rv, u=H.up if nrm is H.x else H.x, colour=I, k=0.03,
                 clip=(-H.up, H.p(0, 0, -1.5)), clipk=0.03)
    sc.torus(H.p(0, 0.15, -0.55), H.up, 1.6, 0.15, Rv=1.85, u=H.x, colour=I, k=0.03)
    sc.torus(H.p(0, 0.15, -1.75), H.up, 1.3, 0.14, Rv=1.5, u=H.x, colour=I, k=0.03)  # collar under the jaw
    for a in (0.6, -0.6, 2.4, -2.4):
        sc.capsule(H.p(np.sin(a) * 1.55, np.cos(a) * 1.7 + 0.15, -0.55), H.p(np.sin(a) * 1.25, np.cos(a) * 1.45 + 0.15,
                   -1.75), 0.11, None, I, k=0.02)
    sc.torus(H.p(0, 0.15, 2.5), H.x, 0.38, 0.12, colour=IL, k=0.02)
    sc.sphere(H.p(1.5, -1.0, 0.0), 0.2, IL, k=0.02)  # padlock
    sc.box(H.p(1.75, -1.0, -0.45), (0.35, 0.3, 0.4), 0.06, I, axes=(H.x, H.fw), k=0.03)
    # the regiment's gorget thrown in the dirt
    gc = np.array([-5.2, -4.6, 3.25])
    pts, rad = [], []
    for a in np.linspace(-1.25, 1.25, 11):
        pts.append(gc + np.array([np.sin(a) * 1.3, -(1 - np.cos(a)) * 0.95, 0.05 * (1 - np.cos(a))]))
        rad.append(max(0.13, 0.36 * np.cos(a) ** 0.7))
    sc.chain(pts, rad, K["VERD"], k=0.08, sharp=0.97)
    emblem(sc, gc + np.array([0, 0, 0.3]), (0, 0, 1), (0, -1, 0), s=0.42)
    sc.chain([pts[0], pts[0] + np.array([-0.6, 0.5, -0.05]), pts[0] + np.array([-0.4, 1.4, -0.05])], [0.12] * 3,
             K["BELT"], k=0.04)
    return f


# ---------------------------------------------------------------- bases for the big ones
def big_base(sc, seed, radius=14.5, rocks=(), nbones=4):
    """Grave base at a bigger radius (prone, mounted and riding figures), with the skeleton materials."""
    from characters2 import std_material
    from body import base
    from skeletons import grave, STONE
    std_material(sc)
    sc.material("satin", BONE, OLD_BONE, STONE)
    sc.material("glow", GHOST)
    sc.material("metal", RUST, RUST_DK)
    base(sc, ground="#463d33", rim="#201d1a", rocks=rocks, rock="#5f5a52", radius=radius)
    grave(sc, seed, None, nbones, False)
    materials(sc)


def skel_body(sc, f, pose, lifted=(R, L), coat="short", z0=13.0, sweep=0.0, seed=0, eye=GHOST, r0=3.0):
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


# ---------------------------------------------------------------- 23. ghillie
def skel_ghillie(sc):
    """Ghillie sniper laid out flat in a shallow grave-scrape, under a shroud of grave-cloth, coat rags, moss and
    dead grass; only the shrouded skull with its two green lights and the rag-wrapped scoped rifle on its bipod
    poke out. Lies across the base so the rifle reads in profile."""
    from body import Figure
    import raiders as rd
    seed = 53
    rng = np.random.default_rng(seed)
    STR = (K["MUD"], K["COAT_DK"], "#3e4632", MOSS[0], MOSS[1], K["PUTTEE"], "#4a4038", "#5a5236", K["COAT"])
    TWIG = ("#3e2e1e", "#4e3a24", "#2e241a")
    big_base(sc, seed)
    sc.material("matte", *MOSS, "#3e4632", "#4a4038", "#5a5236")
    f = Figure(sc, BONE, build="slim", head_tilt=-0.95, head_turn=0.0)
    free_foot(f, (R, L))
    lay = rd.Laid(1.36, f.J["pelvis"], (0, 4.2, 4.2), yaw=-0.75)
    with lay.yaw(sc):
        legsB = {R: ((-4.4, 8.2, 3.7), (-4.0, 12.6, 3.6), (0.2, 1, -0.3)),
                 L: ((2.4, 9.6, 3.7), (3.6, 12.8, 3.6), (0.35, 0.35, -1))}
        with lay.pitch(sc):
            pose = tuple((lay.local(legsB[sd][0]), lay.local(legsB[sd][1]), lay.locald(legsB[sd][2])) for sd in (R, L))
            bones(sc, f, pose, kit=False)
            H = skull(sc, f)
            eyeB = lay.B(H.p(-0.56, -1.0, 0.06))
            hcB, fwB = lay.B(H.c), unit(lay.Bd(H.fw))
            dB, uB = unit((0.0, -1, -0.04)), np.array([0, 0, 1.0])
            P0B = eyeB + dB * 2.2 - uB * 1.3
            P0, d, u = lay.local(P0B), lay.locald(dB), lay.locald(uB)
            hold(f, P0, d, u, fore=3.0, poleR=lay.locald((-1, 0.2, -1)), poleL=lay.locald((1, 0.2, -1)), girth=0.2)
            arms = {sd: [lay.B(f.J[k + sd]) for k in ("shoulder", "elbow", "wrist")] for sd in (R, L)}
        service_rifle(sc, P0B, dB, uB, bayonet=False, scope=True)
        for i, t in enumerate((4.6, 5.6, 6.6)):  # rag strips round the barrel
            c = P0B + dB * t
            sc.torus(c, dB, 0.45, 0.16, colour=STR[i % len(STR)], k=0.05, noise=(0.03, 8, 2))
            e = c + np.array([rng.uniform(-0.5, 0.5), 0, -rng.uniform(1.0, 1.6)])
            e[2] = max(e[2], 3.2)
            sc.capsule(c - uB * 0.4, e, 0.14, 0.06, STR[(i + 3) % len(STR)], k=0.04, noise=(0.03, 8, 2))
        bp = P0B + dB * 6.2 - uB * 0.3  # bipod
        for sx in (-1, 1):
            foot = np.array([bp[0] + sx * 1.2, bp[1] - 0.4, 3.0])
            sc.chain([bp, (bp + foot) / 2 + np.array([sx * 0.3, 0, 0]), foot], [0.17, 0.15, 0.15], K["HELM_DK"], k=0.05)
            sc.sphere(foot, 0.26, K["HELM_DK"], k=0.05)
        sc.box(bp, (0.45, 0.3, 0.3), 0.08, K["HELM_DK"], k=0.04)
        # the shroud: a matted mound of grave-cloth over back and legs, then strips everywhere
        for c, r in (((0, 1.0, 4.5), (3.3, 6.0, 1.9)), ((0, 8.8, 3.8), (3.4, 4.6, 1.2)), ((-3.2, 8.4, 3.8), (1.8, 3.2, 1.0))):
            sc.ellipsoid(c, r, STR[1], k=0.6, clip=((0, 0, -1), (0, 0, 3.05)), noise=(0.14, 3, 0))
        hits = []
        for y in np.arange(-4.0, 15.0, 0.8):
            for x in np.arange(-5.5, 5.6, 0.8):
                q = sc.surface((x, y, 12.0), (0, 0, -1), reach=8.6)
                if q is not None and q[2] > 3.6 and rng.random() > 0.15:
                    hits.append((x, q))
        for x, q in hits:
            if abs(x) > 1.6 or rng.random() < 0.3:
                out = unit((np.sign(x + 1e-3) * rng.uniform(0.5, 1.0), rng.uniform(-0.1, 0.7), -rng.uniform(0.5, 0.9)))
            else:
                out = unit((rng.uniform(-0.4, 0.4), 1.0, -rng.uniform(0.15, 0.35)))
            b = q + out * rng.uniform(1.5, 2.7)
            b[2] = max(b[2], 3.2)
            sc.chain([q - (0, 0, 0.15), (q + b) / 2 + (0, 0, 0.25), b], [rng.uniform(0.18, 0.26), 0.16, 0.1],
                     STR[rng.integers(len(STR))], k=0.06, noise=(0.03, 9, 1))
        for x, q in [hits[i] for i in rng.choice(len(hits), size=min(20, len(hits)), replace=False)]:
            if rng.random() < 0.5:
                tw = unit((rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.6), 1.0))
                tip = q + tw * rng.uniform(1.3, 2.2)
                sc.capsule(q - tw * 0.2, tip, 0.12, 0.05, TWIG[rng.integers(3)], k=0.03)
            else:
                for _ in range(4):
                    gd = unit(np.array([0, 0, 1.0]) + rng.normal(size=3) * 0.4)
                    sc.capsule(q - gd * 0.15, q + gd * rng.uniform(0.9, 1.6), 0.1, 0.02, STR[7], k=0.03)
        # shroud hood over the skull, the face left open so the eyes burn out of it
        sc.ellipsoid(hcB - fwB * 0.45 + (0, 0, 0.3), (2.1, 2.35, 2.0), STR[1], k=0.4, noise=(0.12, 4, 0),
                     clip=(fwB, hcB + fwB * 0.5))
        sc.capsule(hcB - fwB * 0.9 + (0, 0, 0.6), (0, -0.7, 5.5), 1.4, 1.6, STR[1], k=0.6, noise=(0.12, 4, 0))
        for a in np.linspace(-2.4, 2.4, 11):
            p = hcB + fwB * 0.55 + np.array([np.sin(a) * 1.9, 0, np.cos(a) * 1.9]) * np.array([1, 0, 1])
            q = p - fwB * 0.45
            dn = unit(np.array([np.sin(a) * 0.6, -0.4, -1.0]))
            sc.capsule(q, q + dn * rng.uniform(0.9, 1.6), 0.17, 0.09, STR[rng.integers(len(STR))], k=0.06,
                       noise=(0.03, 9, 1))
        for sd in (R, L):  # strips over the arms
            sh, el, wr = arms[sd]
            for t in np.linspace(0.1, 0.9, 4):
                for a_, b_ in ((sh, el), (el, wr)):
                    p = a_ + (b_ - a_) * t + (0, 0, 0.4)
                    o = unit((sgn(sd) * rng.uniform(0.3, 1.0), rng.uniform(-0.5, 0.5), -0.6))
                    sc.capsule(p, p + o * rng.uniform(0.9, 1.4), 0.17, 0.09, STR[rng.integers(len(STR))], k=0.05,
                               noise=(0.03, 9, 1))
        grave_candle(sc, 5.6, -7.4)
    f.J["head"] = lay.world(hcB)
    return f


# ---------------------------------------------------------------- 24. cavalry: the bone horse
def bone_horse(sc):
    """A horse long dead and still walking: bare bones over the horse rig's stance, a ribcage barrel, a long skull
    with ghost-lit sockets, a mane and tail of ghost-fire. Returns the mount joints (saddle, poll, muzzle, hf, hu,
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
            sc.sphere(F(x * 0.85, 1.7, 0.4), 0.33, K["GHOST"], k=0.03, mat="glow")
            sc.capsule(F(x * 0.55, 0.1, 0.9), F(x * 0.7, -0.4, 1.9), 0.3, 0.1, B, k=0.1)              # ear stubs
        sc.ellipsoid(F(0, 4.2, 0.45), (0.35, 0.9, 0.3), None, axes=(F.d(1, 0, 0), hf), op="s", k=0.05)  # nasal
        for t in np.linspace(3.0, 4.9, 6):  # teeth
            for x in (-0.3, 0.3):
                sc.sphere(F(x, t, -0.6), 0.15, OB, k=0.03)
    J.update(saddle=P(0, -1.5, 19.9), withers=P(0, -5.2, 20.6), chest=P(0, -8.8, 17.0), rump=P(0, 7.4, 20.6),
             poll=poll, muzzle=muzzle, hf=hf, hu=hu, head=F(0, 1.8, 0), neck=neck)
    # ghost-fire mane and tail
    rng = np.random.default_rng(54)
    for i, t in enumerate(np.linspace(0.05, 0.95, 9)):
        k_ = min(int(t * 3), 2)
        a, b = neck[k_], neck[k_ + 1]
        c = a + (b - a) * (t * 3 - k_) + np.array([0, 0, 0.6])
        tip = c + np.array([rng.uniform(-0.4, 0.4), 1.6 + rng.uniform(0, 0.8), 1.4 + rng.uniform(0, 0.9)])
        sc.chain([c, (c + tip) / 2 + np.array([0, 0.3, 0]), tip], [0.55, 0.35, 0.06], (K["GHOST"], GHOST_DK)[i % 2],
                 k=0.15, sharp=0.6, mat="glow")
    tl = [P(0, 11.4, 17.6), P(0, 13.2, 16.6), P(0.4, 14.6, 14.6), P(0.8, 15.6, 12.0)]
    sc.chain(tl, [0.6, 0.75, 0.6, 0.1], K["GHOST"], k=0.2, sharp=0.6, mat="glow", noise=(0.08, 4, 1))
    for i in range(4):
        a = tl[1 + i % 2] + np.array([0, 0.2, 0])
        sc.chain([a, a + np.array([rng.uniform(-0.8, 0.8), 1.2, -1.6]), a + np.array([rng.uniform(-1, 1), 1.8, -3.4])],
                 [0.4, 0.25, 0.05], GHOST_DK, k=0.15, mat="glow")
    return J


def skel_cavalry(sc):
    """Dead dragoon on a dead horse: a bare-boned charger with ghost-fire for a mane and tail and witch-light in
    its sockets, an oxblood saddle-cloth with the coffin on it; the trooper in his greatcoat rising in the
    stirrups with the sabre swept up, reins in the other fist."""
    import mounts as mt
    seed = 54
    big_base(sc, seed, radius=15, rocks=[(10, 8, 1.5, 1.2, 0.6), (-9, -9, 1.2, 1.0, 0.4)])
    J = bone_horse(sc)
    mt.saddle(sc, J, K["BELT"], cloth=K["FACING"], trim=K["BRASS"])
    for x in (-1, 1):
        q = sc.surface(J["saddle"] + np.array([x * 8, 0.6, -3.8]), (-x, 0, 0), reach=8)
        if q is not None:
            emblem(sc, q, (x, 0, 0.1), (0, 0, 1), s=1.4)
    rings = mt.bridle(sc, J, K["BELT"], K["VERD"])
    f = Figure_(sc, drop=mt.SEAT, lean=0.1, twist=0.2, head_turn=-0.2, head_tilt=-0.15)
    pose = tuple((np.array(mt.SEAT_LEGS[sd][0]), np.array(mt.SEAT_LEGS[sd][1]), (sgn(sd) * 0.1, -1, 0)) for sd in (R, L))
    H = skel_body(sc, f, pose, coat="short", z0=20.0, sweep=2.2, seed=seed, r0=3.6)
    for sd in (R, L):  # stirrups
        kn, an = (np.array(p) for p in mt.SEAT_LEGS[sd])
        st = an + np.array([0, -1.0, -1.2])
        sc.torus(st + (0, 0, 0.75), (0, 1, 0), 0.85, 0.13, colour=K["HELM_DK"], k=0.03, sharp=1.0)
        sc.box(st + (0, 0, -0.05), (0.85, 0.35, 0.08), 0.04, K["HELM_DK"], k=0.02)
        sc.capsule(st + (0, 0, 1.55), J["saddle"] + (sgn(sd) * 2.4, -0.8, -1.0), 0.12, None, K["BELT"], k=0.04)
    hc = unit(rot(f, (-0.3, 0.25, 1)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-1.4, 0.4, 4.4)), hc, rot(f, (1, 0, 0)), pole=(-1, 0.4, -0.3))
    hand = mt.rein_hand(f)
    blade(sc, f.J["gripR"], hc, rot(f, (0, -1, 0)), length=11.5)
    mt.reins(sc, rings, hand, K["BELT"])
    finish(sc, f, H, helm="cap")
    return f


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
    """Headlamp burning with ghost-fire: a rusted bowl, the glass a disc of witch-light, a beam of tongues."""
    d = unit(d)
    sc.sphere(c - d * 0.3, r, RUST_DK, k=0.08)
    sc.cylinder(c + d * 0.3, d, r * 0.95, 0.18, 0.06, K["HELM_DK"], k=0.04)
    sc.cylinder(c + d * 0.45, d, r * 0.78, 0.06, 0.03, K["GHOST_LT"], k=0.02, mat="glow")
    thrust_rays(sc, c + d * 0.3, d, K["GHOST"], count=6, length=2.4, spread=0.35, rad=0.13, seed=3, r_in=0.0)


def skel_rider(sc):
    """Dispatch rider of the dead: a skeleton hunched over a rusted wartime motorcycle with a coffin for a sidecar,
    ghost-fire burning in the headlamp and pouring from the exhaust; goggles on the helmet brim, scarf streaming,
    a big revolver punched out and firing in one fist, the other hand on the bars."""
    seed = 55
    big_base(sc, seed, radius=14.5, nbones=3)
    W = 2.9
    zc = 3.0 + W
    yf, yr = -8.0, 6.4
    wheel(sc, np.array([0, yf, zc]), W, 1.0)
    wheel(sc, np.array([0, yr, zc]), W, 1.0)
    M, MD = "#4d4f42", "#35372e"  # rotted service olive
    for x in (-0.55, 0.55):  # front forks and rear stays
        sc.capsule((x, yf, zc), (x, yf + 2.0, zc + 6.6), 0.22, None, K["HELM_DK"], k=0.04)
        sc.capsule((x, yr, zc), (x, yr - 4.4, zc + 1.4), 0.2, None, MD, k=0.04)
        sc.capsule((x, yr, zc), (x, yr - 3.0, zc + 4.2), 0.2, None, MD, k=0.04)
    sc.ellipsoid((0, yf + 0.2, zc + W * 0.6), (0.9, 2.6, 0.25), M, axes=((1, 0, 0), unit((0, 1, 0.9))), k=0.1)  # mudguard
    sc.ellipsoid((0, yr + 0.6, zc + W * 0.6), (0.9, 2.8, 0.25), M, axes=((1, 0, 0), unit((0, 1, -0.9))), k=0.1)
    sc.capsule((0, yf + 2.2, zc + 6.4), (0, yr - 3.4, zc + 4.4), 0.32, None, MD, k=0.06)  # top tube
    sc.capsule((0, yf + 2.2, zc + 6.0), (0, -1.0, zc - 0.6), 0.3, None, MD, k=0.06)     # down tube
    sc.capsule((0, -1.0, zc - 0.6), (0, yr - 2.0, zc - 0.2), 0.3, None, MD, k=0.06)
    sc.box((0, -1.4, zc + 0.8), (1.5, 2.1, 1.6), 0.35, "#3a3a34", k=0.1, noise=(0.03, 5, 0))  # engine
    for x in (-1, 1):  # saddlebags with the emblem
        bq = np.array([x * 1.15, yr - 1.2, zc + 2.6])
        sc.box(bq, (0.6, 1.5, 1.2), 0.25, K["BELT"], k=0.1, noise=(0.03, 5, 0))
        emblem(sc, bq + np.array([x * 0.62, 0, 0]), (x, 0, 0), (0, 0, 1), s=0.8)
    for i, z in enumerate(np.linspace(zc + 0.0, zc + 2.2, 5)):
        sc.cylinder((0, -2.4, z + 0.4), (0, 0, 1), 1.5, 0.09, 0.03, K["HELM_DK"], k=0.02)  # cylinder fins
    sc.ellipsoid((0, -2.4, zc + 6.0), (1.7, 3.3, 1.25), M, k=0.2)  # tank
    emblem(sc, onto(sc, np.array([-3, -2.4, zc + 6.0]), (-1, 0, 0)), (-1, 0, 0.2), (0, 0, 1), s=0.9)
    sc.ellipsoid((0, 2.0, zc + 5.6), (1.2, 1.9, 0.45), K["BELT"], k=0.1)  # saddle
    for x in (-1, 1):
        sc.capsule((x * 0.5, 2.8, zc + 5.3), (x * 0.6, 3.2, zc + 3.6), 0.12, None, K["HELM_DK"], k=0.02)  # springs
    hb = np.array([0, yf + 2.2, zc + 7.2])
    sc.capsule(hb + (-2.7, 0.9, 0.5), hb + (2.7, 0.9, 0.5), 0.17, None, K["HELM_DK"], k=0.03)
    sc.capsule(hb, hb + (0, 0.9, 0.5), 0.25, None, K["HELM_DK"], k=0.03)
    for x in (-1, 1):
        sc.capsule(hb + (x * 2.7, 0.9, 0.5), hb + (x * 3.3, 1.2, 0.5), 0.26, None, K["BLACK"], k=0.03)
    ghost_lamp(sc, hb + np.array([0, -1.2, -0.6]), (0, -1, -0.1), r=0.8)
    for x in (-1, 1):  # pegs
        sc.capsule((x * 0.4, -0.4, zc - 0.4), (x * 1.7, -0.4, zc - 0.4), 0.18, None, K["HELM_DK"], k=0.03)
    ex = [(-1.0, -1.6, zc + 0.4), (-1.3, 0.6, zc - 0.9), (-1.3, 5.0, zc - 0.2), (-1.3, 8.6, zc + 0.4)]
    sc.chain([np.array(p) for p in ex], [0.3] * 4, RUST_DK, k=0.08)
    ghost_gout(sc, np.array(ex[-1]) + (0, 0.3, 0), unit((0, 1, 0.25)), np.array([0, 0, 1.0]), length=3.4, r1=1.0, seed=55)
    # the sidecar: a coffin on a frame, its own wheel
    sx = 5.4
    wheel(sc, np.array([sx + 2.0, 1.4, 3.0 + 2.2]), 2.2, 0.8)
    sc.capsule((0.3, -1.0, zc - 0.4), (sx + 2.0, 1.4, 5.2), 0.22, None, MD, k=0.04)
    sc.capsule((0.3, yr - 1.4, zc + 0.0), (sx + 1.0, 4.2, 5.6), 0.22, None, MD, k=0.04)
    with sc.dense(1.2):
        cq = np.array([sx, -0.6, 6.2])
        coffin_shape(sc, cq - np.array([0, 0, 1.0]), (0, 0, 1), (0, -1, 0), 4.8, 2.2, K["WOOD"], noise=(0.03, 6, 1))
        coffin_shape(sc, cq + np.array([0, 0, 0.6]), (0, 0, 1), (0, -1, 0), 4.4, 1.2, None, op="s")  # hollow it out
    for t in (-2.6, 2.4):
        sc.capsule(cq + (-1.55, t, 1.15), cq + (1.55, t, 1.15), 0.1, None, K["HELM_DK"], k=0.03)
    emblem(sc, onto(sc, cq + np.array([4, 0.6, 0]), (1, 0, 0)), (1, 0, 0), (0, 0, 1), s=1.5)
    # the rider
    SEATP = (((-2.3, -4.2, 11.0), (-1.8, -0.9, 6.2), (0, -1, -0.2)), ((2.3, -4.2, 11.0), (1.8, -0.9, 6.2), (0, -1, -0.2)))
    f = Figure_(sc, drop=16.9 - (zc + 6.3), lean=0.42, twist=0.15, head_turn=-0.25, head_tilt=0.2)
    H = skel_body(sc, f, SEATP, coat="short", z0=zc + 6.6, sweep=3.0, seed=seed, r0=3.0)
    place_hand(f, L, hb + (2.9, 1.0, 0.5), (1, 0, 0), (0, 0, -1), "grip", pole=(1, 0.3, -0.6))
    ad = unit(rot(f, (-0.25, -1, 0.05)))
    gax = pistol_hand(f, R, f.J["shoulderR"] + rot(f, (-1.4, -5.4, 0.2)), ad, pole=(-1, 0.3, -0.6))
    lg.revolver(sc, f.J["gripR"], gax, ad, s=PISTOL_S)
    ghost_flash(sc, f.J["gripR"] + (gax * 0.75 + ad * 2.0) * PISTOL_S, ad, seed=55, s=0.9)
    finish(sc, f, H, helm="kettle", dent=False)
    for e in (-1, 1):  # goggles pushed up on the brim
        g = H.p(e * 0.6, -1.6, 1.0)
        sc.torus(g, unit(H.fw + H.up * 0.6), 0.42, 0.13, colour=K["BRASS"], k=0.03)
        sc.cylinder(g, unit(H.fw + H.up * 0.6), 0.35, 0.06, 0.02, K["GLASS"], k=0.02)
    sc.capsule(H.p(-0.2, -1.6, 1.0), H.p(0.2, -1.6, 1.0), 0.1, None, K["BRASS"], k=0.02)
    nk = f.J["neck"]
    bk = unit(rot(f, (0, 1, 0)))
    sc.torus(nk + np.array([0, 0, -0.3]), (0, -0.2, 1), 0.9, 0.35, colour=K["LINEN"], k=0.1)
    sc.chain([nk + bk * 0.8, nk + bk * 2.6 + np.array([0.7, 0, -0.4]), nk + bk * 4.6 + np.array([-0.5, 0, -0.2]),
              nk + bk * 6.4 + np.array([0.6, 0, -0.9]), nk + bk * 7.6 + np.array([0.0, 0, -0.5])], [0.42, 0.38, 0.34, 0.3, 0.2],
             K["LINEN"], k=0.12, noise=(0.04, 6, 1))
    return f


# ---------------------------------------------------------------- 26. packrat
def skel_packrat(sc):
    """Pack-mule of the regiment staggering under a towering load lashed to a coffin lid on his back: a sack of
    medals spilling its ribbons, ration tins, a bundle of spare bones, a shovel, a grave-candle lantern swinging
    off the side and a gramophone horn on top. Rifle slung, both bony fists clenched on the straps."""
    STAG = (((-2.6, 1.0, 9.4), (-3.0, 4.2, 4.3), (-0.4, -1, 0.3)), ((2.2, -3.6, 9.2), (2.7, -4.4, 4.1), (0.3, -1, 0)))
    f, H = trooper(sc, 56, STAG, rocks=[(6.4, -5.0, 1.2, 1.0, 0.5)], drop=1.6, lean=0.4, twist=-0.15, head_turn=0.3,
                   head_tilt=-0.35, roll=0.15, coat="short", strap=False, pouches=True, candle=(-6.2, -4.8))
    rng = np.random.default_rng(56)
    for sd in (R, L):  # fists on the straps
        x = sgn(sd)
        place_hand(f, sd, onto(sc, f.t(x * 1.3, -6, 22.6), tfront(f, 22.6), off=0.9), (0, 0, 1), rot(f, (0, 1, 0)), "fist",
                   pole=(x, 0.2, -1))
    finish(sc, f, H, helm="kettle")
    bk = unit(rot(f, (0, 1, 0)))
    ub = unit(f.t(0, 0, 26) - f.t(0, 0, 18))
    sd_ = unit(np.cross(ub, bk))
    q = onto(sc, f.t(0, 7, 21.5), bk, off=0.1) + ub * 1.8
    coffin_shape(sc, q, bk, ub, 5.0, 0.55, K["WOOD"], noise=(0.03, 6, 1))
    back = q + bk * 0.55
    for i, x in enumerate((-1.3, 1.3)):  # straps over the shoulders
        sh = f.J["shoulder" + (R if x < 0 else L)]
        top = back + sd_ * x * 0.9 + ub * 1.2
        front = onto(sc, f.t(x * 1.3, -6, 21.6), tfront(f, 21.6), off=0.1)
        sc.chain([top - bk * 0.6, sh + np.array([0, 0, 0.9]) + bk * 0.2, sh + (front - sh) * 0.5 + np.array([0, 0, 0.6]),
                  front, front - ub * 3.0], [0.2] * 5, K["BELT"], k=0.06)
    for t in (-2.6, 2.2):  # lashings round the load
        sc.torus(back + bk * 1.3 + ub * t, ub, 2.6, 0.16, Rv=1.7, u=sd_, colour=K["BELT"], k=0.05)
    # sack of medals, bottom of the load
    sk = back + bk * 1.6 - ub * 2.3
    sc.ellipsoid(sk, (2.0, 1.6, 1.8), "#6a5a3e", axes=(sd_, bk), k=0.3, noise=(0.08, 5, 1))
    sc.capsule(sk + ub * 1.6, sk + ub * 2.4 + sd_ * 0.4, 0.55, 0.4, "#6a5a3e", k=0.15)
    for i in range(6):  # medals spilling out
        a = rng.uniform(-1.0, 1.0)
        p = sk + sd_ * (1.6 * np.sin(a)) + bk * (1.3 + 0.2 * np.cos(a)) - ub * (0.4 + 0.25 * i)
        rb = p + ub * 0.7
        sc.box((p + rb) / 2, (0.18, 0.06, 0.35), 0.03, (K["FACING"], K["VERD_DK"], K["LINEN"])[i % 3], axes=(sd_, ub),
               k=0.02)
        sc.cylinder(p - ub * 0.2, bk, 0.3, 0.07, 0.03, K["BRASS"], k=0.02)
    # ration tins, stacked on one side
    for i in range(4):
        sc.cylinder(back + bk * 0.9 + sd_ * 1.8 + ub * (0.1 + 0.85 * i), ub, 0.6, 0.4, 0.06,
                    ("#5a5e4a", "#4a4e3e", "#6a6248")[i % 3], k=0.04)
    # bundle of spare bones across the other side
    bb = back + bk * 1.0 - sd_ * 1.7 + ub * 1.0
    for i in range(5):
        o = rng.normal(size=3) * 0.25
        a = bb + o - sd_ * 0.4 + ub * 1.8
        b = bb + o + sd_ * 0.4 - ub * 1.8
        sc.capsule(a, b, 0.22, 0.2, OLD_BONE, k=0.05)
        sc.sphere(a, 0.36, OLD_BONE, k=0.08)
        sc.sphere(b, 0.32, OLD_BONE, k=0.08)
    sc.torus(bb, ub, 0.8, 0.12, colour=K["BELT"], k=0.03)
    # shovel stuck through the lashings
    sh0 = back + bk * 2.4 + sd_ * 0.6 - ub * 1.0
    shd = unit(ub * 1.0 - sd_ * 0.35)
    sc.capsule(sh0, sh0 + shd * 7.0, 0.18, None, K["WOOD"], k=0.03)
    sc.box(sh0 + shd * 7.7, (0.75, 1.0, 0.1), 0.1, K["HELM"], axes=(sd_, shd), k=0.05)
    sc.capsule(sh0 - shd * 0.2 - sd_ * 0.45, sh0 - shd * 0.2 + sd_ * 0.45, 0.16, None, K["WOOD"], k=0.03)
    # gramophone horn on top
    hb = q + ub * 5.0 + bk * 1.0
    hd = unit(ub + bk * 0.6 - sd_ * 0.3)
    sc.box(hb, (1.0, 1.0, 0.6), 0.15, K["WOOD"], axes=(sd_, bk), k=0.06)
    pts = [hb + ub * 0.5, hb + ub * 1.3 + hd * 0.3, hb + hd * 2.2 + ub * 1.0, hb + hd * 3.8 + ub * 0.8]
    sc.chain(pts, [0.2, 0.3, 0.55, 1.0], K["BRASS"], k=0.1, mat="metal")
    sc.cylinder(pts[-1] + hd * 0.4, hd, 1.65, 0.22, 0.08, K["BRASS"], k=0.1, mat="metal")
    sc.cylinder(pts[-1] + hd * 0.8, hd, 1.35, 0.3, 0.05, None, op="s", k=0.05)
    # grave-candle lantern swinging off the side on a hook
    hk = back + sd_ * 2.6 + ub * 2.4 + bk * 0.6
    sc.capsule(back + sd_ * 1.8 + ub * 2.4 + bk * 0.4, hk, 0.12, None, K["HELM_DK"], k=0.02)
    lt = coffin_lantern(sc, hk - np.array([0, 0, 3.4]), (0, 0, 1), s=0.8)
    sc.capsule(lt, hk, 0.08, None, K["HELM_DK"], k=0.02)
    # rifle slung muzzle-down at the right side
    d = unit(rot(f, (-0.15, -0.35, -1)))
    P0 = onto(sc, f.t(-2.6, 0, 19.0), rot(f, (-1, 0, 0)), off=0.9)
    service_rifle(sc, P0, d, rot(f, (-1, 0, 0)), bayonet=False)
    sc.capsule(P0 - d * 3.6 + rot(f, (-0.2, 0, 0)), f.J["shoulderR"] + np.array([0, 0, 0.7]), 0.13, None, K["BELT"],
               k=0.04)
    return f


# ---------------------------------------------------------------- 27. wounded
def skel_wounded(sc):
    """Down on one knee and hit, in the way the dead are hit: the skull cracked open with witch-light leaking out
    and running down the face, one bony hand pressed to the stove-in ribs, the other hanging on the rifle planted
    butt-down as a crutch. Shot-off bones lie about him: a forearm, finger bones, rib ends and his dented helmet."""
    f, H = trooper(sc, 57, KNEEL, drop=KNEEL_DROP + 0.3, lean=0.3, twist=0.2, head_tilt=0.35, head_turn=-0.2,
                   roll=0.3, coat="short", z0=5.0, pouches=False)
    F = H.F
    c0 = F(0, -0.12, 0.16)
    crack = []
    for x, y, z in ((-0.2, 0.75, 0.45), (-0.45, 0.45, 0.8), (-0.25, 0.1, 1.0), (-0.5, -0.3, 0.92), (-0.35, -0.7, 0.7)):
        dr = unit(F(x, y, z) - c0)
        q = sc.surface(c0 + dr * 4, -dr, reach=4)
        if q is not None:
            crack.append(q - dr * 0.05)
    sc.chain(crack, [0.15, 0.18, 0.14, 0.16, 0.1][:len(crack)], K["GHOST_LT"], k=0.03, sharp=1.0, mat="glow")
    for i, p in enumerate(crack[:3]):  # light leaking out and running down
        sc.sphere(p, 0.28 - 0.04 * i, K["GHOST"], k=0.05, mat="glow")
    if crack:
        a = crack[0]
        pts = [a]
        for t in (0.5, 1.0, 1.5):
            dr = unit(a + H.fw * 0.3 - H.up * t - c0)
            q = sc.surface(c0 + dr * 4, -dr, reach=4)
            if q is not None:
                pts.append(q - dr * 0.03)
        if len(pts) > 1:
            sc.chain(pts, [0.12] * len(pts), K["GHOST"], k=0.03, mat="glow")
    # rifle planted butt-down as a crutch
    butt = np.array(f.J["shoulderR"][:2].tolist() + [3.2]) + rot(f, (-1.6, -2.2, 0)) * np.array([1, 1, 0])
    d = unit(rot(f, (0.15, 0.2, 1)))
    u = ortho(d, rot(f, (0, -1, 0)))
    service_rifle(sc, butt + d * 4.1 + u * 0.9, d, u, bayonet=False)
    grip_on(f, R, butt + d * 10.2 + u * 0.9, d, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.4))
    place_hand(f, L, onto(sc, f.t(-0.6, -6, 20.4), tfront(f, 20.4), off=0.5), rot(f, (-1, 0, -0.2)), rot(f, (0, 1, 0)),
               "open", pole=(1, 0.2, -1))
    finish(sc, f, H, helm=None)
    with sc.part("base"):  # stove-in ribs: broken ends on the ground, and the rest
        loose_helmet(sc, np.array([5.2, -4.4, 3.4]), unit((0.5, -0.2, 1)), s=1.0)
        fa = np.array([-5.6, -3.4, 3.35])
        for e in (-0.12, 0.12):
            sc.capsule(fa + (0, e, 0), fa + (2.6, 0.9 + e, 0.05), 0.17, 0.14, BONE, k=0.05)
        sc.sphere(fa, 0.32, BONE, k=0.08)
        for i in range(4):
            p = fa + np.array([2.9 + 0.25 * i, 1.2 + 0.2 * i, 0.0])
            sc.capsule(p, p + np.array([0.6, 0.2 * (i - 1.5), 0.0]), 0.1, 0.08, BONE, k=0.03)
        for i, (x, y) in enumerate(((3.4, 4.2), (4.4, 3.2), (-2.2, 5.6))):
            p = np.array([x, y, 3.3])
            sc.chain([p, p + np.array([0.7, 0.4, 0.15]), p + np.array([1.4, 0.4, 0.05])], [0.13, 0.12, 0.08], BONE, k=0.05)
    return f


# ---------------------------------------------------------------- 28. flyer
def skel_flyer(sc):
    """Jump-trooper of the dead, mid-leap on a clear flight stand: a rusted wartime jet pack strapped over the
    greatcoat, its twin nozzles roaring ghost-fire at the ground, the coat-tails streaming; rifle levelled with the
    long bayonet driving down at the enemy."""
    from body import flight_stand
    LEAP = (((-1.6, -3.4, 18.6), (-1.8, -2.0, 13.4), (0, -0.4, -1)), ((1.7, 2.6, 16.4), (1.9, 5.8, 13.8), (0, 0.6, -1)))
    f, H = trooper(sc, 58, LEAP, drop=-6.0, lean=0.35, twist=-0.2, head_tilt=0.15, head_turn=0.15, coat="short",
                   z0=17.0, sweep=3.4, lifted=(R, L), strap=False, rocks=[(6.4, 5.0, 1.3, 1.0, 0.5)], candle=(-6.0, -4.6))
    bk = unit(rot(f, (0, 1, 0)))
    ub = unit(f.t(0, 0, 26) - f.t(0, 0, 18))
    ex = unit(np.cross(ub, bk))
    q = onto(sc, f.t(0, 7, 21.4), bk, off=0.1)
    c = q + bk * 1.1
    sc.box(c, (1.0, 0.8, 2.4), 0.3, "#4d4f42", axes=(ex, bk), k=0.1, noise=(0.03, 5, 0))  # the pack
    emblem(sc, c + bk * 0.82, bk, ub, s=1.2)
    for e in (-1, 1):
        tk = c + ex * e * 1.7
        sc.capsule(tk - ub * 2.2, tk + ub * 2.4, 0.95, None, RUST, k=0.1, noise=(0.03, 5, 0))  # tanks
        for t in (-1.2, 1.2):
            sc.torus(tk + ub * t, ub, 0.97, 0.12, colour=K["VERD"], k=0.02)
        nz = tk - ub * 2.9
        sc.cylinder(nz, ub, 0.75, 0.55, 0.1, K["HELM_DK"], k=0.05)  # nozzle
        sc.cylinder(nz - ub * 0.6, ub, 0.55, 0.12, 0.05, None, op="s", k=0.03)
        jd = unit(-ub + bk * 0.35)
        ghost_gout(sc, nz - ub * 0.5, jd, bk, length=6.0, r1=1.3, seed=58 + e)
    for e in (-1, 1):  # shoulder straps
        sh = f.J["shoulder" + (R if e < 0 else L)]
        fr = onto(sc, f.t(e * 1.3, -6, 20.0), tfront(f, 20.0), off=0.1)
        sc.chain([c + ex * e * 0.8 + ub * 2.2, sh + np.array([0, 0, 0.8]), fr], [0.18] * 3, K["BELT"], k=0.05)
    P0, d, u = hip_ready(f, pitch=-0.35)
    hold(f, P0, d, u, fore=3.0, poleR=(-1, 0.4, -0.6), poleL=(0.6, -0.2, -1), girth=0.2)
    service_rifle(sc, P0, d, u, bayonet=True)
    finish(sc, f, H, helm="kettle")
    for e in (-1, 1):  # goggles on the brim
        g = H.p(e * 0.6, -1.6, 1.0)
        sc.torus(g, unit(H.fw + H.up * 0.6), 0.42, 0.13, colour=K["BRASS"], k=0.03)
        sc.cylinder(g, unit(H.fw + H.up * 0.6), 0.35, 0.06, 0.02, K["GLASS"], k=0.02)
    flight_stand(sc, f.J["pelvis"] + np.array([0, 0.3, 0.0]), foot=(0.0, 0.6))
    return f


# ---------------------------------------------------------------- 29. necromancer
def skel_necromancer(sc):
    """The lich-commander who raised the regiment: a tall skeleton in a long black-green robe over the old
    greatcoat, an oxblood tabard with the coffin emblem hanging to the shins, a verdigris circlet of coffin-points
    set with witch-light gems, white-hot soul-fire in the sockets. One hand holds up a grand bone staff crowned with
    a ribcage cradling a skull wreathed in green soul-fire; the other hand is lifted and burning with it."""
    f, H = trooper(sc, 59, BRACED, stone=(-5.8, 5.0, 0.4, 5.2), rocks=[(6.4, 5.0, 1.3, 1.0, 0.5)], drop=0.6,
                   lean=-0.05, twist=0.2, head_tilt=-0.15, head_turn=-0.15, eye=K["GHOST_LT"], coat=None,
                   pouches=False, strap=False, candle=(6.4, -4.2))
    sc.material("glow", GHOST_DK)
    cloak(sc, f, "#2a302b", z0=3.5, r0=4.8, seed=59, tatters=8, sweep=1.4)
    mantle(sc, f, "#2a302b", thick=0.3, noise=(0.05, 4, 0))
    sc.torus(f.t(0, 0.3, 24.0), (0, 0.25, 1), 2.2, 0.55, Rv=1.8, colour=K["FACING"], k=0.3, noise=(0.03, 6, 0))  # collar
    fw = tfront(f, 20)
    pts = []
    for z in np.linspace(22.8, 6.0, 9):  # tabard hanging straight down the front
        q = sc.surface(f.t(0, -7, z), tfront(f, z), reach=9)
        y_ = -1.2 if q is None else min(-1.2, -float(np.dot(q - f.t(0, 0, z), tfront(f, z))) - 0.2)
        pts.append(f.t(0, y_, z))
    for i in range(1, len(pts)):
        if np.dot(pts[i] - pts[i - 1], fw) < 0:
            pts[i] = pts[i] - fw * np.dot(pts[i] - pts[i - 1], fw)
    flat_strip(sc, pts, 1.1, K["FACING"], up=rot(f, (1, 0, 0)), th=0.12)
    for x in (-1.0, -0.33, 0.33, 1.0):  # brass fringe
        p = pts[-1] + unit(rot(f, (1, 0, 0))) * x
        sc.capsule(p, p - np.array([0, 0, 0.8]), 0.09, 0.07, K["BRASS"], k=0.02)
    emblem(sc, pts[3] + fw * 0.15, fw, (0, 0, 1), s=1.4)
    h = unit(rot(f, (-0.08, -0.1, 1)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-1.2, -2.0, 1.8)), h, rot(f, (1, 0, 0)), pole=(-1, 0.4, -0.4))
    g = f.J["gripR"]
    lo, hi = g - h * ((g[2] - 3.2) / h[2]), g + h * 9.0
    sc.capsule(lo, hi, 0.34, 0.3, BONE, k=0.08)  # the staff: long bones socketed end to end
    for t in np.linspace(0.15, 0.85, 4):
        c = lo + (hi - lo) * t
        sc.sphere(c, 0.5, BONE, k=0.1)
        sc.torus(c, h, 0.45, 0.1, colour=K["VERD"], k=0.02)
    hx = unit(np.cross(h, rot(f, (0, -1, 0))))
    for i in range(4):  # a ribcage crown cradling a skull
        a = 2 * np.pi * i / 4 + 0.4
        o = hx * np.cos(a) + np.cross(h, hx) * np.sin(a)
        sc.chain([hi, hi + o * 1.4 + h * 0.8, hi + o * 1.5 + h * 2.4, hi + o * 0.8 + h * 3.4], [0.26, 0.22, 0.18, 0.08],
                 BONE, k=0.06)
    sk = hi + h * 1.9
    with sc.dense(1.5):
        bone_skull(sc, Frame(sk, unit(rot(f, (0.2, -1, 0))), h, 1.1), OLD_BONE)
    for e in (-1, 1):
        sc.sphere(Frame(sk, unit(rot(f, (0.2, -1, 0))), h, 1.1)(e * 0.36, 0.62, 0.04), 0.22, K["GHOST_LT"], k=0.03,
                  mat="glow")
    ghost_gout(sc, sk + h * 0.8, h, rot(f, (0, 1, 0)), length=4.5, r1=1.4, seed=59)
    for i in range(4):
        a = 2 * np.pi * i / 4
        wisp(sc, sk, sk + h * 3.0 + (hx * np.cos(a) + np.cross(h, hx) * np.sin(a)) * 2.2, (K["GHOST"], GHOST_DK)[i % 2],
             seed=60 + i, curl=0.6, r0=0.2, r1=0.06)
    place_hand(f, L, f.J["shoulderL"] + rot(f, (2.0, -3.4, 3.6)), rot(f, (0.2, -0.3, 1)), rot(f, (0.1, -1, 0.2)), "open",
               pole=(1, 0.3, -1))
    palm = f.J["gripL"]
    sc.sphere(palm + rot(f, (0, -0.4, 0.3)), 0.55, K["GHOST_LT"], k=0.08, mat="glow")
    ghost_gout(sc, palm + rot(f, (0, -0.3, 0.4)), (0, 0, 1), rot(f, (0, 1, 0)), length=3.6, r1=1.1, seed=61)
    finish(sc, f, H, helm=None, sleeves=())
    for sd in (R, L):
        f.sleeve(sd, "#2a302b", thick=0.4, to=0.8, flare=0.5, cuff=K["FACING"], noise=(0.03, 6, 0))
    # the circlet: a verdigris band with coffin-points and witch-light gems
    c = H.p(0, 0.15, 0.75)
    sc.torus(c, H.up, 1.42, 0.16, Rv=1.6, u=H.x, colour=K["VERD"], k=0.03)
    for a in np.linspace(-1.2, 1.2, 5):
        o = H.x * np.sin(a) - H.fw * np.cos(a)
        b = c + o * 1.5
        coffin_shape(sc, b + H.up * 0.6, o, H.up, 0.5 + 0.2 * (a == 0), 0.12, K["VERD"])
        sc.sphere(b + H.up * 0.55 + o * 0.12, 0.16, K["GHOST"], k=0.02, mat="glow")
    return f


# ---------------------------------------------------------------- vehicles (no bases; front faces -Y, ground z = 0)
# Built like the vehicles in vehicles.py at their drawing scale, then lifted by _mk (SCALE 1.7). Identity: hulls
# of black coffin-wood planking with verdigris fittings, bone for struts, rails and ribs, a great skull on every
# prow with witch-light in its sockets, clusters of grave-candles for lamps, ghost-fire pouring from the exhausts,
# oxblood drapes and the coffin emblem on the flanks.
from vehicles import tyre, wheel_z, running_gear, track, body_box, aim, ground_cut, _mk
from vehicles import materials as v_materials
from characters2 import _beast_fig

SKS = dict(body="#45382b", dark="#2a2420", trim=K["VERD"], metal="#4e4b44", glass=K["GLASS"], tyre="#1d1b19",
           accent=K["GHOST"], mark=K["FACING"], light=K["GHOST"], spokes=True)
ZUP = np.array([0, 0, 1.0])
XV = np.array([1.0, 0, 0])


def sv_materials(sc):
    v_materials(sc, SKS)
    materials(sc)
    sc.material("satin", BONE, OLD_BONE)
    sc.material("glow", GHOST_DK)


def v_emblem(sc, p, n, s=2.0, up=(0, 0, 1)):
    n = unit(n)
    emblem(sc, onto(sc, np.asarray(p, float) + n * 3.0, n, reach=6.0), n, up, s=s)


def skull_prow(sc, c, fw, up, s=2.5, jaw=0.08):
    """A great bone skull on a prow, witch-light deep in its sockets."""
    F = Frame(np.asarray(c, float), unit(fw), ortho(fw, up), s)
    with sc.dense(1.4):
        bone_skull(sc, F, BONE, gape=jaw)
    for x in (-1, 1):
        sc.sphere(F(x * 0.36, 0.62, 0.04), 0.2 * s, K["GHOST"], k=0.03, mat="glow")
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


def ghost_stack(sc, base, h, r, lean=(0, 0.2, 1), seed=0):
    """Rusted exhaust with a verdigris lip, belching ghost-fire instead of smoke."""
    base = np.asarray(base, float)
    d = unit(lean)
    top = base + d * h
    sc.capsule(base, top, r, r * 0.9, SKS["metal"], k=0.05)
    sc.cylinder(top, d, r * 1.3, 0.2, 0.05, K["VERD"], k=0.03)
    rng = np.random.default_rng(seed)
    for j in range(5):
        a = rng.uniform(0, 2 * np.pi)
        o = np.array([np.cos(a), np.sin(a), 0]) * r * 0.6
        pts = [top + o * 0.3, top + d * 1.0 + o + np.array([0, 0.4, 0]), top + d * 2.2 + o * 1.3 + np.array([0, 1.0, 0.2]),
               top + d * 3.2 + o * 0.8 + np.array([0, 1.8, 0.4])]
        sc.chain(pts, [r * 0.8, r * 0.7, r * 0.45, 0.06], (K["GHOST"], GHOST_DK)[j % 2], k=0.15, sharp=0.6, mat="glow")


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
    skull for a prow with witch-light in its sockets, a coffin-lid turret carrying a long cannon ringed with
    vertebrae, clusters of grave-candles for headlamps, oxblood drapes with the coffin emblem on the flanks and
    ghost-fire belching from the stacks."""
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


def skel_jeep_v(sc):
    """Hollow Regiment field car: an open tub of coffin planking on spoked wheels, thighbone roll bars and bumper,
    a skull on the bonnet with candle-cluster headlamps, a pan-fed gun on a post in the back, ghost-fire from the
    exhaust and spare coffin lids strapped on the tail."""
    S = SKS
    sv_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.0, 2.2
    WY = (-10.0, 9.0)
    for x in (-6.4, 6.4):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True)
    running_gear(sc, 5.6, WY, wheel_z(r), 4.4, S)
    body_box(sc, (0, 0.8, 5.6), (4.8, 11.2, 1.8), 0.2, A, k=0.12, noise=(0.03, 4, 0))  # tub
    for s in (-1, 1):
        plank_seams(sc, (s * 4.85, -9.8, 5.6), (s * 4.85, 11.6, 5.6), (0, 0, 1), 3, 1.1)
        sc.box((s * 6.4, -10.0, 6.0), (1.5, 3.4, 0.2), 0.1, D, k=0.05)  # wings
        sc.box((s * 6.4, 9.0, 6.0), (1.5, 3.4, 0.2), 0.1, D, k=0.05)
        v_emblem(sc, (s * 4.9, 1.8, 5.8), (s, 0, 0), s=1.9)
        bone_rail(sc, (s * 4.4, 3.2, 7.2), (s * 4.0, 3.2, 12.2))  # roll bar uprights
        sc.box((s * 2.2, -1.8, 7.6), (1.5, 1.4, 0.4), 0.3, K["BELT"], k=0.1)  # seats
        sc.box((s * 2.2, -0.5, 8.8), (1.5, 0.35, 1.3), 0.3, K["BELT"], k=0.1)
    bone_rail(sc, (-4.2, 3.2, 12.4), (4.2, 3.2, 12.4))
    body_box(sc, (0, -9.4, 7.0), (4.2, 3.4, 1.2), 0.3, D, k=0.12)  # bonnet
    skull_prow(sc, (0, -11.6, 8.8), (0, -1, 0.15), ZUP, s=1.7)
    bone_rail(sc, (-5.8, -13.4, 4.4), (5.8, -13.4, 4.4), r=0.5)  # bumper
    for s in (-1, 1):
        candle_cluster(sc, (s * 3.2, -12.0, 8.2), n=3, h=1.2, seed=20 + s)
    ghost_stack(sc, (3.6, -7.2, 8.0), 2.2, 0.38, lean=(0.2, 0.5, 1), seed=22)
    post = np.array((-0.6, 6.4, 7.2))
    g = post + ZUP * 4.6
    sc.capsule(post, g - ZUP * 0.8, 0.38, 0.32, S["metal"], k=0.05)
    sc.cylinder(post + ZUP * 0.2, ZUP, 1.0, 0.2, 0.08, K["VERD"], k=0.04)
    dg = aim(0.6, 0.05)
    lg.lmg(sc, g, dg, ZUP, s=lg.LMG_S * 1.2)
    ghost_flash(sc, g + dg * 6.6 * lg.LMG_S * 1.2, dg, seed=23, s=1.1)
    tq = np.array([0, 11.95, 6.4])  # spare coffin lid on the tail
    coffin_shape(sc, tq, (0, 1, 0), ZUP, 3.0, 0.4, D, noise=(0.03, 5, 0))
    emblem(sc, tq + np.array([0, 0.45, 0]), (0, 1, 0), ZUP, s=1.3)
    ground_cut(sc)
    return _beast_fig({"head": g})


def skel_apc_v(sc):
    """Hollow Regiment carrier: a giant ribcage for a hull. A coffin-wood tub on six spoked wheels, a spine of
    vertebrae down the roof with great bone ribs arching over the troop bay, a skull prow over a bone ram, oxblood
    drapes on the flanks, candle-lamps, a shielded gun on the roof and ghost-fire stacks."""
    S = SKS
    sv_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.0, 2.4
    WY = (-10.5, 0.0, 10.5)
    for x in (-7.0, 7.0):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True)
    running_gear(sc, 6.0, WY, wheel_z(r), 4.6, S)
    body_box(sc, (0, 0.5, 6.0), (5.8, 14.0, 2.2), 0.25, A, k=0.12, noise=(0.03, 4, 0))  # the tub
    for s in (-1, 1):
        plank_seams(sc, (s * 5.85, -13.0, 6.0), (s * 5.85, 14.0, 6.0), (0, 0, 1), 3, 1.3)
    sp = [np.array([0, y, 16.0 - 0.012 * y * y]) for y in np.linspace(-11.0, 13.0, 13)]  # spine
    sc.chain(sp, [0.75] * len(sp), BONE, k=0.2)
    for p in sp:
        sc.sphere(p, 1.0, BONE, k=0.15)
        sc.capsule(p, p + np.array([0, 0.6, 1.4]), 0.35, 0.18, BONE, k=0.08)
    for i, y in enumerate(np.linspace(-9.0, 11.0, 8)):  # ribs arching down to the gunwales
        top = np.array([0, y, 16.0 - 0.012 * y * y])
        for s in (-1, 1):
            pts = [top, top + np.array([s * 3.6, 0.6, -0.2]), np.array([s * 6.4, y + 1.2, 12.0]),
                   np.array([s * 6.2, y + 1.6, 8.0])]
            sc.chain(pts, [0.55, 0.5, 0.45, 0.5], BONE, k=0.15)
    sc.box((0, -15.2, 6.4), (5.2, 1.6, 2.0), 0.3, D, k=0.1)  # nose block
    skull_prow(sc, (0, -16.6, 10.4), (0, -1, 0.1), ZUP, s=3.0)
    sp_ = [sp[0], np.array([0, -13.4, 13.6])]
    sc.chain(sp_, [0.75, 0.75], BONE, k=0.2)  # spine runs into the skull
    for s in (-1, 1):
        bone_rail(sc, (s * 1.2, -17.8, 3.8), (s * 5.4, -15.8, 4.2), r=0.5)  # ram
        candle_cluster(sc, (s * 4.4, -14.6, 8.6), n=4, h=1.4, seed=30 + s)
        drape(sc, np.array([s * 6.25, -3.0, 6.0]), (0, 1, 0), (s, 0, 0), 3.0, 1.6, seed=32 + s)
        ghost_stack(sc, (s * 4.6, 14.4, 8.0), 4.2, 0.5, lean=(s * 0.1, 0.35, 1), seed=34 + s)
    cu = np.array((2.4, 6.0, 8.2))
    sc.cylinder(cu, ZUP, 1.8, 0.8, 0.2, D, k=0.08)
    d = aim(0.5, 0.06)
    g = cu + ZUP * 3.0
    sc.capsule(cu, g - ZUP * 0.6, 0.42, 0.38, S["metal"], k=0.05)
    lg.lmg(sc, g, d, ZUP, s=lg.LMG_S * 1.3)
    sh = g + d * 1.6 - ZUP * 0.2
    coffin_shape(sc, sh, -d, ZUP, 1.9, 0.25, D)  # coffin-lid gun shield
    emblem(sc, sh - d * 0.3, -d, ZUP, s=1.1)
    ground_cut(sc)
    return _beast_fig({"head": g})


def skel_car_v(sc):
    """Hollow Regiment staff car: a long black hearse of coffin-wood with an arched roof, open glassless windows
    showing the coffin within, verdigris rails and corner urns of ghost-fire, black funeral plumes, spoked wheels,
    a skull on the radiator, candle lamps and a flag of the regiment on the wing."""
    S = SKS
    sv_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 2.9, 1.8
    for x in (-5.4, 5.4):
        for y in (-10.4, 9.6):
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True)
    running_gear(sc, 4.6, (-10.4, 9.6), wheel_z(r), 4.2, S)
    for s in (-1, 1):  # sweeping wings and running boards
        sc.ellipsoid((s * 5.4, -10.4, 5.0), (1.4, 3.6, 1.6), D, k=0.2, clip=((0, 0, -1), (0, 0, 4.4)))
        sc.ellipsoid((s * 5.4, 9.6, 5.0), (1.4, 3.6, 1.6), D, k=0.2, clip=((0, 0, -1), (0, 0, 4.4)))
        sc.box((s * 5.0, -0.4, 4.4), (0.9, 7.0, 0.25), 0.08, D, k=0.05)
    body_box(sc, (0, -10.6, 6.6), (3.4, 3.8, 1.8), 0.4, D, k=0.15)  # bonnet
    for y in np.linspace(-13.4, -8.0, 5):
        sc.box((0, y, 8.45), (2.8, 0.12, 0.1), 0.04, K["VERD"], k=0.02)
    sc.box((0, -14.5, 6.6), (2.8, 0.3, 1.8), 0.1, K["VERD_DK"], k=0.05)  # radiator
    skull_prow(sc, (0, -14.9, 9.2), (0, -1, 0.1), ZUP, s=1.3)
    for s in (-1, 1):
        candle_cluster(sc, (s * 5.4, -11.6, 6.8), n=3, h=1.1, seed=40 + s)
    # the hearse body: lower panels, open window frames, arched roof
    body_box(sc, (0, 3.0, 6.0), (4.4, 10.0, 1.8), 0.3, A, k=0.12, noise=(0.03, 4, 0))
    roof_z = 14.0
    for s in (-1, 1):
        for y in (-6.6, -1.2, 4.2, 8.8, 12.6):  # window posts
            sc.capsule((s * 4.2, y, 7.6), (s * 4.0, y, roof_z), 0.32, None, D, k=0.05)
            sc.sphere((s * 4.1, y, 7.8), 0.4, K["VERD"], k=0.04)
        sc.capsule((s * 4.2, -6.6, 7.9), (s * 4.2, 12.6, 7.9), 0.3, None, K["VERD"], k=0.04)
        plank_seams(sc, (s * 4.45, -6.6, 6.0), (s * 4.45, 12.6, 6.0), (0, 0, 1), 2, 1.3)
        v_emblem(sc, (s * 4.5, 3.0, 5.8), (s, 0, 0), s=1.5)
    sc.ellipsoid((0, 3.0, roof_z), (4.6, 10.4, 1.4), A, k=0.15, clip=((0, 0, -1), (0, 0, roof_z)))  # roof
    sc.box((0, 3.0, roof_z - 0.1), (4.6, 10.2, 0.3), 0.1, D, k=0.05)
    for x in (-1, 1):
        sc.capsule((x * 3.4, -6.2, roof_z + 1.0), (x * 3.4, 12.2, roof_z + 1.0), 0.16, None, K["VERD"], k=0.03)
    for x in (-1, 1):  # corner plumes of black feathers
        for y in (-6.2, 12.2):
            b = np.array([x * 3.6, y, roof_z + 0.8])
            sc.cylinder(b, ZUP, 0.4, 0.4, 0.08, K["VERD"], k=0.04)
            for k_ in range(3):
                a = 2 * np.pi * k_ / 3
                sc.chain([b + ZUP * 0.3, b + ZUP * 1.4 + np.array([np.cos(a), np.sin(a), 0]) * 0.4,
                          b + ZUP * 2.6 + np.array([np.cos(a), np.sin(a), 0]) * 0.7 + np.array([0, 0.5, 0])],
                         [0.35, 0.45, 0.12], K["BLACK"], k=0.15, noise=(0.04, 6, 1))
    # the coffin inside, seen through the windows
    coffin_shape(sc, np.array([0, 3.2, 7.6]), ZUP, (0, -1, 0), 8.0, 1.8, "#5a4330")
    for y in (-2.0, 3.2, 8.4):
        sc.box((0, y, 9.5), (0.15, 0.6, 0.12), 0.05, K["BRASS"], k=0.02)
    candle_cluster(sc, (0, -5.6, 7.9), n=2, h=1.2, seed=43, sconce=True)
    # the regiment's flag on the wing
    fp = np.array([-5.4, -11.6, 6.2])
    sc.capsule(fp, fp + ZUP * 4.4, 0.12, None, K["VERD"], k=0.02)
    sc.box(fp + ZUP * 3.6 + np.array([0, 1.4, 0]), (0.08, 1.3, 0.85), 0.05, K["FACING"], k=0.04, noise=(0.03, 6, 1))
    emblem(sc, fp + ZUP * 3.6 + np.array([-0.1, 1.4, 0]), (-1, 0, 0), ZUP, s=0.7)
    ground_cut(sc)
    return _beast_fig({"head": np.array([0, -14.9, 9.2])})


def skel_tanker_v(sc):
    """Hollow Regiment fuel wagon: a great iron-banded cask of ghost-fire laid on bone cradles over six spoked
    wheels, a glowing sight-glass down its flank and a valve dripping witch-light, a coffin-wood cab with a skull
    on the radiator, candle lamps, and a ghost-fire stack."""
    S = SKS
    sv_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.0, 2.2
    WY = (-15.0, 8.0, 13.6)
    for x in (-6.6, 6.6):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True)
    running_gear(sc, 5.6, WY, wheel_z(r), 4.6, S)
    sc.box((0, -2.0, 4.6), (4.2, 20.0, 0.6), 0.2, D, k=0.1)  # chassis
    tc = np.array((0, 5.8, 10.4))
    sc.ellipsoid(tc, (4.6, 9.6, 4.6), A, axes=((1, 0, 0), (0, 1, 0)), k=0.2, noise=(0.03, 4, 0))  # the cask
    sc.cylinder(tc, (0, 1, 0), 4.3, 9.3, 0.6, A, k=0.2)
    for y in (-7.6, -3.0, 3.0, 7.6):
        sc.torus(tc + (0, y, 0), (0, 1, 0), 4.35 if abs(y) > 5 else 4.6, 0.3, colour=K["VERD"], k=0.04)
    for a in np.linspace(0, 2 * np.pi, 14, endpoint=False):  # staves
        o = np.array([np.cos(a), 0, np.sin(a)])
        sc.capsule(tc + o * 4.55 - np.array([0, 8.8, 0]), tc + o * 4.55 + np.array([0, 8.8, 0]), 0.07, None, D, k=0.02)
    for s in (-1, 1):
        sc.box(tc + np.array([s * 4.55, 0.0, 0.6]), (0.2, 5.2, 0.55), 0.15, K["GHOST"], k=0.04, mat="glow")  # sight-glass
        sc.box(tc + np.array([s * 4.6, 0.0, 0.6]), (0.22, 5.4, 0.7), 0.1, K["VERD_DK"], k=0.04,
               clip=((s, 0, 0), tc + np.array([s * 4.65, 0, 0.6])))
        for y in (-4.4, 0.0, 4.4):
            sc.box(tc + np.array([s * 4.75, y, 0.6]), (0.1, 0.12, 0.75), 0.03, K["VERD_DK"], k=0.02)
        v_emblem(sc, tc + np.array([s * 4.6, 5.6, -1.8]), (s, 0, 0), s=1.8)
    for y in (-2.0, 3.0, 9.0, 14.0):  # bone cradles: a pair of ribs cupping the cask
        for s in (-1, 1):
            sc.chain([np.array([s * 0.6, y, 5.4]), np.array([s * 3.6, y, 6.0]), np.array([s * 4.9, y, 8.6]),
                      np.array([s * 4.8, y, 11.4])], [0.5, 0.45, 0.42, 0.25], BONE, k=0.15)
    vc = tc + np.array([0, 9.8, -2.2])  # valve at the back, dripping
    sc.cylinder(vc, (0, 1, 0), 0.6, 0.6, 0.1, K["VERD"], k=0.04)
    sc.torus(vc + np.array([0, 0.6, 0]), (0, 1, 0), 0.65, 0.14, colour=K["BRASS"], k=0.02)
    sc.chain([vc + np.array([0, 0.7, -0.4]), vc + np.array([0, 0.8, -1.4]), vc + np.array([0, 0.8, -2.2])],
             [0.22, 0.16, 0.24], K["GHOST"], k=0.05, mat="glow")
    sc.cylinder(tc + np.array([0, -3.0, 4.6]), ZUP, 0.9, 0.3, 0.1, K["VERD"], k=0.05)  # bung
    cab = np.array((0, -13.4, 8.8))
    body_box(sc, cab, (4.6, 3.0, 3.7), 0.3, A, k=0.12, noise=(0.03, 4, 0))
    sc.box(cab + np.array([0, -3.05, 1.9]), (3.6, 0.2, 1.1), 0.1, K["GLASS"], k=0.04)
    for s in (-1, 1):
        plank_seams(sc, cab + np.array([s * 4.65, -2.6, -0.5]), cab + np.array([s * 4.65, 2.6, -0.5]), (0, 0, 1), 3, 1.0)
        candle_cluster(sc, (s * 4.4, -19.6, 7.4), n=3, h=1.2, seed=50 + s)
    body_box(sc, (0, -19.4, 6.8), (3.8, 3.4, 1.7), 0.3, D, k=0.12)  # bonnet
    sc.box((0, -22.9, 7.2), (3.0, 0.25, 1.5), 0.08, K["VERD_DK"], k=0.05)
    skull_prow(sc, (0, -23.3, 9.4), (0, -1, 0.1), ZUP, s=1.4)
    bone_rail(sc, (-5.4, -22.9, 5.6), (5.4, -22.9, 5.6), r=0.5)
    ghost_stack(sc, (4.4, -10.4, 6.0), 9.0, 0.45, lean=(0.05, 0.1, 1), seed=55)
    ground_cut(sc)
    return _beast_fig({"head": tc})


SKEL_VEHICLES = {"skel_tank": _mk(skel_tank_v), "skel_jeep": _mk(skel_jeep_v), "skel_apc": _mk(skel_apc_v),
                 "skel_car": _mk(skel_car_v), "skel_tanker": _mk(skel_tanker_v)}


SKELARMY = {
    "skel_officer": skel_officer, "skel_sergeant": skel_sergeant, "skel_rifleman": skel_rifleman,
    "skel_kneeling": skel_kneeling, "skel_gunner": skel_gunner, "skel_sniper": skel_sniper,
    "skel_scout": skel_scout, "skel_medic": skel_medic, "skel_radio": skel_radio,
    "skel_sword_pistol": skel_sword_pistol, "skel_cursed_blade": skel_cursed_blade, "skel_psycho": skel_psycho,
    "skel_arcanist": skel_arcanist, "skel_chaplain": skel_chaplain, "skel_bard": skel_bard, "skel_druid": skel_druid,
    "skel_bearer": skel_bearer, "skel_flamer": skel_flamer, "skel_emplacement": skel_emplacement,
    "skel_hypnotist": skel_hypnotist, "skel_engineer": skel_engineer, "skel_hostage": skel_hostage,
    "skel_ghillie": skel_ghillie, "skel_cavalry": skel_cavalry, "skel_rider": skel_rider, "skel_packrat": skel_packrat,
    "skel_wounded": skel_wounded, "skel_flyer": skel_flyer, "skel_necromancer": skel_necromancer,
}
SKELARMY.update(SKEL_VEHICLES)
