"""THE HOST: the skeleton army beyond the Hollow Regiment's dead-soldier band (skelarmy.py). Every skeleton here is a
different dead person from a different time and walk of life, risen with whatever it was buried in and armed with
whatever it grabbed on the way out: a scholar with a candle stuck to his skull, a cavalier with a rapier and a
flintlock, a blacksmith with a bellows fire-thrower, a minstrel playing his own ribs. No uniform and no emblem:
mismatched grave gear (shrouds, rotted finery, a crown, an old helm, mail scraps), bare bone showing everywhere,
plausible materials (bleached and stained bone, rust, rotted cloth, tarnished metal, wood), ordinary warm fire,
and dark empty sockets. Nothing glows but ordinary fire (candles, lamps, flames, muzzle flashes), except the
necromancer's blue spell-light.

Shared pieces: dead (base, bones, skull; returns the figure and its Head), host_materials, sleeves, boots, vest,
hats (tricorn, top_hat, wide_hat, flat_cap, beret, nasal_helm, crown, hood, flying_cap, eyeshade, kerchief),
spectacles, skull_candle, beast_skull, weapons (musket, flintlock, rapier, swivel_gun, femur_mallet), fire_gout,
smoke_puff; vehicle kit (iron_railing, headstone, carriage_lamp, shroud_drape) for the grave-made vehicles.
"""
import numpy as np

from body import sgn, R, L
from scene import unit, perp_frame
from characters2 import ribbon, mantle, sword as c2_sword, STEEL
from squad import place_hand, hold, KNEEL, KNEEL_DROP
from marines import aim_dir, rot, hip_ready, grip_on, STRIDE, BRACED, LUNGE
from specialists import frame, star_burst, thrust_rays, wisp
from greenskins import tfront, onto, ortho, pistol_hand
from monsters import Frame
from skeletons import (start, bones, skull, cloak, rag_belt, bandolier, wraps, shin_wraps, bone_skull, BONE, OLD_BONE,
                       RUST, RUST_DK, RUST_LT, EYE)
import skelarmy as sa
from skelarmy import (K, FLASH, FLASH_LT, FIRE, FIRE_DK, materials, free_foot, grave_candle,
                      ghost_flash, flat_strip, coffin_shape, links, PISTOL_S, RIFLE_T)

C = dict(LINEN="#bdb49a", SHROUD="#a59c84", SHROUD_DK="#7d7562", VELVET="#4a3a4e", CRIMSON="#6a2228",
         PLUM="#3a2834", NAVY="#2c3440", MOSS="#4a5038", OCHRE="#7a6232", BROWN="#4b3f30", BLACK="#1c1a18",
         GREY="#5a5a56", GILT="#a8893e", BRONZE="#6e5a34", IRON="#4e4b46", MAIL="#5e5c56", LEATHER="#4a3424",
         LEATHER_DK="#2e2218", WOOD="#5a4330", STRAW="#b39a5a", FEATHER="#d8d0bc", FUR="#5a4632", GLASS="#2a3a34",
         SOOT="#24201e", PAPER="#cfc4a4")
ZUP = np.array([0, 0, 1.0])


def host_materials(sc):
    sc.material("matte", C["LINEN"], C["SHROUD"], C["SHROUD_DK"], C["VELVET"], C["CRIMSON"], C["PLUM"], C["NAVY"],
                C["MOSS"], C["OCHRE"], C["BROWN"], C["STRAW"], C["FEATHER"], C["FUR"], C["SOOT"], C["PAPER"], EYE)
    sc.material("leather", C["LEATHER"], C["LEATHER_DK"], C["BLACK"])
    sc.material("metal", C["GILT"], C["BRONZE"], C["IRON"], C["MAIL"], RUST, RUST_DK, RUST_LT)
    sc.material("satin", C["WOOD"], BONE, OLD_BONE)
    sc.material("gloss", C["GLASS"])
    sc.material("glow", FIRE, FIRE_DK, FLASH, FLASH_LT, K["GHOST"], K["GHOST_LT"])


# ---------------------------------------------------------------- the body
def dead(sc, seed, pose, stone=None, rocks=(), nbones=3, skull_frag=False, roll=0.0, candle=None, lifted=None,
         eye=None, ground="#463d33", **fk):
    """Grave base, bones and skull, nothing else: each model dresses its own dead. Returns (f, H)."""
    f = start(sc, seed, pose, ground=ground, rocks=rocks, stone=stone, bones=nbones, skull_frag=skull_frag, **fk)
    materials(sc)
    host_materials(sc)
    if lifted:
        free_foot(f, lifted)
    bones(sc, f, pose)
    H = skull(sc, f, roll=roll, eye=eye)
    if candle:
        grave_candle(sc, *candle[:2], **({"flame": candle[2]} if len(candle) > 2 else {}))
    f._coat = None
    return f, H


def tie_sternum(sc, f):
    """On deeply bent or seated torsos the sternum floats free of the ribs and is dropped: tie it up to the neck."""
    top = f.t(0, -0.95, 21.9) + np.array([0, 0, 1.5])  # the sternum box stays upright while the torso leans
    sc.capsule(top, f.J["neck"], 0.15, 0.12, BONE, k=0.06)


def sleeves(f, colour, sides=(R, L), to=0.85, thick=0.28, flare=0.0, cuff=None, noise=(0.03, 6, 0)):
    """Rotted sleeves (after the arms are posed)."""
    for sd in sides:
        f.sleeve(sd, colour, thick=thick, to=to, flare=flare, cuff=cuff, noise=noise)


def boots(sc, f, colour, sides=(R, L), top=0.95, cuff=None):
    """Tall boots on the bone shins, a wide turned-down cuff at the top (cuff colour) if given."""
    for sd in sides:
        an, kn = f.J["ankle" + sd], f.J["knee" + sd]
        up = unit(kn - an)
        fd = unit(f.J["foot" + sd])
        sx = unit(np.cross(fd, ZUP))
        sc.capsule(an - up * 0.15, an + (kn - an) * top, 0.6, 0.68, colour, k=0.2, sharp=0.92)
        sc.ellipsoid(an + fd * 0.8 - ZUP * 0.05, (0.72, 1.55, 0.55), colour, axes=(sx, fd), k=0.3, sharp=0.92)
        if cuff:
            sc.cylinder(an + (kn - an) * top + up * 0.15, up, 0.9, 0.4, 0.15, cuff, k=0.1, noise=(0.03, 6, 0))


def vest(sc, f, colour, buttons=None, z=(23.0, 17.6), w=0.75):
    """A waistcoat or doublet front: two panels laid on the ribs, open down the middle, a row of buttons."""
    for s_ in (-1, 1):
        pts = ribbon(sc, f, [(s_ * 0.95, z[0]), (s_ * 1.25, (z[0] * 2 + z[1]) / 3), (s_ * 1.3, (z[0] + z[1] * 2) / 3),
                             (s_ * 1.2, z[1])], w, colour, thick=0.14)
        if buttons and pts:
            for p in pts[1:]:
                sc.sphere(p + tfront(f, p[2] + f.drop) * 0.12 + rot(f, (-s_ * 0.45, 0, 0)), 0.15, buttons, k=0.03)


def back_of(sc, f, x=0.0, z=20.5, off=0.1):
    """A point on the back (probed in from behind), falling back to just behind the spine if the probe slips
    between the ribs."""
    bk = unit(rot(f, (0, 1, 0)))
    q = sc.surface(f.t(x, 7, z), -bk, reach=8.0)
    return (q + bk * off if q is not None else f.t(x, 1.0, z)), bk


# ---------------------------------------------------------------- hats and heads (H space: x left, y back, z up)
def _cup(sc, H, col, z=0.85, r=(1.5, 1.66, 1.0), clipz=0.5, noise=(0.03, 6, 0)):
    sc.ellipsoid(H.p(0, 0.15, z), r, col, k=0.12, sharp=0.95, clip=(-H.up, H.p(0, 0, clipz)), noise=noise)


def tricorn(sc, H, col, trim=None):
    """Three-cornered hat: a crown cupping the skull, the brim turned up into three walls, a point to the front."""
    _cup(sc, H, col, z=0.95, r=(1.5, 1.66, 1.05), clipz=0.55)
    sc.ellipsoid(H.p(0, 0.2, 0.62), (2.3, 2.5, 0.12), col, axes=(H.x, H.fw), k=0.08, sharp=0.95)
    cs = [H.p(0, -2.6, 0.75), H.p(2.35, 1.55, 0.75), H.p(-2.35, 1.55, 0.75)]
    mid = H.p(0, 0.2, 0.7)
    for a, b in ((cs[0], cs[1]), (cs[1], cs[2]), (cs[2], cs[0])):
        m = (a + b) / 2 + (mid - (a + b) / 2) * 0.3 + H.up * 0.85
        sc.chain([a, m, b], [0.2, 0.3, 0.2], col, k=0.12, sharp=0.95, noise=(0.03, 6, 0))
        if trim:
            sc.chain([a + H.up * 0.2, m + H.up * 0.3, b + H.up * 0.2], [0.09, 0.1, 0.09], trim, k=0.03)


def top_hat(sc, H, col, band=None, h=2.4, cock=0.15, crush=True, off=0.0):
    """A tall hat, battered and cocked; off lifts it clear of the skull (knocked off). Returns its top."""
    up = unit(H.up - H.x * cock)
    b = H.p(0, 0.15, 0.85) + up * off
    if not off:
        _cup(sc, H, col, z=0.95, r=(1.45, 1.6, 0.9), clipz=0.5)
    sc.cylinder(b + up * h / 2, up, 1.3, h / 2, 0.15, col, k=0.08, noise=(0.03, 5, 0))
    bx = unit(H.x - up * np.dot(H.x, up))
    sc.ellipsoid(b + up * 0.05, (2.15, 2.35, 0.1), col, axes=(bx, np.cross(up, bx)), k=0.08, sharp=0.95)
    if band:
        sc.cylinder(b + up * 0.45, up, 1.34, 0.3, 0.05, band, k=0.03)
    if crush:
        sc.sphere(b + up * h + bx * 1.2, 0.6, None, op="s", k=0.15)
    return b + up * h


def wide_hat(sc, H, col, brim=2.9, band=None, cock=0.0, pinch=True, holes=0, plume=None):
    """Broad-brimmed hat; cock turns one side of the brim up (cavalier), holes are moth holes, plume a feather."""
    _cup(sc, H, col, z=1.1, r=(1.45, 1.6, 1.0), clipz=0.6)
    sc.ellipsoid(H.p(0, 0.15, 1.45), (1.35, 1.5, 0.75), col, k=0.15)
    if pinch:
        sc.sphere(H.p(0, 0.15, 2.25), 0.45, None, op="s", k=0.15)
    bx = unit(H.x + H.up * cock)
    sc.ellipsoid(H.p(0, 0.1, 0.72), (brim, brim + 0.1, 0.11), col, axes=(bx, H.fw), k=0.1, noise=(0.04, 4, 0))
    if band:
        sc.torus(H.p(0, 0.12, 0.95), H.up, 1.45, 0.14, Rv=1.6, u=H.x, colour=band, k=0.04)
    for i in range(holes):
        a = 1.3 + 2.1 * i
        sc.sphere(H.p(np.cos(a) * brim * 0.75, np.sin(a) * brim * 0.75, 0.72), 0.3, None, op="s", k=0.05)
    if plume:
        sd = 1 if cock >= 0 else -1
        _plume(sc, H, sd, plume, z=1.3)


def _plume(sc, H, sd, col, z=1.3):
    """A long ostrich plume from the hat's side, arching up and curling back and down behind."""
    pts = [H.p(sd * 1.3, 0.2, z), H.p(sd * 1.8, 0.9, z + 1.3), H.p(sd * 1.9, 2.2, z + 2.0), H.p(sd * 1.7, 3.6, z + 1.8),
           H.p(sd * 1.4, 4.6, z + 0.9), H.p(sd * 1.2, 5.0, z - 0.2)]
    sc.chain(pts, [0.25, 0.45, 0.55, 0.5, 0.38, 0.12], col, k=0.15, noise=(0.05, 10, 1))
    for a, b in zip(pts[1:-1], pts[2:]):  # fronds off the shaft
        m = (a + b) / 2
        sc.ellipsoid(m + H.x * sd * 0.35, (0.5, 0.7, 0.25), col, axes=(unit(H.x * sd + H.up * 0.3), unit(b - a)), k=0.1,
                     noise=(0.05, 10, 1))


def flat_cap(sc, H, col):
    sc.ellipsoid(H.p(0, 0.3, 1.15), (1.65, 1.85, 0.8), col, k=0.15, sharp=0.95, clip=(-H.up, H.p(0, 0, 0.6)),
                 noise=(0.03, 6, 0))
    fwd = unit(H.fw - H.up * 0.3)
    sc.ellipsoid(H.p(0, -1.55, 0.72), (1.2, 0.85, 0.09), col, axes=(H.x, fwd), k=0.06, sharp=0.97)


def beret(sc, H, col, band=None, plume=None, side=1):
    """Floppy slashed cap slumped to one side, a feather curling back."""
    sc.ellipsoid(H.p(side * 0.45, 0.3, 1.45), (2.0, 2.05, 0.6), col, axes=(unit(H.x - H.up * 0.2 * side), H.fw),
                 k=0.2, sharp=0.95, noise=(0.04, 5, 0))
    _cup(sc, H, col, z=0.9, r=(1.45, 1.6, 0.85), clipz=0.55)
    if band:
        sc.torus(H.p(0, 0.3, 0.9), H.up, 1.25, 0.17, Rv=1.48, u=H.x, colour=band, k=0.04)
    if plume:
        _plume(sc, H, side, plume, z=1.4)


def nasal_helm(sc, H, col, rim=None, crest=None, cheeks=False):
    """An ancient conical helm with a nasal bar, rusted; crest a stiff ridge of horsehair."""
    sc.ellipsoid(H.p(0, 0.15, 0.85), (1.55, 1.72, 1.45), col, k=0.1, sharp=0.95, clip=(-H.up, H.p(0, 0, 0.45)),
                 noise=(0.03, 6, 0))
    sc.capsule(H.p(0, 0.15, 1.9), H.p(0, 0.25, 2.55), 0.4, 0.12, col, k=0.2)
    sc.torus(H.p(0, 0.15, 0.5), H.up, 1.55, 0.13, Rv=1.72, u=H.x, colour=rim or col, k=0.04)
    sc.box(H.p(0, -1.62, 0.1), (0.2, 0.62, 0.09), 0.05, rim or col, axes=(H.x, unit(H.up - H.fw * 0.12)), k=0.04)
    if cheeks:
        for s_ in (-1, 1):
            sc.box(H.p(s_ * 1.35, -0.55, -0.25), (0.1, 0.75, 0.6), 0.08, col, axes=(H.fw, H.up), k=0.06)
    if crest:
        pts = [H.p(0, -1.0, 2.0), H.p(0, 0.0, 2.6), H.p(0, 1.2, 2.5), H.p(0, 2.2, 1.6), H.p(0, 2.7, 0.4)]
        sc.chain(pts, [0.35, 0.5, 0.5, 0.42, 0.25], crest, k=0.15, noise=(0.04, 10, 1))
    with sc.detail(0.12):
        for (x, y, z) in ((-0.9, -0.6, 1.3), (0.4, 0.9, 1.6), (1.1, 0.5, 1.1)):
            sc.point(H.p(x, y, z), RUST_LT)


def crown(sc, H, col, gem=None, n=7, h=0.95, broken=(), tall=1.0):
    """A crown on the bare skull: a band with points (broken: indices snapped short), gems at the front."""
    c = H.p(0, 0.35, 0.85)
    sc.torus(c, H.up, 1.2, 0.2, Rv=1.42, u=H.x, colour=col, k=0.04, sharp=0.97)
    for i in range(n):
        a = 2 * np.pi * i / n
        o = H.x * np.sin(a) * 1.22 - H.fw * np.cos(a) * 1.44
        b = c + o
        hh = h * tall * (0.4 if i in broken else (1.15 if i == 0 else 1.0))
        tip = b + H.up * hh + unit(o) * 0.12
        sc.capsule(b, tip, 0.24, 0.06, col, k=0.05, sharp=0.97)
        sc.sphere(tip, 0.12, col, k=0.02)
        if gem and i in (0, 1, n - 1):
            sc.sphere(b + H.up * 0.05 + unit(o) * 0.2, 0.17 if i else 0.24, gem, k=0.02, sharp=1.0)


def hood(sc, H, col, deep=False):
    """A rotted shroud hood: face open, tied to the back of the skull, a tail down the back."""
    opening = unit(H.p(0, -1, -0.55) - H.c)
    sc.ellipsoid(H.p(0, 0.25, 0.4), (1.72, 2.05, 1.95), col, shell=0.16, k=0.25, sharp=0.95,
                 clip=(opening, H.p(0, -0.75 if not deep else -0.35, 0.35)), clip2=((0, 0, -1), H.p(0, 0, -1.35)),
                 clipk=0.15, noise=(0.05, 4, 0))
    sc.ellipsoid(H.p(0, 0.75, 0.45), (1.55, 1.3, 1.6), col, k=0.2)
    sc.capsule(H.p(0, 1.7, 0.6), H.p(0.2, 2.7, -1.6), 0.55, 0.15, col, k=0.4)


def cowl(sc, f, H, col, back=1.5, z=22.6):
    """Hood and cloak as one piece of cloth: a cowl round the neck and the hood's back run down onto the shoulders
    (the friar's join, for hoods that otherwise sit on the skull apart from the cape)."""
    nk = f.J["neck"]
    sc.ellipsoid(nk - ZUP * 0.5 + unit(rot(f, (0, 1, 0))) * 0.4, (2.0, 1.8, 1.0), col, k=0.35, noise=(0.05, 4, 0))
    sc.capsule(H.p(0, 1.3, -0.9), f.t(0, back, z), 0.95, 0.8, col, k=0.35, noise=(0.05, 4, 0))


def flying_cap(sc, H, col, lens=None, rim=None):
    """Leather flying helmet with ear flaps, goggles pushed up on the brow."""
    sc.ellipsoid(H.p(0, 0.3, 0.75), (1.55, 1.75, 1.3), col, k=0.12, sharp=0.95, clip=(-H.up, H.p(0, 0, 0.2)),
                 clip2=(unit(-H.fw + H.up * 0.2), H.p(0, -1.35, 0.6)), noise=(0.03, 6, 0))
    for s_ in (-1, 1):
        sc.ellipsoid(H.p(s_ * 1.22, 0.35, -0.2), (0.3, 0.75, 0.85), col, axes=(H.x, H.fw), k=0.12)
    goggles(sc, H, lens or C["GLASS"], rim or C["GILT"], strap=col)


def goggles(sc, H, lens, rim, strap=None, z=1.0):
    n = unit(H.fw + H.up * 0.6)
    for e in (-1, 1):
        g = H.p(e * 0.6, -1.55, z)
        sc.torus(g, n, 0.42, 0.13, colour=rim, k=0.03)
        sc.cylinder(g, n, 0.35, 0.06, 0.02, lens, k=0.02, mat="gloss")
    sc.capsule(H.p(-0.2, -1.55, z), H.p(0.2, -1.55, z), 0.1, None, rim, k=0.02)
    if strap:
        sc.torus(H.p(0, 0.2, z), H.up, 1.42, 0.12, Rv=1.6, u=H.x, colour=strap, k=0.04)


def eyeshade(sc, H, col, band):
    """A clerk's eyeshade: a band round the cranium and a translucent visor jutting over the sockets."""
    sc.torus(H.p(0, 0.35, 0.95), H.up, 1.18, 0.16, Rv=1.4, u=H.x, colour=band, k=0.04)
    fwd = unit(H.fw - H.up * 0.25)
    sc.ellipsoid(H.p(0, -1.55, 0.95), (1.25, 1.0, 0.07), col, axes=(H.x, fwd), k=0.05, sharp=0.97,
                 clip=(H.fw, H.p(0, -0.95, 0.95)), mat="gloss")


def kerchief(sc, H, col, tails=True):
    """A cloth tied over the cranium, knotted at the back."""
    _cup(sc, H, col, z=0.75, r=(1.48, 1.68, 1.25), clipz=0.35, noise=(0.04, 6, 0))
    kn = H.p(0, 1.75, 0.45)
    sc.sphere(kn, 0.36, col, k=0.08)
    if tails:
        for o in (-0.4, 0.35):
            sc.chain([kn, H.p(o, 2.3, -0.3), H.p(o * 1.6, 2.6, -1.1)], [0.22, 0.18, 0.1], col, k=0.08,
                     noise=(0.03, 6, 1))


def spectacles(sc, H, rim=None):
    """Round wire spectacles perched over the empty sockets."""
    rim = rim or C["GILT"]
    for s_ in (-1, 1):
        c = H.p(s_ * 0.58, -1.5, 0.08)
        sc.torus(c, H.fw, 0.44, 0.1, colour=rim, k=0.02, sharp=1.0)
        sc.capsule(c + H.x * s_ * 0.44, H.p(s_ * 1.18, -0.6, 0.18), 0.1, None, rim, k=0.02)
        sc.capsule(H.p(s_ * 1.18, -0.6, 0.18), H.p(s_ * 1.2, 0.5, 0.0), 0.1, None, rim, k=0.02)
    sc.capsule(H.p(-0.14, -1.5, 0.15), H.p(0.14, -1.5, 0.15), 0.1, None, rim, k=0.02)


def skull_candle(sc, H, x=0.35, y=0.4, h=1.5):
    """A stub of candle stuck to the cranium with its own wax, runs of it down the bone, a warm little flame."""
    b = H.p(x, y, 1.45)
    q = sc.surface(b + H.up * 3, -H.up, reach=4)
    b = q if q is not None else b
    wax = OLD_BONE
    sc.ellipsoid(b, (0.75, 0.75, 0.25), wax, axes=(H.x, H.fw), k=0.12)
    sc.cylinder(b + H.up * h / 2, H.up, 0.38, h / 2, 0.1, wax, k=0.08)
    for a in (0.4, 2.2, 4.0):  # runs down the bone
        o = H.x * np.cos(a) + H.fw * np.sin(a)
        p0 = b + o * 0.5
        dr = unit(p0 + o * 0.5 - H.up * 0.6 - H.c)
        q2 = sc.surface(H.c + dr * 4, -dr, reach=4)
        if q2 is not None:
            sc.chain([p0, q2], [0.14, 0.1], wax, k=0.06)
    top = b + H.up * h
    sc.capsule(top, top + H.up * 0.25, 0.06, None, C["BLACK"], k=0.02)
    sc.ellipsoid(top + H.up * 0.55, (0.22, 0.22, 0.45), FIRE, axes=(H.x, H.fw), k=0.03, mat="glow")
    sc.ellipsoid(top + H.up * 0.45, (0.12, 0.12, 0.24), FLASH_LT, axes=(H.x, H.fw), k=0.02, mat="glow")


def beast_skull(sc, c, fw, up, s=1.0, antlers=True, col=None):
    """A stag's skull (long face, dark sockets) with branching antlers."""
    col = col or OLD_BONE
    F = Frame(np.asarray(c, float), unit(fw), ortho(fw, up), s)
    ax = (F.r, F.f)
    sc.ellipsoid(F(0, 0, 0.3), (1.1 * s, 1.3 * s, 0.9 * s), col, axes=ax, k=0.2 * s)
    sc.capsule(F(0, 0.8, 0.1), F(0, 3.1, -0.5), 0.75 * s, 0.38 * s, col, k=0.2 * s)
    for x in (-1, 1):
        sc.sphere(F(x * 0.8, 0.75, 0.45), 0.42 * s, None, op="s", k=0.05)
        sc.sphere(F(x * 0.62, 0.65, 0.42), 0.26 * s, EYE, k=0.02, mat="matte")
    sc.ellipsoid(F(0, 2.6, -0.2), (0.22 * s, 0.6 * s, 0.2 * s), None, axes=ax, op="s", k=0.03)
    if antlers:
        for x in (-1, 1):
            b = F(x * 0.55, -0.2, 0.9)
            o = F.r * x
            pts = [b, b + (o * 1.2 + F.u * 1.4 - F.f * 0.2) * s, b + (o * 2.3 + F.u * 2.4 - F.f * 0.6) * s,
                   b + (o * 2.7 + F.u * 3.9 - F.f * 0.5) * s]
            sc.chain(pts, [0.3 * s, 0.25 * s, 0.2 * s, 0.1 * s], col, k=0.06)
            for p, ln in ((pts[1], 1.3), (pts[2], 1.1), (pts[3] - (o * 0.2 + F.u * 0.5) * s, 0.9)):
                sc.capsule(p, p + (F.f * 0.9 + F.u * 0.8 + o * 0.2) * ln * s, 0.17 * s, 0.07 * s, col, k=0.04)
    return F


# ---------------------------------------------------------------- weapons: old, scavenged, heroic
def musket(sc, P0, d, u, bayonet=False, scope=False, flare=0.0, T=RIFLE_T, wood=None, iron=None, brass=None):
    """A long flintlock gun on the service rifle's frame (P0, d, u; butt plate about P0 - 4.1 d): full-length wooden
    stock, a fishtail butt, the lock and cock on the right, a long round barrel held by brass bands. flare: a
    blunderbuss bell at the muzzle (its radius). bayonet: a long rusty socket spike. scope: a brass telescope.
    Returns the muzzle point."""
    W, I, B = wood or C["WOOD"], iron or RUST_DK, brass or C["GILT"]
    d, u, v = frame(d, u)
    ax = (v, d)
    sc.capsule(P0 - u * 0.45 + d * 0.1, P0 - d * 1.6 - u * 0.8, 0.27 * T, 0.3 * T, W, k=0.08)       # wrist
    sc.box(P0 - d * 2.9 - u * 1.0, (0.3 * T, 1.3, 0.66 * T), 0.2, W, axes=ax, k=0.2)                  # fishtail butt
    sc.box(P0 - d * 4.15 - u * 1.0, (0.33 * T, 0.08, 0.7 * T), 0.05, B, axes=ax, k=0.04, mat="metal")  # butt plate
    sc.capsule(P0 + d * 0.1 - u * 0.15 * T, P0 + d * 7.0 - u * 0.1 * T, 0.3 * T, 0.24 * T, W, k=0.08)  # fore-stock
    m = P0 + d * (9.8 if not flare else 8.8)
    sc.capsule(P0 + d * 0.3 + u * 0.14 * T, m + u * 0.1 * T, 0.17 * T, 0.15 * T, I, k=0.03, sharp=1.0)  # barrel
    for t in (2.6, 4.8, 6.8):
        sc.torus(P0 + d * t, d, 0.33 * T, 0.07 * T, colour=B, k=0.02, sharp=1.0)
    sc.capsule(P0 + d * 1.0 - u * 0.42 * T, P0 + d * (8.6 if not flare else 6.6) - u * 0.25 * T, 0.07 * T, None, W,
               k=0.02)  # ramrod
    lk = P0 + d * 0.45 + v * 0.3 * T
    sc.box(lk, (0.07, 0.75, 0.26 * T), 0.04, I, axes=(v, d), k=0.03)                                 # lock plate
    sc.chain([lk + v * 0.05 - d * 0.35, lk + v * 0.1 - d * 0.3 + u * 0.45 * T, lk + v * 0.1 - d * 0.05 + u * 0.6 * T],
             [0.11, 0.1, 0.12], I, k=0.03)                                                           # the cock
    sc.box(lk + d * 0.45 + u * 0.32 * T, (0.08, 0.12, 0.2), 0.03, I, axes=(v, d), k=0.02)              # frizzen
    sc.torus(P0 + d * 0.25 - u * 0.62 * T, v, 0.26 * T, 0.07 * T, colour=B, k=0.02, sharp=1.0)          # guard
    if flare:  # a blunderbuss: the barrel swells into a trumpet mouth, open, with a thick lip and a dark bore
        rb = flare * T * 0.62
        a0, mo = m - d * 2.4 + u * 0.1 * T, m + d * 0.15 + u * 0.1 * T
        ts = np.linspace(0, 1, 7)
        pts = [a0 + (mo - a0) * t for t in ts]
        rad = [0.17 * T + (rb - 0.17 * T) * t ** 2.4 for t in ts]
        with sc.dense(1.6):
            sc.chain(pts, rad, B, k=0.04, sharp=1.0, mat="metal", clip=(d, mo), clipk=0.02)
            sc.chain([a0 + (mo - a0) * 0.3] + pts[3:] + [mo + d * 0.5], [0.05] + [max(0.06, r - 0.18) for r in rad[3:]]
                     + [rad[-1] - 0.2], None, op="s", k=0.03)
            sc.torus(mo - d * 0.1, d, rb - 0.1, 0.14, colour=B, k=0.03, sharp=1.0, mat="metal")  # the lip
        sc.torus(a0 + d * 0.3, d, 0.2 * T, 0.07 * T, colour=B, k=0.02, sharp=1.0)  # a band where it swells
        tb = 0.7  # the bore: a dark hole at the bottom of the mouth
        rbore = max(0.1, 0.17 * T + (rb - 0.17 * T) * tb ** 2.4 - 0.2)
        sc.cylinder(a0 + (mo - a0) * tb, d, rbore, 0.12, 0.03, C["BLACK"], k=0.02, sharp=1.0, mat="matte")
    else:
        sc.cylinder(m + u * 0.1 * T, d, 0.21 * T, 0.12, 0.04, B, k=0.02)
    if bayonet:
        sc.torus(m - d * 0.4 + u * 0.1 * T, d, 0.2 * T, 0.07 * T, colour=RUST, k=0.02)
        b0 = m - d * 0.3 - u * 0.25 * T
        sc.capsule(m - d * 0.4 + u * 0.1 * T, b0, 0.08 * T, None, RUST, k=0.02)
        sc.capsule(b0, b0 + d * 4.2, 0.16 * T, 0.03, RUST, k=0.03, noise=(0.02, 8, 0))
    if scope:
        so = P0 + u * 0.75 * T + d * 0.6
        sc.capsule(so - d * 0.4, so + d * 3.8, 0.2 * T, 0.24 * T, B, k=0.03, mat="metal")
        for t in (-0.4, 1.6, 3.8):
            sc.torus(so + d * t, d, 0.24 * T, 0.06 * T, colour=I, k=0.02)
        for t in (0.6, 2.8):
            sc.capsule(so + d * t, P0 + u * 0.2 + d * t, 0.08 * T, None, I, k=0.02)
        sc.point(so + d * (3.8 + 0.25 * T), C["GLASS"])
    return m + u * 0.1 * T + d * (0.2 if flare else 0.1)


def flintlock(sc, grip, g, d, s=PISTOL_S):
    """A long horse pistol in a hand (grip along g, barrel along d), drawn s times bigger about the grip: curved
    wooden butt with a brass pommel, lock and cock, a long barrel with a brass muzzle ring. Returns the muzzle."""
    I, W, B = RUST_DK, C["WOOD"], C["GILT"]
    side = unit(np.cross(d, g))
    with sc.scaled(s, pivot=grip):
        sc.capsule(grip - g * 0.55 - d * 0.25, grip + g * 0.5, 0.22, 0.2, W, k=0.05)
        sc.sphere(grip - g * 0.7 - d * 0.3, 0.27, B, k=0.04)
        top = grip + g * 0.75
        sc.capsule(top - d * 0.3, top + d * 1.7 - g * 0.05, 0.22, 0.16, W, k=0.05)
        sc.capsule(top + d * 0.2 + g * 0.13, top + d * 2.7 + g * 0.13, 0.13, 0.12, I, k=0.03, sharp=1.0)
        sc.cylinder(top + d * 2.65 + g * 0.13, d, 0.17, 0.08, 0.03, B, k=0.02)
        sc.box(top + d * 0.15 + side * 0.18, (0.06, 0.35, 0.16), 0.03, I, axes=(side, d), k=0.02)
        sc.chain([top - d * 0.1 + side * 0.2, top - d * 0.05 + side * 0.22 + g * 0.4,
                  top + d * 0.12 + side * 0.22 + g * 0.5], [0.08, 0.07, 0.09], I, k=0.02)
        sc.torus(grip + g * 0.3 + d * 0.35, side, 0.24, 0.06, colour=B, k=0.02)
    return grip + (top + d * 2.75 + g * 0.13 - grip) * s


def rapier(sc, g, h, face, length=11.5):
    """A long thin duelling blade with a swept hilt: a knuckle-bow and a ring guard in tarnished gilt."""
    c2_sword(sc, g, unit(h), length=length, width=0.3, blade=STEEL, hilt=C["GILT"], grip=C["BLACK"], guard=1.6,
             face=unit(face), thick=0.1)
    h = unit(h)
    w = unit(face - h * np.dot(face, h))
    n = np.cross(h, w)
    sc.chain([g + h * 0.75 + n * 0.1, g + h * 0.2 + n * 0.75, g - h * 0.55 + n * 0.55, g - h * 0.8],
             [0.09, 0.09, 0.09, 0.09], C["GILT"], k=0.02)
    sc.torus(g + h * 1.0, w, 0.45, 0.08, colour=C["GILT"], k=0.02)


def femur_mallet(sc, g, h, ln=3.8, s=1.0):
    """A thighbone held as a mallet: grip at g, the big knuckled end along h."""
    h = unit(h)
    a, b = g - h * 0.9 * s, g + h * ln * s
    sc.capsule(a, b - h * 0.3 * s, 0.22 * s, 0.25 * s, OLD_BONE, k=0.06)
    x, _ = perp_frame(h)
    for e in (-1, 1):
        sc.sphere(b + x * e * 0.22 * s, 0.4 * s, OLD_BONE, k=0.08)
    sc.sphere(a - h * 0.1 * s, 0.38 * s, OLD_BONE, k=0.08)
    return b


def swivel_gun(sc, g, d, s=1.0, col=None):
    """A little bronze swivel cannon in an iron yoke on its post (g: the trunnions): muzzle swell, reinforcing
    rings, a knob at the breech and an iron tiller. Returns the muzzle."""
    col = col or C["BRONZE"]
    d = unit(d)
    u = ortho(d, ZUP)
    v = np.cross(d, u)
    a, m = g - d * 1.4 * s, g + d * 5.2 * s
    sc.capsule(a, m, 0.62 * s, 0.42 * s, col, k=0.08, mat="metal")
    for t in (-1.0, 1.0, 3.0):
        sc.torus(g + d * t * s, d, (0.62 - 0.05 * (t + 1)) * s, 0.1 * s, colour=col, k=0.02, mat="metal")
    sc.cylinder(m, d, 0.58 * s, 0.25 * s, 0.1, col, k=0.05, mat="metal")
    sc.cylinder(m + d * 0.1 * s, d, 0.28 * s, 0.4 * s, 0.03, None, op="s", k=0.03)
    sc.sphere(a - d * 0.55 * s, 0.32 * s, col, k=0.05, mat="metal")
    sc.capsule(a, a - d * 2.6 * s - u * 0.4 * s, 0.14 * s, 0.12 * s, C["IRON"], k=0.03)                # tiller
    for e in (-1, 1):
        sc.capsule(g + v * e * 0.8 * s, g + v * e * 0.8 * s - u * 1.2 * s, 0.15 * s, None, C["IRON"], k=0.03)
        sc.sphere(g + v * e * 0.72 * s, 0.22 * s, C["IRON"], k=0.03)
    sc.capsule(g + v * 0.8 * s - u * 1.2 * s, g - v * 0.8 * s - u * 1.2 * s, 0.17 * s, None, C["IRON"], k=0.03)
    return m + d * 0.35 * s


# ---------------------------------------------------------------- fire and smoke
def fire_gout(sc, tip, d, u, length=6.5, r1=1.8, seed=0):
    """A jet of ordinary fire from a nozzle: a white-yellow core opening into a ragged sheaf of orange tongues that
    curl up and darken at the tips."""
    rng = np.random.default_rng(seed)
    d, u, v = frame(d, u)
    for i in range(6):
        t = i / 5
        p = tip + d * length * 0.6 * t + u * 0.3 * t * t
        sc.sphere(p, 0.25 + (r1 * 0.55 - 0.25) * t, (FLASH_LT, FLASH_LT, FLASH, FLASH, FIRE, FIRE)[i], k=0.25,
                  sharp=0.6, mat="glow", noise=(0.1, 4, 1))
    for j in range(9):
        a = rng.uniform(0, 2 * np.pi)
        o = v * np.cos(a) + u * np.sin(a)
        p0 = tip + d * length * rng.uniform(0.2, 0.5)
        ln = length * rng.uniform(0.45, 0.75)
        pts = [p0, p0 + d * ln * 0.4 + o * r1 * 0.5, p0 + d * ln * 0.75 + o * r1 * 0.8 + u * 0.6,
               p0 + d * ln + o * r1 * 0.7 + u * rng.uniform(1.0, 2.2)]
        r0 = r1 * rng.uniform(0.3, 0.45)
        sc.chain(pts, [r0, r0 * 0.8, r0 * 0.5, 0.06], (FIRE, FIRE_DK, FLASH)[j % 3], k=0.15, sharp=0.6, mat="glow",
                 noise=(0.06, 5, 1))


def smoke_puff(sc, a, d, n=4, r=0.5, seed=0, rise=0.3):
    """A rolling trail of dirty smoke from a along d, swelling and rising."""
    rng = np.random.default_rng(seed)
    d = unit(d)
    pts, rad = [np.asarray(a, float)], [r]
    for i in range(n):
        pts.append(pts[-1] + d * (0.8 + 0.25 * i) + ZUP * rise * i + rng.normal(size=3) * 0.15)
        rad.append(r * (1.1 + 0.3 * i))
    sc.chain(pts, rad, sa.SMOKE, k=0.35, noise=(0.1, 3, 0))
    for p, rr in zip(pts[2:], rad[2:]):
        sc.sphere(p + rng.normal(size=3) * rr * 0.4, rr * 0.7, sa.SMOKE_LT, k=0.3, noise=(0.08, 3, 0))


# ---------------------------------------------------------------- vehicle kit
def iron_railing(sc, a, b, h=2.2, n=None, col=None):
    """A length of wrought-iron cemetery railing from a to b (on the deck): spear-topped bars between two rails."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    col = col or C["IRON"]
    n = n or max(3, int(np.linalg.norm(b - a) / 1.1))
    for t in np.linspace(0, 1, n):
        p = a + (b - a) * t
        sc.capsule(p, p + ZUP * h, 0.14, None, col, k=0.02)
        sc.octa(p + ZUP * (h + 0.25), 0.22, 1.8, col, k=0.02)
    for z in (0.35, h * 0.8):
        sc.capsule(a + ZUP * z, b + ZUP * z, 0.12, None, col, k=0.02)


def headstone(sc, c, n, w=2.0, h=3.0, t=0.45, col=None, seed=0, lean=0.0):
    """A round-topped grave slab standing at c (bottom centre) facing n, a sunk panel on its face, moss at its
    foot. Used as armour plate and as walls."""
    col = col or "#7a7670"
    rng = np.random.default_rng(seed)
    n = unit(n)
    lat = unit(np.cross(ZUP, n))
    up = unit(ZUP - n * lean)
    c = np.asarray(c, float)
    mid = c + up * (h - w) / 2
    sc.box(mid, (w, (h - w) / 2 + 0.05, t), 0.12, col, axes=(lat, up), k=0.06, noise=(0.04, 4, 0))
    sc.cylinder(c + up * (h - w), n, w, t, 0.12, col, k=0.06, noise=(0.04, 4, 0))
    sc.box(c + up * (h - w) * 0.6 + n * t, (w * 0.6, (h - w) * 0.3 + 0.2, 0.08), 0.04, "#55524d",
           axes=(lat, up), k=0.02, op="s")
    for _ in range(3):
        sc.sphere(c + lat * rng.uniform(-w * 0.8, w * 0.8) + up * rng.uniform(0.1, 0.6) + n * t * 0.8,
                  rng.uniform(0.25, 0.4), "#4e5a30", k=0.1)


def carriage_lamp(sc, c, d, s=1.0):
    """A funeral-carriage lamp: a square brass-framed lantern with warm glass, a little roof and a bracket."""
    d = unit(d)
    x = unit(np.cross(ZUP, d))
    c = np.asarray(c, float)
    sc.box(c, (0.55 * s, 0.55 * s, 0.75 * s), 0.08, K["GHOST"], axes=(x, d), k=0.03, mat="glow")
    for ex in (-1, 1):
        for ey in (-1, 1):
            sc.capsule(c + (x * ex + d * ey) * 0.58 * s - ZUP * 0.8 * s, c + (x * ex + d * ey) * 0.58 * s + ZUP * 0.8 * s,
                       0.09 * s, None, C["GILT"], k=0.02)
    sc.box(c + ZUP * 0.85 * s, (0.7 * s, 0.7 * s, 0.12 * s), 0.05, C["GILT"], axes=(x, d), k=0.03)
    sc.capsule(c + ZUP * 0.9 * s, c + ZUP * 1.5 * s, 0.35 * s, 0.08 * s, C["BLACK"], k=0.05)
    sc.box(c - ZUP * 0.85 * s, (0.62 * s, 0.62 * s, 0.1 * s), 0.05, C["GILT"], axes=(x, d), k=0.03)


def shroud_drape(sc, c, lat, n, w, h, col=None, seed=0):
    """A rotted burial shroud hung over a flank from a brass rail: ragged hem, a torn hole."""
    lat, n = unit(lat), unit(n)
    rng = np.random.default_rng(seed)
    col = col or C["SHROUD"]
    c = np.asarray(c, float)
    sc.box(c, (w, h, 0.14), 0.1, col, axes=(lat, ZUP), k=0.3, noise=(0.05, 3, 0))
    for x in np.linspace(-w + 0.5, w - 0.5, 5):
        p = c + lat * x - ZUP * (h - 0.3)
        sc.capsule(p, p - ZUP * rng.uniform(0.9, 1.8), 0.45, 0.08, col, k=0.25)
    sc.capsule(c + ZUP * h - lat * w, c + ZUP * h + lat * w, 0.22, None, C["GILT"], k=0.04)
    sc.sphere(c + lat * w * 0.3 - ZUP * h * 0.2, 0.55, None, op="s", k=0.1)


# ================================================================ the host
# ---------------------------------------------------------------- arcanist: the scholar
def skel_arcanist(sc):
    """A dead scholar who never stopped reading: a moth-eaten academic gown hanging open off the ribs, round
    spectacles on the empty sockets and a candle stub stuck to his cranium with its own wax. An open grimoire on
    one bony palm, its pages ruled with faded ink; the other hand thrust up with a quill to make a point. Quills and
    a scroll case at the rope belt."""
    f, H = dead(sc, 43, STRIDE, stone=(5.8, 5.0, -0.4, 4.6), drop=1.0, lean=0.05, twist=-0.25, head_turn=0.3,
                head_tilt=0.15, roll=0.1, candle=(-6.4, -4.2))
    GOWN = C["PLUM"]
    cloak(sc, f, GOWN, z0=5.2, r0=3.9, seed=43, tatters=6, sweep=1.8)
    mantle(sc, f, GOWN, thick=0.24, noise=(0.05, 4, 0))
    q, bk = back_of(sc, f, 0, 22.4, off=0.2)
    hx = unit(rot(f, (1, 0, 0)))
    sc.ellipsoid(q + bk * 0.25 - ZUP * 0.4, (1.9, 0.55, 1.2), GOWN, axes=(hx, bk), k=0.35, noise=(0.04, 5, 0))  # hood down
    sc.ellipsoid(q + bk * 0.55 - ZUP * 0.5, (1.4, 0.2, 0.8), C["CRIMSON"], axes=(hx, bk), k=0.2)  # its lining
    c = rag_belt(sc, f, C["BROWN"], front=(), back=(), knot=True, seed=43)
    for i, x in enumerate((-1.2, -0.9)):  # quills
        p = c + rot(f, (x, -0.9, 0.0))
        sc.capsule(p - ZUP * 0.3, p + rot(f, (-0.3 - 0.2 * i, -0.3, 2.2)), 0.1, 0.06, C["FEATHER"], k=0.02)
        sc.ellipsoid(p + rot(f, (-0.3 - 0.2 * i, -0.3, 1.9)), (0.25, 0.08, 0.7), C["FEATHER"], k=0.03)
    sco = c + rot(f, (1.7, 0.2, -1.4))
    sc.capsule(sco - ZUP * 1.1, sco + ZUP * 1.1, 0.42, None, C["LEATHER"], k=0.08)
    sc.cylinder(sco + ZUP * 1.15, ZUP, 0.46, 0.15, 0.05, C["GILT"], k=0.02)
    hd = unit(rot(f, (0.1, -1, 0.05)))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.6, -6.6, 0.8)), hd, rot(f, (0, 0, -1)), "open",
               pole=(-1, 0.3, -0.6))
    bp = f.J["shoulderL"] + rot(f, (-0.4, -4.4, -3.2))
    place_hand(f, L, bp, rot(f, (-0.5, -1, 0)), (0, 0, 1), "open", pole=(1, 0.3, -0.8))
    sleeves(f, GOWN, to=0.72, thick=0.32, flare=0.7)
    spectacles(sc, H)
    skull_candle(sc, H)
    g = f.J["gripL"] + np.array([0, 0, 0.45])
    ex = unit(rot(f, (1, 0, 0)))
    fy = unit(rot(f, (0, -1, 0)))
    for e in (-1, 1):  # two open leaves rising into a V from the spine
        n = unit(np.array([0, 0, 1.0]) - ex * e * 0.3 + fy * 0.25)
        lat = unit(ex * e + np.array([0, 0, 0.3]))
        cc = g + lat * 1.25
        sc.box(cc, (1.25, 1.65, 0.1), 0.06, C["LEATHER"], axes=(lat, fy), k=0.04)
        sc.box(cc + n * 0.22, (1.15, 1.55, 0.14), 0.05, C["PAPER"], axes=(lat, fy), k=0.03)
        for i in range(3):
            a = cc + n * 0.38 + fy * (0.9 - 0.7 * i) - lat * 0.7
            sc.capsule(a, a + lat * (1.2 - 0.25 * i), 0.07, None, "#3a2a1e", k=0.01)  # lines of faded ink
    sc.capsule(g - fy * 1.65, g + fy * 1.65, 0.25, None, C["LEATHER"], k=0.04)
    wr = f.J["gripR"]  # a quill held up to make a point
    sc.capsule(wr - hd * 0.4, wr + hd * 3.0, 0.1, 0.04, C["FEATHER"], k=0.02)
    sc.ellipsoid(wr + hd * 2.0, (0.35, 1.1, 0.06), C["FEATHER"], axes=(unit(np.cross(hd, (0, 0, 1))), hd), k=0.03,
                 noise=(0.04, 8, 1))
    return f


# ---------------------------------------------------------------- bard: the ribcage xylophone
def skel_bard(sc):
    """No lungs, so no horn: a dead fiddler sawing away at an old violin tucked under his jawbone, the bow drawn
    across the strings, the skull cocked to listen. A floppy feathered cap, a puffed and slashed sleeve rag, a
    lute with snapped strings slung on his back for later."""
    f, H = dead(sc, 45, BRACED, rocks=[(6.4, 5.0, 1.3, 1.0, 0.5)], drop=0.8, lean=0.16, twist=-0.2,
                head_tilt=0.42, head_turn=0.3, roll=0.28, candle=(-6.2, -4.6))
    # the lute on his back, neck up past the right shoulder, on a strap across the ribs
    q, bk = back_of(sc, f, 0.0, 19.0, off=0.0)
    up = unit(rot(f, (-0.35, 0.0, 1)))
    lx = unit(np.cross(up, bk))
    body = q + bk * 0.45
    sc.ellipsoid(body, (1.55, 2.0, 0.75), C["WOOD"], axes=(lx, up), k=0.2)
    sc.cylinder(body + bk * 0.72 + up * 0.3, bk, 0.42, 0.1, 0.03, None, op="s", k=0.03)  # sound hole
    nk0, nk1 = body + up * 1.8, body + up * 6.2
    sc.capsule(nk0, nk1, 0.3, 0.24, C["WOOD"], k=0.05)
    sc.box(nk1 + up * 0.6 - bk * 0.4, (0.32, 0.8, 0.18), 0.06, C["WOOD"], axes=(lx, unit(up - bk * 0.7)), k=0.04)
    for e in (-0.15, 0.15):  # snapped strings curling off the neck
        a = nk1 + lx * e + bk * 0.3
        sc.chain([a, a + bk * 0.5 + lx * e * 3 - up * 0.4, a + bk * 0.2 + lx * e * 5 - up * 1.0], [0.1, 0.1, 0.1],
                 C["FEATHER"], k=0.02)
    bandolier(sc, f, C["LEATHER"], z=21.0, flip=True)
    rag_belt(sc, f, C["OCHRE"], front=(-0.5, 0.5), back=(-0.3, 0.6), seed=45, length=3.8)
    # the violin: its chin end on the left collarbone, the neck out to the left hand
    fw = tfront(f, 22.6)
    cb = onto(sc, f.t(1.3, -6, 22.9), fw, off=0.1)
    vd = unit(rot(f, (0.8, -0.85, 0.1)))
    n = ortho(vd, unit(ZUP + fw * 0.3))
    w = unit(np.cross(n, vd))
    VAR, VAR_DK = "#8a4a22", "#3a2416"
    sc.ellipsoid(cb + vd * 1.15, (1.1, 1.0, 0.36), VAR, axes=(w, vd), k=0.25, sharp=0.95)   # lower bout
    sc.ellipsoid(cb + vd * 2.55, (0.9, 0.8, 0.34), VAR, axes=(w, vd), k=0.25, sharp=0.95)   # upper bout
    sc.ellipsoid(cb + vd * 1.85, (0.7, 0.6, 0.34), VAR, axes=(w, vd), k=0.25, sharp=0.95)   # waist
    sc.box(cb + vd * 0.25 + n * 0.3, (0.45, 0.35, 0.12), 0.08, VAR_DK, axes=(w, vd), k=0.05)  # chin rest
    sc.box(cb + vd * 1.5 + n * 0.45, (0.4, 0.06, 0.18), 0.03, "#c8b48a", axes=(w, vd), k=0.02)  # bridge
    sc.capsule(cb + vd * 2.0 + n * 0.38, cb + vd * 5.0 + n * 0.3, 0.16, 0.13, VAR_DK, k=0.04)  # fingerboard
    sc.capsule(cb + vd * 3.2, cb + vd * 5.2, 0.17, 0.15, VAR, k=0.04)                          # neck
    sc.box(cb + vd * 5.6 + n * 0.1, (0.2, 0.45, 0.22), 0.06, VAR, axes=(w, vd), k=0.04)        # pegbox
    sc.torus(cb + vd * 6.15 + n * 0.1, w, 0.24, 0.1, colour=VAR, k=0.03)                        # scroll
    for e in (-1, 1):
        sc.capsule(cb + vd * 5.5 + n * 0.1 + w * e * 0.2, cb + vd * 5.5 + n * 0.1 + w * e * 0.5, 0.07, None, VAR_DK,
                   k=0.02)  # pegs
    for e in (-1, 1):  # f-holes
        sc.capsule(cb + vd * 1.55 + w * e * 0.4 + n * 0.32, cb + vd * 2.05 + w * e * 0.38 + n * 0.32, 0.05, None,
                   None, op="s", k=0.01)
    grip_on(f, L, cb + vd * 4.6 - n * 0.05, vd, n, pole=(1, 0.3, -0.8))
    # the bow drawn across the strings by the right hand
    ct = cb + vd * 1.75 + n * 0.55
    bd = unit(-w * 0.95 + vd * 0.25)
    G = ct + bd * 2.6
    grip_on(f, R, G, -bd, n, pole=(-1, 0.3, -0.8))
    g = f.J["gripR"]
    a0, a1 = g + bd * 0.5, g - bd * 7.2
    sc.chain([a0, (a0 + a1) / 2 + n * 0.25, a1], [0.1, 0.09, 0.07], VAR_DK, k=0.03)              # the stick
    sc.capsule(a0 - bd * 0.25 - n * 0.2, a1 + bd * 0.1 - n * 0.05, 0.05, None, C["FEATHER"], k=0.02)  # the hair
    sc.box(g - n * 0.2, (0.15, 0.3, 0.18), 0.04, VAR_DK, axes=(n, -bd), k=0.03)                 # frog
    sleeves(f, C["CRIMSON"], sides=(L,), to=0.4, thick=0.34, noise=(0.05, 5, 0))
    sh, el = f.J["shoulderL"], f.J["elbowL"]
    for t in (0.22, 0.4):  # slashes in the puff showing a lining
        sc.torus(sh + (el - sh) * t, el - sh, 1.05, 0.14, colour=C["OCHRE"], k=0.04)
    beret(sc, H, C["NAVY"], band=C["OCHRE"], plume="#3e6a4a", side=1)
    return f


# ---------------------------------------------------------------- sword and pistol: the cavalier
def skel_sword_pistol(sc):
    """A dead cavalier charging: rapier raised high to cut, a long flintlock horse pistol punched out and firing; a
    plumed broad hat with the brim pinned up, a lace falling collar over the collarbones, a crimson doublet front
    and a cape flying off one shoulder, tall cuffed boots on the shin bones."""
    f, H = dead(sc, 40, LUNGE, stone=(5.6, 5.2, -0.4, 4.4), drop=1.6, lean=0.22, twist=0.4, head_turn=-0.35,
                head_tilt=-0.05, candle=(-6.2, 4.6))
    vest(sc, f, C["CRIMSON"], buttons=C["GILT"])
    cloak(sc, f, C["NAVY"], z0=9.0, r0=3.3, seed=40, tatters=5, sweep=3.0)
    mantle(sc, f, C["NAVY"], thick=0.22, noise=(0.04, 5, 0))
    nk = f.J["neck"]
    sc.ellipsoid(nk + rot(f, (0, -0.25, -0.75)), (2.1, 1.7, 0.2), C["LINEN"],
                 axes=(unit(rot(f, (1, 0, 0))), unit(rot(f, (0, 1, 0.4)))), k=0.1, noise=(0.03, 8, 0))  # collar
    bandolier(sc, f, C["LEATHER"], z=21.2)
    rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(), knot=False)
    hs = unit(rot(f, (0.3, 0.55, 0.75)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (0.2, 0.4, 4.4)), hs, rot(f, (1, 0, 0)), pole=(-1, 0.5, 0.2))
    ad = unit(rot(f, (0.0, -1, 0.05)))
    gax = pistol_hand(f, L, f.J["shoulderL"] + rot(f, (0.3, -5.8, 0.4)), ad, pole=(1, 0.3, -0.6))
    rapier(sc, f.J["gripR"], hs, rot(f, (0, -1, 0)))
    m = flintlock(sc, f.J["gripL"], gax, ad)
    ghost_flash(sc, m, ad, seed=40, s=0.9)
    sleeves(f, C["CRIMSON"], to=0.8, thick=0.34, cuff=C["LINEN"])
    boots(sc, f, C["LEATHER_DK"], top=0.92, cuff=C["LEATHER"])
    wide_hat(sc, H, C["BLACK"], brim=2.7, band=C["GILT"], cock=0.28, plume=C["CRIMSON"])
    return f


# ---------------------------------------------------------------- bearer: the bone totem
def skel_bearer(sc):
    """An old barrow-king's bearer from before iron, carrying the host's totem: a tall pole held two-handed, two
    skulls threaded on it, a thighbone crossbar trailing rag streamers and strings of finger-bone charms, a stag's
    skull with its antlers at the top. Fur over the shoulders, a bronze torc and arm-rings, a ragged hide kilt."""
    f, H = dead(sc, 47, STRIDE, stone=(6.0, 4.8, -0.3, 4.2), drop=1.0, lean=0.08, twist=0.25, head_turn=-0.3,
                head_tilt=-0.2, candle=(-6.4, -4.0))
    rng = np.random.default_rng(47)
    cloak(sc, f, C["FUR"], z0=13.5, r0=3.3, seed=47, tatters=4, sweep=1.0)
    mantle(sc, f, C["FUR"], thick=0.34, noise=(0.04, 10, 0))
    nk = f.J["neck"] + rot(f, (0, -0.15, -0.55))
    sc.torus(nk, unit(rot(f, (0, 0.3, 1))), 1.25, 0.22, Rv=1.1, colour=C["BRONZE"], k=0.04, mat="metal",
             clip=(unit(rot(f, (0, 1, -0.2))), nk + rot(f, (0, 0.6, 0))), clipk=0.03)
    for s_ in (-1, 1):  # torc terminals
        sc.sphere(nk + rot(f, (s_ * 0.55, -1.0, 0.05)), 0.3, C["BRONZE"], k=0.03, mat="metal")
    rag_belt(sc, f, C["BROWN"], front=(-0.7, 0.0, 0.7), back=(-0.5, 0.5), seed=47, length=4.4)
    h = unit(rot(f, (-0.06, 0.05, 1)))
    A = f.J["shoulderR"] + rot(f, (-0.6, -2.6, -3.4))
    grip_on(f, R, A, h, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.6))
    gR = f.J["gripR"]
    grip_on(f, L, gR + h * 5.6 + rot(f, (0, -0.1, 0)), h, rot(f, (1, 0, 0)), pole=(1, 0.2, -0.6))
    for sd in (R, L):  # bronze arm-rings
        sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
        for t in (0.55, 0.68):
            sc.torus(sh + (el - sh) * t, el - sh, 0.42, 0.13, colour=C["BRONZE"], k=0.03, mat="metal")
    bot = gR - h * ((gR[2] - 3.3) / h[2])
    tp = gR + h * ((45.0 - gR[2]) / h[2])
    sc.capsule(bot, tp, 0.36, 0.3, C["WOOD"], k=0.04, noise=(0.02, 7, 1))
    fw = unit(rot(f, (0, -1, 0)))
    ex = unit(np.cross(h, fw))
    for z, sz, yaw in ((35.5, 1.05, 0.0), (41.0, 0.85, 0.5)):  # skulls threaded on the pole
        cz = gR + h * ((z - gR[2]) / h[2])
        Fz = Frame(cz, unit(fw * np.cos(yaw) + ex * np.sin(yaw)), h, sz)
        with sc.dense(1.4):
            bone_skull(sc, Fz, OLD_BONE)
        for x in (-1, 1):
            sc.sphere(Fz(x * 0.36, 0.7, 0.04), 0.2 * sz, EYE, k=0.02, mat="matte")
    cb = gR + h * ((38.4 - gR[2]) / h[2])  # thighbone crossbar, lashed on
    W = 4.2
    sc.capsule(cb - ex * W, cb + ex * W, 0.3, 0.3, OLD_BONE, k=0.06)
    for e in (-1, 1):
        for o in (-1, 1):
            sc.sphere(cb + ex * e * W + fw * o * 0.25, 0.42, OLD_BONE, k=0.08)
    sc.torus(cb, unit(ex + h), 0.5, 0.14, colour=C["LEATHER"], k=0.03)
    with sc.tag("banner"):  # rag streamers off the crossbar: what is left of an old banner
        for i, x in enumerate(np.linspace(-W + 0.6, W - 0.6, 6)):
            a = cb + ex * x + fw * 0.1
            ln = rng.uniform(3.5, 6.5)
            pts = [a + ex * 0.2 * np.sin(t * 5 + i) * t * 2 - ZUP * ln * t + fw * 0.4 * t * t for t in np.linspace(0, 1, 5)]
            flat_strip(sc, pts, rng.uniform(0.3, 0.5), (C["CRIMSON"], C["SHROUD"], C["OCHRE"])[i % 3], up=fw)
    for e in (-1, 1):  # strings of finger bones
        a = cb + ex * e * (W - 0.2)
        pts = [a + ZUP * -0.3 - ZUP * 0.55 * i + ex * e * 0.1 * i for i in range(6)]
        for p0, p1 in zip(pts, pts[1:]):
            sc.capsule(p0, p1, 0.11, None, C["LEATHER_DK"], k=0.02)
        for p in pts[1::2]:
            sc.capsule(p - ZUP * 0.1, p - ZUP * 0.55 + fw * 0.1, 0.15, 0.12, OLD_BONE, k=0.03)
    beast_skull(sc, tp + h * 0.7, unit(fw * 0.9 + ZUP * 0.1), h, s=1.15)
    for z in (30.0, 44.0):  # feather and rag knots tied on
        p = gR + h * ((z - gR[2]) / h[2])
        sc.torus(p, h, 0.42, 0.15, colour=C["CRIMSON"], k=0.03)
        sc.chain([p + ex * 0.4, p + ex * 0.8 - ZUP * 1.2, p + ex * 0.7 - ZUP * 2.2], [0.2, 0.25, 0.08], C["FEATHER"],
                 k=0.08, noise=(0.03, 9, 1))
    with sc.dense(1.2):  # ochre hand-print daubed on the brow
        with sc.tag("warpaint"):
            for x, z in ((-0.25, 0.9), (0.0, 1.05), (0.25, 0.9), (0.0, 0.6)):
                sc.daub([H.p(x, -4, z), H.p(x * 0.6, -4, z - 0.3)], -H.fw, C["OCHRE"], width=0.2, spacing=0.05,
                        reach=5)
    return f


# ---------------------------------------------------------------- flamer: the blacksmith
def skel_flamer(sc):
    """A dead blacksmith braced into a roaring jet of fire from a forge-bellows fire-thrower at the hip: an iron
    pipe on a pleated leather bellows, fed by a hose from a cauldron of live coals on his back. A scorched
    leather apron over the ribs, a sooty kerchief, tongs hanging off the belt."""
    f, H = dead(sc, 48, BRACED, rocks=[(-6.4, 5.0, 1.3, 1.0, 0.5)], drop=1.0, lean=0.1, twist=-0.4,
                head_tilt=0.05, candle=(6.4, 4.4))
    AP = C["LEATHER"]
    top_, bot_ = onto(sc, f.t(0, -6, 22.4), tfront(f, 22.4), off=0.2), f.t(0, -1.6, 11.2)
    ex = unit(rot(f, (1, 0, 0)))
    sc.box((top_ + bot_) / 2, (1.85, np.linalg.norm(top_ - bot_) / 2, 0.13), 0.1, AP, axes=(ex, unit(top_ - bot_)),
           k=0.12, noise=(0.04, 4, 0))
    for s_ in (-1, 1):
        sc.capsule(top_ + ex * s_ * 1.4, f.J["neck"] + rot(f, (s_ * 0.3, 0.1, -0.2)), 0.14, None, C["LEATHER_DK"],
                   k=0.05)
    with sc.detail(0.1):  # scorch marks
        for x, z in ((-0.7, 15.0), (0.6, 13.2), (0.2, 18.4)):
            q = onto(sc, f.t(x, -6, z), tfront(f, z), reach=8)
            sc.ellipsoid(q, (0.5, 0.4, 0.05), C["SOOT"], axes=(ex, (0, 0, 1)), k=0.02)
    c = rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(), knot=False)
    tg = c + rot(f, (-1.7, -0.3, -0.4))  # tongs
    for e in (-0.15, 0.15):
        sc.chain([tg, tg + rot(f, (e - 0.2, -0.2, -2.0)), tg + rot(f, (e * 3 - 0.2, -0.5, -3.4))], [0.12, 0.12, 0.1],
                 C["IRON"], k=0.03)
    # the cauldron of coals on his back
    q, bk = back_of(sc, f, 0, 20.6, off=0.1)
    ub = unit(f.t(0, 0, 26) - f.t(0, 0, 18))
    cc = q + bk * 1.6 - ub * 0.4
    sc.ellipsoid(cc, (1.6, 1.4, 1.5), C["IRON"], axes=(ex, bk), k=0.1, sharp=0.95,
                 clip=(ub, cc + ub * 0.7), noise=(0.03, 6, 0))
    sc.torus(cc + ub * 0.7, ub, 1.5, 0.18, Rv=1.3, u=ex, colour=C["IRON"], k=0.04)
    rng = np.random.default_rng(48)
    for _ in range(7):  # coals, a couple of them glowing
        p = cc + ub * 0.65 + ex * rng.uniform(-0.9, 0.9) + bk * rng.uniform(-0.8, 0.8)
        sc.sphere(p, rng.uniform(0.3, 0.45), C["SOOT"], k=0.1)
    for _ in range(4):
        p = cc + ub * 0.85 + ex * rng.uniform(-0.7, 0.7) + bk * rng.uniform(-0.6, 0.6)
        sc.sphere(p, 0.22, FIRE, k=0.05, mat="glow")
    for e in (-1, 1):
        sh = f.J["shoulder" + (R if e < 0 else L)]
        fr = onto(sc, f.t(e * 1.3, -6, 20.0), tfront(f, 20.0), off=0.1)
        sc.chain([cc + ex * e * 1.0 + ub * 0.5, sh + np.array([0, 0, 0.8]) + bk * 0.2, fr], [0.18] * 3,
                 C["LEATHER_DK"], k=0.05)
    # the fire-thrower
    d = unit(rot(f, (0.15, -1, -0.05)))
    u = np.array([0, 0, 1.0])
    P0 = f.J["shoulderR"] + rot(f, (1.0, -3.6, -3.2))
    hold(f, P0, d, u, left=False, poleR=(-1, 0.5, -0.5))
    dd, uu, vv = frame(d, u)
    hp = P0 + dd * 3.0 - uu * 1.15
    place_hand(f, L, hp, dd, np.cross(dd, uu), pole=(0.6, -0.3, -1))
    G = P0 - unit(uu - dd * 0.25) * 0.85
    sc.capsule(G - uu * 0.5, P0 + dd * 0.2, 0.26, 0.26, C["WOOD"], k=0.05)
    sc.capsule(G, G - dd * 2.2 - uu * 0.2, 0.3, 0.32, C["WOOD"], k=0.06)  # stock under the arm
    bl = P0 + dd * 1.3 - uu * 0.1  # pleated bellows
    for t in np.linspace(-0.9, 0.9, 4):
        sc.ellipsoid(bl + dd * t, (0.85 - 0.12 * abs(t), 0.32, 0.75 - 0.1 * abs(t)), C["LEATHER"], axes=(vv, dd),
                     k=0.15)
    for e in (-1, 1):
        sc.box(bl + uu * e * 0.78, (0.85, 1.25, 0.08), 0.05, C["WOOD"], axes=(vv, dd), k=0.03)
    sc.capsule(hp - uu * -0.9, hp - uu * 0.6, 0.24, 0.24, C["WOOD"], k=0.04)  # fore handle
    sc.capsule(P0 + dd * 2.2, P0 + dd * 6.7, 0.34, 0.26, C["IRON"], k=0.04)
    for t in (3.0, 4.6, 6.2):
        sc.torus(P0 + dd * t, dd, 0.33, 0.08, colour=RUST_DK, k=0.02)
    sc.cylinder(P0 + dd * 6.75, dd, 0.42, 0.15, 0.05, C["IRON"], k=0.03)
    sc.chain([P0 - dd * 0.4 - uu * 0.3, P0 - dd * 1.6 + vv * 1.6 - uu * 1.0, f.t(1.8, 2.6, 17.0), cc - ub * 1.2],
             [0.24] * 4, C["LEATHER_DK"], k=0.1, noise=(0.03, 10, 2))  # hose to the cauldron
    fire_gout(sc, P0 + dd * 6.9, dd, uu, length=7.5, r1=2.0, seed=48)
    kerchief(sc, H, C["SOOT"])
    for sd in (R, L):
        wraps(sc, f, sd, C["LEATHER"], t=(0.75, 0.9))
    return f


# ---------------------------------------------------------------- vehicles
def skel_apc_v(sc, crewed=False):
    """The bone-carriage: a giant ribcage for a hull over a coffin-wood tub on six iron-shod carriage wheels, a
    spine of vertebrae down the roof, a skull prow over a ram of grave slabs, burial shrouds hung on the flanks,
    brass funeral-carriage lamps, a bronze swivel gun on the roof behind a coffin lid, and smoking stacks."""
    from skelarmy import (SKS, sv_materials, skull_prow, bone_rail, plank_seams, ghost_stack)
    from vehicles import tyre, wheel_z, running_gear, body_box, aim, ground_cut
    from characters2 import _beast_fig
    S = SKS
    sv_materials(sc)
    host_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.0, 2.4
    WY = (-10.5, 0.0, 10.5)
    for x in (-7.0, 7.0):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True)
    running_gear(sc, 6.0, WY, wheel_z(r), 4.6, S)
    body_box(sc, (0, 0.5, 6.0), (5.8, 14.0, 2.2), 0.25, A, k=0.12, noise=(0.03, 4, 0))
    for s in (-1, 1):
        plank_seams(sc, (s * 5.85, -13.0, 6.0), (s * 5.85, 14.0, 6.0), (0, 0, 1), 3, 1.3)
    sp = [np.array([0, y, 16.0 - 0.012 * y * y]) for y in np.linspace(-11.0, 13.0, 13)]
    sc.chain(sp, [0.75] * len(sp), BONE, k=0.2)
    for p in sp:
        sc.sphere(p, 1.0, BONE, k=0.15)
        sc.capsule(p, p + np.array([0, 0.6, 1.4]), 0.35, 0.18, BONE, k=0.08)
    for i, y in enumerate(np.linspace(-9.0, 11.0, 8)):
        top = np.array([0, y, 16.0 - 0.012 * y * y])
        for s in (-1, 1):
            if crewed and i == 6 and s < 0:  # a rib prised out of the roof: the captain's hatch
                continue
            pts = [top, top + np.array([s * 3.6, 0.6, -0.2]), np.array([s * 6.4, y + 1.2, 12.0]),
                   np.array([s * 6.2, y + 1.6, 8.0])]
            sc.chain(pts, [0.55, 0.5, 0.45, 0.5], BONE, k=0.15)
    sc.box((0, -14.8, 6.4), (5.2, 2.2, 2.0), 0.3, D, k=0.1)
    skull_prow(sc, (0, -16.6, 10.4), (0, -1, 0.1), ZUP, s=3.0)
    sc.chain([sp[0], np.array([0, -13.4, 13.6]), np.array([0, -15.0, 12.0])], [0.75, 0.75, 0.75], BONE, k=0.2)
    sc.capsule((0, -15.0, 8.0), (0, -16.0, 9.6), 1.0, 0.8, BONE, k=0.2)  # the skull sits on the nose
    for i, x in enumerate((-3.4, 0.0, 3.4)):  # a ram of grave slabs leaning forward
        headstone(sc, (x, -16.4, 3.0), (0, -1, 0.0), w=1.5, h=4.4 + 0.6 * (i == 1), t=0.5, seed=60 + i, lean=0.35)
    for s in (-1, 1):
        carriage_lamp(sc, (s * 4.9, -14.6, 9.4), (0, -1, 0), s=1.1)
        sc.capsule((s * 4.9, -14.6, 8.3), (s * 4.9, -14.2, 7.6), 0.2, None, S["metal"], k=0.03)
        shroud_drape(sc, np.array([s * 6.25, -3.0, 6.0]), (0, 1, 0), (s, 0, 0), 3.0, 1.6, seed=32 + s)
        shroud_drape(sc, np.array([s * 6.25, 7.0, 6.2]), (0, 1, 0), (s, 0, 0), 2.2, 1.3, col=C["SHROUD_DK"], seed=36 + s)
        ghost_stack(sc, (s * 4.6, 14.4, 8.0), 4.2, 0.5, lean=(s * 0.1, 0.35, 1), seed=34 + s)
    cu = np.array((1.2, 4.0, 8.2))
    sc.cylinder(cu, ZUP, 1.8, 0.8, 0.2, D, k=0.08)
    d = aim(0.15, 0.06)
    g = cu + ZUP * 3.0
    sc.capsule(cu, g - ZUP * 1.2, 0.42, 0.38, S["metal"], k=0.05)
    swivel_gun(sc, g, d, s=1.2)
    sh = g + d * 2.8 - ZUP * 0.6
    coffin_shape(sc, sh, -d, ZUP, 1.9, 0.25, D)
    sc.capsule(sh - ZUP * 1.0, g - ZUP * 1.0, 0.18, None, S["metal"], k=0.03)
    if crewed:
        # the driver up front on a coachman's box ahead of the first rib, his shins down into the prow box
        DX = 2.8
        sc.box((DX, -10.9, 9.05), (1.5, 1.0, 0.85), 0.15, D, k=0.06)
        sc.box((DX, -10.85, 10.1), (1.4, 0.95, 0.2), 0.18, C["LEATHER_DK"], k=0.08)
        sc.box((DX, -10.0, 10.75), (1.45, 0.16, 0.9), 0.12, D, k=0.06)  # backrest, standing on the box
        W = np.array([DX, -13.7, 11.3])
        sc.capsule((DX, -15.2, 8.2), W - np.array([0, -0.2, 0.2]), 0.16, None, C["IRON"], k=0.03)
        sc.torus(W, unit((0, -0.6, 1)), 0.9, 0.15, colour=C["WOOD"], k=0.03)
        driver(sc, (DX, -11.1, 9.05), W, look="miner", seed=74)
        # the captain kneeling on the deck, head and shoulders up through the gap, a spyglass to one eye
        captain(sc, np.array([-3.3, 9.5, 8.2]), seed=75)
    ground_cut(sc)
    return _beast_fig({"head": g})


def mail(sc, f, col=None, z=(16.2, 23.4), tear=True):
    """A rusty mail shirt over the ribs, open at the neck, its hem ragged and torn up one side."""
    col = col or C["MAIL"]
    ax = (unit(rot(f, (1, 0, 0))), unit(rot(f, (0, 1, 0))))
    c = f.t(0, 0.2, (z[0] + z[1]) / 2 + 0.4)
    clip2 = (unit(rot(f, (0.6, -0.3, -1))), f.t(0.8, 0, z[0] + 1.0)) if tear else ((0, 0, -1), f.t(0, 0, z[0]))
    sc.ellipsoid(c, (2.55, 1.95, (z[1] - z[0]) / 2 + 0.9), col, axes=ax, shell=0.14, k=0.15, sharp=0.95,
                 clip=((0, 0, 1), f.t(0, 0, z[1])), clip2=clip2, clipk=0.05, noise=(0.05, 14, 0))


def tabard(sc, f, col, z=(23.2, 12.6), w=1.35, back=False):
    """A cloth panel hanging off the collarbones (surcoat, scapular, tabard)."""
    y = 1.3 if back else -1.25
    top, bot = f.t(0, y, z[0]), f.t(0, y - (0.25 if not back else -0.25), z[1])
    sc.box((top + bot) / 2, (w, np.linalg.norm(top - bot) / 2, 0.13), 0.06, col,
           axes=(rot(f, (1, 0, 0)), unit(top - bot)), k=0.15, noise=(0.05, 4, 0))
    return top, bot


def coffin_pack(sc, c, ex, ey, s=1.0):
    """A small coffin worn on the back as a box (ex across, ey out from the back)."""
    ez = np.cross(ex, ey)
    coffin_shape(sc, c - ey * 0.6 * s, ey, ez, 2.4 * s, 1.3 * s, C["WOOD"], noise=(0.03, 6, 1))
    return ez


# ---------------------------------------------------------------- sergeant: the grave-captain
def skel_sergeant(sc):
    """The grave-captain: a dead privateer half turned to wave the host on, a heavy cutlass carried low in one
    fist. A battered tricorn with tarnished lace, a navy frock coat gone to rags with deep ochre cuffs, a crimson
    sash, a baldric, and one gold tooth still in the grin."""
    f, H = dead(sc, 32, STRIDE, rocks=[(6.6, 4.8, 1.3, 1.0, 0.5)], drop=1.0, lean=0.12, twist=0.45, head_turn=0.7,
                head_tilt=-0.1, candle=(-6.2, -4.4))
    vest(sc, f, C["OCHRE"], buttons=C["GILT"])
    cloak(sc, f, C["NAVY"], z0=7.0, r0=3.8, seed=32, tatters=6, sweep=1.4)
    mantle(sc, f, C["NAVY"], thick=0.22, noise=(0.04, 5, 0))
    rag_belt(sc, f, C["CRIMSON"], front=(0.6,), back=(), seed=32, knot=True, length=3.8)
    bandolier(sc, f, C["LEATHER"], z=21.0)
    h = unit(rot(f, (-0.15, -0.6, -0.75)))
    G = f.J["shoulderR"] + rot(f, (-0.9, -1.6, -4.6))
    grip_on(f, R, G, h, rot(f, (1, 0, 0.2)), pole=(-1, 0.4, -0.6))
    c2_sword(sc, f.J["gripR"], h, length=7.2, width=0.8, blade=STEEL, hilt=C["GILT"], grip=C["BLACK"], guard=1.8,
             curved=0.1, face=rot(f, (1, 0, 0)), thick=0.15)
    g = f.J["gripR"]
    sc.chain([g + h * 0.75, g + h * 0.2 + rot(f, (-0.75, 0, 0)), g - h * 0.75], [0.11, 0.11, 0.11], C["GILT"], k=0.02)
    place_hand(f, L, f.J["shoulderL"] + rot(f, (2.4, 1.6, 3.4)), rot(f, (0.4, 0.6, 1)), rot(f, (0, -1, 0.2)), "open",
               pole=(1, -0.3, -0.6))
    sleeves(f, C["NAVY"], to=0.8, thick=0.3)
    for sd in (R, L):  # deep turned-back cuffs
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        sc.capsule(el + (wr - el) * 0.55, el + (wr - el) * 0.8, 0.72, 0.8, C["OCHRE"], k=0.1)
    tricorn(sc, H, C["BLACK"], trim=C["GILT"])
    F = H.F
    sc.sphere(F(0.1, 0.8, -0.6), 0.13 * 1.55, C["GILT"], k=0.02, sharp=1.0)  # the gold tooth
    return f


# ---------------------------------------------------------------- sniper: the poacher
def skel_sniper(sc):
    """A dead poacher hunched on one knee under a moss-green hood, cheekbone on the stock of a long fowling piece
    with a brass telescope lashed on; a mud-brown cloak, a powder horn and a brace of rabbit bones at the belt."""
    f, H = dead(sc, 36, KNEEL, stone=(-5.6, 4.6, 0.3, 4.2), drop=KNEEL_DROP + 0.3, lean=0.3, twist=0.25,
                head_tilt=0.3, head_turn=-0.1, roll=0.3, candle=(6.2, -4.0))
    cloak(sc, f, C["BROWN"], z0=4.6, r0=3.4, seed=36, tatters=7)
    mantle(sc, f, C["MOSS"], thick=0.22, noise=(0.05, 4, 0))
    c = rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(), knot=False)
    p = c + rot(f, (1.5, -0.5, -0.5))  # powder horn
    sc.chain([p, p + rot(f, (0.3, -0.7, -0.7)), p + rot(f, (0.2, -1.6, -1.0))], [0.45, 0.35, 0.13], OLD_BONE, k=0.1)
    sc.cylinder(p, unit(rot(f, (-0.3, 0.7, 0.7))), 0.47, 0.12, 0.04, C["GILT"], k=0.02)
    rb = c + rot(f, (-1.6, 0.3, -0.6))  # rabbit skeletons hung by the hind legs
    for e in (0.0, 0.6):
        a = rb + rot(f, (-e * 0.4, e, 0))
        sc.capsule(a, a - ZUP * 1.6, 0.16, 0.12, OLD_BONE, k=0.05)
        sc.ellipsoid(a - ZUP * 1.9, (0.25, 0.3, 0.38), OLD_BONE, k=0.05)
    P0, d, u = sa.shoulder(f, pitch=-0.02, twist_aim=0.2)
    hold(f, P0, d, u, fore=3.0, poleR=(-1, 0.3, -0.4), poleL=(0.3, 0, -1), girth=0.2)
    musket(sc, P0, d, u, scope=True)
    for i, t in enumerate((5.4, 7.0)):
        sc.torus(P0 + d * t, d, 0.42, 0.15, colour=(C["MOSS"], C["BROWN"])[i], k=0.05, noise=(0.03, 8, 2))
    sleeves(f, C["BROWN"], to=0.8)
    hood(sc, H, C["MOSS"])
    cowl(sc, f, H, C["MOSS"])
    return f


# ---------------------------------------------------------------- scout: the courier
def skel_scout(sc):
    """A dead mail courier still running his round, flat out over the graves: a short brass-belled blunderbuss in
    one fist, the other arm pointing the way, a satchel of undelivered letters flapping open and spilling them
    behind him, a flat cap and a long scarf streaming back."""
    RUN = (((-2.0, 2.6, 10.4), (-2.3, 6.2, 7.6), (-0.2, -0.4, -1)), ((2.1, -3.6, 10.4), (2.4, -4.4, 4.1), (0.2, -1, 0)))
    f, H = dead(sc, 37, RUN, rocks=[(-6.6, -4.8, 1.2, 1.0, 0.5)], drop=0.7, lean=0.35, twist=-0.3,
                head_turn=0.2, head_tilt=-0.1, lifted=R, candle=(6.2, 5.0))
    vest(sc, f, C["GREY"], buttons=C["GILT"], z=(23.0, 18.0))
    rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(), knot=False)
    bandolier(sc, f, C["LEATHER"], z=21.4, flip=True)
    sat = f.J["hipL"] + rot(f, (1.0, 0.6, 0.6))
    ch_ = onto(sc, f.t(0, -6, 20.6), tfront(f, 20.6), off=0.15)
    sc.chain([sat + rot(f, (0, 0, 1.0)), ch_, f.J["shoulderR"] + np.array([0, 0, 0.6])], [0.15] * 3, C["LEATHER_DK"],
             k=0.04)
    sc.box(sat, (0.7, 1.4, 1.1), 0.25, C["LEATHER"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.1)
    sc.box(sat + rot(f, (0.3, 0.6, 1.1)), (0.75, 1.3, 0.12), 0.06, C["LEATHER_DK"],
           axes=(unit(rot(f, (1, 0, 0.8))), rot(f, (0, 1, 0))), k=0.04)  # flap thrown open
    rng = np.random.default_rng(37)
    prev = sat + rot(f, (0, 0.3, 1.2))
    for i in range(4):  # letters spilling out behind
        p = sat + rot(f, (0.3 + rng.uniform(-0.5, 0.5), 1.4 + 1.1 * i, 1.3 + 0.5 * i))
        sc.box(p, (0.65, 0.45, 0.06), 0.04, C["PAPER"], axes=(unit(rng.normal(size=3)), unit(rng.normal(size=3))),
               k=0.02)
        sc.capsule(prev, p, 0.1, None, C["PAPER"], k=0.02)
        prev = p
    d = unit(rot(f, (0.05, -1, 0.2)))
    u = unit(rot(f, (0.2, 0, 1)))
    dd, uu, _ = frame(d, u)
    g = unit(uu - dd * 0.25)
    G = f.J["shoulderR"] + rot(f, (-0.7, -2.6, -2.6))
    place_hand(f, R, G, dd, np.cross(g, dd), pole=(-1, 0.3, -0.7))
    musket(sc, G + g * 0.85, dd, uu, flare=0.75, T=1.6)
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.3, -6.0, 1.4)), rot(f, (-0.05, -1, 0.15)), (0, 0, -1), "open",
               pole=(1, 0.3, -0.8))
    sleeves(f, C["GREY"], sides=(L,), to=0.6)
    flat_cap(sc, H, C["NAVY"])
    SC = sa.SCARF
    nk = f.J["neck"] + rot(f, (0, 0.1, -0.1))
    sc.torus(nk, unit(rot(f, (0, -0.25, 1))), 0.85, 0.42, colour=SC, k=0.1, noise=(0.03, 8, 1))
    sc.torus(nk + np.array([0, 0, 0.55]), unit(rot(f, (0, 0.2, 1))), 0.75, 0.36, colour=SC, k=0.1)
    kn_ = nk + rot(f, (0.7, 0.8, 0.1))
    sc.sphere(kn_, 0.5, SC, k=0.1, noise=(0.04, 6, 0))
    back = unit(rot(f, (0.15, 1, -0.05)))
    for o, ln in ((0.0, 6.2), (0.7, 4.6)):
        pts = [kn_ + back * ln * t + rot(f, (0.4 * t + o * t, 0, 0.5 * np.sin(t * 7 + o) * t)) for t in np.linspace(0, 1, 7)]
        flat_strip(sc, pts, 0.55, SC, up=rot(f, (0.3, 0, 1)))
    wraps(sc, f, L, C["LINEN"])
    return f


# ---------------------------------------------------------------- medic: the barber-surgeon
def skel_medic(sc):
    """A dead barber-surgeon in a broad black hat and a blood-and-ichor stained apron: a big glass jar of green
    embalming fluid held up to the light in one hand, a spare thighbone tucked under the other arm, needle and
    gut thread through his fingers; a surgeon's bag and a bone saw at the belt."""
    f, H = dead(sc, 38, (((-2.6, 0.2, 9.8), (-3.2, 1.0, 4.1), (-0.5, -1, 0)), ((2.4, -1.8, 9.8), (2.9, -2.4, 4.1),
                                                                            (0.45, -1, 0))),
                rocks=[(6.4, 4.6, 1.3, 1.0, 0.5)], drop=0.9, lean=0.18, twist=0.25, head_turn=-0.35,
                head_tilt=-0.25, roll=-0.2, candle=(-6.0, -4.8))
    fw = tfront(f, 19.0)
    ex = unit(rot(f, (1, 0, 0)))
    top, bot = onto(sc, f.t(0, -6, 22.0), tfront(f, 22.0), off=0.25), f.t(0, -1.9, 10.6)
    sc.box((top + bot) / 2, (1.9, np.linalg.norm(top - bot) / 2, 0.13), 0.12, C["LINEN"],
           axes=(ex, unit(top - bot)), k=0.15, noise=(0.04, 4, 0))
    for i, (x, z) in enumerate(((-0.6, 16.5), (0.7, 14.0), (0.1, 12.0), (-0.9, 13.2))):
        q = onto(sc, f.t(x, -6, z), fw, reach=8)
        sc.ellipsoid(q, (0.45, 0.35, 0.05), ("#5a6a3a", "#5a2420")[i % 2], axes=(ex, (0, 0, 1)), k=0.02)
    for s_ in (-1, 1):
        sc.capsule(top + ex * s_ * 1.5, f.J["neck"] + rot(f, (s_ * 0.4, 0.1, -0.2)), 0.12, None, C["LEATHER_DK"],
                   k=0.04)
    c = rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(), knot=False)
    sat = f.J["hipL"] + rot(f, (1.9, 0.6, -0.4))  # surgeon's bag, a brass clasp
    sc.ellipsoid(sat, (0.95, 1.6, 1.2), C["LEATHER"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.15)
    sc.capsule(sat + rot(f, (0, -1.3, 1.1)), sat + rot(f, (0, 1.3, 1.1)), 0.18, None, C["GILT"], k=0.03)
    sc.capsule(sat + (0, 0, 1.3), f.t(-1.4, -0.4, 24.4), 0.14, None, C["LEATHER_DK"], k=0.04)
    bs = c + rot(f, (-1.6, -0.6, -0.4))  # bone saw: a bow frame and a toothed blade
    sd_ = unit(rot(f, (0.1, -0.3, -1)))
    sc.capsule(bs, bs + sd_ * 3.0, 0.14, None, C["IRON"], k=0.02)
    sc.box(bs + sd_ * 1.7 + rot(f, (0, -0.4, 0)), (0.06, 1.3, 0.3), 0.03, STEEL, axes=(rot(f, (1, 0, 0)), sd_), k=0.02)
    sc.capsule(bs - sd_ * 0.6, bs + sd_ * 0.1, 0.22, None, C["WOOD"], k=0.03)
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.6, -2.8, 2.6)), (0, -0.2, 1), (1, 0, 0), "grip",
               pole=(-1, 0.4, -0.6))
    g = f.J["gripR"]
    jc = g + np.array([0, 0, 1.6])
    sc.capsule(jc - (0, 0, 1.2), jc + (0, 0, 0.9), 0.95, 0.95, "#6a8a44", k=0.06, mat="gloss")
    sc.cylinder(jc + (0, 0, 1.25), (0, 0, 1), 0.85, 0.28, 0.08, C["WOOD"], k=0.04)
    sc.torus(jc + (0, 0, 0.95), (0, 0, 1), 0.95, 0.12, colour=C["IRON"], k=0.03)
    sc.capsule(jc + (0, 0, -0.3), jc + (0.55, -0.4, 0.2), 0.32, 0.25, OLD_BONE, k=0.05)  # a finger bone pickled in it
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
             [0.1, 0.1, 0.1], C["LINEN"], k=0.02)
    sleeves(f, C["BLACK"], sides=(R,), to=0.55)
    # the sleeve carries on into what is left of his coat: the right shoulder and the right side and back of the
    # ribs, torn off down the spine and ragged at the hem, strips hanging
    col = C["BLACK"]
    ex, ey = unit(rot(f, (1, 0, 0))), unit(rot(f, (0, 1, 0)))
    sc.ellipsoid(f.t(-0.3, 0.25, 20.0), (2.65, 2.05, 3.8), col, axes=(ex, ey), shell=0.15, k=0.15, sharp=0.95,
                 clip=(unit(rot(f, (1, -0.8, 0.2))), f.t(-0.35, 0, 20.0)),
                 clip2=(unit(rot(f, (0.35, -0.25, -1))), f.t(-1.0, 0, 17.2)), clipk=0.08, noise=(0.05, 4, 0))
    sc.capsule(f.t(-0.8, 0.45, 24.6), f.J["shoulderR"] + (0, 0.15, 0.3), 0.85, 0.88, col, sharp=0.9, k=0.4,
               noise=(0.04, 5, 0))
    rng_ = np.random.default_rng(38)
    for i in range(6):
        a = np.radians(rng_.uniform(95, 195))  # round the right flank and back, just above the ragged hem
        o = unit(ex * np.cos(a) + ey * np.sin(a))
        z = 17.2 + 0.35 * (2.5 * np.cos(a) + 1) - 0.25 * 2.0 * np.sin(a) + 0.45
        p = sc.surface(f.t(0, 0, z) + o * 6.0, -o, reach=5.0)
        if p is None:
            continue
        ln = rng_.uniform(1.0, 2.4)
        q = p - ZUP * ln + o * 0.2
        sc.chain([p + ZUP * 0.5 - o * 0.05, (p + q) / 2 + o * 0.08, q], [0.2, 0.16, 0.08], col, k=0.08,
                 noise=(0.04, 5, 1))
    wide_hat(sc, H, C["BLACK"], brim=2.6, band=C["LEATHER_DK"], pinch=False)
    return f


# ---------------------------------------------------------------- radio: the telegraph clerk
def field_set(sc, f, c, ex, ey):
    """The set on his back: a wooden case strapped on, brass dials, a crank and warm-glowing valves. Returns the
    aerial base."""
    ez = np.cross(ex, ey)
    sc.box(c, (1.9, 1.15, 2.3), 0.25, C["WOOD"], axes=(ex, ey), k=0.15, noise=(0.03, 6, 1))
    for z in (-1.7, 1.7):
        sc.box(c + ez * z, (1.98, 1.22, 0.12), 0.04, C["IRON"], axes=(ex, ey), k=0.03)
    for xx in (-0.9, 0.0, 0.9):
        sc.cylinder(c + ey * 1.2 + ex * xx + ez * 0.9, ey, 0.34, 0.12, 0.04, C["GILT"], k=0.03)
    for xx in (-1.0, -0.4):
        sc.cylinder(c + ez * 2.55 + ex * xx, ez, 0.26, 0.4, 0.12, K["GHOST"], k=0.03, mat="glow")
        sc.torus(c + ez * 2.35 + ex * xx, ez, 0.3, 0.08, colour=C["IRON"], k=0.02)
    cr = c + ex * 2.0 - ez * 0.6
    sc.capsule(cr, cr + ex * 0.5, 0.12, None, C["IRON"], k=0.02)
    sc.capsule(cr + ex * 0.5, cr + ex * 0.5 - ez * 0.9, 0.12, None, C["IRON"], k=0.02)
    sc.capsule(cr + ex * 0.5 - ez * 0.9, cr + ex * 1.0 - ez * 0.9, 0.18, None, C["WOOD"], k=0.03)
    for s_ in (-1, 1):
        pts = [c + (ex * s_ * 1.3 + ez * 2.0) - ey * 1.0, f.t(s_ * 1.4, 0.6, 25.1), f.t(s_ * 1.6, -1.7, 22.6),
               f.t(s_ * 1.8, -1.4, 19.6), f.t(s_ * 2.0, -0.4, 17.6)]
        pts[2:] = [onto(sc, p + tfront(f, 21.0) * 3, tfront(f, 21.0), off=0.15) for p in pts[2:]]
        sc.chain(pts, [0.2] * 5, C["LEATHER_DK"], k=0.08)
    return c + ez * 2.3 + ex * 1.4


def skel_radio(sc):
    """A dead telegraph clerk in an eyeshade, sleeve garters and a waistcoat, under a wooden field set and baffled
    by it: he tried to talk into the handset (no lungs) and has its cord tied round his jaw as if he tried to eat
    it, the handset dangling useless under his chin; one hand scratching his skull under the eyeshade, a nail-banded
    club in the other. The aerial flies a darned sock."""
    f, H = dead(sc, 39, BRACED, rocks=[(-6.6, 4.8, 1.3, 1.0, 0.5)], drop=0.9, lean=0.1, twist=-0.3,
                head_turn=-0.2, head_tilt=0.0, roll=-0.15, candle=(6.4, -4.4))
    vest(sc, f, C["BROWN"], buttons=C["GILT"], z=(22.8, 17.8))
    rag_belt(sc, f, C["BLACK"], front=(), back=(), knot=False)
    ex, ey = rot(f, (1, 0, 0)), unit(rot(f, (0, 1, f.lean)))
    ez = np.cross(ex, ey)
    a0 = field_set(sc, f, f.t(0, 2.9, 21.0), ex, ey)
    tip = a0 + ez * 11.5 + ey * 2.4
    sc.chain([a0, a0 + ez * 3.8 + ey * 0.3, a0 + ez * 7.6 + ey * 1.1, tip], [0.32, 0.27, 0.22, 0.18], C["IRON"],
             k=0.03)
    sc.sphere(tip, 0.3, C["GILT"], k=0.03)
    pc = tip - ez * 1.6 + ey * 0.6  # the sock, hanging off the aerial
    sc.chain([tip - ez * 0.2, pc, pc - ez * 1.2 + ey * 0.2, pc - ez * 1.4 + ey * 1.0], [0.42, 0.5, 0.48, 0.45],
             C["CRIMSON"], k=0.15, noise=(0.03, 8, 0))
    sc.torus(tip - ez * 0.5, ez, 0.42, 0.14, colour=C["LINEN"], k=0.04)
    F = H.F
    # the cord wound round and round the front of the jawbone like a spring, each turn passing in through the
    # mouth between the teeth and out under the chin, then knotted at the jaw's corner
    zv = unit(F(0, 0, 1) - F(0, 0, 0))
    coil = []
    nt = 44
    for i in range(nt + 1):
        uu = -1.0 + 2.0 * i / nt
        x = 0.46 * uu
        c_ = F(x, 0.74 - 1.6 * x * x, -0.92)
        tg = unit(F(x + 0.01, 0.74 - 1.6 * (x + 0.01) ** 2, -0.92) - c_)
        nrm = unit(np.cross(tg, zv))
        if np.dot(nrm, F(0, 1, 0) - F(0, 0, 0)) < 0:
            nrm = -nrm
        th = 2 * np.pi * 3.5 * i / nt
        coil.append(c_ + (nrm * np.cos(th) * 0.3 + zv * np.sin(th) * 0.33) * F.s)
    sc.chain(coil, [0.085] * len(coil), C["BLACK"], k=0.02)
    kn_ = F(-0.62, 0.2, -0.95)
    sc.chain([coil[0], (coil[0] + kn_) / 2, kn_], [0.085, 0.09, 0.1], C["BLACK"], k=0.02)
    sc.sphere(kn_, 0.24, C["BLACK"], k=0.03)
    hd = kn_ + np.array([0.0, 0, -2.6]) + H.fw * 0.6
    sc.chain([kn_, kn_ + np.array([0, 0, -1.2]) + H.fw * 0.4, hd + np.array([0, 0, 1.0])], [0.1] * 3, C["BLACK"],
             k=0.03)
    sc.capsule(hd + np.array([0, 0, 1.0]), hd - np.array([0, 0, 1.0]), 0.3, 0.3, C["BLACK"], k=0.05)
    for e in (-1, 1):
        sc.cylinder(hd + np.array([0, 0, e * 1.0]) + H.fw * 0.2, H.fw, 0.42, 0.14, 0.06, C["BLACK"], k=0.04)
    sc.chain([hd - np.array([0, 0, 1.0]), hd + np.array([-0.4, 0.4, -2.0]), f.t(-2.6, 1.0, 17.6), f.t(-2.0, 2.4, 19.6)],
             [0.1] * 4, C["BLACK"], k=0.05)
    place_hand(f, R, H.p(-1.85, 0.3, 1.0), H.up, H.x, "open", pole=(-1, 0.3, -1))
    h = unit(rot(f, (0.15, 0.25, 1)))
    grip_on(f, L, f.J["shoulderL"] + rot(f, (1.6, -3.0, 0.8)), h, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.8))
    g = f.J["gripL"]
    sc.capsule(g - h * 1.0, g + h * 4.6, 0.32, 0.6, C["WOOD"], k=0.05, noise=(0.03, 6, 1))
    for t in (2.6, 3.6, 4.4):
        sc.torus(g + h * t, h, 0.56 + 0.05 * t, 0.12, colour=C["IRON"], k=0.02)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        o = unit(np.cross(h, (np.cos(a), np.sin(a), 0.3)))
        sc.capsule(g + h * 3.1 + o * 0.6, g + h * 3.1 + o * 1.0, 0.1, 0.04, C["IRON"], k=0.02)
    sc.sphere(g - h * 1.1, 0.38, C["WOOD"], k=0.05)
    sleeves(f, C["LINEN"], to=0.85, thick=0.26)
    for sd in (R, L):  # sleeve garters
        sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
        sc.torus(sh + (el - sh) * 0.62, el - sh, 1.02, 0.14, colour=C["CRIMSON"], k=0.04)
    eyeshade(sc, H, "#3e6a4a", C["BLACK"])
    return f


# ---------------------------------------------------------------- cursed blade: the knight-errant
def skel_cursed_blade(sc):
    """A dead knight-errant in a low side-lunge, wound round for the next cut: a living blade has grown into what
    is left of his blood, rising from the bone fist, black-red veins creeping up the arm bones into the ribs. A
    rusted nasal helm with cheek-plates, a torn mail shirt, a faded surcoat, the blade dripping on the dirt."""
    from marines import cursed_blade, on_limb, CURSE, CURSE_DK, FLESH
    SIDE = (((-4.6, -3.4, 9.0), (-5.4, -1.6, 4.1), (-0.5, -1, 0)), ((4.9, 0.8, 8.2), (8.6, 1.4, 4.0), (0.3, -1, 0)))
    f, H = dead(sc, 41, SIDE, rocks=[(6.4, 5.2, 1.2, 1.0, 0.5)], drop=3.4, lean=0.32, twist=0.5, head_turn=-0.55,
                head_tilt=0.05, candle=(-6.0, 5.4))
    sc.material("gloss", CURSE, CURSE_DK)
    sc.material("matte", FLESH)
    mail(sc, f)
    tabard(sc, f, C["OCHRE"], z=(22.9, 12.4), w=1.25)
    rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(0.3,), knot=False)
    h = unit(rot(f, (-0.45, 0.4, 0.8)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-4.0, 1.6, 0.6)), h, rot(f, (0, -0.6, -0.4)), pole=(-0.4, 0.6, -1))
    g = f.J["gripR"]
    BS = 1.35
    with sc.scaled(BS, pivot=g):
        gc, s_ = cursed_blade(sc, g, h, rot(f, (0, -1, -0.3)), L=7.4)
    gc = g + (gc - g) * BS
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.6, -4.6, 0.2)), rot(f, (0.2, -1, 0.1)), (0, 0, -1), "open",
               pole=(1, 0.4, -1))
    sleeves(f, C["MAIL"], sides=(L,), to=0.5, thick=0.2, noise=(0.05, 14, 0))
    nasal_helm(sc, H, RUST, rim=RUST_DK, cheeks=True)
    el, wr, sh = f.J["elbowR"], f.J["wristR"], f.J["shoulderR"]
    ends = []
    for k_, a0 in enumerate((-1.2, 0.0, 1.2)):
        path = [(t, a0 + 0.3 * np.sin(t * 9 + k_)) for t in np.linspace(0.0, 0.9, 7)]
        q = on_limb(sc, el, wr, path, CURSE_DK, [0.13] * 7, sink=0.03)
        if q:
            ends.append(q[-1])
    qa = on_limb(sc, sh, el, [(t, 0.4 * np.sin(t * 7)) for t in np.linspace(0.1, 1.0, 6)], CURSE_DK, [0.12] * 6,
                 sink=0.03)
    # the blade's blood runs on as one stream from the shoulder along the collarbone and down over the mail to where
    # his heart was, and pools there in a clot swollen like a heart
    hp = onto(sc, f.t(0.75, -6, 20.6), tfront(f, 20.6), off=0.15)
    sb = onto(sc, sh + np.array([0, 0, 1.2]), np.array([0, 0, 1.0]), reach=2.0, off=0.1)  # over the shoulder knob
    st = ([qa[0]] if qa else []) + [sb]
    for x in (-1.9, -1.2):  # along the top of the collarbone
        st.append(onto(sc, f.t(x, -0.9, 24.5), np.array([0, 0, 1.0]), reach=2.0, off=0.1))
    for x, z in ((-0.5, 22.6), (0.15, 21.8), (0.5, 21.2)):  # and down over the mail
        st.append(onto(sc, f.t(x, -6, z), tfront(f, z), off=0.12))
    st.append(hp)
    sc.chain(st, list(np.linspace(0.17, 0.25, len(st))), CURSE, k=0.06, mat="gloss", noise=(0.02, 9, 3))
    hn = unit(tfront(f, 20.6))
    sc.ellipsoid(hp + hn * 0.1, (0.65, 0.4, 0.75), CURSE_DK, axes=(unit(rot(f, (1, 0, 0.3))), hn), k=0.15, mat="gloss",
                 noise=(0.04, 6, 1))
    sc.ellipsoid(hp + hn * 0.3 + np.array([0, 0, 0.15]), (0.4, 0.25, 0.45), CURSE, axes=(unit(rot(f, (1, 0, 0.3))), hn),
                 k=0.1, mat="gloss")
    rng_ = np.random.default_rng(141)
    for i in range(5):  # veins spreading from it over the chest
        a = 2 * np.pi * i / 5 + 0.4
        pts = [hp]
        for j in (1, 2):
            pts.append(onto(sc, f.t(0.75 + np.cos(a) * 0.8 * j, -6, 20.6 + np.sin(a) * 0.8 * j
                                    + rng_.uniform(-0.2, 0.2)), tfront(f, 20.6), off=0.04))
        sc.chain(pts, [0.12, 0.09, 0.06], CURSE_DK, k=0.03, mat="gloss")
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


# ---------------------------------------------------------------- psycho: the stage mentalist
def skel_psycho(sc):
    """A dead stage mentalist still giving the performance: the skull split along a dark crack, one hand clamped to
    the temple and the other thrust out palm-first. His own battered top hat rises off his head for the levitation
    trick, hung on the act's black stage wires, which show. Tailcoat rags, a waistcoat and a bow tie."""
    f, H = dead(sc, 42, BRACED, rocks=[(-6.6, 4.8, 1.3, 1.0, 0.5)], drop=0.9, lean=-0.12, twist=0.25,
                head_tilt=-0.25, head_turn=0.25, roll=-0.2, candle=(6.2, 5.0))
    WIRE = "#2a2724"
    vest(sc, f, C["CRIMSON"], buttons=C["GILT"], z=(22.6, 18.0))
    cloak(sc, f, C["BLACK"], z0=10.0, r0=3.2, seed=42, tatters=4, sweep=1.6)
    mantle(sc, f, C["BLACK"], thick=0.2, noise=(0.04, 5, 0))
    nk = onto(sc, f.t(0, -6, 23.6), tfront(f, 23.6), off=0.15)
    ex = unit(rot(f, (1, 0, 0)))
    for e in (-1, 1):  # bow tie
        sc.ellipsoid(nk + ex * e * 0.45, (0.45, 0.15, 0.3), C["BLACK"], axes=(ex, tfront(f, 23.6)), k=0.05)
    sc.sphere(nk, 0.2, C["BLACK"], k=0.03)
    rag_belt(sc, f, C["BLACK"], front=(), back=(), knot=False)
    F = H.F
    c0 = F(0, -0.12, 0.16)
    crack = []
    for x, y, z in ((0.3, 0.62, 0.5), (0.5, 0.4, 0.82), (0.32, 0.1, 1.0), (0.55, -0.25, 0.96), (0.38, -0.6, 0.82),
                    (0.5, -0.95, 0.5)):
        dr = unit(F(x, y, z) - c0)
        q = sc.surface(c0 + dr * 4, -dr, reach=4)
        if q is not None:
            crack.append(q - dr * 0.05)
    sc.chain(crack, [0.16, 0.18, 0.14, 0.17, 0.13, 0.1][:len(crack)], EYE, k=0.03, sharp=1.0)
    place_hand(f, R, H.p(-1.85, 0.1, 0.35), H.up, H.x, "open", pole=(-1, 0.3, -1))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.6, -4.8, 2.4)), rot(f, (0.15, -0.4, 1)), rot(f, (0.1, -1, 0.2)),
               "open", pole=(1, 0.3, -1))
    sleeves(f, C["BLACK"], to=0.8, cuff=C["LINEN"])
    src = crack[len(crack) // 2] if crack else H.p(0, 0, 1.5)
    hc = top_hat(sc, H, C["BLACK"], band=C["CRIMSON"], h=2.2, cock=-0.35, off=3.0)  # lifted off, tilting away
    hb = hc - unit(H.up + H.x * 0.35) * 1.6
    for i in range(3):
        wisp(sc, src, hb + H.x * (i - 1) * 1.0 - H.up * 0.6, WIRE, seed=i, curl=0.08, r0=0.12, r1=0.1)
    # the real power: blue-white psychic light where his heart was, bursting out between the ribs and rising up the
    # neck to pour out of the eye sockets (the one cold glow allowed him)
    from specialists import WISPS
    sc.material("glow", *WISPS)
    rng = np.random.default_rng(42)
    fwd, upv = unit(tfront(f, 21.0)), np.array([0, 0, 1.0])
    core = f.t(0.55, -0.35, 21.0)
    sc.sphere(core, 0.6, WISPS[3], k=0.1, mat="glow")
    sc.sphere(core, 0.95, WISPS[2], k=0.2, mat="glow", noise=(0.08, 5, 1))
    for i in range(7):  # bursting forward and up out through the ribs, lopsided toward his heart side
        dd = unit(fwd * 1.0 + upv * rng.uniform(0.2, 0.9) + rot(f, (1, 0, 0)) * rng.uniform(-0.3, 0.8)
                  + rng.normal(0, 0.12, 3))
        e = core + dd * rng.uniform(3.0, 4.8)
        wisp(sc, core, e, WISPS[i % 5], seed=200 + i, curl=0.5, r0=0.2, r1=0.12)
        if i % 2 == 0:
            e2 = e + unit(dd + upv * 0.4 + rng.normal(0, 0.5, 3)) * rng.uniform(1.2, 2.0)
            wisp(sc, e, e2, WISPS[(i + 2) % 5], seed=220 + i, curl=0.4, r0=0.13, r1=0.1)
            sc.sphere(e2, 0.2, WISPS[3], k=0.05, mat="glow")
    nk = f.J["neck"]
    for i in range(3):  # the stream rising up the neck into the skull
        wisp(sc, core, nk + rng.normal(0, 0.15, 3), WISPS[(i + 1) % 5], seed=240 + i, curl=0.35, r0=0.22, r1=0.16)
        wisp(sc, nk, H.c, WISPS[(i + 2) % 5], seed=250 + i, curl=0.25, r0=0.18, r1=0.16)
    for x in (-1, 1):  # and out of the eye sockets, streaming up and back
        e = H.p(x * 0.56, -1.05, 0.06)
        sc.sphere(e, 0.3, WISPS[3], k=0.03, mat="glow")
        for j in range(2):
            dd = unit(H.fw * 0.6 + H.up * (1.0 + 0.4 * j) + H.x * x * (0.25 + 0.3 * j))
            wisp(sc, e, e + dd * (2.8 + 0.9 * j), WISPS[(2 + j + (x > 0)) % 5], seed=260 + j + 2 * (x > 0), curl=0.4,
                 r0=0.19, r1=0.1)
    return f


# ---------------------------------------------------------------- chaplain: the friar
def skel_chaplain(sc):
    """A dead friar striding in a hooded brown habit belted with a knotted cord, a rosary of finger bones, a tall
    staff with a lantern held high and pouring warm holy light, an iron censer swinging from the other fist and
    breathing smoke."""
    f, H = dead(sc, 44, STRIDE, rocks=[(6.6, -4.8, 1.2, 1.0, 0.5)], drop=1.0, lean=0.0, twist=0.25,
                head_tilt=-0.2, head_turn=-0.15, candle=(-6.4, 4.6))
    HAB = C["BROWN"]
    cloak(sc, f, HAB, z0=3.6, r0=4.2, seed=44, tatters=6, sweep=1.2)
    mantle(sc, f, HAB, thick=0.24, noise=(0.05, 4, 0))
    tabard(sc, f, C["SHROUD_DK"], z=(23.0, 10.0), w=1.0)  # scapular
    c = rag_belt(sc, f, C["LINEN"], front=(), back=(), knot=True, seed=44)
    kn = c + rot(f, (0.9, -0.8, -0.2))
    sc.chain([kn, kn + rot(f, (0.1, -0.2, -2.0)), kn + rot(f, (0.0, -0.3, -4.0))], [0.18, 0.18, 0.16], C["LINEN"],
             k=0.05)
    for t in (1.5, 3.0):
        sc.sphere(kn + rot(f, (0.05, -0.25, -t)), 0.28, C["LINEN"], k=0.05)
    rs = c + rot(f, (-0.9, -1.0, -0.2))  # rosary of finger bones
    beads = [rs + rot(f, (0.1 * np.sin(i), -0.15 * i, -0.45 * i)) for i in range(7)]
    for p in beads:
        sc.capsule(p, p - ZUP * 0.3, 0.15, 0.13, OLD_BONE, k=0.03)
    sc.chain(beads, [0.08] * len(beads), C["LEATHER_DK"], k=0.02)
    h = unit(rot(f, (-0.12, -0.12, 1)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.9, -1.4, 4.4)), h, rot(f, (1, 0, 0)), pole=(-1, 0.4, -0.4))
    g = f.J["gripR"]
    lo, hi = g - h * 8.0, g + h * 6.0
    sc.capsule(lo, hi, 0.3, 0.26, C["WOOD"], k=0.04, noise=(0.03, 7, 1))
    sc.capsule(hi, hi + h * 1.0 + rot(f, (0, -1.2, 0)), 0.22, 0.2, C["IRON"], k=0.03)
    lp = hi + h * 1.0 + rot(f, (0, -1.6, -1.9))
    sc.capsule(lp + ZUP * 1.0, hi + h * 1.0 + rot(f, (0, -1.4, 0)), 0.09, None, C["IRON"], k=0.02)
    carriage_lamp(sc, lp, rot(f, (0, -1, 0)), s=0.8)
    HOLY = "#ffd98a"
    sc.material("glow", HOLY)
    star_burst(sc, lp, HOLY, count=14, r_in=0.35, r_out=2.6, rad=0.1, seed=44, min_z=-0.6)  # holy light
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.4, -3.2, -2.2)), rot(f, (0, -0.4, -1)), rot(f, (-1, 0, 0)), "fist",
               pole=(1, 0.3, -0.6))
    gL = f.J["gripL"]
    cw = gL + rot(f, (0.6, -0.8, -3.4))
    for e in (-1, 1):
        sc.capsule(gL - np.array([0, 0, 0.3]), cw + rot(f, (e * 0.6, 0, 0.6)), 0.06, None, C["IRON"], k=0.02)
    sc.ellipsoid(cw, (0.85, 0.85, 0.75), C["IRON"], k=0.08, noise=(0.02, 6, 0))
    sc.ellipsoid(cw + np.array([0, 0, 0.55]), (0.6, 0.6, 0.35), RUST_DK, k=0.06)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        sc.sphere(cw + np.array([np.cos(a) * 0.82, np.sin(a) * 0.82, 0.05]), 0.16, FIRE, k=0.02, mat="glow")
    rng = np.random.default_rng(44)
    pts = [cw + (0, 0, 0.8)]
    for i in range(6):
        pts.append(pts[-1] + np.array([rng.uniform(-0.2, 0.5), rng.uniform(0.0, 0.5), 0.85]))
    sc.chain(pts, [0.3, 0.42, 0.52, 0.58, 0.55, 0.45, 0.32], sa.SMOKE, k=0.25, noise=(0.08, 4, 0))
    sleeves(f, HAB, to=0.8, thick=0.34, flare=0.6)
    hood(sc, H, HAB)
    nk = f.J["neck"]  # the cowl: hood and habit one piece of cloth round the neck
    sc.ellipsoid(nk - ZUP * 0.5 + unit(rot(f, (0, 1, 0))) * 0.4, (2.0, 1.8, 1.0), HAB, k=0.35, noise=(0.05, 4, 0))
    sc.capsule(H.p(0, 1.3, -0.9), f.t(0, 1.5, 22.6), 0.95, 0.8, HAB, k=0.35, noise=(0.05, 4, 0))
    return f


# ---------------------------------------------------------------- druid
def skel_druid(sc):
    """Long in the ground and the ground has taken him back: a sapling grown up through the ribcage and out past the
    collarbone, moss on the shoulders, ivy up the bones, roots from the feet, a flower in one eye socket and
    toadstools on the bare cranium. He leans on a grave-cross gone green, a puff of spores drifting off his palm."""
    MOSS = sa.MOSS
    rng = np.random.default_rng(46)
    f, H = dead(sc, 46, STRIDE, stone=(-5.8, 5.0, 0.4, 4.0), drop=1.4, lean=0.22, twist=0.2, head_tilt=0.12,
                head_turn=-0.2, roll=0.15)
    sc.material("matte", *MOSS)
    sc.material("satin", "#c8b36a", "#a89a74", "#8a4a3a")
    cloak(sc, f, C["SHROUD"], z0=10.5, r0=3.4, seed=46, tatters=7)  # his burial shroud, green only where moss is
    rag_belt(sc, f, C["BROWN"], front=(0.2,), back=(-0.3,), seed=46)
    with sc.tag("moss"):
        sc.torus(f.t(0, 0.4, 24.0), (0, 0.3 - f.lean, 1), 2.1, 0.55, Rv=1.7, colour=MOSS[0], k=0.45,
                 noise=(0.18, 4, 1))
    tr = [f.t(0.2, 0.3, 19.2), f.t(-0.4, 0.2, 21.8), f.t(-1.3, 0.3, 24.6), f.t(-2.2, 0.6, 28.0), f.t(-2.6, 1.0, 31.4)]
    sc.chain(tr, [0.42, 0.38, 0.32, 0.24, 0.14], C["WOOD"], k=0.12, noise=(0.03, 7, 1))
    tips = []
    for i, (a, b, ln) in enumerate(((2, -1, 2.6), (3, 1, 2.4), (3, -1, 2.0), (4, 1, 1.6), (4, -1, 1.8))):
        o = unit(rot(f, (b * 0.9 - 0.3, rng.uniform(-0.6, 0.6), 0.7)))
        e = tr[a] + o * ln
        sc.chain([tr[a], (tr[a] + e) / 2 + np.array([0, 0, 0.3]), e], [0.18, 0.13, 0.07], C["WOOD"], k=0.06)
        tips.append(e)
    tips.append(tr[-1])
    with sc.tag("leaves"):
        for t_ in tips:
            for j in range(5):
                p = t_ + rng.normal(size=3) * 0.35
                sc.ellipsoid(p, (0.55, 0.4, 0.14), MOSS[(j + 1) % 3],
                             axes=(unit(rng.normal(size=3)), unit(rng.normal(size=3))), k=0.06)
    with sc.tag("moss"):
        for _ in range(18):
            x, z = rng.uniform(-2.4, 2.4), rng.uniform(18.5, 25.0)
            q = sc.surface(f.t(x, 7, z), rot(f, (0, -1, 0)), reach=9)
            if q is not None:
                sc.ellipsoid(q, (rng.uniform(0.5, 0.9), rng.uniform(0.5, 0.9), 0.25), MOSS[rng.integers(3)], k=0.25,
                             noise=(0.08, 6, 1))
    for sd in (R, L):
        an = f.J["ankle" + sd]
        for i in range(3):
            a = rng.uniform(0, 2 * np.pi)
            p0 = an + np.array([np.cos(a) * 0.4, np.sin(a) * 0.4, -0.3])
            p2 = np.array([an[0] + np.cos(a) * 2.4, an[1] + np.sin(a) * 2.4, 3.05])
            sc.chain([p0, (p0 + p2) / 2 + np.array([0, 0, 0.3]), p2], [0.22, 0.16, 0.08], C["WOOD"], k=0.1)
    hS = unit(rot(f, (0.05, -0.15, 1)))
    grip_on(f, L, f.J["shoulderL"] + rot(f, (1.4, -2.6, -0.6)), hS, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.6))
    g = f.J["gripL"]
    t0 = (g[2] - 3.1) / hS[2]
    bot, top = g - hS * t0, g + hS * 5.0
    sc.box((bot + top) / 2, (0.32, 0.32, np.linalg.norm(top - bot) / 2), 0.1, C["WOOD"],
           axes=(rot(f, (1, 0, 0)), np.cross(hS, rot(f, (1, 0, 0)))), k=0.05, noise=(0.03, 6, 1))
    cb = top - hS * 1.6
    ex = unit(rot(f, (1, 0, 0)))
    sc.box(cb, (1.8, 0.3, 0.3), 0.1, C["WOOD"], axes=(ex, rot(f, (0, 1, 0))), k=0.05, noise=(0.03, 6, 1))
    with sc.tag("leaves"):
        for i in range(8):
            p = bot + (top - bot) * (0.25 + 0.09 * i) + ex * 0.3 * np.sin(i * 1.7)
            sc.ellipsoid(p, (0.42, 0.3, 0.12), MOSS[i % 3], axes=(unit(rng.normal(size=3)), unit(rng.normal(size=3))),
                         k=0.05)
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-1.6, -3.8, -0.8)), rot(f, (-0.3, -1, 0)), (0, 0, 1), "open",
               pole=(-1, 0.3, -0.8))
    for sd in (R, L):
        sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
        with sc.tag("leaves"):
            from marines import on_limb
            on_limb(sc, sh, el, [(t, 3.0 * t) for t in np.linspace(0.1, 1.0, 7)], MOSS[2], [0.12] * 7, sink=0.03)
            for kn, an in ((f.J["hip" + sd], f.J["knee" + sd]), (f.J["knee" + sd], f.J["ankle" + sd])):
                on_limb(sc, kn, an, [(t, 2.8 * t + 1.0) for t in np.linspace(0.05, 0.9, 6)], MOSS[2], [0.12] * 6,
                        sink=0.08)
    # the waist gone to green: an ivy rope wound twice round the hips over the belt, in fresh leaf and a few small
    # pale flowers, moss on the hip bones, a fern unfurling out of the pelvis and toadstools on the shroud behind
    LEAF, PETAL = ("#6a8a36", "#7e9c40", "#5a7a30"), "#ddd3ae"
    sc.material("matte", *LEAF, PETAL)
    pc = f.J["pelvis"] + np.array([0, 0, 0.9])
    ex_, ey_ = unit(rot(f, (1, 0, 0))), unit(rot(f, (0, 1, 0)))
    for k_ in range(2):
        ring = []
        for a in np.linspace(0, 2 * np.pi, 17):
            o = ex_ * np.cos(a) * 2.05 + ey_ * np.sin(a) * 1.55
            ring.append(pc + o + np.array([0, 0, 0.45 * np.sin(2 * a + k_ * 2.2) + k_ * 0.6 - 0.3]))
        with sc.tag("leaves"):
            sc.chain(ring, [0.12] * len(ring), C["WOOD"] if k_ else MOSS[2], k=0.05, noise=(0.02, 9, 1 + k_))
            for i, p in enumerate(ring[:-1]):
                if (i + k_) % 2:
                    continue
                o = unit(p - pc - np.array([0, 0, p[2] - pc[2]]))
                lf = unit(o * 0.8 + np.array([0, 0, rng.uniform(-0.7, 0.7)]) + rng.normal(0, 0.25, 3))
                sd_ = unit(np.cross(lf, o) + 1e-3)
                sc.ellipsoid(p + lf * 0.5, (0.55, 0.32, 0.07), LEAF[(i + k_) % 3], axes=(lf, sd_), k=0.03)
                sc.capsule(p, p + lf * 0.2, 0.05, None, LEAF[2], k=0.02)
        for i in ((10, 13) if k_ else (9, 12, 15)):  # small pale flowers on the front of the vine
            p = ring[i]
            o = unit(p - pc - np.array([0, 0, p[2] - pc[2]]))
            c_ = p + o * 0.25
            b1, b2 = perp_frame(o)
            for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
                pd = b1 * np.cos(a) + b2 * np.sin(a)
                sc.ellipsoid(c_ + pd * 0.27, (0.25, 0.15, 0.05), PETAL, axes=(pd, np.cross(o, pd)), k=0.02)
            sc.sphere(c_ + o * 0.06, 0.12, "#c8b36a", k=0.02)
    with sc.tag("moss"):
        for a in (-0.4, 0.5, 2.4, 4.6):  # moss on the hip bones
            o = ex_ * np.cos(a) + ey_ * np.sin(a)
            q = sc.surface(pc + o * 5 + np.array([0, 0, -0.6]), -o, reach=6)
            if q is not None:
                sc.ellipsoid(q, (0.5, 0.45, 0.25), MOSS[int(a * 7) % 3], axes=(np.cross(o, ZUP), ZUP), k=0.2,
                             noise=(0.08, 6, 1))
    fb = pc + ex_ * 1.0 - ey_ * 0.9 - np.array([0, 0, 0.5])  # a fern out of the front of the pelvis
    for j, (sx, up_) in enumerate(((0.9, 1.1), (0.2, 1.6), (1.4, 0.5))):
        dd = unit(ex_ * sx - ey_ * 0.7 + np.array([0, 0, up_]))
        side = unit(np.cross(dd, ZUP) + 1e-3)
        pts = [fb]
        for t in np.linspace(0.6, 3.2, 6):
            pts.append(fb + dd * t + np.array([0, 0, -0.1 * t * t]) - ey_ * 0.06 * t * t)
        with sc.tag("leaves"):
            sc.chain(pts, [0.1, 0.09, 0.08, 0.07, 0.06, 0.05, 0.04], LEAF[2], k=0.03)
            for i, p in enumerate(pts[1:-1]):
                for e in (-1, 1):
                    lw = 0.48 - 0.07 * i
                    sc.ellipsoid(p + side * e * lw * 0.9, (lw, 0.15, 0.05), LEAF[(i + j) % 2], axes=(side * e, dd),
                                 k=0.03)
            sc.sphere(pts[-1], 0.12, LEAF[1], k=0.03)
    for x, z, sz in ((-0.5, -0.2, 0.35), (0.3, 0.2, 0.28), (0.9, -0.5, 0.24)):  # toadstools on the shroud
        q = sc.surface(pc + ey_ * 5 + ex_ * x + np.array([0, 0, z]), -ey_, reach=6)
        if q is not None:
            sc.capsule(q - ey_ * 0.1, q + ey_ * sz * 0.8 + ZUP * sz * 1.0, 0.1 * sz / 0.3, None, "#a89a74", k=0.04)
            sc.ellipsoid(q + ey_ * sz * 0.9 + ZUP * sz * 1.15, (sz * 1.1, sz * 1.1, sz * 0.45), "#8a4a3a", k=0.05)
    pR = f.J["gripR"] - np.array([0, 0, 0.25])
    pts = [pR]
    for i in range(5):
        pts.append(pts[-1] + np.array([rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 0.8]))
    for p in pts[1:]:
        sc.sphere(p, 0.2, "#b8ad88", k=0.05)
    sc.chain(pts, [0.1, 0.09, 0.08, 0.07, 0.06, 0.05], "#b8ad88", k=0.05)
    fc = H.p(0.56, -1.1, 0.06)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        o = H.x * np.cos(a) + H.up * np.sin(a)
        sc.ellipsoid(fc + o * 0.35 - H.fw * 0.1, (0.28, 0.16, 0.06), "#c8b36a", axes=(o, np.cross(H.fw, o)), k=0.03)
    sc.sphere(fc - H.fw * 0.15, 0.17, "#8a4a3a", k=0.02)
    for x, y, sz in ((0.7, 0.3, 0.55), (-0.6, 0.8, 0.42), (0.1, -0.3, 0.36)):
        b = H.p(x, y, 1.2)
        q = sc.surface(b + H.up * 3, -H.up, reach=4)
        b = q if q is not None else b
        sc.capsule(b - H.up * 0.1, b + H.up * sz * 1.6, 0.14 * sz / 0.5, None, "#a89a74", k=0.05)
        sc.ellipsoid(b + H.up * sz * 1.7, (sz * 1.1, sz * 1.1, sz * 0.45), "#8a4a3a", k=0.06)
    for _ in range(6):
        q = sc.surface(H.p(rng.uniform(-1.2, 1.2), rng.uniform(-0.8, 1.2), 4), -H.up, reach=5)
        if q is not None:
            with sc.tag("moss"):
                sc.ellipsoid(q, (0.45, 0.45, 0.18), MOSS[rng.integers(3)], k=0.2, noise=(0.06, 6, 1))
    return f


# ---------------------------------------------------------------- emplacement: the miner
def volley_gun(sc, P0, d, u, top, s=None):
    """An old seven-barrelled volley gun on a timber tripod, wooden spade grips at the breech (man_the_gun puts the
    hands on them). Returns the muzzle."""
    from specialists import EMPLACE_S, spade_grips, tripod
    s = s or EMPLACE_S
    d, u, v = frame(d, u)
    with sc.scaled(s, pivot=P0):
        sc.box(P0 + d * 1.1, (0.75, 1.2, 0.75), 0.2, C["WOOD"], axes=(v, d), k=0.08)
        for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
            o = v * np.cos(a) + u * np.sin(a)
            sc.capsule(P0 + d * 1.8 + o * 0.42, P0 + d * 8.4 + o * 0.42, 0.2, 0.18, RUST_DK, k=0.03)
        sc.capsule(P0 + d * 1.8, P0 + d * 8.4, 0.2, 0.18, RUST_DK, k=0.03)
        for t in (2.4, 5.0, 7.8):
            sc.torus(P0 + d * t, d, 0.62, 0.12, colour=C["BRONZE"], k=0.03, mat="metal")
        sc.cylinder(P0 + d * 8.5, d, 0.15, 0.3, 0.02, None, op="s", k=0.02)
        sc.capsule(P0 + d * 0.9 + v * 0.8, P0 + d * 0.9 + v * 1.5 - u * 0.4, 0.13, None, C["IRON"], k=0.02)  # crank
        sc.capsule(P0 + d * 0.9 + v * 1.5 - u * 0.4, P0 + d * 0.9 + v * 1.9 - u * 0.4, 0.2, None, C["WOOD"], k=0.03)
        spade_grips(sc, P0, d, u, C["WOOD"], C["IRON"])
    tripod(sc, P0, d, u, top, C["WOOD"], r=0.22, s=s)
    return P0 + d * 8.7 * s


def coffin_wall(sc, cy, rows=4, seed=0):
    """Coffins stacked on their backs as a breastwork across the front of the base. Returns the top height."""
    rng = np.random.default_rng(seed)
    z = 3.0
    hh = 2.35
    with sc.part("figure"):  # a wall several coffins high shapes the profile: figure part (impostor)
        for r in range(rows):
            x = rng.uniform(-0.4, 0.4)
            yaw = rng.uniform(-0.06, 0.06)
            q = np.array([x, cy, z + hh * r])
            ax = np.array([np.cos(yaw), np.sin(yaw), 0])
            coffin_shape(sc, q, ZUP, ax, 3.5, hh, (C["WOOD"], "#4a3a2a")[r % 2], noise=(0.03, 6, 1))
            for t in (-1.6, 1.6):
                sc.capsule(q + ax * t + np.array([0, -1.75, hh * 0.5]), q + ax * t + np.array([0, -1.95, hh * 0.5]),
                           0.22, None, C["IRON"], k=0.03)  # handles
    return z + hh * rows


def skel_emplacement(sc):
    """A dead miner hunkered on one knee behind a breastwork of stacked coffins, both bony fists on the spade grips
    of an old seven-barrelled volley gun on a timber tripod, a flash at the muzzles; a leather miner's cap with a
    candle burning on its front, a waistcoat and a rolled shirt sleeve, a pick on the coffins."""
    from specialists import gun_frame, man_the_gun
    f, H = dead(sc, 49, KNEEL, drop=KNEEL_DROP, lean=0.22, head_tilt=0.25)
    top = coffin_wall(sc, -7.5, seed=49)
    P0, d, u = gun_frame(f, top)
    man_the_gun(f, P0, d, u)
    m = volley_gun(sc, P0, d, u, top)
    ghost_flash(sc, m, d, seed=49, s=1.2)
    vest(sc, f, C["GREY"], buttons=C["IRON"])
    rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(-0.2,), knot=False)
    flat_cap(sc, H, C["LEATHER_DK"])
    cb = H.p(0, -1.75, 1.2)  # the cap candle in a little iron holder
    sc.box(cb, (0.35, 0.15, 0.35), 0.05, C["IRON"], axes=(H.x, H.up), k=0.02)
    sc.cylinder(cb - H.fw * -0.3 + H.up * 0.75, H.up, 0.22, 0.6, 0.05, OLD_BONE, k=0.04)
    sc.ellipsoid(cb + H.fw * 0.3 + H.up * 1.65, (0.17, 0.17, 0.36), FIRE, axes=(H.x, H.fw), k=0.02, mat="glow")
    with sc.part("figure"):  # a pick laid on the coffins (on top of the wall, so with it in the figure part)
        a = np.array([2.6, -7.4, top + 0.15])
        sc.capsule(a, a + np.array([-2.6, 0.3, 0.0]), 0.2, None, C["WOOD"], k=0.03)
        sc.chain([a + np.array([0.05, -1.2, 0.05]), a + np.array([0, 0, 0.1]), a + np.array([-0.05, 1.2, 0.05])],
                 [0.08, 0.28, 0.08], C["IRON"], k=0.05)
    return f


# ---------------------------------------------------------------- hypnotist
def skel_hypnotist(sc):
    """A dead mesmerist under a shroud hood: a gilt pocket-watch swung on its chain from a raised fist, the other
    bony hand splayed at the viewer, fingers wide, willing you to look at the watch. A velvet waistcoat with the
    watch-pocket empty."""
    f, H = dead(sc, 50, BRACED, rocks=[(6.4, -5.0, 1.2, 1.0, 0.5)], drop=1.0, lean=0.1, twist=0.2, head_tilt=0.1,
                head_turn=0.1, candle=(-6.2, 4.6))
    vest(sc, f, C["VELVET"], buttons=C["GILT"], z=(22.8, 17.4))
    cloak(sc, f, C["SHROUD_DK"], z0=6.0, r0=3.7, seed=50, tatters=6, sweep=1.2)
    mantle(sc, f, C["SHROUD_DK"], thick=0.22, noise=(0.05, 4, 0))
    rag_belt(sc, f, C["BLACK"], front=(), back=(), knot=False)
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-2.6, -3.2, 3.8)), rot(f, (-0.2, -0.25, 1)), rot(f, (1, 0, 0)),
               "fist", pole=(-1, 0.3, -1))
    pv = f.J["shoulderL"] + rot(f, (1.6, -5.4, -0.4))
    place_hand(f, L, pv, rot(f, (0.15, -0.1, 1)), rot(f, (0.1, -1, 0.05)), "open", pole=(1, 0.3, -1))
    sleeves(f, C["SHROUD_DK"], to=0.75, thick=0.3, flare=0.5)
    hood(sc, H, C["SHROUD_DK"])
    cowl(sc, f, H, C["SHROUD_DK"])
    g = f.J["gripR"]
    top = g - np.array([0, 0, 0.5])
    sw = unit((-0.6, -0.2, -1.0))
    n_l, sp = 12, 0.4
    cd = unit(np.cross(sw, (0, 1, 0)))
    for i in range(n_l):
        sc.torus(top + sw * sp * i, cd if i % 2 else unit(np.cross(sw, cd)), 0.2, 0.065, colour=C["GILT"], k=0.02,
                 sharp=1.0)
    sc.capsule(top - sw * 0.1, top + sw * sp * (n_l - 1), 0.05, None, C["GILT"], k=0.02)
    vf = unit(rot(f, (0.1, -1, 0)))
    wc = top + sw * (sp * n_l + 1.3)
    sx = unit(np.cross(vf, -sw))
    sc.cylinder(wc, vf, 1.3, 0.3, 0.12, C["GILT"], k=0.06)
    sc.cylinder(wc + vf * 0.32, vf, 1.05, 0.06, 0.03, C["PAPER"], k=0.02)
    sc.capsule(wc - sw * 1.2, top + sw * sp * (n_l - 1), 0.14, None, C["GILT"], k=0.03)
    sc.torus(wc - sw * 1.35, sx, 0.25, 0.08, colour=C["GILT"], k=0.02)
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        sc.sphere(wc + vf * 0.38 + (sx * np.cos(a) - sw * np.sin(a)) * 0.85, 0.07, C["BLACK"], k=0.01)
    sc.capsule(wc + vf * 0.4, wc + vf * 0.4 - sw * 0.7, 0.06, None, C["BLACK"], k=0.01)
    sc.capsule(wc + vf * 0.4, wc + vf * 0.4 + sx * 0.5, 0.06, None, C["BLACK"], k=0.01)
    return f


# ---------------------------------------------------------------- engineer: the gravedigger
def skel_engineer(sc):
    """The gravedigger, bent over a plunger detonator set on a coffin, both bony hands on the T-handle and about to
    push; the wire runs off across the dirt to a bundle of dynamite with a fizzing fuse. A flat cap, a waistcoat
    over the ribs, rolled sleeves, his spade on his back and a coil of wire at the hip."""
    CR = (((-2.5, -2.2, 9.2), (-2.7, 1.0, 4.1), (-0.3, -1, 0)), ((2.5, -3.4, 9.8), (2.7, -1.2, 4.1), (0.3, -1, 0)))
    f, H = dead(sc, 51, CR, drop=2.6, lean=0.55, twist=0.05, head_tilt=0.2, head_turn=0.25,
                rocks=[(6.6, 5.0, 1.2, 1.0, 0.5)])
    tie_sternum(sc, f)
    vest(sc, f, C["BROWN"], buttons=C["IRON"], z=(22.8, 17.6))
    rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(), knot=False)
    cy = -6.4
    with sc.part("base"):
        sc.box((0.4, cy, 3.9), (3.0, 1.25, 0.9), 0.2, C["WOOD"], k=0.08, noise=(0.03, 6, 1))
        sc.box((0.4, cy, 4.85), (3.1, 1.35, 0.12), 0.08, "#4a3a2a", k=0.04)
    bx = np.array([0.4, cy, 5.95])
    sc.box(bx, (1.2, 0.9, 0.95), 0.12, "#40382c", k=0.06)
    sc.box(bx + np.array([0, -0.92, 0.1]), (0.8, 0.06, 0.5), 0.04, C["PAPER"], k=0.02)  # a faded maker's label
    for e in (-1, 1):
        sc.cylinder(bx + np.array([e * 0.8, 0.3, 1.0]), (0, 0, 1), 0.18, 0.14, 0.04, C["GILT"], k=0.02)
    tb = bx + np.array([0, 0, 6.0])
    sc.capsule(bx + np.array([0, 0, 0.9]), tb, 0.22, None, C["IRON"], k=0.03)
    ex = np.array([1.0, 0, 0])
    sc.capsule(tb - ex * 1.5, tb + ex * 1.5, 0.3, None, C["WOOD"], k=0.04)
    for sd, e in ((R, -1), (L, 1)):
        grip_on(f, sd, tb + ex * e * 0.95, ex, (0, 0.3, -1), pole=(e, 0.2, 0.4))
    flat_cap(sc, H, C["GREY"])
    ch = np.array([-6.0, 4.8, 3.6])
    for i, o in enumerate(((0, 0), (0.6, 0.2), (0.3, -0.5))):
        sc.capsule(ch + (o[0], o[1], -0.4), ch + (o[0] + 0.3, o[1] - 0.2, 1.6), 0.36, None, "#8a3a2a", k=0.05)
    sc.torus(ch + (0.35, -0.1, 0.6), (0.15, -0.1, 1), 0.85, 0.12, colour=C["LEATHER_DK"], k=0.03)
    for e in (-1, 1):
        a = bx + np.array([e * 0.8, 0.3, 1.05])
        mid = np.array([-2.8 + e * 0.3, -0.5, 3.15])
        sc.chain([a, a + np.array([e * 0.6, 0.6, -0.2]), bx + np.array([-1.4, 1.0, -0.9]), mid, ch + (0.4, -0.2, 1.2)],
                 [0.08] * 5, C["BLACK"], k=0.05)
    sc.sphere(ch + (0.6, -0.4, 1.9), 0.3, FLASH, k=0.04, mat="glow")
    star_burst(sc, ch + (0.6, -0.4, 1.9), FIRE, count=7, r_in=0.2, r_out=0.9, rad=0.07, seed=51)
    bk = unit(rot(f, (0, 1, 0)))
    q, _ = back_of(sc, f, 1.2, 20.0, off=0.35)
    hd = unit(rot(f, (-0.4, 0, 1)))
    sc.capsule(q - hd * 4.0, q + hd * 3.0, 0.2, None, C["WOOD"], k=0.03)
    sc.box(q - hd * 5.0, (0.8, 1.05, 0.1), 0.1, C["IRON"], axes=(rot(f, (1, 0, 0.4)), hd), k=0.05)
    sc.capsule(q + hd * 3.0 - rot(f, (0.5, 0, 0)), q + hd * 3.0 + rot(f, (0.5, 0, 0)), 0.17, None, C["WOOD"], k=0.03)
    sc.capsule(q + hd * 2.5, f.J["shoulderL"] + np.array([0, 0.2, 0.4]), 0.12, None, C["LEATHER_DK"], k=0.03)
    hip = f.J["hipL"] + rot(f, (0.7, 0, 1.0))
    sc.torus(hip, rot(f, (1, 0, 0)), 0.9, 0.3, colour="#5a4a30", k=0.06, noise=(0.03, 10, 2))
    return f


# ---------------------------------------------------------------- hostage: the deposed king
def skel_hostage(sc):
    """A dead king taken by the enemy: forced down on both knees in the rags of a velvet robe, his crown knocked
    off and lying in the dirt, wrists manacled behind on a chain run to an iron stake, the skull locked in a rusted
    gibbet cage."""
    KN2 = (((-1.9, -1.6, 3.9), (-1.9, 3.6, 4.1), (0, 1, -0.2)), ((1.9, -1.4, 3.9), (1.9, 3.8, 4.1), (0, 1, -0.2)))
    f, H = dead(sc, 52, KN2, drop=6.0, lean=0.12, twist=0.1, head_tilt=0.35, head_turn=-0.2, roll=0.25,
                candle=(6.0, -4.8))
    # the robe in two pieces so the arms pinned behind him stay outside the cloth: an ermine-hemmed royal
    # shoulder-cape draped over the upper arms and elbows (wide enough to fall round them), and the robe's long
    # back skirt from the belt down, behind which the manacled fists rest
    rng = np.random.default_rng(52)
    sR, sL = f.J["shoulderR"], f.J["shoulderL"]
    top = (sR + sL) / 2
    back = rot(f, (0, 1, 0))
    z0, z1 = 12.9, top[2] + 0.4
    bot = f.t(0, 0.35, z0 + f.drop) * np.array([1, 1, 0]) + np.array([0, 0, z0])
    capel = dict(expo=1.2, squash=1.0, folds=9, famp=0.35, lean=(top[0] - bot[0], top[1] - bot[1]), k=0.2,
                 clip=(unit(-back), top - back * 0.6), clipk=0.1)
    sc.cone(bot[0], bot[1], z0, z1, 3.75, 2.6, C["VELVET"], shell=0.15, noise=(0.05, 3, 0), **capel)
    sc.cone(bot[0], bot[1], z0, z1, 3.75, 2.6, C["FEATHER"], shell=0.3, noise=(0.04, 10, 0),
            clip2=((0, 0, 1), (0, 0, z0 + 0.75)), **capel)  # the ermine hem
    for i in range(16):  # ermine tails
        a = np.radians(rng.uniform(10, 170)) + np.pi
        o = unit(rot(f, (np.cos(a), -np.sin(a), 0)))
        p = sc.surface(bot + o * 6.0 + np.array([0, 0, rng.uniform(0.2, 0.55)]), -o, reach=4.0)
        if p is not None:
            sc.ellipsoid(p - o * 0.02, (0.1, 0.1, 0.2), C["BLACK"], axes=(np.cross(o, ZUP), ZUP), k=0.02)
    mantle(sc, f, C["VELVET"], thick=0.24, noise=(0.05, 4, 0))
    sk0, sk1 = 5.6, 11.4
    sb = f.t(0, 0.4, sk0 + f.drop) * np.array([1, 1, 0])
    st = f.J["pelvis"]
    sc.cone(sb[0], sb[1], sk0, sk1, 3.3, 1.75, C["VELVET"], expo=1.3, squash=1.0, folds=9, famp=0.45,
            lean=(st[0] - sb[0], st[1] - sb[1]), shell=0.15, k=0.2, noise=(0.06, 3, 0),
            clip=(unit(-back), st + back * 0.2), clipk=0.1)
    for i in range(6):  # torn strips off the robe's hem
        a = np.radians(rng.uniform(30, 150))
        o = unit(rot(f, (np.cos(a), np.sin(a), 0)))
        p = sc.surface(np.array([sb[0], sb[1], sk0]) + o * 5.5 + np.array([0, 0, 0.5]), -o, reach=3.0)
        if p is None:
            continue
        p = p - o * 0.1
        q = p + np.array([0, 0, -rng.uniform(1.0, 2.0)]) + o * 0.25
        q[2] = max(q[2], 3.4)
        sc.chain([p + (0, 0, 0.4), (p + q) / 2 + o * 0.05, q], [0.2, 0.17, 0.1], C["VELVET"], k=0.08,
                 noise=(0.04, 5, 1))
    rag_belt(sc, f, C["CRIMSON"], front=(0.0,), back=(), seed=52)
    for sd in (R, L):
        x = sgn(sd)
        place_hand(f, sd, f.t(x * 0.55, 3.4, 15.9 + 0.3 * x), rot(f, (-x * 0.3, 0.2, -1)), rot(f, (-x, 0, 0)), "fist",
                   pole=(x, 1.0, 0.1))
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
    c = H.p(0, 0.15, 0.15)
    for nrm, R_, Rv in ((H.x, 1.95, 2.25), (H.fw, 1.75, 2.25)):
        sc.torus(c, nrm, R_, 0.13, Rv=Rv, u=H.up if nrm is H.x else H.x, colour=I, k=0.03,
                 clip=(-H.up, H.p(0, 0, -1.5)), clipk=0.03)
    sc.torus(H.p(0, 0.15, -0.55), H.up, 1.6, 0.15, Rv=1.85, u=H.x, colour=I, k=0.03)
    sc.torus(H.p(0, 0.15, -1.75), H.up, 1.3, 0.14, Rv=1.5, u=H.x, colour=I, k=0.03)
    for a in (0.6, -0.6, 2.4, -2.4):
        sc.capsule(H.p(np.sin(a) * 1.55, np.cos(a) * 1.7 + 0.15, -0.55), H.p(np.sin(a) * 1.25, np.cos(a) * 1.45 + 0.15,
                   -1.75), 0.11, None, I, k=0.02)
    sc.torus(H.p(0, 0.15, 2.5), H.x, 0.38, 0.12, colour=IL, k=0.02)
    sc.sphere(H.p(1.5, -1.0, 0.0), 0.2, IL, k=0.02)
    sc.box(H.p(1.75, -1.0, -0.45), (0.35, 0.3, 0.4), 0.06, I, axes=(H.x, H.fw), k=0.03)
    with sc.part("base"):  # the crown, knocked off and lying tipped in the dirt
        gc = np.array([-5.2, -4.4, 3.45])
        up = unit((0.5, -0.3, 0.8))
        x_, _ = perp_frame(up)
        y_ = np.cross(up, x_)
        sc.torus(gc, up, 1.2, 0.22, colour=C["GILT"], k=0.04, mat="metal")
        for i in range(7):
            a = 2 * np.pi * i / 7
            o = x_ * np.cos(a) + y_ * np.sin(a)
            hh = 0.4 if i in (2, 5) else 0.95
            sc.capsule(gc + o * 1.2, gc + o * 1.3 + up * hh, 0.24, 0.07, C["GILT"], k=0.04, mat="metal")
        sc.sphere(gc + x_ * 1.35 + up * 0.1, 0.24, C["CRIMSON"], k=0.02, sharp=1.0)
    return f


# ---------------------------------------------------------------- ghillie: the poacher in the barrow
def skel_ghillie(sc):
    """A dead poacher laid out flat in a shallow scrape, under a matted shroud of grave-cloth, rags, moss and dead
    grass; only the hooded skull and the rag-wrapped long fowling piece with its brass telescope poke out, on a
    forked-stick rest. Lies across the base so the gun reads in profile."""
    from body import Figure
    import raiders as rd
    seed = 53
    rng = np.random.default_rng(seed)
    STR = (C["BROWN"], C["SHROUD_DK"], "#3e4632", sa.MOSS[0], sa.MOSS[1], C["SHROUD"], "#4a4038", "#5a5236", C["MOSS"])
    TWIG = ("#3e2e1e", "#4e3a24", "#2e241a")
    sa.big_base(sc, seed)
    host_materials(sc)
    sc.material("matte", *sa.MOSS, "#3e4632", "#4a4038", "#5a5236")
    f = Figure(sc, BONE, build="slim", head_tilt=-0.95, head_turn=0.0)
    free_foot(f, (R, L))
    lay = rd.Laid(1.36, f.J["pelvis"], (0, 4.2, 4.2), yaw=-0.75)
    with lay.yaw(sc):
        legsB = {R: ((-4.4, 8.2, 3.7), (-4.0, 12.6, 3.6), (0.2, 1, -0.3)),
                 L: ((2.4, 9.6, 3.7), (3.6, 12.8, 3.6), (0.35, 0.35, -1))}
        with lay.pitch(sc):
            pose = tuple((lay.local(legsB[sd][0]), lay.local(legsB[sd][1]), lay.locald(legsB[sd][2])) for sd in (R, L))
            bones(sc, f, pose)
            H = skull(sc, f)
            eyeB = lay.B(H.p(-0.56, -1.0, 0.06))
            hcB, fwB = lay.B(H.c), unit(lay.Bd(H.fw))
            dB, uB = unit((0.0, -1, -0.04)), np.array([0, 0, 1.0])
            P0B = eyeB + dB * 2.2 - uB * 1.3
            P0, d, u = lay.local(P0B), lay.locald(dB), lay.locald(uB)
            hold(f, P0, d, u, fore=3.0, poleR=lay.locald((-1, 0.2, -1)), poleL=lay.locald((1, 0.2, -1)), girth=0.2)
            arms = {sd: [lay.B(f.J[k + sd]) for k in ("shoulder", "elbow", "wrist")] for sd in (R, L)}
        musket(sc, P0B, dB, uB, scope=True)
        for i, t in enumerate((4.6, 5.6, 6.6)):
            c = P0B + dB * t
            sc.torus(c, dB, 0.45, 0.16, colour=STR[i % len(STR)], k=0.05, noise=(0.03, 8, 2))
            e = c + np.array([rng.uniform(-0.5, 0.5), 0, -rng.uniform(1.0, 1.6)])
            e[2] = max(e[2], 3.2)
            sc.capsule(c - uB * 0.4, e, 0.14, 0.06, STR[(i + 3) % len(STR)], k=0.04, noise=(0.03, 8, 2))
        bp = P0B + dB * 6.2 - uB * 0.3  # a forked stick for a rest
        foot = np.array([bp[0], bp[1] - 0.2, 3.0])
        sc.capsule(foot, bp - uB * 0.3, 0.2, 0.17, TWIG[1], k=0.05)
        for sx in (-1, 1):
            sc.capsule(bp - uB * 0.35, bp + np.array([sx * 0.55, 0, 0.45]), 0.14, 0.1, TWIG[1], k=0.04)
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
        sc.ellipsoid(hcB - fwB * 0.45 + (0, 0, 0.3), (2.1, 2.35, 2.0), STR[1], k=0.4, noise=(0.12, 4, 0),
                     clip=(fwB, hcB + fwB * 0.5))
        sc.capsule(hcB - fwB * 0.9 + (0, 0, 0.6), (0, -0.7, 5.5), 1.4, 1.6, STR[1], k=0.6, noise=(0.12, 4, 0))
        for a in np.linspace(-2.4, 2.4, 11):
            p = hcB + fwB * 0.55 + np.array([np.sin(a) * 1.9, 0, np.cos(a) * 1.9]) * np.array([1, 0, 1])
            q = p - fwB * 0.45
            dn = unit(np.array([np.sin(a) * 0.6, -0.4, -1.0]))
            sc.capsule(q, q + dn * rng.uniform(0.9, 1.6), 0.17, 0.09, STR[rng.integers(len(STR))], k=0.06,
                       noise=(0.03, 9, 1))
        for sd in (R, L):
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


# ---------------------------------------------------------------- cavalry: the dead knight
def host_body(sc, f, pose, lifted=(R, L), eye=None):
    """Bones and skull for a figure built outside dead() (mounted, seated as crew): returns H."""
    host_materials(sc)
    free_foot(f, lifted)
    bones(sc, f, pose)
    return skull(sc, f, eye=eye)


def skel_cavalry(sc):
    """A dead knight on a dead horse: a bare-boned charger with a mane and tail of rotted horsehair, a crimson
    saddle-cloth gone to tatters; the knight in mail and a faded surcoat under a crested nasal helm, rising in the
    stirrups with a longsword swept up, reins in the other fist."""
    import mounts as mt
    seed = 54
    sa.big_base(sc, seed, radius=15, rocks=[(10, 8, 1.5, 1.2, 0.6), (-9, -9, 1.2, 1.0, 0.4)])
    J = sa.bone_horse(sc)
    mt.saddle(sc, J, C["LEATHER_DK"])
    # the saddle-cloth: on a bare ribcage the mounts' full barrel drape read as a red ball inside the ribs, so only
    # a blanket laid over the top of the ribs, its hem rotted into a few hanging tatters down the flanks
    s_ = J["saddle"]
    sc.ellipsoid(s_ + (0, 0.0, -4.1), (3.95, 3.9, 4.3), C["CRIMSON"], shell=0.2, k=0.15, sharp=0.95,
                 clip=((0, 0, -1), s_ + (0, 0, -2.9)), clipk=0.1, noise=(0.03, 6, 0))
    rng = np.random.default_rng(seed)
    for x in (-1, 1):
        sc.capsule(s_ + (x * 3.75, -2.6, -2.95), s_ + (x * 3.75, 2.6, -2.95), 0.14, None, C["GILT"], k=0.05)
        for y in (-2.2, -0.8, 0.6, 1.9):
            ln = rng.uniform(1.0, 2.2)
            top = s_ + np.array([x * 3.78, y + rng.uniform(-0.2, 0.2), -2.8])
            sc.box(top + np.array([x * 0.05, 0, -ln / 2]), (0.08, rng.uniform(0.3, 0.5), ln / 2), 0.06, C["CRIMSON"],
                   axes=((1, 0, 0), (0, 1, 0)), k=0.08, noise=(0.03, 6, 0))
    rings = mt.bridle(sc, J, C["LEATHER_DK"], C["IRON"])
    f = sa.Figure_(sc, drop=mt.SEAT, lean=0.1, twist=0.2, head_turn=-0.2, head_tilt=-0.15)
    pose = tuple((np.array(mt.SEAT_LEGS[sd][0]), np.array(mt.SEAT_LEGS[sd][1]), (sgn(sd) * 0.1, -1, 0)) for sd in (R, L))
    H = host_body(sc, f, pose)
    mail(sc, f, tear=False)
    tabard(sc, f, C["LINEN"], z=(22.9, 15.0), w=1.3)
    tabard(sc, f, C["LINEN"], z=(22.9, 15.0), w=1.3, back=True)
    cloak(sc, f, C["CRIMSON"], z0=19.5, r0=3.6, seed=seed, tatters=5, sweep=2.2)
    for sd in (R, L):
        kn, an = (np.array(p) for p in mt.SEAT_LEGS[sd])
        st = an + np.array([0, -1.0, -1.2])
        sc.torus(st + (0, 0, 0.75), (0, 1, 0), 0.85, 0.13, colour=C["IRON"], k=0.03, sharp=1.0)
        sc.box(st + (0, 0, -0.05), (0.85, 0.35, 0.08), 0.04, C["IRON"], k=0.02)
        sc.capsule(st + (0, 0, 1.55), J["saddle"] + (sgn(sd) * 2.4, -0.8, -1.0), 0.12, None, C["LEATHER_DK"], k=0.04)
    hc = unit(rot(f, (-0.3, 0.25, 1)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-1.4, 0.4, 4.4)), hc, rot(f, (1, 0, 0)), pole=(-1, 0.4, -0.3))
    hand = mt.rein_hand(f)
    c2_sword(sc, f.J["gripR"], hc, length=11.0, width=0.6, blade=STEEL, hilt=RUST_DK, grip=C["LEATHER_DK"],
             guard=2.0, face=rot(f, (0, -1, 0)), thick=0.14)
    mt.reins(sc, rings, hand, C["LEATHER_DK"])
    sleeves(f, C["MAIL"], to=0.6, thick=0.2, noise=(0.05, 14, 0))
    nasal_helm(sc, H, RUST, rim=RUST_DK, crest=C["CRIMSON"], cheeks=True)
    return f


# ---------------------------------------------------------------- rider and bike: the dead despatch courier
def bike(sc, seed, rider=True, sidecar=True):
    """The rusted old motorcycle with a coffin for a sidecar (sidecar=False: without), its own spoked wheel under
    it; a warm headlamp, smoke from the exhaust. Returns (hb, zc): the handlebar centre and wheel-centre height."""
    W = 2.9
    zc = 3.0 + W
    yf, yr = -8.0, 6.4
    sa.wheel(sc, np.array([0, yf, zc]), W, 1.0)
    sa.wheel(sc, np.array([0, yr, zc]), W, 1.0)
    M, MD = "#2c2a28", C["IRON"]
    for x in (-0.55, 0.55):
        sc.capsule((x, yf, zc), (x, yf + 2.0, zc + 6.6), 0.22, None, MD, k=0.04)
        sc.capsule((x, yr, zc), (x, yr - 4.4, zc + 1.4), 0.2, None, MD, k=0.04)
        sc.capsule((x, yr, zc), (x, yr - 3.0, zc + 4.2), 0.2, None, MD, k=0.04)
    sc.ellipsoid((0, yf + 0.2, zc + W * 0.6), (0.9, 2.6, 0.25), M, axes=((1, 0, 0), unit((0, 1, 0.9))), k=0.1)
    sc.ellipsoid((0, yr + 0.6, zc + W * 0.6), (0.9, 2.8, 0.25), M, axes=((1, 0, 0), unit((0, 1, -0.9))), k=0.1)
    sc.capsule((0, yf + 2.2, zc + 6.4), (0, yr - 3.4, zc + 4.4), 0.32, None, MD, k=0.06)
    sc.capsule((0, yf + 2.2, zc + 6.0), (0, -1.0, zc - 0.6), 0.3, None, MD, k=0.06)
    sc.capsule((0, -1.0, zc - 0.6), (0, yr - 2.0, zc - 0.2), 0.3, None, MD, k=0.06)
    sc.box((0, -1.4, zc + 0.8), (1.5, 2.1, 1.6), 0.35, "#3a3a34", k=0.1, noise=(0.03, 5, 0))
    for x in (-1, 1):  # saddlebags, one buckle undone
        bq = np.array([x * 1.15, yr - 1.2, zc + 2.6])
        sc.box(bq, (0.6, 1.5, 1.2), 0.25, C["LEATHER"], k=0.1, noise=(0.03, 5, 0))
        sc.box(bq + np.array([x * 0.62, 0, 0.5]), (0.06, 0.25, 0.2), 0.03, C["GILT"], k=0.02)
    for z in np.linspace(zc + 0.0, zc + 2.2, 5):
        sc.cylinder((0, -2.4, z + 0.4), (0, 0, 1), 1.5, 0.09, 0.03, C["IRON"], k=0.02)
    sc.ellipsoid((0, -2.4, zc + 6.0), (1.7, 3.3, 1.25), M, k=0.2)
    sc.ellipsoid((0, 2.0, zc + 5.6), (1.2, 1.9, 0.45), C["LEATHER_DK"], k=0.1)
    for x in (-1, 1):
        sc.capsule((x * 0.5, 2.8, zc + 5.3), (x * 0.6, 3.2, zc + 3.6), 0.12, None, C["IRON"], k=0.02)
    hb = np.array([0, yf + 2.2, zc + 7.2])
    sc.capsule(hb + (-2.7, 0.9, 0.5), hb + (2.7, 0.9, 0.5), 0.17, None, C["IRON"], k=0.03)
    sc.capsule(hb, hb + (0, 0.9, 0.5), 0.25, None, C["IRON"], k=0.03)
    for x in (-1, 1):
        sc.capsule(hb + (x * 2.7, 0.9, 0.5), hb + (x * 3.3, 1.2, 0.5), 0.26, None, C["BLACK"], k=0.03)
    lc, ld = hb + np.array([0, -1.2, -0.6]), unit((0, -1, -0.1))
    sc.sphere(lc - ld * 0.3, 0.8, RUST_DK, k=0.08)
    sc.cylinder(lc + ld * 0.3, ld, 0.76, 0.18, 0.06, C["GILT"], k=0.04)
    sc.cylinder(lc + ld * 0.45, ld, 0.62, 0.06, 0.03, K["GHOST_LT"] if rider else C["GLASS"], k=0.02,
                mat="glow" if rider else "gloss")
    for x in (-1, 1):
        sc.capsule((x * 0.4, -0.4, zc - 0.4), (x * 1.7, -0.4, zc - 0.4), 0.18, None, C["IRON"], k=0.03)
    ex = [(-1.0, -1.6, zc + 0.4), (-1.3, 0.6, zc - 0.9), (-1.3, 5.0, zc - 0.2), (-1.3, 8.6, zc + 0.4)]
    sc.chain([np.array(p) for p in ex], [0.3] * 4, RUST_DK, k=0.08)
    sx = 5.4
    if not sidecar:
        return hb, zc
    sa.wheel(sc, np.array([sx + 2.0, 1.4, 3.0 + 2.2]), 2.2, 0.8)
    sc.capsule((0.3, -1.0, zc - 0.4), (sx + 2.0, 1.4, 5.2), 0.22, None, MD, k=0.04)
    sc.capsule((0.3, yr - 1.4, zc + 0.0), (sx + 1.0, 4.2, 5.6), 0.22, None, MD, k=0.04)
    with sc.dense(1.2):
        cq = np.array([sx, -0.6, 6.2])
        coffin_shape(sc, cq - np.array([0, 0, 1.0]), (0, 0, 1), (0, -1, 0), 4.8, 2.2, C["WOOD"], noise=(0.03, 6, 1))
        coffin_shape(sc, cq + np.array([0, 0, 0.6]), (0, 0, 1), (0, -1, 0), 4.4, 1.2, None, op="s")
    for t in (-2.6, 2.4):
        sc.capsule(cq + (-1.55, t, 1.15), cq + (1.55, t, 1.15), 0.1, None, C["IRON"], k=0.03)
    for t in (-1.0, 1.6):  # a sack of post in the coffin
        sc.ellipsoid(cq + np.array([0, t, 0.6]), (1.0, 1.2, 0.8), C["SHROUD"], k=0.2, noise=(0.05, 5, 0))
    return hb, zc


def skel_rider(sc):
    """A dead despatch courier hunched over a rusted old motorcycle with a coffin for a sidecar full of undelivered
    post: a leather flying helmet and goggles, a long scarf streaming back, a long leather coat, a flintlock horse
    pistol punched out and firing in one fist, the other hand on the bars."""
    seed = 55
    sa.big_base(sc, seed, radius=14.5, nbones=3)
    host_materials(sc)
    hb, zc = bike(sc, seed, sidecar=False)
    SEATP = (((-2.3, -4.2, 11.0), (-1.8, -0.9, 6.2), (0, -1, -0.2)), ((2.3, -4.2, 11.0), (1.8, -0.9, 6.2), (0, -1, -0.2)))
    f = sa.Figure_(sc, drop=16.9 - (zc + 6.3), lean=0.42, twist=0.15, head_turn=-0.25, head_tilt=0.2)
    H = host_body(sc, f, SEATP)
    tie_sternum(sc, f)
    cloak(sc, f, C["LEATHER"], z0=zc + 6.6, r0=3.0, seed=seed, tatters=11, sweep=3.0)
    mantle(sc, f, C["LEATHER"], thick=0.22, noise=(0.04, 5, 0))
    place_hand(f, L, hb + (2.9, 1.0, 0.5), (1, 0, 0), (0, 0, -1), "grip", pole=(1, 0.3, -0.6))
    ad = unit(rot(f, (-0.25, -1, 0.05)))
    gax = pistol_hand(f, R, f.J["shoulderR"] + rot(f, (-1.4, -5.4, 0.2)), ad, pole=(-1, 0.3, -0.6))
    m = flintlock(sc, f.J["gripR"], gax, ad)
    ghost_flash(sc, m, ad, seed=55, s=0.9)
    sleeves(f, C["LEATHER"], to=0.8, thick=0.3)
    flying_cap(sc, H, C["LEATHER_DK"])
    # a long silk scarf wound round the neck bones, knotted, the two flat tails flagging back in the wind
    from riders import flying_scarf
    U = unit(f.J["head"] - f.J["neck"])
    nk = f.J["neck"] + U * 0.75
    flying_scarf(sc, nk, U, (0.15, 1.0, 0.1), C["LINEN"], seed=seed, tails=((7.2, 1.2), (5.0, 0.95)), wrap=0.72)
    return f


def skel_bike(sc):
    """The despatch courier's motorcycle and coffin sidecar parked without him (three wheels: it stands on its
    own), the engine cold, his leather flying helmet and goggles left on the saddle and the scarf over the bars."""
    seed = 55
    sa.big_base(sc, seed, radius=14.5, nbones=3)
    host_materials(sc)
    hb, zc = bike(sc, seed, rider=False)
    s0 = np.array([0, 2.0, zc + 6.05])  # the helmet on the saddle, crown up, flaps hanging
    sc.ellipsoid(s0 + ZUP * 0.6, (1.45, 1.6, 1.05), C["LEATHER_DK"], k=0.12, clip=((0, 0, -1), s0 + ZUP * 0.15),
                 noise=(0.03, 6, 0))
    for x in (-1, 1):
        sc.ellipsoid(s0 + np.array([x * 1.3, 0.2, 0.0]), (0.28, 0.7, 0.8), C["LEATHER_DK"], axes=((1, 0, 0), (0, 1, 0)),
                     k=0.12)
        g = s0 + np.array([x * 0.55, -1.4, 0.9])
        sc.torus(g, unit((0, -1, 0.5)), 0.42, 0.13, colour=C["GILT"], k=0.03)
        sc.cylinder(g, unit((0, -1, 0.5)), 0.35, 0.06, 0.02, C["GLASS"], k=0.02, mat="gloss")
    sc.chain([hb + (-1.6, 0.9, 0.6), hb + (-0.4, 0.8, 0.9), hb + (0.8, 0.9, 0.6), hb + (1.4, 0.6, -1.2),
              hb + (1.5, 0.3, -3.0)], [0.38, 0.4, 0.36, 0.3, 0.2], C["LINEN"], k=0.12, noise=(0.04, 6, 1))
    from characters2 import _beast_fig
    return _beast_fig({"head": hb})


# ---------------------------------------------------------------- packrat: the hoarder
def skel_packrat(sc):
    """A dead porter bent nearly double under a giant coffin, far too big for him, strapped lengthways down his
    back with its head end reared up over his skull. His knees buckle, his spine bows and both bony fists haul on
    the shoulder straps. Only three other things: a coil of rope on the lid, a shovel lashed across it and a lantern
    swinging off the side."""
    BENT = (((-2.3, -2.0, 8.4), (-2.7, 1.4, 4.1), (-0.3, -1, 0)), ((2.3, -3.6, 8.8), (2.6, -0.8, 4.1), (0.3, -1, 0)))
    f, H = dead(sc, 56, BENT, rocks=[(6.4, -5.0, 1.2, 1.0, 0.5)], drop=3.0, lean=0.8, twist=-0.1, head_turn=0.25,
                head_tilt=0.25, roll=0.12, candle=(-6.2, -4.8))
    tie_sternum(sc, f)
    rag_belt(sc, f, C["OCHRE"], front=(0.2,), back=(), seed=56)
    flat_cap(sc, H, C["GREY"])
    for sd in (R, L):
        x = sgn(sd)
        place_hand(f, sd, onto(sc, f.t(x * 1.3, -6, 22.6), tfront(f, 22.6), off=0.9), (0, 0, 1), rot(f, (0, 1, 0)), "fist",
                   pole=(x, 0.2, -1))
    # the coffin: lid outward, laid along his bowed spine from the nape to well below the waist, its head end
    # stopping short of the skull, and lifted clear of the bones under its whole footprint
    T, S_ = 2.6, 7.6
    ub = unit(f.J["neck"] - f.J["pelvis"])
    bk = ortho(ub, rot(f, (0, 1, 0)))
    sd_ = unit(np.cross(ub, bk))
    c0 = f.J["neck"] + ub * (1.2 - S_)
    hmax = 0.0
    for t in np.linspace(-1, 1, 11):
        for x in (-0.42, -0.2, 0.0, 0.2, 0.42):
            p_ = c0 + ub * t * S_ + sd_ * x * S_ * (1.0 if t < 0.55 else 0.7)
            h_ = sc.surface(p_ + bk * 8, -bk, reach=12)
            if h_ is not None:
                hmax = max(hmax, float(np.dot(h_ - c0, bk)))
    q = c0 + bk * (hmax + 0.2)
    coffin_shape(sc, q, bk, ub, S_, T, C["WOOD"], noise=(0.03, 6, 1))
    lid = q + bk * T
    coffin_shape(sc, lid - bk * 0.05, bk, ub, S_ * 1.03, 0.35, "#4a3626")  # the lid, a lip proud of the box
    lid = lid + bk * 0.3
    for e in (-1, 1):  # brass handles down both sides
        for t in (-0.45, 0.25):
            hp = q + bk * T * 0.5 + ub * t * S_ + sd_ * e * (0.5 * S_ * (0.82 if t > 0 else 0.7) + 0.05)
            sc.torus(hp + sd_ * e * 0.25, ub, 0.55, 0.12, Rv=0.3, u=sd_, colour=C["GILT"], k=0.03)
    sc.box(lid + ub * 0.35 * S_, (0.9, 0.6, 0.06), 0.05, C["GILT"], axes=(sd_, ub), k=0.02)  # name plate
    # shoulder straps from the coffin's sides over the shoulders to the fists, and a belly band round it
    for i, x in enumerate((-1, 1)):
        sh = f.J["shoulder" + (R if x < 0 else L)]
        top = q + ub * 0.55 * S_ + sd_ * x * 0.28 * S_ + bk * 0.3
        front = onto(sc, f.t(x * 1.3, -6, 21.6), tfront(f, 21.6), off=0.1)
        sc.chain([top, sh + np.array([0, 0, 0.9]) + bk * 0.2, sh + (front - sh) * 0.5 + np.array([0, 0, 0.6]),
                  front, front - ub * 3.0], [0.22] * 5, C["LEATHER_DK"], k=0.06)
    for t in (-0.25, 0.4):
        c0 = q + ub * t * S_
        w = 0.5 * S_ * (0.7 if t < 0 else 0.86) + 0.1
        sc.chain([c0 - sd_ * w + bk * 0.2, c0 - sd_ * w + bk * (T + 0.5), c0 + sd_ * w + bk * (T + 0.5),
                  c0 + sd_ * w + bk * 0.2], [0.16] * 4, C["LEATHER_DK"], k=0.05)
    # 1. a coil of rope on the lid
    rc = lid + ub * -0.05 * S_ + sd_ * 0.9 + bk * 0.25
    for i in range(3):
        sc.torus(rc + bk * 0.22 * i, bk, 1.15 - 0.06 * i, 0.22, colour=C["STRAW"], k=0.08, noise=(0.03, 8, 1))
    # 2. a shovel lashed diagonally across the lid
    shd = unit(ub * 1.0 + sd_ * 0.45)
    s0 = lid + bk * 0.3 - shd * 3.6 - sd_ * 0.6
    sc.capsule(s0, s0 + shd * 7.2, 0.19, None, C["WOOD"], k=0.03)
    sc.capsule(s0 - unit(np.cross(shd, bk)) * 0.5, s0 + unit(np.cross(shd, bk)) * 0.5, 0.17, None, C["WOOD"], k=0.03)
    sc.box(s0 + shd * 8.0, (0.85, 1.1, 0.1), 0.12, C["IRON"], axes=(unit(np.cross(bk, shd)), shd), k=0.05)
    # 3. a lantern swinging off the coffin's side
    hk = q + ub * 0.1 * S_ + sd_ * (0.5 * S_ * 0.78 + 0.4) + bk * T * 0.5
    sc.capsule(hk - sd_ * 0.6, hk, 0.12, None, C["IRON"], k=0.02)
    sc.capsule(hk, hk - np.array([0, 0, 1.4]), 0.08, None, C["IRON"], k=0.02)
    carriage_lamp(sc, hk - np.array([0, 0, 2.4]), rot(f, (1, 0, 0)), s=0.7)
    return f


# ---------------------------------------------------------------- wounded: the farmer
def skel_wounded(sc):
    """A dead farmer down on one knee and hit, in the way the dead are hit: the skull cracked open, one bony hand
    pressed to the stove-in ribs, the other hanging on a pitchfork planted as a crutch; hairline fractures and chips
    in the long bones, a snapped rib sprung out. The shot-off bones lie about him: a forearm, finger bones, rib
    ends. A rotted smock vest, a rope belt."""
    f, H = dead(sc, 57, KNEEL, drop=KNEEL_DROP + 0.3, lean=0.3, twist=0.2, head_tilt=0.35, head_turn=-0.2, roll=0.3)
    vest(sc, f, C["SHROUD"], z=(22.6, 16.6), w=0.85)
    rag_belt(sc, f, C["STRAW"], front=(), back=(), knot=True, seed=57)
    F = H.F
    c0 = F(0, -0.12, 0.16)
    crack = []
    for x, y, z in ((-0.2, 0.75, 0.45), (-0.45, 0.45, 0.8), (-0.25, 0.1, 1.0), (-0.5, -0.3, 0.92), (-0.35, -0.7, 0.7)):
        dr = unit(F(x, y, z) - c0)
        q = sc.surface(c0 + dr * 4, -dr, reach=4)
        if q is not None:
            crack.append(q - dr * 0.05)
    sc.chain(crack, [0.15, 0.18, 0.14, 0.16, 0.1][:len(crack)], EYE, k=0.03, sharp=1.0, mat="matte")
    butt = np.array(f.J["shoulderR"][:2].tolist() + [3.2]) + rot(f, (-1.6, -2.2, 0)) * np.array([1, 1, 0])
    d = unit(rot(f, (-0.06, 0.2, 1)))  # leaning a little out from him, so the head clears his shoulder and arm
    w = unit(np.cross(d, rot(f, (0, 1, 0))))
    top = butt + d * 13.0
    sc.capsule(butt, top, 0.26, 0.24, C["WOOD"], k=0.03, noise=(0.02, 7, 1))
    sc.capsule(top - w * 1.0, top + w * 1.0, 0.18, None, RUST_DK, k=0.03)
    for e in (-1, 0, 1):
        tb = top + w * e * 0.95
        sc.capsule(tb, tb + d * 3.0 + w * e * 0.15, 0.15, 0.05, RUST_DK, k=0.03)
    grip_on(f, R, butt + d * 10.2, d, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.4))
    place_hand(f, L, onto(sc, f.t(-0.6, -6, 20.4), tfront(f, 20.4), off=0.5), rot(f, (-1, 0, -0.2)), rot(f, (0, 1, 0)),
               "open", pole=(1, 0.2, -1))
    # the bones themselves are damaged: dark hairline fractures zigzagging along the long bones, chips knocked out
    # of them, and a snapped rib sprung out from his side
    fw_ = unit(rot(f, (0, -1, 0)))
    for a_, b_, t0, t1, up_ in ((f.J["hipL"], f.J["kneeL"], 0.3, 0.7, ZUP), (f.J["kneeR"], f.J["ankleR"], 0.25, 0.6, ZUP),
                                (f.J["shoulderL"], f.J["elbowL"], 0.3, 0.75, fw_ + ZUP * 0.3),
                                (f.J["elbowR"], f.J["wristR"], 0.2, 0.55, fw_)):
        ax_ = unit(b_ - a_)
        tp = unit(up_ - ax_ * np.dot(up_, ax_))
        qs = []
        for i, t in enumerate(np.linspace(t0, t1, 7)):  # probed from just off the bone, so nothing near is hit
            ang = 0.75 * (-1) ** i
            dr = tp * np.cos(ang) + np.cross(ax_, tp) * np.sin(ang)
            q = sc.surface(a_ + (b_ - a_) * t + dr * 0.9, -dr, reach=1.2)
            if q is not None:
                qs.append(q - dr * 0.03)
        if len(qs) >= 2:
            with sc.dense(2.0):  # finer voxels here, or a hairline this thin drops out of the mesh
                sc.chain(qs, [0.1] * len(qs), "#1e1812", k=0.02, mat="matte")
    for a_, b_, t, ang, up_ in ((f.J["hipL"], f.J["kneeL"], 0.52, 1.2, ZUP), (f.J["kneeR"], f.J["ankleR"], 0.7, -1.0, ZUP),
                                (f.J["shoulderL"], f.J["elbowL"], 0.5, 1.4, fw_)):
        ax_ = unit(b_ - a_)
        tp = unit(up_ - ax_ * np.dot(up_, ax_))
        dr = tp * np.cos(ang) + np.cross(ax_, tp) * np.sin(ang)
        q = sc.surface(a_ + (b_ - a_) * t + dr * 0.9, -dr, reach=1.2)
        if q is not None:
            sc.sphere(q + dr * 0.12, 0.3, None, op="s", k=0.03)  # a chip knocked out
        q = sc.surface(a_ + (b_ - a_) * (t - 0.14) - dr * 0.9, dr, reach=1.2)
        if q is not None:  # and a split cut into the bone across from it, a third of the way through
            sc.cylinder(q, ax_, 0.34, 0.05, 0.02, None, op="s", k=0.02)
    rb_ = onto(sc, f.t(2.6, -0.4, 18.4), rot(f, (1, 0, 0)), off=-0.05)  # a rib snapped, its end sprung out
    sc.capsule(rb_, rb_ + rot(f, (0.9, -0.5, -0.35)), 0.13, 0.06, BONE, k=0.03)
    with sc.part("base"):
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
        for i in range(3):  # bits of the skull
            p = np.array([-3.0 + 0.7 * i, -5.6 + 0.3 * i, 3.2])
            sc.ellipsoid(p, (0.35, 0.28, 0.12), BONE, k=0.05)
    return f


# ---------------------------------------------------------------- flyer: the daredevil
def skel_flyer(sc):
    """A dead daredevil mid-leap on a clear flight stand, two great firework rockets strapped to his back roaring
    fire at the ground; a leather flying helmet and goggles, a scarf streaming, a long coat flapping, and a
    brass-belled blunderbuss levelled down at the enemy."""
    from body import flight_stand
    LEAP = (((-1.6, -3.4, 18.6), (-1.8, -2.0, 13.4), (0, -0.4, -1)), ((1.7, 2.6, 16.4), (1.9, 5.8, 13.8), (0, 0.6, -1)))
    f, H = dead(sc, 58, LEAP, drop=-6.0, lean=0.35, twist=-0.2, head_tilt=0.15, head_turn=0.15, lifted=(R, L),
                rocks=[(6.4, 5.0, 1.3, 1.0, 0.5)], candle=(-6.0, -4.6))
    cloak(sc, f, C["LEATHER"], z0=16.5, r0=3.0, seed=58, tatters=4, sweep=3.4)
    mantle(sc, f, C["LEATHER"], thick=0.22, noise=(0.04, 5, 0))
    bk = unit(rot(f, (0, 1, 0)))
    ub = unit(f.t(0, 0, 26) - f.t(0, 0, 18))
    ex = unit(np.cross(ub, bk))
    q = onto(sc, f.t(0, 7, 21.4), bk, off=0.1)
    c = q + bk * 1.0
    sc.box(c, (1.6, 0.4, 1.6), 0.2, C["WOOD"], axes=(ex, bk), k=0.06)  # a board the rockets are lashed to
    rng = np.random.default_rng(58)
    for e in (-1, 1):
        tk = c + ex * e * 1.25 + bk * 0.6
        sc.capsule(tk - ub * 2.6, tk + ub * 2.4, 0.95, None, (C["CRIMSON"], C["OCHRE"])[e > 0], k=0.06)
        for t in (-1.6, 0.0, 1.6):
            sc.torus(tk + ub * t, ub, 0.96, 0.16, colour=C["PAPER"], k=0.02)
        sc.capsule(tk + ub * 2.4, tk + ub * 4.2, 0.95, 0.08, C["PAPER"], k=0.08)  # paper nose cone
        sc.capsule(tk - ub * 2.6, tk - ub * 2.6 - ZUP * 0.01 + ub * -0.4 - bk * 1.2 - ZUP * 9.0, 0.12, 0.08,
                   C["WOOD"], k=0.02)  # guide stick
        nz = tk - ub * 2.9
        sc.cylinder(nz, ub, 0.7, 0.35, 0.1, C["SOOT"], k=0.05)
        fire_gout(sc, nz - ub * 0.4, unit(-ub + bk * 0.35), bk, length=5.5, r1=1.2, seed=58 + e)
    for e in (-1, 1):
        sh = f.J["shoulder" + (R if e < 0 else L)]
        fr = onto(sc, f.t(e * 1.3, -6, 20.0), tfront(f, 20.0), off=0.1)
        sc.chain([c + ex * e * 0.8 + ub * 1.6, sh + np.array([0, 0, 0.8]), fr], [0.18] * 3, C["LEATHER_DK"], k=0.05)
    sc.torus(f.t(0, 0.2, 19.0), unit(rot(f, (0, 0.1, 1))), 2.2, 0.18, Rv=1.7, colour=C["LEATHER_DK"], k=0.05)
    P0, d, u = hip_ready(f, pitch=-0.35)
    hold(f, P0, d, u, fore=3.0, poleR=(-1, 0.4, -0.6), poleL=(0.6, -0.2, -1), girth=0.2)
    musket(sc, P0, d, u, flare=0.8)
    sleeves(f, C["LEATHER"], to=0.8, thick=0.3)
    flying_cap(sc, H, C["LEATHER_DK"])
    nk = f.J["neck"]
    sc.torus(nk + np.array([0, 0, -0.3]), (0, -0.2, 1), 0.9, 0.35, colour=sa.SCARF, k=0.1)
    sc.chain([nk + bk * 0.8, nk + bk * 2.6 + np.array([0.7, 0, 0.6]), nk + bk * 4.6 + np.array([-0.5, 0, 1.2]),
              nk + bk * 6.0 + np.array([0.4, 0, 1.6])], [0.42, 0.38, 0.32, 0.2], sa.SCARF, k=0.12, noise=(0.04, 6, 1))
    flight_stand(sc, f.J["pelvis"] + np.array([0, 0.3, 0.0]), foot=(0.0, 0.6))
    return f


# ---------------------------------------------------------------- necromancer
SOUL, SOUL_LT = "#5ab8ff", "#e2f4ff"  # the necromancer's spell-light: the one cold glow in the host


def soul_gout(sc, tip, d, u, length=6.5, r1=1.8, seed=0):
    """A sheaf of blue spell-fire (the necromancer's alone)."""
    rng = np.random.default_rng(seed)
    d, u, v = frame(d, u)
    for i in range(6):
        t = i / 5
        sc.sphere(tip + d * length * 0.6 * t + u * 0.3 * t * t, 0.25 + (r1 * 0.55 - 0.25) * t,
                  SOUL_LT if i < 3 else SOUL, k=0.25, sharp=0.6, mat="glow", noise=(0.1, 4, 1))
    for j in range(9):
        a = rng.uniform(0, 2 * np.pi)
        o = v * np.cos(a) + u * np.sin(a)
        p0 = tip + d * length * rng.uniform(0.2, 0.5)
        ln = length * rng.uniform(0.45, 0.75)
        pts = [p0, p0 + d * ln * 0.4 + o * r1 * 0.5, p0 + d * ln * 0.75 + o * r1 * 0.8 + u * 0.6,
               p0 + d * ln + o * r1 * 0.7 + u * rng.uniform(1.0, 2.2)]
        r0 = r1 * rng.uniform(0.3, 0.45)
        sc.chain(pts, [r0, r0 * 0.8, r0 * 0.5, 0.06], SOUL, k=0.15, sharp=0.6, mat="glow", noise=(0.06, 5, 1))


def skel_necromancer(sc):
    """The necromancer who woke them all: a tall skeleton in a long black-green robe over a rotted crimson tabard
    with a tarnished gilt fringe, a bone circlet set with blue stones, cold spell-light in the sockets (the one
    skeleton in the host allowed a cold glow). One hand holds up a grand staff of long bones socketed end to end,
    crowned with a ribcage cradling a skull wreathed in blue soul-fire; the other hand is lifted and burning with
    it."""
    f, H = dead(sc, 59, BRACED, stone=(-5.8, 5.0, 0.4, 5.2), rocks=[(6.4, 5.0, 1.3, 1.0, 0.5)], drop=0.6,
                lean=-0.05, twist=0.2, head_tilt=-0.15, head_turn=-0.15, eye=SOUL_LT, candle=(6.4, -4.2, (SOUL, SOUL_LT)))
    sc.material("glow", SOUL, SOUL_LT)
    ROBE = "#2a302b"
    cloak(sc, f, ROBE, z0=3.5, r0=4.8, seed=59, tatters=8, sweep=1.4)
    mantle(sc, f, ROBE, thick=0.3, noise=(0.05, 4, 0))
    sc.torus(f.t(0, 0.3, 24.0), (0, 0.25, 1), 2.2, 0.55, Rv=1.8, colour=ROBE, k=0.3, noise=(0.03, 6, 0))
    fw = tfront(f, 20)
    pts = []
    for z in np.linspace(22.8, 6.0, 9):
        q = sc.surface(f.t(0, -7, z), tfront(f, z), reach=9)
        y_ = -1.2 if q is None else min(-1.2, -float(np.dot(q - f.t(0, 0, z), tfront(f, z))) - 0.2)
        pts.append(f.t(0, y_, z))
    for i in range(1, len(pts)):
        if np.dot(pts[i] - pts[i - 1], fw) < 0:
            pts[i] = pts[i] - fw * np.dot(pts[i] - pts[i - 1], fw)
    flat_strip(sc, pts, 1.1, C["CRIMSON"], up=rot(f, (1, 0, 0)), th=0.12)
    for x in (-1.0, -0.33, 0.33, 1.0):
        p = pts[-1] + unit(rot(f, (1, 0, 0))) * x
        sc.capsule(p, p - np.array([0, 0, 0.8]), 0.09, 0.07, C["GILT"], k=0.02)
    for i in (2, 4, 6):  # a column of small bone discs sewn down it
        sc.cylinder(pts[i] + fw * 0.15, fw, 0.35, 0.08, 0.03, OLD_BONE, k=0.02)
    h = unit(rot(f, (-0.08, -0.1, 1)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-1.2, -2.0, 1.8)), h, rot(f, (1, 0, 0)), pole=(-1, 0.4, -0.4))
    g = f.J["gripR"]
    lo, hi = g - h * ((g[2] - 3.2) / h[2]), g + h * 9.0
    sc.capsule(lo, hi, 0.34, 0.3, BONE, k=0.08)
    for t in np.linspace(0.15, 0.85, 4):
        c = lo + (hi - lo) * t
        sc.sphere(c, 0.5, BONE, k=0.1)
        sc.torus(c, h, 0.45, 0.1, colour=C["BRONZE"], k=0.02)
    hx = unit(np.cross(h, rot(f, (0, -1, 0))))
    for i in range(4):
        a = 2 * np.pi * i / 4 + 0.4
        o = hx * np.cos(a) + np.cross(h, hx) * np.sin(a)
        sc.chain([hi, hi + o * 1.4 + h * 0.8, hi + o * 1.5 + h * 2.4, hi + o * 0.8 + h * 3.4], [0.26, 0.22, 0.18, 0.08],
                 BONE, k=0.06)
    sk = hi + h * 1.9
    with sc.dense(1.5):
        bone_skull(sc, Frame(sk, unit(rot(f, (0.2, -1, 0))), h, 1.1), OLD_BONE)
    for e in (-1, 1):
        sc.sphere(Frame(sk, unit(rot(f, (0.2, -1, 0))), h, 1.1)(e * 0.36, 0.62, 0.04), 0.22, SOUL_LT, k=0.03,
                  mat="glow")
    soul_gout(sc, sk + h * 0.8, h, rot(f, (0, 1, 0)), length=4.5, r1=1.4, seed=59)
    for i in range(4):
        a = 2 * np.pi * i / 4
        wisp(sc, sk, sk + h * 3.0 + (hx * np.cos(a) + np.cross(h, hx) * np.sin(a)) * 2.2, SOUL, seed=60 + i, curl=0.6,
             r0=0.2, r1=0.06)
    place_hand(f, L, f.J["shoulderL"] + rot(f, (2.0, -3.4, 3.6)), rot(f, (0.2, -0.3, 1)), rot(f, (0.1, -1, 0.2)), "open",
               pole=(1, 0.3, -1))
    palm = f.J["gripL"]
    sc.sphere(palm + rot(f, (0, -0.4, 0.3)), 0.55, SOUL_LT, k=0.08, mat="glow")
    soul_gout(sc, palm + rot(f, (0, -0.3, 0.4)), (0, 0, 1), rot(f, (0, 1, 0)), length=3.6, r1=1.1, seed=61)
    for sd in (R, L):
        f.sleeve(sd, ROBE, thick=0.4, to=0.8, flare=0.5, cuff=C["CRIMSON"], noise=(0.03, 6, 0))
    c = H.p(0, 0.35, 0.85)  # circlet of bone points set with blue stones
    sc.torus(c, H.up, 1.2, 0.17, Rv=1.42, u=H.x, colour=OLD_BONE, k=0.03)
    for i, a in enumerate(np.linspace(-1.2, 1.2, 5)):
        o = H.x * np.sin(a) * 1.22 - H.fw * np.cos(a) * 1.44
        b = c + o
        sc.capsule(b, b + H.up * (1.1 if i == 2 else 0.7) + unit(o) * 0.15, 0.2, 0.05, OLD_BONE, k=0.04)
        sc.sphere(b + H.up * 0.1 + unit(o) * 0.18, 0.15, SOUL, k=0.02, mat="glow")
    return f


# ---------------------------------------------------------------- the other grave-made vehicles
def _vkit():
    from skelarmy import SKS, sv_materials, skull_prow, bone_rail, plank_seams, ghost_stack
    from vehicles import tyre, wheel_z, running_gear, body_box, aim, ground_cut
    return SKS, sv_materials, skull_prow, bone_rail, plank_seams, ghost_stack, tyre, wheel_z, running_gear, body_box, \
        aim, ground_cut


def skel_jeep_v(sc, crewed=False):
    """The funeral buggy: an open tub of coffin planking on spoked carriage wheels, thighbone roll bars and bumper, a
    skull on the bonnet between two brass funeral-carriage lamps, a length of wrought-iron cemetery railing round
    the back, a bronze swivel gun on a post, a spare coffin lid strapped on the tail."""
    S, sv_materials, skull_prow, bone_rail, plank_seams, ghost_stack, tyre, wheel_z, running_gear, body_box, aim, \
        ground_cut = _vkit()
    from characters2 import _beast_fig
    sv_materials(sc)
    host_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.0, 2.2
    WY = (-10.0, 9.0)
    for x in (-6.4, 6.4):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True)
    running_gear(sc, 5.6, WY, wheel_z(r), 4.4, S)
    body_box(sc, (0, 0.8, 5.6), (4.8, 11.2, 1.8), 0.2, A, k=0.12, noise=(0.03, 4, 0))
    for s in (-1, 1):
        plank_seams(sc, (s * 4.85, -9.8, 5.6), (s * 4.85, 11.6, 5.6), (0, 0, 1), 3, 1.1)
        sc.box((s * 6.4, -10.0, 6.0), (1.5, 3.4, 0.2), 0.1, D, k=0.05)
        sc.box((s * 6.4, 9.0, 6.0), (1.5, 3.4, 0.2), 0.1, D, k=0.05)
        bone_rail(sc, (s * 4.4, 3.2, 7.2), (s * 4.0, 3.2, 12.2))
        sc.box((s * 2.2, -1.8, 7.6), (1.5, 1.4, 0.4), 0.3, C["LEATHER_DK"], k=0.1)
        sc.box((s * 2.2, -0.5, 8.8), (1.5, 0.35, 1.3), 0.3, C["LEATHER_DK"], k=0.1)
        iron_railing(sc, (s * 4.4, 4.4, 7.3), (s * 4.4, 11.4, 7.3), h=2.0)
    iron_railing(sc, (-4.0, 11.6, 7.3), (4.0, 11.6, 7.3), h=2.0)
    bone_rail(sc, (-4.2, 3.2, 12.4), (4.2, 3.2, 12.4))
    body_box(sc, (0, -9.4, 7.0), (4.2, 3.4, 1.2), 0.3, D, k=0.12)
    skull_prow(sc, (0, -11.6, 8.8), (0, -1, 0.15), ZUP, s=1.7)
    bone_rail(sc, (-5.8, -13.4, 4.4), (5.8, -13.4, 4.4), r=0.5)
    for s in (-1, 1):
        sc.capsule((s * 3.2, -11.6, 8.0), (s * 3.2, -11.8, 9.0), 0.2, None, S["metal"], k=0.03)
        carriage_lamp(sc, (s * 3.2, -11.8, 9.9), (0, -1, 0), s=0.9)
    ghost_stack(sc, (3.6, -7.2, 8.0), 2.2, 0.38, lean=(0.2, 0.5, 1), seed=22)
    post = np.array((-0.6, 4.4, 7.2))
    g = post + ZUP * 4.6
    sc.capsule(post, g - ZUP * 1.3, 0.38, 0.32, S["metal"], k=0.05)
    sc.cylinder(post + ZUP * 0.2, ZUP, 1.0, 0.2, 0.08, C["IRON"], k=0.04)
    dg = aim(0.6, 0.05)
    swivel_gun(sc, g, dg, s=1.1)
    tq = np.array([0, 11.95, 6.4])
    coffin_shape(sc, tq, (0, 1, 0), ZUP, 3.0, 0.4, D, noise=(0.03, 5, 0))
    for t in (-1.2, 1.2):
        sc.capsule(tq + np.array([-1.0, 0.25, t]), tq + np.array([1.0, 0.25, t]), 0.12, None, C["LEATHER_DK"], k=0.03)
    if crewed:
        W = np.array([2.2, -4.6, 10.0])
        sc.capsule((2.2, -6.2, 8.0), W - np.array([0, -0.2, 0.2]), 0.18, None, C["IRON"], k=0.03)  # steering column
        sc.torus(W, unit((0, -0.6, 1)), 1.0, 0.16, colour=C["WOOD"], k=0.03)
        driver(sc, (2.2, -1.6, 8.0), W, look="aviator", seed=71)
        a = g - dg * 1.4 * 1.1
        tiller = a - dg * 2.6 * 1.1 - ortho(dg, ZUP) * 0.44
        stander(sc, tiller, a - dg * 0.6, dg, floor=7.4, look="pirate", seed=72)
    ground_cut(sc)
    return _beast_fig({"head": g})


def skel_car_v(sc, crewed=False):
    """The hearse: a long black coffin-wood carriage with an arched roof on spoked wheels, open glassless windows
    showing the coffin within, gilt rails and black funeral plumes at the corners, a skull on the radiator between
    brass carriage lamps, a black crape pennant on the wing."""
    S, sv_materials, skull_prow, bone_rail, plank_seams, ghost_stack, tyre, wheel_z, running_gear, body_box, aim, \
        ground_cut = _vkit()
    from characters2 import _beast_fig
    sv_materials(sc)
    host_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 2.9, 1.8
    for x in (-5.4, 5.4):
        for y in (-10.4, 9.6):
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True)
    running_gear(sc, 4.6, (-10.4, 9.6), wheel_z(r), 4.2, S)
    for s in (-1, 1):
        sc.ellipsoid((s * 5.4, -10.4, 5.0), (1.4, 3.6, 1.6), D, k=0.2, clip=((0, 0, -1), (0, 0, 4.4)))
        sc.ellipsoid((s * 5.4, 9.6, 5.0), (1.4, 3.6, 1.6), D, k=0.2, clip=((0, 0, -1), (0, 0, 4.4)))
        sc.box((s * 5.0, -0.4, 4.4), (0.9, 7.0, 0.25), 0.08, D, k=0.05)
    body_box(sc, (0, -10.6, 6.6), (3.4, 3.8, 1.8), 0.4, D, k=0.15)
    for y in np.linspace(-13.4, -8.0, 5):
        sc.box((0, y, 8.45), (2.8, 0.12, 0.1), 0.04, C["GILT"], k=0.02)
    sc.box((0, -14.5, 6.6), (2.8, 0.3, 1.8), 0.1, C["IRON"], k=0.05)
    skull_prow(sc, (0, -14.9, 9.2), (0, -1, 0.1), ZUP, s=1.3)
    for s in (-1, 1):
        sc.capsule((s * 2.9, -12.4, 7.9), (s * 3.5, -12.4, 9.4), 0.22, None, S["metal"], k=0.05)
        carriage_lamp(sc, (s * 3.5, -12.4, 10.1), (0, -1, 0), s=0.8)
    body_box(sc, (0, 3.0, 6.0), (4.4, 10.0, 1.8), 0.3, A, k=0.12, noise=(0.03, 4, 0))
    roof_z = 14.0
    for s in (-1, 1):
        for y in (-6.6, -1.2, 4.2, 8.8, 12.6):
            sc.capsule((s * 4.2, y, 7.6), (s * 4.0, y, roof_z), 0.32, None, D, k=0.05)
            sc.sphere((s * 4.1, y, 7.8), 0.4, C["GILT"], k=0.04)
        sc.capsule((s * 4.2, -6.6, 7.9), (s * 4.2, 12.6, 7.9), 0.3, None, C["GILT"], k=0.04)
        plank_seams(sc, (s * 4.45, -6.6, 6.0), (s * 4.45, 12.6, 6.0), (0, 0, 1), 2, 1.3)
    sc.ellipsoid((0, 3.0, roof_z), (4.6, 10.4, 1.4), A, k=0.15, clip=((0, 0, -1), (0, 0, roof_z)))
    sc.box((0, 3.0, roof_z - 0.1), (4.6, 10.2, 0.3), 0.1, D, k=0.05)
    for x in (-1, 1):
        sc.capsule((x * 3.4, -6.2, roof_z + 1.0), (x * 3.4, 12.2, roof_z + 1.0), 0.16, None, C["GILT"], k=0.03)
    for x in (-1, 1):
        for y in (-6.2, 12.2):
            b = np.array([x * 3.6, y, roof_z + 0.8])
            sc.cylinder(b, ZUP, 0.4, 0.4, 0.08, C["GILT"], k=0.04)
            for k_ in range(3):
                a = 2 * np.pi * k_ / 3
                sc.chain([b + ZUP * 0.3, b + ZUP * 1.4 + np.array([np.cos(a), np.sin(a), 0]) * 0.4,
                          b + ZUP * 2.6 + np.array([np.cos(a), np.sin(a), 0]) * 0.7 + np.array([0, 0.5, 0])],
                         [0.35, 0.45, 0.12], C["BLACK"], k=0.15, noise=(0.04, 6, 1))
    coffin_shape(sc, np.array([0, 3.2, 7.6]), ZUP, (0, -1, 0), 8.0, 1.8, "#5a4330")
    for y in (-2.0, 3.2, 8.4):
        sc.box((0, y, 9.5), (0.15, 0.6, 0.12), 0.05, C["GILT"], k=0.02)
    sa.candle_cluster(sc, (-1.6, -5.6, 7.9), n=2, h=1.2, seed=43, sconce=True)
    fp = np.array([-5.4, -11.6, 6.2])
    sc.capsule(fp, fp + ZUP * 4.4, 0.12, None, C["GILT"], k=0.02)
    flat_strip(sc, [fp + ZUP * 4.2, fp + ZUP * 3.9 + np.array([0, 1.4, 0]), fp + ZUP * 3.3 + np.array([0.1, 2.8, 0])],
               0.55, C["BLACK"], up=(1, 0, 0))
    if crewed:
        sc.box((1.7, -8.4, 8.9), (1.5, 1.0, 0.55), 0.15, D, k=0.06)  # the coachman's box seat on the bonnet
        sc.box((1.7, -8.35, 9.6), (1.4, 0.95, 0.2), 0.18, C["LEATHER_DK"], k=0.08)  # its buttoned cushion
        for x in (1.0, 2.4):
            sc.sphere((x, -8.35, 9.8), 0.07, C["GILT"], k=0.02)
        sc.box((1.7, -7.25, 10.5), (1.45, 0.16, 0.75), 0.12, D, k=0.06)  # a low backrest he leans into
        W = np.array([1.7, -11.0, 10.4])
        sc.capsule((1.7, -12.4, 8.3), W - np.array([0, -0.2, 0.2]), 0.16, None, C["IRON"], k=0.03)
        sc.torus(W, unit((0, -0.6, 1)), 0.9, 0.15, colour=C["WOOD"], k=0.03)
        # sat down into the cushion, the left leg stretched out over the bonnet, the right drawn back with the boot
        # up on the bonnet just in front of the seat and the knee high, at his ease
        legs = (((-1.6, -4.7, 19.3), (-1.7, -3.2, 14.5), (-0.05, -1, 0.05)), LEGS_OUT[1])
        driver(sc, (1.7, -8.6, 8.75), W, look="undertaker", seed=73, pose=legs)
    ground_cut(sc)
    return _beast_fig({"head": np.array([0, -14.9, 9.2])})


def skel_tanker_v(sc):
    """The lamp-oil wagon: a great iron-banded cask laid on bone cradles over six spoked wheels, an amber sight-glass
    down its flank and a valve dripping oil, a coffin-wood cab with a skull on the radiator, brass carriage lamps,
    a sooty stack, and cemetery railing along the chassis."""
    S, sv_materials, skull_prow, bone_rail, plank_seams, ghost_stack, tyre, wheel_z, running_gear, body_box, aim, \
        ground_cut = _vkit()
    from characters2 import _beast_fig
    sv_materials(sc)
    host_materials(sc)
    A, D = S["body"], S["dark"]
    AMBER, OIL = "#8a5a1e", "#2a1a10"
    sc.material("gloss", AMBER, OIL)
    r, w = 3.0, 2.2
    WY = (-15.0, 8.0, 13.6)
    for x in (-6.6, 6.6):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True)
    running_gear(sc, 5.6, WY, wheel_z(r), 4.6, S)
    sc.box((0, -2.0, 4.6), (4.2, 20.0, 0.6), 0.2, D, k=0.1)
    tc = np.array((0, 5.8, 10.4))
    sc.ellipsoid(tc, (4.6, 9.6, 4.6), A, axes=((1, 0, 0), (0, 1, 0)), k=0.2, noise=(0.03, 4, 0))
    sc.cylinder(tc, (0, 1, 0), 4.3, 9.3, 0.6, A, k=0.2)
    for y in (-7.6, -3.0, 3.0, 7.6):
        sc.torus(tc + (0, y, 0), (0, 1, 0), 4.35 if abs(y) > 5 else 4.6, 0.3, colour=C["IRON"], k=0.04)
    for a in np.linspace(0, 2 * np.pi, 14, endpoint=False):
        o = np.array([np.cos(a), 0, np.sin(a)])
        sc.capsule(tc + o * 4.55 - np.array([0, 8.8, 0]), tc + o * 4.55 + np.array([0, 8.8, 0]), 0.07, None, D, k=0.02)
    for s in (-1, 1):
        sc.box(tc + np.array([s * 4.55, 0.0, 0.6]), (0.2, 5.2, 0.55), 0.15, AMBER, k=0.04, mat="gloss")
        sc.box(tc + np.array([s * 4.6, 0.0, 0.6]), (0.22, 5.4, 0.7), 0.1, C["IRON"], k=0.04,
               clip=((s, 0, 0), tc + np.array([s * 4.65, 0, 0.6])))
        for y in (-4.4, 0.0, 4.4):
            sc.box(tc + np.array([s * 4.75, y, 0.6]), (0.1, 0.12, 0.75), 0.03, C["IRON"], k=0.02)
        iron_railing(sc, (s * 4.0, -7.4, 5.1), (s * 4.0, 15.6, 5.1), h=1.6, n=12)
    for y in (-2.0, 3.0, 9.0, 14.0):
        for s in (-1, 1):
            sc.chain([np.array([s * 0.6, y, 5.4]), np.array([s * 3.6, y, 6.0]), np.array([s * 4.9, y, 8.6]),
                      np.array([s * 4.8, y, 11.4])], [0.5, 0.45, 0.42, 0.25], BONE, k=0.15)
    vc = tc + np.array([0, 9.8, -2.2])
    sc.cylinder(vc, (0, 1, 0), 0.6, 0.6, 0.1, C["IRON"], k=0.04)
    sc.torus(vc + np.array([0, 0.6, 0]), (0, 1, 0), 0.65, 0.14, colour=C["GILT"], k=0.02)
    sc.chain([vc + np.array([0, 0.7, -0.4]), vc + np.array([0, 0.8, -1.4]), vc + np.array([0, 0.8, -2.2])],
             [0.22, 0.16, 0.24], OIL, k=0.05, mat="gloss")
    sc.cylinder(tc + np.array([0, -3.0, 4.6]), ZUP, 0.9, 0.3, 0.1, C["IRON"], k=0.05)
    cab = np.array((0, -13.4, 8.8))
    body_box(sc, cab, (4.6, 3.0, 3.7), 0.3, A, k=0.12, noise=(0.03, 4, 0))
    sc.box(cab + np.array([0, -3.05, 1.9]), (3.6, 0.2, 1.1), 0.1, C["GLASS"], k=0.04)
    for s in (-1, 1):
        plank_seams(sc, cab + np.array([s * 4.65, -2.6, -0.5]), cab + np.array([s * 4.65, 2.6, -0.5]), (0, 0, 1), 3, 1.0)
        sc.capsule((s * 4.0, -19.6, 8.2), (s * 4.4, -19.6, 9.2), 0.18, None, S["metal"], k=0.03)
        carriage_lamp(sc, (s * 4.4, -19.6, 10.0), (0, -1, 0), s=0.8)
    body_box(sc, (0, -19.4, 6.8), (3.8, 3.4, 1.7), 0.3, D, k=0.12)
    sc.box((0, -22.9, 7.2), (3.0, 0.25, 1.5), 0.08, C["IRON"], k=0.05)
    skull_prow(sc, (0, -23.3, 9.4), (0, -1, 0.1), ZUP, s=1.4)
    bone_rail(sc, (-5.4, -22.9, 5.6), (5.4, -22.9, 5.6), r=0.5)
    ghost_stack(sc, (4.4, -10.4, 6.0), 9.0, 0.45, lean=(0.05, 0.1, 1), seed=55)
    ground_cut(sc)
    return _beast_fig({"head": tc})


# ---------------------------------------------------------------- crew: seated and standing skeletons in vehicles
SEAT_POSE = (((-1.5, -5.0, 15.0), (-1.7, -5.8, 9.8), (0, -1, 0.3)), ((1.5, -5.0, 15.0), (1.7, -5.8, 9.8), (0, -1, 0.3)))
SEAT_PT = np.array([0, 0.5, 14.3])  # figure space: the seat under a seated figure (drop 0)
S_CREW = 1 / 1.7                    # vehicles are drawn at 1/1.7 and lifted by _mk: crew drawn at true size


def _crew_block(sc, V, ref, yaw=0.0):
    """Context and point map for a crew figure built in its own space: its point `ref` lands on vehicle point V,
    turned by yaw about Z, drawn at true mini scale inside the vehicle's drawing scale."""
    from contextlib import ExitStack
    V, ref = np.asarray(V, float), np.asarray(ref, float)
    s = S_CREW
    P = (V - ref * s) / (1 - s)
    c, sn = np.cos(yaw), np.sin(yaw)
    Rm = np.array([[c, -sn, 0], [sn, c, 0], [0, 0, 1]])

    def toF(w):
        return Rm.T @ ((np.asarray(w, float) - V) / s) + ref

    def dirF(v):
        return Rm.T @ np.asarray(v, float)
    st = ExitStack()
    st.enter_context(sc.scaled(s, pivot=P))
    st.enter_context(sc.rotated(ZUP, yaw, pivot=ref))
    return st, toF, dirF


def _dress(sc, f, H, look, seed):
    if look == "aviator":  # a 1920s flier: leather flying coat and gauntlets, fleece collar, helmet and goggles
        LE, LD = C["LEATHER"], C["LEATHER_DK"]
        mantle(sc, f, LE, thick=0.24, noise=(0.03, 6, 0))
        # the coat body buttoned up over the ribs (crew are drawn in a scaled block, where the probed vest panels
        # miss the bones, so it is a shell round the torso), a placket of buttons down the front
        cz, ry = 19.6, 1.95
        sc.ellipsoid(f.t(0, 0.05, cz), (2.45, ry, 4.0), LE, shell=0.18, k=0.15, sharp=0.92,
                     clip=((0, 0, -1), f.t(0, 0, 15.9)), clip2=((0, 0, 1), f.t(0, 0, 23.5)), noise=(0.03, 6, 0))
        for z in (22.2, 20.9, 19.6, 18.3, 17.2):
            yf = ry * np.sqrt(max(0.0, 1 - (0.45 / 2.45) ** 2 - ((z - cz) / 4.0) ** 2)) + 0.18
            sc.sphere(f.t(0.45, 0.05 - yf, z), 0.2, C["GILT"], k=0.03)
        sc.capsule(f.t(0.3, 0.05 - ry - 0.12, 19.6), f.t(0.3, 0.05 - ry * 0.8, 22.6), 0.1, None, LD, k=0.05)
        sleeves(f, LE, to=0.97, thick=0.24, flare=0.2, cuff=LD)  # sleeves down into flared gauntlet cuffs
        sc.torus(f.t(0, 0, 16.9), unit(rot(f, (0, 0, 1))), 2.15, 0.26, Rv=1.6, u=unit(rot(f, (1, 0, 0))), colour=LD,
                 k=0.06)  # the coat belted at the waist
        sc.box(f.t(0, -1.75, 16.9), (0.32, 0.1, 0.26), 0.05, C["GILT"], axes=(rot(f, (1, 0, 0)), ZUP), k=0.02)
        sc.torus(f.J["neck"] + rot(f, (0, 0.25, -0.5)), unit(rot(f, (0, 0.35, 1))), 1.45, 0.42, Rv=1.3,
                 colour=C["STRAW"], k=0.12, noise=(0.05, 12, 0))  # turned-up fleece collar
        # the leather helmet (the cap kit's dome is clipped away, so this one is drawn here): a close dome down
        # to the brow, laced ear flaps, a chin strap, the goggles pushed up on the brow
        sc.ellipsoid(H.p(0, 0.25, 0.55), (1.6, 1.8, 1.45), LD, k=0.12, sharp=0.95, clip=(-H.up, H.p(0, 0, -0.35)),
                     clip2=(unit(H.fw - H.up * 0.35), H.p(0, -0.95, 0.55)), noise=(0.03, 6, 0))
        sc.capsule(H.p(0, -0.6, 1.55), H.p(0, 1.6, 0.3), 0.14, None, LE, k=0.05)  # the centre seam
        for s_ in (-1, 1):
            sc.ellipsoid(H.p(s_ * 1.3, 0.3, -0.45), (0.32, 0.8, 1.0), LD, axes=(H.x, H.fw), k=0.12)
            sc.capsule(H.p(s_ * 1.3, 0.05, -1.3), H.p(s_ * 0.6, -0.55, -2.05), 0.1, None, LD, k=0.04)
        goggles(sc, H, C["GLASS"], C["GILT"], strap=LD, z=1.05)
        sc.torus(f.J["neck"] + np.array([0, 0, -0.3]), (0, -0.2, 1), 0.9, 0.35, colour=sa.SCARF, k=0.1)
        bk = np.array([0, 1.0, 0])
        nk = f.J["neck"]
        sc.chain([nk + bk * 0.8, nk + bk * 2.6 + np.array([0.7, 0, -0.4]), nk + bk * 4.2 + np.array([-0.4, 0, -0.6])],
                 [0.42, 0.36, 0.22], sa.SCARF, k=0.12, noise=(0.04, 6, 1))
    elif look == "pirate":
        vest(sc, f, C["OCHRE"], buttons=C["GILT"])
        rag_belt(sc, f, C["CRIMSON"], front=(0.6,), back=(), seed=seed)
        kerchief(sc, H, C["CRIMSON"])
    elif look == "undertaker":
        vest(sc, f, C["BLACK"], buttons=C["GILT"])
        mantle(sc, f, C["BLACK"], thick=0.22, noise=(0.04, 5, 0))
        sleeves(f, C["BLACK"], to=0.85, cuff=C["LINEN"])
        t = top_hat(sc, H, C["BLACK"], band=C["BLACK"], h=2.6, cock=0.05, crush=False)
        sc.chain([t - H.up * 2.0 + H.fw * -1.3, H.p(0.3, 2.6, 0.6), H.p(0.6, 3.8, -0.6)], [0.25, 0.22, 0.12],
                 C["BLACK"], k=0.08, noise=(0.03, 6, 1))  # a crape weeper streaming off the hat
    elif look == "clerk":
        vest(sc, f, C["BROWN"], buttons=C["GILT"])
        sleeves(f, C["LINEN"], to=0.85)
        flat_cap(sc, H, C["GREY"])
    elif look == "regiment":
        sa.gorget(sc, f)
        mantle(sc, f, sa.K["COAT"], thick=0.22, noise=(0.04, 5, 0))
        sa.coat_sleeves(sc, f)
        sa.helmet(sc, H, "kettle")
    elif look == "miner":
        vest(sc, f, C["GREY"], buttons=C["IRON"])
        mantle(sc, f, C["BROWN"], thick=0.22, noise=(0.04, 5, 0))  # a sapper's work smock over the bones
        sleeves(f, C["BROWN"], to=0.75, cuff=C["LEATHER_DK"])
        rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(), knot=False)
        nasal_helm(sc, H, RUST, rim=RUST_DK)
    elif look == "captain":  # a dead sea-captain: navy coat across the shoulders, crimson sash, laced tricorn
        mantle(sc, f, C["NAVY"], thick=0.22, noise=(0.04, 5, 0))
        sleeves(f, C["NAVY"], to=0.8, cuff=C["OCHRE"])
        rag_belt(sc, f, C["CRIMSON"], front=(0.6,), back=(), seed=seed)
        tricorn(sc, H, C["BLACK"], trim=C["GILT"])


LEGS_OUT = (((-1.6, -5.2, 14.6), (-1.8, -9.4, 12.2), (0, -0.4, 1)), ((1.6, -5.2, 14.6), (1.8, -9.4, 12.2), (0, -0.4, 1)))


def driver(sc, V, wheel, look="aviator", seed=0, yaw=0.0, pose=None):
    """A skeleton sat with its pelvis on vehicle point V, both bony hands on the steering wheel (vehicle point)."""
    st, toF, dirF = _crew_block(sc, V, SEAT_PT, yaw)
    with st:
        f = sa.Figure_(sc, lean=0.15, head_tilt=0.05, head_turn=0.15)
        H = host_body(sc, f, pose or SEAT_POSE)
        W = toF(wheel)
        for sd, e in ((R, -1), (L, 1)):
            place_hand(f, sd, W + np.array([e * 1.45, 0.1, 0.1]), (0, -0.3, 1), (-e, 0, 0), "grip",
                       pole=(e, 0.4, -0.8))
        _dress(sc, f, H, look, seed)
    return f


def stander(sc, grip, grip2, d, floor, look="pirate", seed=0):
    """A skeleton on a deck at height `floor`, kneeling behind a gun, one hand on its tiller (grip), the other on the
    breech (grip2), facing along d."""
    d = unit(np.array([d[0], d[1], 0.0]))
    yaw = np.arctan2(d[0], -d[1])
    foot = np.asarray(grip, float) - d * 1.6
    V = np.array([foot[0], foot[1], floor])
    st, toF, dirF = _crew_block(sc, V, np.array([0, 0.0, 3.0]), yaw)
    # the gun sits at knee height to a stood man, so he kneels behind it rather than folding over it: down on the
    # left knee with the toes tucked under, the right foot planted, leaning in a little over the breech
    pose = (((-1.5, -5.0, 8.6), (-1.6, -4.8, 3.85), (-0.1, -1, 0)), ((1.7, 0.4, 3.5), (1.8, 5.0, 4.0), (0, 0.45, -0.9)))
    with st:
        f = sa.Figure_(sc, lean=0.3, head_tilt=0.25, drop=7.5)
        H = host_body(sc, f, pose, lifted=(L,))
        place_hand(f, R, toF(grip), (0, -1, 0), (1, 0, 0), "grip", pole=(-1, 0.4, -0.8))
        place_hand(f, L, toF(grip2), (0, -1, 0.2), (0, 0, -1), "grip", pole=(1, 0.4, -0.8))
        _dress(sc, f, H, look, seed)
    return f


def captain(sc, V, seed=0, yaw=0.0):
    """A skeleton kneeling on a deck at vehicle point V (its feet's floor), facing -Y turned by yaw, a brass
    spyglass held to one eye in both hands."""
    st, toF, dirF = _crew_block(sc, V, np.array([0, 0.0, 3.0]), yaw)
    pose = (((-1.5, -5.0, 8.6), (-1.6, -4.8, 3.85), (-0.1, -1, 0)), ((1.7, 0.4, 3.5), (1.8, 5.0, 4.0), (0, 0.45, -0.9)))
    with st:
        f = sa.Figure_(sc, lean=0.3, head_tilt=-0.05, head_turn=-0.1, drop=7.5)
        H = host_body(sc, f, pose, lifted=(L,))
        fw, up = unit(H.fw - H.up * np.dot(H.fw, H.up)), H.up
        eye = H.p(-0.5, -1.35, 0.15)
        place_hand(f, R, eye + fw * 1.0 - up * 0.4, fw, (0, 0, 1), "grip", pole=(-1, 0.2, -1))
        place_hand(f, L, eye + fw * 2.7 - up * 0.5, fw, (0, 0, 1), "grip", pole=(1, 0.2, -1))
        BR = C["BRONZE"]
        for a, b, r in ((0.0, 1.0, 0.24), (0.95, 2.1, 0.32), (2.05, 4.2, 0.42)):  # three drawn brass sections
            sc.capsule(eye + fw * a, eye + fw * b, r, r, BR, k=0.03)
            sc.torus(eye + fw * b, fw, r + 0.03, 0.07, colour=BR, k=0.02)
        sc.cylinder(eye + fw * 2.7, fw, 0.47, 0.5, 0.04, C["LEATHER_DK"], k=0.02)  # leather wrap
        sc.cylinder(eye + fw * 4.4, fw, 0.46, 0.3, 0.03, BR, k=0.02)  # sun hood
        _dress(sc, f, H, "captain", seed)
    return f


from vehicles import _mk  # noqa: E402

SKELHOST = {
    "skel_sergeant": skel_sergeant, "skel_sniper": skel_sniper, "skel_scout": skel_scout, "skel_medic": skel_medic,
    "skel_radio": skel_radio, "skel_sword_pistol": skel_sword_pistol, "skel_cursed_blade": skel_cursed_blade,
    "skel_psycho": skel_psycho, "skel_arcanist": skel_arcanist, "skel_chaplain": skel_chaplain,
    "skel_bard": skel_bard, "skel_druid": skel_druid, "skel_bearer": skel_bearer, "skel_flamer": skel_flamer,
    "skel_emplacement": skel_emplacement, "skel_hypnotist": skel_hypnotist, "skel_engineer": skel_engineer,
    "skel_hostage": skel_hostage, "skel_ghillie": skel_ghillie, "skel_cavalry": skel_cavalry,
    "skel_rider": skel_rider, "skel_bike": skel_bike, "skel_packrat": skel_packrat, "skel_wounded": skel_wounded,
    "skel_flyer": skel_flyer, "skel_necromancer": skel_necromancer,
    "skel_jeep": _mk(skel_jeep_v), "skel_apc": _mk(skel_apc_v), "skel_car": _mk(skel_car_v),
    "skel_tanker": _mk(skel_tanker_v),
    "skel_jeep_crewed": _mk(skel_jeep_v, True),
    "skel_car_crewed": _mk(skel_car_v, True),
    "skel_apc_crewed": _mk(skel_apc_v, True),
}
for _k in ("skel_jeep_crewed", "skel_car_crewed", "skel_apc_crewed"):
    SKELHOST[_k].__doc__ = {"skel_jeep_crewed": "The funeral buggy crewed: a dead aviator in leather flying coat, "
                            "helmet and goggles at the wheel, a dead pirate kneeling at the swivel gun.",
                            "skel_car_crewed": "The hearse with a dead undertaker sat up on the open coachman's box "
                            "in front of the roof, hands on the wheel, crape streaming off his top hat.",
                            "skel_apc_crewed": "The bone-carriage crewed: a dead sapper in a rusty nasal helm on a "
                            "coachman's box at the wheel behind the skull prow, and a dead sea-captain in a laced "
                            "tricorn kneeling inside the ribcage, head and shoulders up through a gap where a rib "
                            "was prised out, a brass spyglass to his eye."}[_k]
