"""The Greenskins: a brutal, scrappy orc warband. Every role is an orc; variety comes from build and age: lean
scouts, hulking gunners, grizzled old officers and sawbones.

Identity: crude riveted scrap armour of blackened iron with rust, one big spiked pauldron on the left shoulder, a
jagged sawtooth edge on every plate, blade and bayonet (the recurring kit detail), red-ochre war paint, and the
warband's emblem, a bone-white tusked skull, raised on pauldrons, plates, banners and vehicles. Oversized, crude,
riveted guns, drawn far past heroic scale: war_rifle, heavy_gun (belt-fed), scattergun (double-barrelled),
hand_cannon (pistol), long_rifle (sniper), a scrap flamer; the sawback cleaver for close work.

Shared pieces: materials, gs_base; orc_body / orc_kit (torso gear, before the arms) / orc_arms (pauldron, wraps) /
orc_face / iron_helm; glyph (the emblem), saw_teeth, scrap_plate, pauldron, loin_flap, war_paint; weapons war_rifle,
heavy_gun, scattergun, hand_cannon, long_rifle, cleaver, stick_grenade.
Existing orc models that already cover roles: orc_berserker (axe), orc_bazooka (rocket); orc_arcanist here
supersedes the older horde orc_shaman.
"""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L, base_part
from scene import unit, shade, perp_frame, rot_point
from characters2 import pointy_ears, hood_up, IVORY
from squad import place_hand, hold, cross_patch, KNEEL, KNEEL_DROP
from specialists import frame, star_burst, wisp, WISPS, fire_gout, sandbag_wall, tripod, spade_grips
from marines import (rot, aim_dir, shouldered, hip_ready, grip_on, on_head, on_limb, cursed_blade,
                     STRIDE, BRACED, LUNGE, CROUCH, THROW)
import raiders as rd
from bards import skull

G = dict(IRON="#3a3835", IRON_LT="#5d5953", RUST="#764328", RUST_LT="#93582f", STEEL="#8a8c88",
         LEATHER="#4e3522", LEATHER_DK="#2e1f15", CLOTH="#5a4a33", CLOTH_DK="#40372a", RAG="#6a5a3e",
         OCHRE="#8a2a18", BONE="#d4c8a4", TEETH="#ddd2b0", WOOD="#5a3d25", WOOD_DK="#3e2a1a", BRASS="#a8823a",
         FUR="#4a3d2e", BLACK="#1d1b19", FIRE="#ff8a2a", GLOW="#ffc060", GLASS="#3e4a3a", MOUTH="#3a1210",
         PAINT="#5e2618", WHITE="#d8d4c8")
ORC_SKINS = ("#56683a", "#4b5e33", "#63724a", "#506540", "#5e6b42", "#465a31")
HAIRS = ("#161210", "#221a14", "#2e2418", "#161210", "#3a3026", "#161210")
ORC_EYE = "#c8701c"
WS = 1.65           # orc heroic weapon scale (about the grip)

# stances (knee, ankle, foot) R then L: wide, heavy, hunched
OWIDE = (((-2.9, 0.4, 9.6), (-3.5, 1.4, 4.1), (-0.5, -1, 0)), ((2.8, -1.6, 9.6), (3.4, -2.0, 4.1), (0.45, -1, 0)))
OSTRIDE = (((-2.4, 2.2, 9.6), (-2.8, 5.0, 4.3), (-0.35, -1, 0.25)), ((2.4, -3.8, 9.8), (2.7, -4.8, 4.1), (0.3, -1, 0)))


def materials(sc):
    sc.material("metal", G["IRON"], G["IRON_LT"], G["STEEL"], G["BRASS"])
    sc.material("satin", G["RUST"], G["RUST_LT"], G["BLACK"])
    sc.material("leather", G["LEATHER"], G["LEATHER_DK"])
    sc.material("matte", G["CLOTH"], G["CLOTH_DK"], G["RAG"], G["FUR"], G["OCHRE"])
    sc.material("gloss", G["GLASS"], G["MOUTH"])
    sc.material("glow", G["FIRE"], G["GLOW"])


@base_part
def gs_base(sc, seed, radius=10.5):
    """Trampled dark earth with a rock, a tuft of dead grass and a piece of warband junk: a tusked skull, a riveted
    scrap plate or a scatter of big spent casings."""
    rng = np.random.default_rng(500 + seed)
    rocks = [(rng.uniform(-8, 8), rng.uniform(4.5, 8), rng.uniform(1.1, 1.6), rng.uniform(0.8, 1.2), 0.5)]
    base(sc, ground="#594d3a", rock="#6b6354", rim="#26211c", grass="#6a6236", rocks=rocks, radius=radius,
         tufts=[(rng.uniform(-7, 7), -rng.uniform(5, 7), 5, 1.1)])
    a = rng.uniform(0.15, 0.85) * np.pi + (np.pi if seed % 2 else 0)  # behind or in front, off to one side
    rr = 7.0 * radius / 10.5
    p = np.array([rr * np.cos(a), rr * np.sin(a), 3.0])
    kind = seed % 3
    if kind == 0:
        fw = unit((-np.cos(a), -np.sin(a), 0.35))
        skull(sc, p + (0, 0, 0.55), fw, (0, 0, 1), s=0.75, bone=G["BONE"], dark=G["BLACK"])
        for s_ in (-1, 1):  # tusks
            sd = unit(np.cross(fw, (0, 0, 1)))
            q = p + (0, 0, 0.35) + fw * 0.55 + sd * s_ * 0.38
            sc.capsule(q, q + (0, 0, 0.75) + fw * 0.25 + sd * s_ * 0.15, 0.13, 0.04, IVORY, k=0.03)
    elif kind == 1:
        ax = ((np.cos(a + 1.2), np.sin(a + 1.2), 0.18), (-np.sin(a + 1.2), np.cos(a + 1.2), 0))
        sc.box(p + (0, 0, 0.1), (1.5, 1.0, 0.09), 0.05, G["RUST"], axes=ax, k=0.05, noise=(0.04, 4, 0))
        for i in range(4):
            sc.sphere(p + np.array(ax[0]) * (-1.1 + 0.73 * i) + (0, 0, 0.3), 0.12, G["IRON_LT"], k=0.02)
    else:
        for i in range(5):
            b = rng.uniform(0, np.pi)
            q = p + np.array([rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), 0.2])
            sc.capsule(q, q + (0.8 * np.cos(b), 0.8 * np.sin(b), 0), 0.19, 0.17, G["BRASS"], k=0.02)


# ---------------------------------------------------------------- emblem and the sawtooth
def glyph(sc, q, n, up=(0, 0, 1), s=1.0, bone=None, dark=None):
    """The warband emblem: a crude bone-white tusked skull in low relief, centred on surface point q (normal n)."""
    bone, dark = bone or G["BONE"], dark or G["BLACK"]
    n = unit(n)
    up = unit(np.asarray(up, float) - n * np.dot(up, n))
    x = np.cross(up, n)
    q = np.asarray(q, float)
    with sc.detail(0.05):
        sc.ellipsoid(q + up * 0.18 * s, (0.56 * s, 0.5 * s, 0.1), bone, axes=(x, up), k=0.03, sharp=1.0)   # cranium
        sc.box(q - up * 0.36 * s, (0.33 * s, 0.2 * s, 0.09), 0.05 * s, bone, axes=(x, up), k=0.03, sharp=1.0)  # jaw
        for e in (-1, 1):
            sc.ellipsoid(q + up * 0.15 * s + x * e * 0.22 * s + n * 0.07, (0.15 * s, 0.12 * s, 0.05), dark,
                         axes=(x, up), k=0.01, sharp=1.0)                                             # sockets
            sc.capsule(q - up * 0.42 * s + x * e * 0.33 * s + n * 0.04, q + up * 0.05 * s + x * e * 0.6 * s + n * 0.04,
                       0.1 * s, 0.035, bone, k=0.02, sharp=1.0)                                      # tusks
        sc.box(q - up * 0.32 * s + n * 0.09, (0.24 * s, 0.025, 0.03), 0.01, dark, axes=(x, up), k=0.01)  # teeth line
        sc.ellipsoid(q - up * 0.07 * s + n * 0.08, (0.06 * s, 0.07 * s, 0.03), dark, axes=(x, up), k=0.01)  # nose


def saw_teeth(sc, a, b, out, down, n, colour, ln=0.5, r=0.15):
    """A jagged sawtooth edge: n teeth along a->b pointing along `down`, standing a little off the plate along out."""
    a, b, out, down = np.asarray(a, float), np.asarray(b, float), unit(out), unit(down)
    for t in np.linspace(0, 1, n):
        p = a + (b - a) * t
        sc.capsule(p - down * 0.12, p + down * ln + out * 0.04, r, 0.03, colour, k=0.03, sharp=1.0)


def rivet_row(sc, a, b, n, colour=None, r=0.11):
    a, b = np.asarray(a, float), np.asarray(b, float)
    for t in np.linspace(0, 1, n):
        sc.sphere(a + (b - a) * t, r, colour or G["IRON_LT"], k=0.02, sharp=1.0)


def front(f):
    """Torso front normal, with the figure's twist and forward lean."""
    return unit(rot(f, (0, -1.0, -f.lean)))


def tfront(f, z):
    """Forward at height z on the torso (the twist only builds up toward the shoulders)."""
    return unit(f.t(0, -1, z) - f.t(0, 0, z))


def onto(sc, p, n, reach=8.0, off=0.0):
    """Probe in from p (outside) along -n: the first surface hit, lifted by off along n (else p itself)."""
    n = unit(n)
    q = sc.surface(np.asarray(p, float), -n, reach=reach)
    return np.asarray(p, float) if q is None else q + n * off


def ortho(a, b):
    """b made perpendicular to unit(a), normalised."""
    a = unit(a)
    b = np.asarray(b, float)
    return unit(b - a * np.dot(b, a))


def pistol_hand(f, side, grip, d, up=(0, 0, 1), pole=None):
    """Close a hand on a pistol grip at `grip`: fingers along the bore d, thumb side toward the barrel.
    Returns the grip axis (pass it to hand_cannon)."""
    d = unit(d)
    g = ortho(d, up)
    n = np.cross(g, d) if side == R else np.cross(d, g)
    place_hand(f, side, grip, d, n, "grip", pole=pole)
    return g


# ---------------------------------------------------------------- scrap armour
def scrap_plate(sc, f, colour=None, emblem=True, teeth=True, patch=True):
    """Breastplate beaten from scrap: a shell over the chest, a rusty patch plate riveted over one side, rivet rows,
    a sawtooth lower edge and the tusked skull on the sternum."""
    w, m = f.w, f.m
    ch = f.J["chest"]
    fw = front(f)
    I = colour or G["IRON"]
    sc.ellipsoid(ch + fw * 0.1 - (0, 0, 0.25), (2.4 * w + 0.5, 1.55 * min(m, 1.12) + 0.55, 2.55), I, shell=0.17,
                 k=0.1, sharp=0.95, clip=(-fw, ch + fw * 0.35), clipk=0.05, noise=(0.03, 4, 0))
    ex = rot(f, (1, 0, 0))
    up = np.cross(fw, ex) * -1
    up = unit(up) if up[2] > 0 else -unit(up)
    if patch:  # rusty patch plate over the right breast, riveted on
        q = onto(sc, f.t(-1.25 * w, -6, 22.4), fw)
        sc.box(q - fw * 0.02, (0.95, 0.07, 0.8), 0.06, G["RUST"], axes=(unit(ex - fw * 0.35), up), k=0.04,
               noise=(0.04, 5, 0))
        for dx, dz in ((-0.75, 0.62), (0.75, 0.62), (-0.75, -0.62), (0.75, -0.62)):
            sc.sphere(onto(sc, q + ex * dx + up * dz + fw * 2, fw), 0.11, G["IRON_LT"], k=0.02, sharp=1.0)
    for x in (-1.8 * w, 1.8 * w):  # rivet columns down the sides
        pts = [onto(sc, f.t(x, -6, z), fw) for z in (23.2, 22.2, 21.2, 20.4)]
        for p in pts:
            sc.sphere(p, 0.11, G["IRON_LT"], k=0.02, sharp=1.0)
    if teeth:  # sawtooth bottom edge
        for x in np.linspace(-1.75 * w, 1.75 * w, 7):
            q = onto(sc, f.t(x, -6, 20.0), fw, off=-0.05)
            dn = unit(-up + fw * 0.15)
            sc.capsule(q - dn * 0.15, q + dn * 0.6, 0.17, 0.03, I, k=0.03, sharp=1.0)
    if emblem:
        q = onto(sc, f.t(0.15, -6, 21.9), fw)
        glyph(sc, q, fw, up, s=0.95)
    for sx in (-1, 1):  # straps over the shoulders
        sc.torus(f.t(0, 0.2, 21.4), unit(rot(f, (sx * 0.6, 0.02, 0.8))), 2.8 * w + 0.35, 0.13, Rv=2.05,
                 colour=G["LEATHER_DK"], k=0.06)


def pauldron(sc, f, side, spikes=3, emblem=True, colour=None, big=1.0):
    """Big riveted iron shoulder dome over two lames, spiked, the tusked skull on its face. Padded inside so it stays
    on a raised arm; strapped under the arm."""
    I = colour or G["IRON"]
    sh, el = f.J["shoulder" + side], f.J["elbow" + side]
    s_ = sgn(side)
    a = unit(el - sh)
    o = np.array([s_, 0, 0])
    nrm = unit(o * 0.55 + (0, 0, 1.0) - a * 0.25)
    c = sh + a * 0.35 * big + (0, 0, 0.35) + o * 0.15
    sc.ellipsoid(c - nrm * 0.25, (1.25 * big, 1.25 * big, 0.95 * big), G["LEATHER_DK"], k=0.2)  # padding
    sc.ellipsoid(c, (1.75 * big, 1.7 * big, 1.35 * big), I, axes=perp_frame(nrm)[:2], shell=0.18, k=0.08,
                 sharp=0.95, clip=(-nrm, c - nrm * 0.25), clipk=0.05, noise=(0.03, 4, 0))
    for i in (1, 2):  # lames below the dome
        cc = c + a * (0.75 * i) * big - nrm * 0.35 * i
        sc.ellipsoid(cc, (1.55 * big - 0.12 * i, 1.55 * big - 0.12 * i, 0.9), shade(I, 1.15 if i == 1 else 1.0),
                     axes=perp_frame(nrm)[:2], shell=0.14, k=0.06, sharp=0.95, clip=(-nrm, cc), clipk=0.05)
    u0, v0 = perp_frame(nrm)[:2]
    for ang in np.linspace(0, 2 * np.pi, 9, endpoint=False):  # rivets round the rim
        r_ = u0 * np.cos(ang) + v0 * np.sin(ang)
        q = sc.surface(c + r_ * 1.55 * big + nrm * 2.0, -nrm, reach=3.0)
        if q is not None:
            sc.sphere(q, 0.12, G["IRON_LT"], k=0.02, sharp=1.0)
    top = c + nrm * 1.3 * big
    for i in range(spikes):
        ang = 2 * np.pi * i / max(spikes, 1) + 0.4
        p = c + nrm * 1.0 * big + (u0 * np.cos(ang) + v0 * np.sin(ang)) * 0.75 * big
        dd = unit(nrm + (u0 * np.cos(ang) + v0 * np.sin(ang)) * 0.35)
        sc.capsule(p - dd * 0.2, p + dd * 1.5 * big, 0.26, 0.03, G["IRON_LT"], k=0.04, sharp=1.0)
    if emblem:
        sd = unit(o * 1.0 + (0, -0.35, 0.25))
        q = sc.surface(c + sd * 3.0, -sd, reach=3.5)
        if q is not None:
            glyph(sc, q, sd, (0, 0, 1), s=0.85)
    sc.torus(sh + o * 0.25 - (0, 0, 0.55), unit(o + (0, 0, 0.35)), 1.2, 0.14, colour=G["LEATHER_DK"], k=0.05)
    return top


def loin_flap(sc, f, colour=None, width=1.1, length=4.2, back=True):
    """Cloth flaps hanging from the belt, front (and back), draped over whatever is in front of them; the hem cut
    into ragged points. Call before the arms and guns, so the drape only sees the legs."""
    col = colour or G["CLOTH_DK"]
    ex = rot(f, (1, 0, 0))
    for sd in ((-1, 1) if back else (-1,)):
        out = rot(f, (0, sd * 1.0, 0))
        top = f.t(0, sd * 1.45, 17.0)
        pts = [top]
        for i in range(1, 4):
            p = top + np.array([0, 0, -length * i / 3]) + out * 0.15 * i
            ahead = -9.0
            for x in (-width * 0.8, 0.0, width * 0.8):
                q = sc.surface(p + ex * x + out * 6.0, -out, reach=8.0)
                if q is not None:
                    ahead = max(ahead, np.dot(q - p, out))
            if ahead > -0.35:
                p = p + out * (ahead + 0.35)
            pts.append(p)
        for a_, b_ in zip(pts[:-1], pts[1:]):
            dn = unit(b_ - a_)
            nn = unit(np.cross(ex, dn))
            sc.box((a_ + b_) / 2, (width, 0.1, np.linalg.norm(b_ - a_) / 2 + 0.15), 0.07, col,
                   axes=(ex, nn), k=0.12, noise=(0.04, 5, 1))
        end, dn = pts[-1], unit(pts[-1] - pts[-2])
        for x in np.linspace(-width * 0.75, width * 0.75, 3):  # ragged points
            sc.capsule(end + ex * x - dn * 0.2, end + ex * x + dn * 0.55, 0.3, 0.04, col, k=0.06)


def war_paint(sc, f, style="claw", colour=None):
    """Red-ochre war paint probed onto the face: 'claw' (three raking stripes over the left eye), 'eyes' (a band
    across the eyes), 'cheeks' (two bold bars across each cheekbone)."""
    col = colour or G["PAINT"]
    hc = f.J["head"]
    fw = unit(f.hp(0, -1, 0) - hc)
    pts = []
    if style == "claw":
        for k_ in range(3):
            x0 = 0.15 + 0.32 * k_
            pts += [(x0 + 0.25 * t + dx, 0.85 - 1.7 * t) for t in np.linspace(0, 1, 22) for dx in (-0.05, 0.05)]
    elif style == "eyes":
        pts = [(x, z) for x in np.linspace(-1.15, 1.15, 26) for z in (0.16, 0.06, -0.04, -0.14) if abs(x) > 0.12]
    elif style == "cheeks":
        for sx in (-1, 1):
            for z0 in (-0.42, -0.78):
                pts += [(sx * x, z0 + dz) for x in np.linspace(0.62, 1.3, 12) for dz in (-0.06, 0.06)]
    with sc.detail(0.06):
        for x, z in pts:
            q = sc.surface(f.hp(x, -3.6, z), -fw, reach=4.5)
            if q is not None and np.dot(q - hc, fw) > 0.6:
                sc.point(q, col, mat="matte")


# ---------------------------------------------------------------- orcs
def orc_body(sc, seed, legs, drop=0.5, build="muscular", skin=None, lifted=None, trousers=None, kneel=False,
             **kw):
    """Base, legs in heavy iron-toed boots, torso and bull neck."""
    materials(sc)
    gs_base(sc, seed)
    skin = skin or ORC_SKINS[seed % len(ORC_SKINS)]
    f = rd.RFigure(sc, skin, build=build, drop=drop, nose=1.35, eye=ORC_EYE, **kw)
    f._seed = seed
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft, grounded=(side != lifted))
    tc = trousers or (G["CLOTH"], G["CLOTH_DK"], "#4e4636")[seed % 3]
    if kneel:
        sc.ellipsoid(np.array(legs[0][0]) + (0, 1.2, -0.25), (0.85, 2.6, 0.5), tc, k=0.4)
    f.trousers(tc, thick=0.28)
    free = {}
    if lifted:
        kn, an = f.J["knee" + lifted], f.J["ankle" + lifted]
        free[lifted] = -np.cross(unit(kn - an), (1, 0, 0))
    rd.boots(f, G["LEATHER_DK"], height=0.5, cuff=G["IRON"], free=free)
    for sd in (R, L):  # iron toe caps
        if sd in free:
            continue
        an, ft = f.J["ankle" + sd], f.J["foot" + sd]
        fh = unit(ft - (0, 0, ft[2]))
        g = an[2] - 3.0
        c = an + fh * 1.45 - (0, 0, g - 0.6)
        sc.ellipsoid(c, (0.72, 0.6, 0.5), G["IRON"], axes=(np.cross(fh, (0, 0, 1)), fh), k=0.15, sharp=0.95)
    f.torso(chest=False)
    sc.capsule(f.J["neck"] + (0, 0.15, -0.4), f.hp(0, 0.35, -1.3), 1.15 * min(f.m, 1.25), 0.95, skin, sharp=0.8,
               k=0.6)  # bull neck
    f._tc = tc
    return f


def orc_kit(sc, f, plate=True, shirt=None, flap=True, belt=True, bare=False, emblem=True):
    """Torso gear, before the arms are posed: sleeveless jerkin (or bare chest), scrap breastplate, belt with a
    sawtooth buckle plate, loin flaps."""
    if bare:
        rd.bare_chest(sc, f)
    else:
        f.shirt(shirt or (G["LEATHER"], G["CLOTH_DK"], G["LEATHER_DK"])[f._seed % 3], thick=0.24, to_hips=True,
                sharp=0.93)
    if plate:
        scrap_plate(sc, f, emblem=emblem)
    if belt:
        c = f.belt(17.4, G["LEATHER_DK"], None, thick=0.45)
        fw = rot(f, (0, -1, 0))
        q = c + fw * 1.75
        sc.box(q, (0.6, 0.16, 0.5), 0.1, G["IRON"], axes=(rot(f, (1, 0, 0)), fw), k=0.05)  # iron buckle plate
        saw_teeth(sc, q + rot(f, (-0.45, -0.12, -0.45)), q + rot(f, (0.45, -0.12, -0.45)), fw, (0, 0, -1), 3,
                  G["IRON"], ln=0.35, r=0.12)
    if flap:
        loin_flap(sc, f)
    f._plate = plate


def orc_arms(sc, f, side=L, spikes=3, emblem=None, wraps=True, colour=None):
    """After the arms: the big spiked pauldron (with the emblem when the chest has none) and forearm wraps."""
    if side:
        pauldron(sc, f, side, spikes=spikes, emblem=(not f._plate) if emblem is None else emblem, colour=colour)
    if wraps:
        for sd in (R, L):
            if "wrist" + sd in f.J:
                f.wraps(sd, G["LEATHER"], 0.55)


def orc_face(sc, f, hair="topknot", helm=None, paint="claw", mouth=None, tusk=1.0, beard=None, hcol=None):
    """Orc head: heavy brow ridge, broad jaw, swept-back ears, tusks jutting up past the lip; hair, war paint, mouth
    ('roar' wide open, 'snarl' teeth bared, None closed), and optionally an iron helm."""
    skin = f.skin
    hp = f.hp
    hcol = hcol or HAIRS[f._seed % len(HAIRS)]
    with sc.dense(2.0):
        sc.ellipsoid(hp(0, -0.62, -1.12), (1.28, 0.98, 0.78), skin, sharp=0.8, k=0.45)  # broad jaw
        f.head(ears=False)
        sc.capsule(hp(-0.82, -1.36, 0.44), hp(0.82, -1.36, 0.44), 0.3, None, skin, sharp=0.8, k=0.25)  # brow ridge
        for s in (-1, 1):  # ears: swept back and up, a notch bitten out of one
            sc.capsule(f.hp(s * 1.4, 0.0, -0.05), f.hp(s * 2.35, 0.75, 0.4), 0.34, 0.05, skin, k=0.2)
        sc.sphere(hp(-1.95, 0.5, 0.35), 0.16, None, op="s", k=0.05)
    if paint:  # before the mouth and tusks, so the probes only find skin
        war_paint(sc, f, paint)
    if mouth == "roar":
        rd.bared_teeth(sc, f, gape=0.5, width=0.6)
    elif mouth == "snarl":
        rd.bared_teeth(sc, f, gape=0.12, width=0.6)
    with sc.dense(2.0):
        for s in (-1, 1):  # tusks: rooted in the underjaw, curving up and out clear of the lip
            t_ = tusk
            sc.chain([hp(s * 0.5, -1.45, -1.6), hp(s * 0.6, -1.98, -1.2), hp(s * 0.72, -2.2, -0.62 + 0.15 * (t_ - 1)),
                      hp(s * 0.8, -2.12, -0.3 + 0.2 * (t_ - 1))], [0.22 * t_, 0.19 * t_, 0.12 * t_, 0.04], IVORY,
                     k=0.04, sharp=1.0)
    f.brows(hcol, 1.5)
    if beard:
        f.beard(beard, hcol)
    if helm:
        iron_helm(sc, f, helm)
    if hair == "topknot":
        f.hair("topknot", hcol)
        sc.torus(hp(0, 0.6, 1.62), unit(hp(0, 0.1, 1) - f.J["head"]), 0.42, 0.12, colour=G["IRON_LT"], k=0.04)
    elif hair == "mohawk" and not helm:
        rd.mohawk(sc, f, hcol, 1.1)
    elif hair == "long":
        f.hair("long", hcol, length=0.8)
    elif hair == "bun":
        f.hair("bun", hcol)
    elif hair == "braids":
        for s in (-1, 1):
            pts = [hp(s * 1.2, 0.6, 0.6), hp(s * 1.55, 0.9, -0.8), hp(s * 1.7, 1.0, -2.6)]
            sc.chain(pts, [0.32, 0.3, 0.24], hcol, k=0.1, noise=(0.05, 9, 2))


def iron_helm(sc, f, kind="pot"):
    """Riveted iron cap pulled low over the brow, rising at the front, a thick rim, a sawtooth crest down the
    middle. kind: pot, horned (curved horns), spike (one tall spike), visor (a slit face-bar over the brow)."""
    hp, hc = f.hp, f.J["head"]
    I = G["IRON"]
    pn = unit(hp(0, -0.3, -1) - hc)
    p0 = hp(0, 0, 0.1)

    def zcut(y):
        return 0.1 - 0.3 * y

    with sc.dense(1.6):
        sc.ellipsoid(hp(0, 0.15, 0.55), (1.8, 2.0, 1.9), I, k=0.15, sharp=0.95, clip=(pn, p0), clipk=0.08,
                     noise=(0.02, 5, 0))
        rim = []
        for a in np.linspace(0, 2 * np.pi, 17):
            x, y = 1.82 * np.cos(a), 0.15 + 2.04 * np.sin(a)
            rim.append(hp(x, y, zcut(y) + 0.05))
        sc.chain(rim, [0.2] * len(rim), I, k=0.06)
        for i, a in enumerate(np.linspace(0, 2 * np.pi, 12, endpoint=False)):
            x, y = 1.92 * np.cos(a), 0.15 + 2.14 * np.sin(a)
            sc.sphere(hp(x, y, zcut(y) + 0.08), 0.12, G["IRON_LT"], k=0.02, sharp=1.0)
        for y in np.linspace(-1.2, 1.6, 7):  # sawtooth crest
            zt = 0.55 + 1.9 * np.sqrt(max(0.0, 1 - ((y - 0.15) / 2.0) ** 2))
            b = hp(0, y, zt - 0.15)
            sc.capsule(b, hp(0, y + 0.25, zt + 0.55), 0.2, 0.03, G["IRON_LT"], k=0.04, sharp=1.0)
        sc.box(hp(0, -1.95, 0.05), (0.14, 0.12, 0.55), 0.05, I, axes=(unit(hp(1, 0, 0) - hc), unit(hp(0, -1, 0) - hc)),
               k=0.05)  # nasal bar
        if kind == "horned":
            for s in (-1, 1):
                pts = [hp(s * 1.55, 0.1, 1.0), hp(s * 2.5, -0.1, 1.6), hp(s * 2.9, -0.6, 2.7), hp(s * 2.6, -1.2, 3.5)]
                sc.chain(pts, [0.45, 0.36, 0.24, 0.07], "#3a3026", k=0.12, noise=(0.03, 10, 2))
        elif kind == "spike":
            sc.capsule(hp(0, 0.2, 2.1), hp(0, 0.5, 4.0), 0.35, 0.04, G["IRON_LT"], k=0.06, sharp=1.0)
        elif kind == "visor":
            fw = unit(hp(0, -1, 0) - hc)
            sc.box(hp(0, -1.85, 0.62), (1.35, 0.16, 0.22), 0.06, I, axes=(unit(hp(1, 0, 0) - hc), fw), k=0.06)


def gut(sc, f, cover=None):
    """A heavy orc belly pushed out under the plate; cover: a leather wrap laced over it."""
    sc.ellipsoid(f.t(0, -0.55, 19.0), (2.0 * f.w, 1.6, 2.0), f.skin, k=0.9, sharp=0.8)
    if cover:
        sc.ellipsoid(f.t(0, -0.5, 19.1), (2.0 * f.w + 0.25, 1.85, 2.25), cover, k=0.8, sharp=0.93)


# ---------------------------------------------------------------- weapons (P0 = bore point above the grip)
def war_rifle(sc, P0, d, u, ws=WS, **kw):
    with sc.scaled(ws, pivot=P0):
        _war_rifle(sc, P0, d, u, **kw)


def _war_rifle(sc, P0, d, u, length=5.4, bayonet=True, drum=False, scope=False, stock=True):
    """Orc rifle: slab-sided riveted receiver, a fat pipe barrel clamped over a gas tube, a slotted box brake, a
    plank stock with an iron butt plate, a long box magazine (or a drum), and a sawtooth bayonet."""
    d, u, v = frame(d, u)
    ax = (v, d)
    I, IL, W = G["IRON"], G["IRON_LT"], G["WOOD"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.26, 0.24, W, k=0.05)                                   # grip
    sc.box(P0 + d * 0.65 + u * 0.02, (0.56, 1.65, 0.72), 0.1, I, axes=ax, k=0.04, sharp=1.0)        # receiver
    for e in (-1, 1):
        sc.box(P0 + d * 0.6 + v * e * 0.56, (0.05, 1.2, 0.5), 0.03, G["RUST"], axes=ax, k=0.02)    # side plates
        for t in (-0.3, 0.5, 1.3):
            sc.sphere(P0 + d * t + v * e * 0.62 + u * 0.3, 0.1, IL, k=0.01, sharp=1.0)
    if stock:
        sc.box(P0 - d * 1.9 - u * 0.28, (0.36, 1.25, 0.62), 0.12, W, axes=ax, k=0.08, noise=(0.03, 6, 1))  # plank
        sc.box(P0 - d * 3.15 - u * 0.28, (0.4, 0.1, 0.72), 0.04, I, axes=ax, k=0.03)                 # butt plate
        sc.torus(P0 - d * 1.2 - u * 0.25, d, 0.5, 0.08, colour=I, k=0.02)                              # iron band
    sc.capsule(P0 + d * 1.8, P0 + d * length, 0.34, None, I, k=0.03, sharp=1.0)                       # barrel
    sc.capsule(P0 + d * 1.9 - u * 0.52, P0 + d * (length - 1.1) - u * 0.52, 0.2, None, IL, k=0.03)   # gas tube
    for t in (2.6, length - 1.3):
        sc.box(P0 + d * t - u * 0.22, (0.42, 0.2, 0.6), 0.05, I, axes=ax, k=0.03)                    # clamps
    sc.box(P0 + d * 2.6 - u * 0.2, (0.48, 0.8, 0.5), 0.12, W, axes=ax, k=0.06)                      # handguard
    mb = P0 + d * (length + 0.35)
    sc.box(mb, (0.48, 0.45, 0.48), 0.07, I, axes=ax, k=0.03)                                           # box brake
    for e in (-1, 1):
        sc.box(mb + v * e * 0.47, (0.09, 0.13, 0.26), 0.02, None, axes=ax, op="s", k=0.02)
    if drum:
        sc.cylinder(P0 + d * 1.0 - u * 1.05, v, 0.85, 0.32, 0.12, I, k=0.05)
        sc.cylinder(P0 + d * 1.0 - u * 1.05, v, 0.35, 0.4, 0.06, IL, k=0.03)
    else:
        sc.box(P0 + d * 1.15 - u * 1.1, (0.3, 0.46, 0.9), 0.06, IL, axes=(v, unit(d - u * 0.2)), k=0.03)  # magazine
    sc.box(P0 - d * 0.1 + u * 0.68, (0.12, 0.18, 0.14), 0.03, I, axes=ax, k=0.02)                     # rear notch
    sc.box(P0 + d * (length - 0.2) + u * 0.38, (0.05, 0.08, 0.18), 0.02, I, axes=ax, k=0.02)          # front post
    sc.capsule(P0 + d * 0.5 + v * 0.45, P0 + d * 0.5 + v * 0.85 - u * 0.15, 0.08, None, IL, k=0.02)  # charging lug
    if scope:  # a brass telescope lashed on with wire
        S = P0 + u * 0.95
        sc.capsule(S - d * 0.6, S + d * 2.6, 0.24, 0.3, G["BRASS"], k=0.03, mat="metal")
        sc.cylinder(S + d * 2.65, d, 0.3, 0.04, 0.02, G["GLASS"], k=0.02, mat="gloss")
        for t in (0.0, 1.6):
            sc.torus(S + d * t, d, 0.3, 0.07, colour=G["IRON_LT"], k=0.02)
            sc.capsule(S + d * t, P0 + d * t + u * 0.4, 0.09, None, G["IRON_LT"], k=0.02)
    if bayonet:  # sawtooth bayonet under the muzzle
        b0 = P0 + d * (length - 0.6) - u * 0.5
        sc.box(b0, (0.22, 0.2, 0.18), 0.04, I, axes=ax, k=0.02)
        sc.box(b0 + d * 1.15 - u * 0.12, (0.05, 1.1, 0.24), 0.02, G["STEEL"], axes=ax, k=0.02, sharp=1.0)
        sc.capsule(b0 + d * 2.2 - u * 0.12, b0 + d * 2.65 - u * 0.05, 0.12, 0.02, G["STEEL"], k=0.02)
        for t in np.linspace(0.3, 1.9, 5):
            sc.capsule(b0 + d * t - u * 0.3, b0 + d * (t + 0.18) - u * 0.55, 0.07, 0.02, G["STEEL"], k=0.02)


def heavy_gun(sc, P0, d, u, ws=1.75):
    with sc.scaled(ws, pivot=P0):
        _heavy_gun(sc, P0, d, u)


def _heavy_gun(sc, P0, d, u, mounted=False):
    """Belt-fed big gun: a heavy riveted box, two pipe barrels side by side in a perforated jacket, a spade-ish
    rear handle, a carry bar welded on top, a sawtooth bash plate under the muzzles."""
    d, u, v = frame(d, u)
    ax = (v, d)
    I, IL, W = G["IRON"], G["IRON_LT"], G["WOOD"]
    g = unit(u - d * 0.25)
    if not mounted:  # hand-held: pistol grip, stock block, fore grip
        sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.27, 0.25, W, k=0.05)
        sc.box(P0 - d * 1.7 - u * 0.25, (0.34, 0.9, 0.6), 0.12, W, axes=ax, k=0.08)                   # stock block
        sc.box(P0 - d * 2.65 - u * 0.25, (0.38, 0.1, 0.7), 0.04, I, axes=ax, k=0.03)
        sc.capsule(P0 + d * 3.0 - u * 0.55, P0 + d * 3.0 - u * 1.45, 0.26, 0.24, W, k=0.05)           # fore grip
    sc.box(P0 + d * 0.9 + u * 0.1, (0.82, 2.0, 0.95), 0.12, I, axes=ax, k=0.05, sharp=1.0)
    sc.box(P0 + d * 0.9 + u * 1.08, (0.7, 1.7, 0.08), 0.04, G["RUST"], axes=ax, k=0.02)             # top cover
    for e in (-1, 1):
        rivet_row(sc, P0 + d * -0.7 + v * e * 0.84 + u * 0.65, P0 + d * 2.5 + v * e * 0.84 + u * 0.65, 5, r=0.13)
        rivet_row(sc, P0 + d * -0.7 + v * e * 0.84 - u * 0.5, P0 + d * 2.5 + v * e * 0.84 - u * 0.5, 5, r=0.13)
    sc.box(P0 + d * 4.6 + u * 0.1, (1.08, 2.2, 0.74), 0.16, IL, axes=ax, k=0.05)                      # jacket
    for t in np.linspace(3.0, 6.2, 5):
        for e in (-1, 1):
            sc.cylinder(P0 + d * t + v * e * 1.08 + u * 0.1, v, 0.22, 0.12, 0.02, None, op="s", k=0.02)  # cooling holes
    for e in (-1, 1):
        sc.capsule(P0 + d * 6.5 + v * e * 0.44, P0 + d * 7.6 + v * e * 0.44, 0.36, None, I, k=0.03, sharp=1.0)
        sc.cylinder(P0 + d * 7.7 + v * e * 0.44, d, 0.46, 0.22, 0.05, I, k=0.02)
        sc.cylinder(P0 + d * 7.9 + v * e * 0.44, d, 0.22, 0.22, 0.02, None, op="s", k=0.02)
    sc.capsule(P0 + d * 0.0 + u * 1.45, P0 + d * 2.0 + u * 1.45, 0.16, None, I, k=0.03)               # carry bar
    for t in (0.0, 2.0):
        sc.capsule(P0 + d * t + u * 1.0, P0 + d * t + u * 1.45, 0.13, None, I, k=0.02)
    bp = P0 + d * 6.4 - u * 0.66
    sc.box(bp, (0.7, 0.8, 0.1), 0.03, I, axes=(v, d), k=0.04)
    saw_teeth(sc, bp - v * 0.6 + d * 0.8, bp + v * 0.6 + d * 0.8, -u, d, 4, G["STEEL"], ln=0.45, r=0.13)
    sc.box(P0 + d * 1.2 - v * 0.95, (0.2, 0.55, 0.4), 0.04, I, axes=ax, k=0.02)                       # feed tray


def scattergun(sc, P0, d, u, ws=WS):
    with sc.scaled(ws, pivot=P0):
        _scattergun(sc, P0, d, u)


def _scattergun(sc, P0, d, u):
    """Double-barrelled scattergun: two fat tubes welded side by side, flared bell muzzles, a heavy wooden stock,
    an iron strap round the breech."""
    d, u, v = frame(d, u)
    ax = (v, d)
    I, IL, W = G["IRON"], G["IRON_LT"], G["WOOD"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.27, 0.25, W, k=0.05)
    sc.box(P0 + d * 0.4, (0.72, 1.0, 0.6), 0.1, I, axes=ax, k=0.04, sharp=1.0)
    sc.box(P0 - d * 1.8 - u * 0.3, (0.32, 1.25, 0.58), 0.15, W, axes=ax, k=0.1)
    sc.box(P0 - d * 3.05 - u * 0.3, (0.36, 0.1, 0.68), 0.04, I, axes=ax, k=0.03)
    for e in (-1, 1):
        sc.capsule(P0 + d * 1.2 + v * e * 0.38, P0 + d * 4.8 + v * e * 0.38, 0.37, None, I, k=0.03, sharp=1.0)
        sc.cylinder(P0 + d * 5.0 + v * e * 0.42, d, 0.52, 0.3, 0.06, I, k=0.03)
        sc.cylinder(P0 + d * 5.15 + v * e * 0.42, d, 0.28, 0.3, 0.03, None, op="s", k=0.02)
        sc.capsule(P0 + d * 0.6 + v * e * 0.38 + u * 0.5, P0 + d * 0.1 + v * e * 0.38 + u * 0.85, 0.08, None, IL,
                   k=0.02)  # hammers
    sc.torus(P0 + d * 1.4, d, 0.86, 0.13, colour=IL, k=0.02)
    sc.box(P0 + d * 2.6 - u * 0.48, (0.7, 0.85, 0.36), 0.12, W, axes=ax, k=0.05)                       # fore-end
    for t in (0.0, 0.35, 0.7, 1.05):  # shells in a loop on the stock
        sc.capsule(P0 - d * (1.4 + t) - v * 0.38 - u * 0.5, P0 - d * (1.4 + t) - v * 0.38 - u * 0.05, 0.13, None,
                   "#8a2a1c", k=0.02)


def hand_cannon(sc, g, gax, d, ws=WS):
    """Big pistol: grip through the fist at g along gax, bore along d."""
    with sc.scaled(ws, pivot=g):
        _hand_cannon(sc, g, gax, d)


def _hand_cannon(sc, g, gax, d):
    d, gax = unit(d), unit(gax)
    u = unit(gax - d * np.dot(gax, d))
    v = np.cross(d, u)
    P0 = g + u * 0.75
    I, IL, W = G["IRON"], G["IRON_LT"], G["WOOD"]
    sc.capsule(g - u * 0.55, P0, 0.24, 0.22, W, k=0.04)
    sc.box(P0 + d * 0.35, (0.4, 0.8, 0.5), 0.08, I, axes=(v, d), k=0.04)
    sc.cylinder(P0 + d * 0.3 - u * 0.05, d, 0.6, 0.34, 0.08, IL, k=0.04)                             # cylinder
    sc.capsule(P0 + d * 0.6 + u * 0.1, P0 + d * 2.3 + u * 0.1, 0.31, None, I, k=0.03, sharp=1.0)
    sc.box(P0 + d * 2.35 + u * 0.1, (0.4, 0.22, 0.4), 0.05, I, axes=(v, d), k=0.02)
    sc.capsule(P0 - d * 0.4 + u * 0.3, P0 - d * 0.65 + u * 0.55, 0.09, None, IL, k=0.02)             # hammer
    for t in (0.9, 1.6):
        sc.sphere(P0 + d * t + u * 0.1 + v * 0.3, 0.08, IL, k=0.01)


def long_rifle(sc, P0, d, u, ws=WS, **kw):
    with sc.scaled(ws, pivot=P0):
        _war_rifle(sc, P0, d, u, length=7.8, bayonet=False, scope=True, **kw)


def cleaver(sc, g, h, b, L=3.6, W=1.35, ws=1.45, seed=0, bloody=False):
    """Sawback cleaver through the fist at g: wrapped grip along h, a broad slab of a blade whose cutting edge faces
    b, the spine cut into teeth, a hanging hole near the tip, a bright ground edge."""
    with sc.scaled(ws, pivot=g):
        h = unit(h)
        b = unit(b - h * np.dot(b, h))
        s = np.cross(h, b)
        I = G["IRON"]
        sc.capsule(g - h * 0.9, g + h * 0.7, 0.25, 0.23, G["LEATHER_DK"], k=0.03, noise=(0.03, 10, 2))
        sc.sphere(g - h * 1.0, 0.3, G["IRON_LT"], k=0.03)
        sc.box(g + h * 0.8, (0.45, 0.16, 0.3), 0.06, I, axes=(b, h), k=0.03)                          # collar
        c = g + h * (0.8 + L / 2) + b * (W * 0.35)
        sc.box(c, (W * 0.6, L / 2, 0.11), 0.05, I, axes=(b, h), k=0.04, sharp=1.0,
               clip=(unit(h + b * 0.9), g + h * (0.8 + L) + b * W * 0.2), noise=(0.02, 5, 0))       # blade
        sc.box(c + b * (W * 0.55), (0.1, L / 2 - 0.1, 0.09), 0.03, G["STEEL"], axes=(b, h), k=0.03, sharp=1.0,
               clip=(unit(h + b * 0.9), g + h * (0.8 + L) + b * W * 0.2), mat="metal")               # edge
        for t in np.linspace(1.1, 0.75 + L, 6):  # sawtooth spine
            sc.capsule(g + h * t - b * (W * 0.22), g + h * (t + 0.22) - b * (W * 0.22 + 0.42), 0.12, 0.02, I,
                       k=0.02, sharp=1.0)
        sc.cylinder(g + h * (0.8 + L * 0.78) + b * (W * 0.25), s, 0.2, 0.3, 0.03, None, op="s", k=0.02)  # hole
        for t in (1.3, 2.2):
            sc.sphere(g + h * t + b * 0.15 + s * 0.12, 0.09, G["IRON_LT"], k=0.01)
        if bloody:
            rng = np.random.default_rng(seed)
            with sc.detail(0.06):
                for _ in range(10):
                    t = rng.uniform(1.4, 0.8 + L)
                    for e in (-1, 1):
                        q = sc.surface(g + h * t + b * rng.uniform(0.2, W * 0.8) + s * e * 2, -s * e, reach=3)
                        if q is not None:
                            sc.point(q, "#5a1410", mat="gloss")


def mace(sc, g, h, L=3.6, s=1.0):
    """Spiked iron mace through the fist at g: a banded haft along h, a flanged iron head studded with spikes."""
    h = unit(h)
    with sc.scaled(s, pivot=g):
        sc.capsule(g - h * 0.9, g + h * L, 0.22, 0.2, G["WOOD_DK"], k=0.04)
        sc.sphere(g - h * 1.0, 0.3, G["IRON"], k=0.04)
        for t in (0.9, L - 0.4):
            sc.torus(g + h * t, h, 0.24, 0.08, colour=G["IRON"], k=0.02)
        c = g + h * (L + 0.5)
        u0, v0 = perp_frame(h)[:2]
        sc.ellipsoid(c, (0.7, 0.7, 0.95), G["IRON"], axes=(u0, v0), k=0.08, sharp=0.95)
        for i in range(6):
            a = 2 * np.pi * i / 6
            o = u0 * np.cos(a) + v0 * np.sin(a)
            sc.box(c + o * 0.6, (0.08, 0.5, 0.85), 0.04, G["IRON_LT"], axes=(np.cross(h, o), o), k=0.03)  # flanges
            sc.capsule(c + o * 0.9 + h * 0.45, c + o * 1.5 + h * 0.75, 0.13, 0.03, G["IRON_LT"], k=0.02, sharp=1.0)
        sc.capsule(c + h * 0.8, c + h * 1.7, 0.18, 0.03, G["IRON_LT"], k=0.02, sharp=1.0)


def stick_grenade(sc, g, h, s=1.0, lit=False):
    """Stick grenade: a wooden handle along h through g, an iron can with a riveted band on the end."""
    h = unit(h)
    sc.capsule(g - h * 0.9 * s, g + h * 1.4 * s, 0.14 * s, None, G["WOOD"], k=0.03)
    c = g + h * 2.0 * s
    sc.cylinder(c, h, 0.48 * s, 0.6 * s, 0.12 * s, G["IRON"], k=0.04)
    sc.torus(c, h, 0.5 * s, 0.07 * s, colour=G["IRON_LT"], k=0.02)
    sc.box(c + perp_frame(h)[0] * 0.45 * s, (0.04, 0.25 * s, 0.25 * s), 0.02, G["OCHRE"],
           axes=(perp_frame(h)[0], h), k=0.01)
    if lit:
        sc.capsule(g - h * 0.9 * s, g - h * 1.4 * s + (0, 0, 0.1), 0.06, None, G["BLACK"], k=0.02)
        sc.sphere(g - h * 1.45 * s + (0, 0, 0.12), 0.2, G["GLOW"], k=0.03, mat="glow")


def muzzle_flash(sc, tip, d, seed=0, s=1.0):
    star_burst(sc, tip + unit(d) * 0.6 * s, G["GLOW"], count=10, r_in=0.2, r_out=1.7 * s, rad=0.13, seed=seed,
               min_z=-1.0)
    sc.sphere(tip + unit(d) * 0.5 * s, 0.45 * s, "#fff1b8", k=0.05, mat="glow")


def trophy_skulls(sc, f, n=3, z=17.0, side=R):
    """Little skulls (one tusked) hung from the belt on that side."""
    c = f.t(0, 0.08, z)
    s_ = sgn(side)
    for i in range(n):
        a = s_ * (0.75 + 0.42 * i)
        p = c + rot(f, (np.sin(a) * (1.95 * f.w + 0.55), -np.cos(a) * 1.75, -0.9 - 0.25 * (i % 2)))
        o = unit(rot(f, (np.sin(a), -np.cos(a), 0)))
        sc.capsule(c + rot(f, (np.sin(a) * (1.95 * f.w + 0.4), -np.cos(a) * 1.6, 0)), p + (0, 0, 0.4), 0.07, None,
                   G["LEATHER_DK"], k=0.02)
        skull(sc, p, o, (0, 0, 1), s=0.38, bone=G["BONE"], dark=G["BLACK"])


# ---------------------------------------------------------------- the orcs
def orc_rifleman(sc):
    """Rifleman stomping forward and firing from the hip, roaring, the muzzle flashing; pot helm, claw paint."""
    seed = 1
    f = orc_body(sc, seed, OSTRIDE, drop=1.2, lean=0.26, twist=0.35, head_turn=-0.25, head_tilt=0.0)
    orc_kit(sc, f)
    P0, d, u = hip_ready(f, pitch=0.1)
    P0 = P0 + np.array([0, 0, 0.9])
    hold(f, P0, d, u, fore=2.6 * WS, poleR=(-1, 0.3, -0.8), girth=0.45)
    war_rifle(sc, P0, d, u)
    muzzle_flash(sc, P0 + d * 5.9 * WS, d, seed, s=1.2)
    orc_arms(sc, f)
    orc_face(sc, f, hair=None, helm="pot", paint="claw", mouth="roar")
    return f


def orc_kneeling(sc):
    """Down on one knee, war_rifle shouldered and laid on target, a drum magazine; bald, long braids, eye-band paint."""
    seed = 2
    f = orc_body(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.26, twist=0.5, head_tilt=0.18, kneel=True)
    orc_kit(sc, f, flap=False)
    P0, d, u = shouldered(f, ws=WS)
    hold(f, P0, d, u, fore=2.6 * WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1), girth=0.45)
    war_rifle(sc, P0, d, u, drum=True)
    orc_arms(sc, f)
    orc_face(sc, f, hair="braids", paint="eyes", mouth="snarl")
    return f


def orc_gunner(sc):
    """Big war_rifle fired from the hip, leaning back into the recoil, the belt running up from an ammo crate on his
    back, spent cases tumbling, both muzzles flashing."""
    seed = 3
    f = orc_body(sc, seed, BRACED, drop=0.9, lean=-0.18, twist=-0.3, head_tilt=-0.1, build="heavy")
    gut(sc, f)
    orc_kit(sc, f)
    P0, d, u = hip_ready(f, pitch=0.06)
    P0 = P0 + rot(f, (0.4, 0.3, 0.3))
    s = 1.75
    place_hand(f, R, P0 - unit(u - d * 0.25) * 0.85 * s, d, np.cross(unit(u - d * 0.25), d), pole=(-1, 0.6, -0.6))
    pistol_hand(f, L, P0 + (d * 3.0 - u * 1.05) * s, d, u, pole=(0.6, 0.2, -1))
    heavy_gun(sc, P0, d, u, ws=s)
    v_ = np.cross(d, u)
    for e in (-1, 1):
        muzzle_flash(sc, P0 + (d * 8.2 + v_ * e * 0.44) * s, d, seed + e, s=1.3)
    orc_arms(sc, f, spikes=4)
    b = f.t(0, 2.9, 21.0)  # ammo crate on the back, belt over the shoulder into the feed
    ex, ey = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    sc.box(b, (1.7, 0.95, 1.9), 0.2, G["WOOD"], axes=(ex, ey), k=0.15, noise=(0.03, 6, 1))
    for z in (-1.2, 1.2):
        sc.box(b + (0, 0, z), (1.78, 1.02, 0.12), 0.04, G["IRON"], axes=(ex, ey), k=0.03)
    glyph(sc, onto(sc, b + ey * 3, ey), ey, (0, 0, 1), s=1.0)
    feed = P0 + (d * 1.2 - v_ * 0.9) * s
    sh = f.J["shoulderR"]
    pts = [b - ex * 1.2 + (0, 0, 1.9), sh + (0, 0.4, 1.5), sh + rot(f, (-0.9, -1.4, 0.2)), feed]
    sc.chain(pts, [0.22] * 4, G["BRASS"], k=0.1, mat="metal")
    for i in range(6):  # spent cases dropping
        p = P0 + rot(f, (1.4 + 0.25 * i, 0.3 * i, -0.8 - 0.9 * i))
        sc.capsule(p, p + (0.35, 0.1, -0.2), 0.14, None, G["BRASS"], k=0.02)
    orc_face(sc, f, hair="mohawk", paint="cheeks", mouth="roar", tusk=1.2)
    return f


def orc_officer(sc):
    """The boss: biggest of the warband, roaring the charge with a hand_cannon thrust out at the enemy and a great sawback
    cleaver resting on his shoulder; horned helm, fur mantle and a ragged cape, skulls at the belt."""
    from horde import leaned_cape
    seed = 4
    f = orc_body(sc, seed, OWIDE, drop=0.8, build="heavy", lean=0.12, twist=-0.3, head_turn=0.2, head_tilt=-0.12)
    gut(sc, f, cover=G["LEATHER_DK"])
    leaned_cape(sc, f, G["CLOTH_DK"], z0=6.0, r0=5.0, collar=False)
    orc_kit(sc, f)
    trophy_skulls(sc, f, 3, side=L)
    hd = unit(rot(f, (-0.15, 0.65, 0.85)))  # held up steep, so the blade's spine rests on top of the pauldron
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.75, -2.3, -0.4)), hd, rot(f, (1, 0.3, 0)), pole=(-1, 0.4, -0.8))
    ad = unit(rot(f, (-0.1, -1, 0.1)))
    gax = pistol_hand(f, L, f.J["shoulderL"] + rot(f, (-0.6, -5.6, 0.6)), ad, pole=(1, 0.2, -0.6))
    hand_cannon(sc, f.J["gripL"], gax, ad)
    orc_arms(sc, f, spikes=5)
    pauldron(sc, f, R, spikes=2, emblem=False, big=0.9)
    sc.torus(f.t(0, 0.35, 24.1), (0, 0.25 - f.lean, 1), 2.4, 0.8, Rv=2.0, colour=G["FUR"], k=0.4,
             noise=(0.04, 9, 1))  # fur mantle
    cleaver(sc, f.J["gripR"], hd, rot(f, (0, -0.3, 1)), L=4.4, W=1.6, ws=1.3)
    orc_face(sc, f, hair=None, helm="horned", paint="claw", mouth="roar", tusk=1.3)
    return f


def orc_sergeant(sc):
    """Veteran mid-stride, half turned to bellow at the warband behind him, a bloody cleaver raised high to drive them on, a
    hand_cannon hanging ready in the other fist."""
    seed = 5
    f = orc_body(sc, seed, OSTRIDE, drop=1.0, lean=0.15, twist=0.45, head_turn=0.75, head_tilt=-0.15)
    orc_kit(sc, f)
    trophy_skulls(sc, f, 2, side=R)
    hc = unit(rot(f, (-0.2, 0.15, 1)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-1.6, -0.8, 4.6)), hc, rot(f, (1, -0.2, 0)), pole=(-1, 0.4, -0.3))
    ad = unit(rot(f, (0.1, -1, -0.5)))
    gax = pistol_hand(f, L, f.J["shoulderL"] + rot(f, (1.4, -1.8, -4.8)), ad, pole=(1, 0.3, -0.6))
    orc_arms(sc, f, spikes=3)
    cleaver(sc, f.J["gripR"], hc, rot(f, (0, -1, 0.2)), L=3.8, bloody=True, seed=seed)
    hand_cannon(sc, f.J["gripL"], gax, ad)
    orc_face(sc, f, hair="topknot", paint="eyes", mouth="roar")
    return f


def orc_shotgunner(sc):
    """Lunging in close behind a scattergun fired from the hip, a bandolier of shells across his jerkin; visored helm."""
    seed = 6
    f = orc_body(sc, seed, LUNGE, drop=1.9, lean=0.22, twist=-0.55, head_tilt=0.12)
    orc_kit(sc, f, plate=False)
    rd.bandolier(sc, f, side=1, shells="#8a2a1c")
    P0, d, u = hip_ready(f, pitch=0.02)
    P0 = P0 + rot(f, (0.2, 0.0, 0.8))
    hold(f, P0, d, u, fore=2.6 * WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1), girth=0.5)
    scattergun(sc, P0, d, u)
    v_ = np.cross(d, u)
    for e in (-1, 1):
        muzzle_flash(sc, P0 + (d * 5.3 + v_ * e * 0.42) * WS, d, seed + e, s=1.1)
    orc_arms(sc, f)
    orc_face(sc, f, hair=None, helm="visor", paint="cheeks", mouth="snarl")
    return f


def orc_sword_pistol(sc):
    """Cleaver-sword swung up over his head for a downward hack, hand_cannon punched out at arm's length and firing;
    lunging, roaring."""
    seed = 8
    f = orc_body(sc, seed, LUNGE, drop=1.6, lean=0.2, twist=0.4, head_turn=-0.35, head_tilt=-0.05)
    orc_kit(sc, f)
    hs = unit(rot(f, (0.35, 0.65, 0.65)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (0.4, 0.6, 4.4)), hs, rot(f, (1, 0, 0)), pole=(-1, 0.5, 0.2))
    ad = unit(rot(f, (0.0, -1, 0.05)))
    gax = pistol_hand(f, L, f.J["shoulderL"] + rot(f, (0.4, -5.8, 0.4)), ad, pole=(1, 0.3, -0.6))
    orc_arms(sc, f)
    cleaver(sc, f.J["gripR"], hs, rot(f, (0, -1, 0)), L=5.4, W=1.2, ws=1.45)
    hand_cannon(sc, f.J["gripL"], gax, ad)
    muzzle_flash(sc, f.J["gripL"] + (gax * 0.85 + ad * 2.6) * WS, ad, seed, s=0.9)
    orc_face(sc, f, hair="topknot", paint="claw", mouth="roar")
    return f


# ---------------------------------------------------------------- support orcs
def radio_set(sc, f, c, ex, ey, scale=1.0):
    """Big scrap radio set on the back: army-green case, dials, a speaker, glowing valves, a battery slung under it,
    the tusked skull on its flank. Returns the aerial base."""
    s = scale
    ez = np.cross(ex, ey)
    sc.box(c, (2.0 * s, 1.25 * s, 2.4 * s), 0.3, "#4e5440", axes=(ex, ey), k=0.2, noise=(0.03, 5, 0))
    sc.box(c + ey * 1.3 * s, (1.7 * s, 0.08, 2.0 * s), 0.06, G["IRON"], axes=(ex, ey), k=0.04)
    for i, xx in enumerate((-0.9, 0.0, 0.9)):
        sc.cylinder(c + ey * 1.4 * s + ex * xx * s + ez * 1.1 * s, ey, 0.34 * s, 0.12, 0.04,
                    G["BRASS"] if i == 1 else G["IRON_LT"], k=0.03)
    sc.torus(c + ey * 1.38 * s - ez * 0.8 * s, ey, 0.85 * s, 0.15, colour=G["IRON_LT"], k=0.03)  # speaker
    sc.cylinder(c + ey * 1.3 * s - ez * 0.8 * s, ey, 0.8 * s, 0.06, 0.02, G["BLACK"], k=0.02)
    for xx in (-1.2, -0.6):
        sc.cylinder(c + (ez * 2.65 + ex * xx) * s, ez, 0.26, 0.4, 0.12, G["FIRE"], k=0.03, mat="glow")
        sc.torus(c + (ez * 2.45 + ex * xx) * s, ez, 0.3, 0.08, colour=G["IRON"], k=0.02)
    for xx in (-1.0, 1.0):
        rivet_row(sc, c + (ex * xx * 2.02 + ey * 1.0 + ez * 2.0) * s, c + (ex * xx * 2.02 + ey * 1.0 - ez * 2.0) * s, 6)
    glyph(sc, onto(sc, c + ex * 5, ex), ex, ez, s=1.3)
    sc.box(c - ez * 3.1 * s + ey * 0.2, (1.6 * s, 0.95 * s, 0.75 * s), 0.12, G["BLACK"], axes=(ex, ey), k=0.08)
    sc.chain([c + (-ez * 2.6 + ey * 1.1 - ex * 1.0) * s, c + (-ez * 0.9 + ey * 1.6 - ex * 1.8) * s,
              c + (ez * 0.5 + ey * 1.4 - ex * 1.9) * s], [0.14] * 3, "#8a2a1c", k=0.04)
    for s_ in (-1, 1):  # straps over the shoulders and down the chest
        pts = [c + (ex * s_ * 1.3 + ez * 2.0) * s - ey * 1.0 * s, f.t(s_ * 1.4, 0.6, 25.1), f.t(s_ * 1.6, -1.7, 22.6),
               f.t(s_ * 1.8, -1.4, 19.6), f.t(s_ * 2.1, -0.4, 17.6)]
        pts[2:] = [onto(sc, p + front(f) * 3, front(f), off=0.15) for p in pts[2:]]
        sc.chain(pts, [0.22] * 5, G["LEATHER"], k=0.08)
    return c + (ez * 2.4 + ex * 1.5) * s


def orc_radio(sc):
    """Signaller on the move under a huge scrap radio set, bellowing the boss's orders into the handset and flinging
    an arm out at the target; a whip aerial flying an ochre pennant with the tusked skull."""
    seed = 11
    f = orc_body(sc, seed, OSTRIDE, drop=1.0, lean=0.2, twist=-0.4, head_turn=-0.25, head_tilt=-0.1, build="avg")
    orc_kit(sc, f, plate=False)
    ex, ey = rot(f, (1, 0, 0)), unit(rot(f, (0, 1, f.lean)))
    ez = np.cross(ex, ey)
    a0 = radio_set(sc, f, f.t(0, 3.0, 21.2), ex, ey)
    tip = a0 + ez * 10.0 + ey * 2.6
    sc.chain([a0, a0 + ez * 3.5 + ey * 0.3, a0 + ez * 7.0 + ey * 1.2, tip], [0.2, 0.17, 0.14, 0.12], G["IRON_LT"],
             k=0.03)
    pc = tip - ez * 1.4 + ey * 1.3
    sc.box(pc, (0.1, 1.3, 1.05), 0.06, G["OCHRE"], axes=(ex, ey), k=0.05, noise=(0.03, 6, 1))  # pennant
    glyph(sc, pc + ex * 0.12, ex, ez, s=1.15)
    hm = unit(rot(f, (-0.35, 0.25, 1)))  # spiked mace raised in the right fist
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-2.0, -1.8, 3.0)), hm, rot(f, (1, 0, 0)), pole=(-1, 0.4, -0.4))
    hx = unit(f.hp(1, 0, 0) - f.J["head"])
    ear, mouth = f.hp(1.85, -0.05, -0.1), f.hp(1.2, -1.75, -1.35)
    hs = unit(mouth - ear)
    grip_on(f, L, (ear + mouth) / 2 + hx * 0.45, hs, -hx, pole=(1, 0.2, -1))
    orc_arms(sc, f, spikes=2)
    mace(sc, f.J["gripR"], hm, s=1.5)
    sc.capsule(ear + hx * 0.35, mouth + hx * 0.35, 0.27, 0.27, G["BLACK"], k=0.05)  # handset
    sc.cylinder(ear + hx * 0.35, hx, 0.42, 0.14, 0.06, G["BLACK"], k=0.04)
    sc.chain([mouth + hx * 0.35, mouth + (0.6, 0.3, -1.6), f.t(2.8, 1.0, 19.0), f.t(2.2, 2.4, 19.6)],
             [0.12] * 4, G["BLACK"], k=0.05)
    orc_face(sc, f, hair="topknot", paint="cheeks", mouth="roar")
    return f


def orc_scout(sc):
    """Lean, rangy orc scout sprinting flat out, one boot kicked up, hand_cannon levelled in one fist and a long knife
    held reversed in the other; a hooded rag cloak over the shoulders, a spyglass and a loot sack on the back."""
    seed = 12
    RUN = (((-2.0, 2.6, 10.4), (-2.3, 6.2, 7.6), (-0.2, -0.4, -1)), ((2.1, -3.6, 10.4), (2.4, -4.4, 4.1), (0.2, -1, 0)))
    f = orc_body(sc, seed, RUN, drop=0.7, lean=0.4, twist=-0.35, head_turn=0.25, head_tilt=0.1, build="slim",
                 lifted=R)
    orc_kit(sc, f, plate=False, flap=True)
    b = f.t(0.6, 2.4, 20.6)
    sc.ellipsoid(b, (1.6, 1.15, 1.7), G["RAG"], k=0.3, noise=(0.06, 4, 0))  # loot sack
    sc.capsule(b + (0, 0, 1.5), b + (0.2, 0.3, 2.3), 0.32, 0.1, G["RAG"], k=0.1)
    sc.capsule(f.t(-2.4, 0.6, 18.0), f.t(-2.6, 0.4, 21.2), 0.3, 0.26, G["BRASS"], k=0.03, mat="metal")  # spyglass
    sc.capsule(f.t(1.4, -1.0, 24.6), f.t(-2.0, 0.2, 17.4), 0.14, None, G["LEATHER_DK"], k=0.04)
    ad = unit(rot(f, (-0.1, -1, 0.12)))
    gax = pistol_hand(f, R, f.J["shoulderR"] + rot(f, (-1.2, -5.4, -0.4)), ad, pole=(-1, 0.4, -0.5))
    kd = unit(rot(f, (0.1, 0.5, -1)))  # knife reversed, blade along the forearm
    grip_on(f, L, f.J["shoulderL"] + rot(f, (1.4, 2.6, -4.2)), -kd, rot(f, (-1, 0, 0)), pole=(1, -0.5, -0.3))
    orc_arms(sc, f, side=None)
    hand_cannon(sc, f.J["gripR"], gax, ad)
    g = f.J["gripL"]
    with sc.scaled(1.7, pivot=g):  # a long sawback blade, held reversed
        sc.capsule(g + kd * 0.75, g - kd * 0.65, 0.22, None, G["LEATHER_DK"], k=0.03)
        flat = ortho(kd, rot(f, (1, 0, 0)))
        sc.box(g + kd * 0.75, (0.3, 0.12, 0.3), 0.04, G["IRON"], axes=(flat, kd), k=0.02)  # guard
        sc.box(g + kd * 2.4, (0.07, 1.7, 0.45), 0.03, G["STEEL"], axes=(flat, kd), k=0.02, sharp=1.0)
        sd_ = ortho(kd, rot(f, (0, 1, 0)))
        saw_teeth(sc, g + kd * 1.2 - sd_ * 0.4, g + kd * 3.4 - sd_ * 0.4, flat, -sd_, 6, G["STEEL"], ln=0.25, r=0.08)
    orc_face(sc, f, hair="mohawk", paint="eyes", mouth="snarl", tusk=0.85)
    hp = f.hp  # rag hood thrown back over the shoulders
    sc.torus(f.t(0, 0.4, 24.2), (0, 0.4 - f.lean, 1), 2.1, 0.62, Rv=1.8, colour=G["RAG"], k=0.4, noise=(0.05, 4, 0))
    sc.ellipsoid(f.J["neck"] + rot(f, (0, 1.7, -0.1)), (1.7, 1.0, 1.25), G["RAG"], k=0.6, noise=(0.05, 4, 0))
    return f


def orc_medic(sc):
    """Orc sawbones stooped over his work: a huge glass syringe of green muck raised in one fist, a toothed bone saw
    in the other, a blood-stained leather apron over his plate, a stitched satchel with the cross, a brass
    magnifier swung down over one eye; old and grizzled."""
    from machines import blood
    seed = 13
    f = orc_body(sc, seed, OWIDE, drop=1.4, lean=0.32, twist=0.3, head_turn=-0.2, head_tilt=0.22, build="avg")
    orc_kit(sc, f, plate=False, flap=False)
    fw = front(f)
    ex = rot(f, (1, 0, 0))
    WH = G["WHITE"]
    sc.box(f.t(0, -1.95, 18.6), (1.9, 0.14, 3.8), 0.2, WH, axes=(ex, fw), k=0.3, noise=(0.04, 5, 0))  # white apron
    sc.box(f.t(0, -1.75, 14.0), (1.8, 0.14, 1.2), 0.2, WH, axes=(ex, (0, -1, 0)), k=0.3, noise=(0.04, 5, 0))
    cross_patch(sc, f.t(0, -1.95, 20.4), fw, size=1.0, white=WH)
    blood(sc, f.t(0, -2.4, 17.4), fw, n=6, size=0.45, seed=seed)
    sc.torus(f.t(0, 0.25, 21.4), unit(rot(f, (0.6, 0.02, 0.8))), 2.8 * f.w + 0.5, 0.3, Rv=2.15, colour=WH, k=0.08,
             noise=(0.03, 6, 0))  # white sash over the shoulder
    cross_patch(sc, f.t(-1.1, -2.6, 22.3), tfront(f, 22.3), size=0.7, white=WH)
    sat = f.J["hipL"] + rot(f, (2.0, 0.4, -0.6))
    sc.box(sat, (0.9, 1.6, 1.3), 0.3, G["LEATHER"], k=0.12)
    sc.box(sat + (0, 0, 1.3), (1.0, 1.7, 0.18), 0.12, G["LEATHER_DK"], k=0.06)
    cross_patch(sc, sat + rot(f, (0.95, 0, 0.1)), rot(f, (1, 0, 0)), size=0.85, white=G["WHITE"])
    sc.capsule(sat + (0, 0, 1.4), f.t(-1.4, -0.4, 24.6), 0.14, None, G["LEATHER_DK"], k=0.04)
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.8, -2.6, 2.4)), (0, -0.25, 1), (1, 0, 0), "grip",
               pole=(-1, 0.4, -0.6))
    sw = unit(rot(f, (0.2, -1, -0.25)))
    grip_on(f, L, f.J["shoulderL"] + rot(f, (0.8, -5.0, -2.4)), sw, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.6))
    orc_arms(sc, f, spikes=2, colour=G["WHITE"])
    g, gx = f.J["gripR"], unit(f.J["gripaxisR"])
    gx = gx if gx[2] > 0 else -gx
    sc.capsule(g - gx * 1.0, g + gx * 3.4, 0.62, 0.62, "#cfe4ea", k=0.05, mat="clear")  # syringe barrel
    sc.capsule(g - gx * 0.7, g + gx * 3.0, 0.48, 0.48, "#7ac83a", k=0.03, mat="glow")
    sc.cylinder(g - gx * 1.1, gx, 0.85, 0.1, 0.04, G["IRON"], k=0.02)
    sc.capsule(g - gx * 1.1, g - gx * 2.4, 0.15, None, G["IRON"], k=0.02)
    sc.cylinder(g - gx * 2.45, gx, 0.55, 0.09, 0.03, G["IRON"], k=0.02)
    sc.capsule(g + gx * 3.5, g + gx * 5.6, 0.11, 0.04, G["STEEL"], k=0.02)  # needle
    gL = f.J["gripL"]
    sc.capsule(gL - sw * 0.9, gL + sw * 0.7, 0.25, None, G["BONE"], k=0.03)  # bone saw
    bl = ortho(sw, (0, 0, -1))
    side = np.cross(sw, bl)
    sc.box(gL + sw * 2.6 + bl * 0.35, (0.07, 1.8, 0.6), 0.03, G["STEEL"], axes=(side, sw), k=0.02)
    saw_teeth(sc, gL + sw * 1.0 + bl * 0.9, gL + sw * 4.2 + bl * 0.9, side, bl, 8, G["STEEL"], ln=0.3, r=0.09)
    orc_face(sc, f, hair="bun", paint=None, mouth=None, tusk=1.1, hcol="#77726a")
    hp = f.hp
    hb = unit(hp(0, 1, 0.6) - f.J["head"])  # white bow tying up the bun
    hx = unit(hp(1, 0, 0) - f.J["head"])
    kn = hp(0, 1.7, 1.95)
    for e in (-1, 1):
        sc.ellipsoid(kn + hx * e * 0.75 + hb * 0.15, (0.6, 0.22, 0.42), G["WHITE"], axes=(hx, hb), k=0.08)
        sc.capsule(kn + hb * 0.1, kn + hx * e * 0.45 + hb * 0.5 - np.array([0, 0, 1.0]), 0.16, 0.1, G["WHITE"], k=0.05)
    sc.sphere(kn + hb * 0.2, 0.3, G["WHITE"], k=0.06)
    # brass magnifier on a headband, swung down over the right eye
    fwh = unit(hp(0, -1, 0) - f.J["head"])
    sc.torus(hp(0, 0.15, 0.7), unit(hp(0, 0, 1) - f.J["head"]), 1.6, 0.12, Rv=1.85, colour=G["LEATHER_DK"], k=0.05)
    sc.capsule(hp(-1.6, -0.6, 0.7), hp(-0.6, -2.05, 0.15), 0.1, None, G["IRON"], k=0.03)
    sc.cylinder(hp(-0.55, -2.1, 0.05), fwh, 0.55, 0.12, 0.04, G["BRASS"], k=0.03)
    sc.cylinder(hp(-0.55, -2.24, 0.05), fwh, 0.44, 0.04, 0.02, "#bfe0d0", k=0.02, mat="gloss")
    return f



# ---------------------------------------------------------------- shared extras for the second wave
STRIPS = ("#4e4a32", "#5a5236", "#3e3a28", "#6a5e3c", "#4a5230", "#55482e")  # ghillie jute, dead grass, rag
HYP = ("#7a2ab8", "#c040c0", "#e070e8", "#ffd27a")  # hypnotist: violet, magenta, pink, gold
MOSS = ("#4a5e2a", "#5d7034", "#3e4e24")
FUNGUS, FUNGUS_LT, SPORE = "#a8916a", "#cdbb92", "#c8f07a"


def slung_rifle(sc, f, side=1):
    """War rifle slung diagonally across the back, muzzle up over the shoulder on `side` (+1 = left), its strap
    across the chest. Call after orc_kit (the probe needs the back) and before the arms."""
    bk = unit(rot(f, (0, 1, 0)))
    d = unit(rot(f, (side * 1.0, 0.1, 1.15)))
    q = onto(sc, f.t(-side * 0.3, 6, 20.4), bk)
    P0 = q + bk * 0.85
    war_rifle(sc, P0, d, bk, bayonet=False)
    sc.torus(f.t(0, 0.2, 21.4), unit(rot(f, (-side * 0.6, 0.02, 0.8))), 2.8 * f.w + 0.35, 0.13, Rv=2.05,
             colour=G["LEATHER_DK"], k=0.06)


def strips_on(sc, f, rng, n, zr, xr, colour_set=STRIPS, length=(1.0, 2.4)):
    """Hanging jute strips and dead grass probed onto the back and shoulders."""
    bk = unit(rot(f, (0, 1, 0)))
    for _ in range(n):
        x, z = rng.uniform(*xr), rng.uniform(*zr)
        q = sc.surface(f.t(x, 7, z), -bk, reach=9)
        if q is None:
            continue
        ln = rng.uniform(*length)
        end = q + bk * rng.uniform(0.1, 0.5) + rot(f, (rng.uniform(-0.4, 0.4), 0, 0)) - np.array([0, 0, ln])
        sc.capsule(q - bk * 0.1, end, 0.17, 0.06, colour_set[rng.integers(len(colour_set))], k=0.05,
                   noise=(0.03, 8, 2))


# ---------------------------------------------------------------- marksmen
def orc_sniper(sc):
    """Lean, patient marksman crouched low over a long scoped rifle, a rag hood pulled up and a ragged mantle over
    the shoulders, a bandolier of brass rounds; eye-band paint."""
    seed = 14
    f = orc_body(sc, seed, CROUCH, drop=1.8, lean=0.32, twist=0.45, head_tilt=0.2, build="slim")
    orc_kit(sc, f, plate=False)
    rd.bandolier(sc, f, side=-1, shells=G["BRASS"], w=f.w)
    P0, d, u = shouldered(f, ws=WS)
    hold(f, P0, d, u, fore=2.6 * WS, poleR=(-1, 0.5, -0.5), poleL=(0.6, -0.2, -1), girth=0.45)
    long_rifle(sc, P0, d, u)
    orc_arms(sc, f, spikes=0)
    orc_face(sc, f, hair=None, paint="eyes", mouth=None, tusk=0.9)
    hood_up(sc, f, G["RAG"])
    sc.torus(f.t(0, 0.4, 24.2), (0, 0.4 - f.lean, 1), 2.2, 0.62, Rv=1.9, colour=G["RAG"], k=0.4,
             noise=(0.05, 4, 0))  # ragged mantle
    strips_on(sc, f, np.random.default_rng(seed), 14, (21.0, 24.0), (-2.2, 2.2), (G["RAG"], G["CLOTH_DK"]),
              (0.8, 1.8))
    return f


def orc_ghillie(sc):
    """Ghillie sniper flat on his belly: a shaggy mound of jute strips, burlap, twigs and dead grass over the whole
    body, legs and hood, one leg drawn up, the strip-wrapped long rifle poking out on a bent-rod bipod. Only the
    tusks and the painted eyes show under the hood. Lies across the base so the rifle reads in profile."""
    seed = 15
    rng = np.random.default_rng(seed)
    STR = STRIPS + (G["LEATHER_DK"], "#3a4a2a", G["CLOTH_DK"], "#6e6440")  # jute, dead grass, rag, moss
    TWIG = ("#3e2e1e", "#4e3a24", "#2e241a")
    materials(sc)
    gs_base(sc, seed, radius=14.5)
    skin = ORC_SKINS[seed % len(ORC_SKINS)]
    f = rd.RFigure(sc, skin, build="avg", head_tilt=-0.95, head_turn=0.0, nose=1.35, eye=ORC_EYE)
    f._seed, f._plate, f._tc = seed, False, G["CLOTH_DK"]
    lay = rd.Laid(1.36, f.J["pelvis"], (0, 3.0, 4.6), yaw=-0.75)
    with lay.yaw(sc):
        legsB = {R: ((-4.8, 7.2, 4.0), (-4.2, 12.2, 3.8), (0.2, 1, -0.3)),
                 L: ((1.7, 9.0, 3.95), (2.1, 14.3, 3.8), (0.35, 0.35, -1))}
        with lay.pitch(sc):
            for sd in (R, L):
                kn, an, fd = legsB[sd]
                f.leg(sd, lay.local(kn), lay.local(an), foot=lay.locald(fd), grounded=False)
            f.trousers(G["CLOTH_DK"], thick=0.26)
            rd.boots(f, G["LEATHER_DK"], height=0.5, cuff=G["IRON"], free={sd: lay.locald(legsB[sd][2]) for sd in (R, L)})
            f.torso(chest=False)
            sc.capsule(f.J["neck"] + (0, 0.15, -0.4), f.hp(0, 0.35, -1.3), 1.15 * min(f.m, 1.25), 0.95, skin,
                       sharp=0.8, k=0.6)  # bull neck
            f.shirt(G["LEATHER_DK"], thick=0.22)
            # rifle in the laid frame: along -Y, the scope's eyepiece just in front of the right eye
            eyeB = lay.B(f.hp(-0.52, -1.62, 0.0))
            dB, uB = unit((0.0, -1, -0.04)), np.array([0, 0, 1.0])
            P0B = eyeB + dB * (0.6 * WS + 1.0) - uB * 0.95 * WS
            P0, d, u = lay.local(P0B), lay.locald(dB), lay.locald(uB)
            hold(f, P0, d, u, fore=2.6 * WS, poleR=lay.locald((-1, 0.2, -1)), poleL=lay.locald((1, 0.2, -1)),
                 girth=0.45)
            orc_arms(sc, f, side=None)
            orc_face(sc, f, hair=None, paint="eyes", mouth=None, tusk=1.15)
        with sc.scaled(WS, pivot=P0B):  # a shorter barrel than the stock long rifle, so the muzzle stays near the base
            _war_rifle(sc, P0B, dB, uB, length=6.2, bayonet=False, scope=True)
        for i, t in enumerate((3.0, 3.9, 4.8, 5.6)):  # strips wound round the barrel
            c = P0B + dB * t * WS
            sc.torus(c, dB, 0.5 * WS, 0.2, colour=STR[i % len(STR)], k=0.06, noise=(0.04, 8, 2))
            e = c + np.array([rng.uniform(-0.6, 0.6), 0, -rng.uniform(1.2, 2.0)])
            e[2] = max(e[2], 3.2)
            sc.capsule(c - uB * 0.5, e, 0.15, 0.06, STR[(i + 3) % len(STR)], k=0.04, noise=(0.03, 8, 2))
        bp = P0B + dB * 4.4 * WS - uB * 0.45 * WS  # bent-rod bipod under the barrel
        for sx in (-1, 1):
            foot = np.array([bp[0] + sx * 1.3, bp[1] - 0.4, 3.0])
            knee = (bp + foot) / 2 + np.array([sx * 0.35, 0, 0])
            sc.chain([bp, knee, foot], [0.2, 0.18, 0.18], G["IRON"], k=0.05)
            sc.sphere(foot, 0.3, G["IRON"], k=0.05)
        sc.box(bp, (0.5, 0.35, 0.35), 0.08, G["IRON"], k=0.04)
        # the suit: a matted mound over back and legs, then strips everywhere
        for c, r in (((0, 0.8, 4.8), (3.8, 6.4, 2.3)), ((0, 8.8, 3.9), (3.9, 4.8, 1.4)),
                     ((-3.6, 8.4, 4.0), (2.0, 3.4, 1.1))):
            sc.ellipsoid(c, r, STR[1], k=0.6, clip=((0, 0, -1), (0, 0, 3.05)), noise=(0.14, 3, 0))
        hits = []  # probe the whole body first, so no strip roots on another strip's thin tip
        for y in np.arange(-5.0, 15.0, 0.75):
            for x in np.arange(-6.0, 6.1, 0.75):
                q = sc.surface((x, y, 12.0), (0, 0, -1), reach=8.6)
                if q is not None and q[2] > 3.6 and rng.random() > 0.12:
                    hits.append((x, q))
        for x, q in hits:  # shaggy strips: drooping off the sides, lying back along the top
            if abs(x) > 1.6 or rng.random() < 0.3:
                out = unit((np.sign(x + 1e-3) * rng.uniform(0.5, 1.0), rng.uniform(-0.1, 0.7), -rng.uniform(0.5, 0.9)))
            else:
                out = unit((rng.uniform(-0.4, 0.4), 1.0, -rng.uniform(0.15, 0.35)))
            b = q + out * rng.uniform(1.7, 3.0)
            b[2] = max(b[2], 3.2)
            mid = (q + b) / 2 + (0, 0, 0.25)
            sc.chain([q - (0, 0, 0.15), mid, b], [rng.uniform(0.19, 0.27), 0.17, 0.11], STR[rng.integers(len(STR))],
                     k=0.06, noise=(0.03, 9, 1))
        for x, q in [hits[i] for i in rng.choice(len(hits), size=min(26, len(hits)), replace=False)]:
            if rng.random() < 0.5:  # twigs, forked, sticking up out of the shag
                tw = unit((rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.6), 1.0))
                tip = q + tw * rng.uniform(1.4, 2.4)
                col = TWIG[rng.integers(3)]
                sc.capsule(q - tw * 0.2, tip, 0.13, 0.05, col, k=0.03)
                fk = unit(tw + np.array([rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), 0]))
                m = q + (tip - q) * 0.55
                sc.capsule(m, m + fk * 0.9, 0.08, 0.03, col, k=0.02)
            else:  # stiff dead-grass tufts
                for _ in range(4):
                    gd = unit(np.array([0, 0, 1.0]) + rng.normal(size=3) * 0.4)
                    sc.capsule(q - gd * 0.15, q + gd * rng.uniform(1.0, 1.8), 0.11, 0.02, STRIPS[(1, 3, 5)[rng.integers(3)]],
                               k=0.03)
        # hood over the head, its fringe hanging round the face: only tusks and eyes peek out
        H = lay.B(f.J["head"])
        fwB = unit(lay.Bd(f.hp(0, -1, 0) - f.J["head"]))
        sc.ellipsoid(H - fwB * 0.45 + (0, 0, 0.3), (2.3, 2.55, 2.25), STR[1], k=0.4, noise=(0.12, 4, 0),
                     clip=(fwB, H + fwB * 0.6))
        sc.capsule(H - fwB * 0.9 + (0, 0, 0.7), (0, -0.7, 5.9), 1.5, 1.7, STR[1], k=0.6, noise=(0.12, 4, 0))
        for a in np.linspace(-2.4, 2.4, 13):
            p = H + fwB * 0.65 + np.array([np.sin(a) * 2.1, 0, np.cos(a) * 2.1]) * np.array([1, 0, 1])
            q = p - fwB * 0.45
            dn = unit(np.array([np.sin(a) * 0.6, -0.4, -1.0]))
            sc.capsule(q, q + dn * rng.uniform(1.0, 1.9), 0.18, 0.1, STR[rng.integers(len(STR))], k=0.06,
                       noise=(0.03, 9, 1))
        for i in range(7):  # dead grass and a twig or two standing up off the crown of the hood
            p = H - fwB * (0.6 + 0.25 * i) + np.array([rng.uniform(-1.2, 1.2), 0, 0])
            q = sc.surface(p + (0, 0, 5), (0, 0, -1), reach=6.0)
            if q is not None:
                gd = unit((rng.uniform(-0.4, 0.4), rng.uniform(0, 0.5), 1.0))
                sc.capsule(q - gd * 0.15, q + gd * rng.uniform(1.0, 1.9), 0.12, 0.03,
                           (TWIG + STRIPS)[rng.integers(len(TWIG) + len(STRIPS))], k=0.03)
        for sd in (R, L):  # strips over the arms
            sh, el, wr = (lay.B(f.J[k + sd]) for k in ("shoulder", "elbow", "wrist"))
            for t in np.linspace(0.1, 0.9, 5):
                for a, b_ in ((sh, el), (el, wr)):
                    p = a + (b_ - a) * t + (0, 0, 0.55)
                    o = unit((sgn(sd) * rng.uniform(0.3, 1.0), rng.uniform(-0.5, 0.5), -0.6))
                    sc.capsule(p, p + o * rng.uniform(1.0, 1.6), 0.18, 0.1, STR[rng.integers(len(STR))], k=0.05,
                               noise=(0.03, 9, 1))
    f.J["head"] = lay.world(lay.B(f.J["head"]))
    return f


# ---------------------------------------------------------------- assault
def orc_grenadier(sc):
    """Mid-throw: torso wound right back, a lit stick grenade cocked behind the head, the other arm flung out at
    the target; more grenades tucked in the belt and the rifle slung."""
    seed = 16
    f = orc_body(sc, seed, THROW, drop=1.0, lean=-0.1, twist=-0.8, head_turn=0.65, head_tilt=-0.05)
    orc_kit(sc, f)
    for x in (0.9, 1.6):  # grenades tucked in the belt, cans up
        q = onto(sc, f.t(x, -6, 17.6), tfront(f, 17.6), off=0.05)
        stick_grenade(sc, q - np.array([0, 0, 1.0]), (0, 0, 1), s=1.2)
    slung_rifle(sc, f, side=1)
    sh = f.J["shoulderR"]
    gx = unit((0.15, 0.75, 0.65))  # handle pointing back and up, the can cocked behind the head
    grip_on(f, R, sh + np.array([0.4, 2.8, 2.9]), gx, (1, 0, 0), pole=(-0.6, 1, -0.6))
    place_hand(f, L, f.J["shoulderL"] + np.array([-0.6, -5.8, 1.6]), (-0.1, -1, 0.15), (0, 0, -1), "open",
               pole=(1, 0, -1))
    orc_arms(sc, f)
    stick_grenade(sc, f.J["gripR"] - gx * 0.2, gx, s=1.6, lit=True)
    orc_face(sc, f, hair="topknot", paint="claw", mouth="roar")
    return f


def orc_cursed_blade(sc):
    """Low side-lunge, torso wound round for the next cut: a living blade grown into his bloodstream rises from
    his fist, black veins swelling up the forearm and neck, blood tendrils running into the fleshy hilt; the
    wavy blood-red blade is toothed and spined with bone and drips onto the base."""
    from marines import CURSE, CURSE_DK, FLESH
    seed = 17
    SIDE = (((-4.6, -3.4, 9.0), (-5.4, -1.6, 4.1), (-0.5, -1, 0)), ((4.9, 0.8, 8.2), (8.6, 1.4, 4.0), (0.3, -1, 0)))
    f = orc_body(sc, seed, SIDE, drop=4.0, lean=0.35, twist=0.5, head_turn=-0.55, head_tilt=0.05, build="avg")
    sc.material("gloss", CURSE, CURSE_DK)
    sc.material("matte", FLESH)
    orc_kit(sc, f, plate=False)
    h = unit((-0.45, 0.4, 0.8))
    grip_on(f, R, f.J["shoulderR"] + np.array([-4.0, 1.6, 0.6]), h, (0, -0.6, -0.4), pole=(-0.4, 0.6, -1))
    g = f.J["gripR"]
    BS = 1.3
    with sc.scaled(BS, pivot=g):
        gc, s_ = cursed_blade(sc, g, h, (0, -1, -0.3), L=7.4)
    gc = g + (gc - g) * BS
    place_hand(f, L, f.J["shoulderL"] + np.array([1.6, -4.6, 0.2]), (0.2, -1, 0.1), (0, 0, -1), "open",
               pole=(1, 0.4, -1))
    orc_arms(sc, f, side=L, wraps=False)
    f.wraps(L, G["LEATHER"], 0.55)
    el, wr = f.J["elbowR"], f.J["wristR"]
    ends = []
    for k_, a0 in enumerate((-0.7, 0.0, 0.7)):  # black veins swelling up the forearm
        path = [(t, a0 + 0.25 * np.sin(t * 9 + k_)) for t in np.linspace(-0.05, 0.85, 7)]
        q = on_limb(sc, el, wr, path, CURSE_DK, [0.18, 0.18, 0.17, 0.17, 0.16, 0.16, 0.15], sink=0.05)
        if q:
            ends.append(q[-1])
    sh = f.J["shoulderR"]
    on_limb(sc, sh, el, [(t, 0.3 * np.sin(t * 7)) for t in np.linspace(0.3, 1.0, 6)], CURSE_DK, [0.14] * 6,
            sink=0.05)
    top = unit(np.array([0, 0, 1.0]) - unit(wr - el) * unit(wr - el)[2])
    for i, q in enumerate(ends):  # blood tendrils into the hilt
        tgt = (g - h * 0.8, gc, gc + s_ * 0.25)[i % 3]
        mid = (q + tgt) / 2 + top * 0.8
        sc.chain([q, mid, tgt], [0.18, 0.17, 0.16], CURSE, k=0.05, mat="gloss")
    orc_face(sc, f, hair="long", paint="claw", mouth="roar", tusk=1.15)
    on_head(sc, f, [(-0.95, -0.2, -1.6), (-1.15, -0.6, -1.1), (-1.25, -0.9, -0.6), (-1.2, -1.1, -0.2)], CURSE_DK,
            (0.12, 0.11, 0.1, 0.1), sink=0.04)
    low = np.array([0, 0, -1.0])
    bb = unit(np.array([0, -1, -0.3]) - h * np.dot((0, -1, -0.3), h))
    e = bb if bb[2] < 0 else -bb
    for t in (1.6, 3.4, 5.2):  # drips off the lower edge
        p = g + h * t + e * (1.0 - 0.07 * t)
        sc.chain([p, p + low * 0.5, p + low * 0.95], [0.17, 0.13, 0.17], CURSE, k=0.05, mat="gloss")
    with sc.part("base"):  # blood on the ground under the blade
        for i in range(9):
            x, y = -6.5 + rng_u(seed, i, -2.0, 2.5), 1.0 + rng_u(seed, i + 20, -2.5, 2.5)
            r = rng_u(seed, i + 40, 0.3, 0.8)
            sc.ellipsoid((x, y, 3.15), (r, r * 0.7, 0.1), CURSE, k=0.05, mat="gloss")
    return f


def rng_u(seed, i, a, b):
    return float(np.random.default_rng(seed * 1000 + i).uniform(a, b))


# ---------------------------------------------------------------- weird ones
def orc_psycho(sc):
    """Psychic orc reeling under the power: a riveted iron plate bolted over half his skull, one hand clamped to
    the temple, the other thrust out palm-first; electric-blue wisps pour off the plate and the palm and whip up
    a skull, a rusty plate and a cleaver off the ground. Eyes bulging, roaring."""
    seed = 18
    f = orc_body(sc, seed, OWIDE, drop=0.9, lean=-0.12, twist=0.25, head_tilt=-0.25, head_turn=0.25, build="avg")
    sc.material("glow", *WISPS)
    orc_kit(sc, f, plate=False)
    slung_rifle(sc, f, side=1)
    hc = f.J["head"]
    hx = unit(f.hp(1, 0, 0) - hc)
    hz = unit(f.hp(0, 0, 1) - hc)
    place_hand(f, R, f.hp(-2.15, -0.35, 0.25), hz, hx, "open", pole=(-1, 0.3, -1))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.6, -4.8, 2.4)), rot(f, (0.15, -0.4, 1)), rot(f, (0.1, -1, 0.2)),
               "open", pole=(1, 0.3, -1))
    orc_arms(sc, f, spikes=3)
    orc_face(sc, f, hair="mohawk", paint=None, mouth="roar", tusk=1.1)
    rd.manic_eyes(sc, f, iris=WISPS[3], glow=True, size=1.1)
    with sc.dense(1.6):  # iron plate bolted over the left side of the skull
        pn = unit(f.hp(1, 0.2, 0.4) - hc)
        sc.ellipsoid(f.hp(0.25, 0.25, 0.35), (2.05, 2.25, 2.1), G["IRON"], shell=0.16, k=0.08, sharp=0.95,
                     clip=(-pn, f.hp(0.55, 0, 0)), clipk=0.05)
        for a in np.linspace(-0.9, 1.2, 5):
            q = sc.surface(hc + unit(f.hp(np.cos(a) * 0.4 + 0.7, np.sin(a), 0.6) - hc) * 4, -unit(
                f.hp(np.cos(a) * 0.4 + 0.7, np.sin(a), 0.6) - hc), reach=4)
            if q is not None:
                sc.sphere(q, 0.17, G["IRON_LT"], k=0.02, sharp=1.0)
    src = f.hp(1.3, 0.1, 1.5)
    for i in range(4):  # wisps boiling off the plate
        a = 2 * np.pi * i / 4 + 0.3
        wisp(sc, src, src + np.array([np.cos(a) * 1.8, np.sin(a) * 1.8, 3.5 + i * 0.4]), WISPS[i % 5], seed=i,
             curl=0.6, r0=0.2, r1=0.08)
    palm = f.J["gripL"]
    out = unit(rot(f, (0.2, -1, 0.35)))
    up_ = np.array([0, 0, 1.0])
    junk = [palm + out * 3.6 + up_ * 2.4 + rot(f, (-1.6, 0, 0)), palm + out * 4.2 + up_ * 0.2 + rot(f, (1.8, 0, 0)),
            palm + out * 2.6 + up_ * 4.4 + rot(f, (0.9, 0, 0))]
    for i, j in enumerate(junk):
        for k_ in range(2):
            wisp(sc, palm + out * 0.3, j, WISPS[(i + k_ * 2) % 5], seed=10 + i * 3 + k_, curl=0.55 + 0.2 * k_,
                 r0=0.22, r1=0.14)
    skull(sc, junk[0], out, (0.3, 0, 1), s=0.75, bone=G["BONE"], dark=G["BLACK"])
    ax_ = unit(np.cross(out, up_))
    sc.box(junk[1], (1.0, 0.1, 0.8), 0.06, G["RUST"], axes=(ax_, unit(out + up_ * 0.6)), k=0.04, noise=(0.04, 5, 0))
    cleaver(sc, junk[2], unit(ax_ + up_ * 0.5), unit(out - up_ * 0.3), L=2.6, W=1.0, ws=1.0)
    star_burst(sc, palm + out * 0.4, WISPS[3], count=10, r_in=0.3, r_out=1.4, rad=0.1, seed=seed, min_z=-0.8)
    return f


def orc_hypnotist(sc):
    """Hypnotist: a tusked skull on a chain swung mid-arc from one raised fist, a violet eye glowing in its brow
    and gold-and-magenta spiral rings turning round it; the other hand splayed out at the viewer with a spiral of
    light curling off the palm. Staring glowing eyes under a cowl; his rifle slung."""
    seed = 27
    f = orc_body(sc, seed, OWIDE, drop=1.0, lean=0.1, twist=0.2, head_tilt=0.08, head_turn=0.1, build="avg")
    sc.material("glow", *HYP)
    orc_kit(sc, f, plate=False)
    sc.torus(f.t(0, 0.2, 21.4), unit(rot(f, (0.6, 0.02, 0.8))), 2.8 * f.w + 0.45, 0.3, Rv=2.1,
             colour="#4a2e52", k=0.08, noise=(0.03, 6, 0))  # violet-dyed sash
    slung_rifle(sc, f, side=-1)
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-2.6, -3.2, 3.8)), rot(f, (-0.2, -0.25, 1)), rot(f, (1, 0, 0)),
               "fist", pole=(-1, 0.3, -1))
    pv = f.J["shoulderL"] + rot(f, (1.6, -5.4, -0.4))
    place_hand(f, L, pv, rot(f, (0.15, -0.1, 1)), rot(f, (0.1, -1, 0.05)), "open", pole=(1, 0.3, -1))
    orc_arms(sc, f, spikes=2)
    # the pendulum: chain from the bottom of the fist, swung out to one side
    g = f.J["gripR"]
    top = g - np.array([0, 0, 0.6])
    sw = unit((-0.65, -0.2, -1.0))
    n_links = 12
    sp = 0.44
    cd = unit(np.cross(sw, (0, 1, 0)))
    for i in range(n_links):
        c = top + sw * sp * i
        n_ = cd if i % 2 else unit(np.cross(sw, cd))
        sc.torus(c, n_, 0.24, 0.075, colour=G["IRON_LT"], k=0.02, sharp=1.0)
    sc.capsule(top - sw * 0.1, top + sw * sp * (n_links - 1), 0.06, None, G["IRON_LT"], k=0.02)
    wc = top + sw * (sp * n_links + 0.95)
    vf = unit(rot(f, (0.1, -1, 0)))
    skull(sc, wc, vf, -sw, s=1.15, bone=G["BONE"], dark=G["BLACK"], third_eye=HYP[0])
    sc.capsule(top + sw * sp * (n_links - 1), wc - sw * 0.8, 0.12, None, G["IRON"], k=0.03)  # ring into the crown
    sx = unit(np.cross(vf, -sw))
    for e in (-1, 1):  # two big tusks crossing under the jaw
        a0 = wc + sw * 1.0 + sx * e * 0.55 + vf * 0.3
        sc.chain([a0, a0 + sw * 0.9 + sx * e * 0.5, a0 + sw * 1.3 + sx * e * 1.3 - vf * 0.1], [0.24, 0.17, 0.04],
                 IVORY, k=0.04, sharp=1.0)
    for i, (r_, col) in enumerate(((2.0, HYP[3]), (2.7, HYP[1]))):  # spiral rings about the weight, facing us
        pts = [wc + (sx * np.cos(a) + sw * np.sin(a)) * (r_ * (0.55 + 0.45 * a / (2 * np.pi)))
               for a in np.linspace(0, 2 * np.pi * 1.1, 26)]
        pts = [wc + sx * 0.9] + pts[3:]
        sc.chain(pts, list(np.linspace(0.16, 0.08, len(pts))), col, k=0.04, sharp=1.0, mat="glow")
    arc = [wc - sx * 0.6 + np.array([0, 0, 0.3])]  # the swing's trail, fading back toward plumb
    for t in np.linspace(0.15, 0.6, 5):
        a = np.arctan2(sw[0], -sw[2]) * (1 - t)
        arc.append(top + np.array([np.sin(a), sw[1] * (1 - t), -np.cos(a)]) * (sp * n_links + 0.95))
    sc.chain(arc, list(np.linspace(0.2, 0.05, len(arc))), HYP[2], k=0.04, sharp=1.0, mat="glow")
    # spiral of light curling off the splayed palm, facing the viewer
    palm = f.J["gripL"] - vf * 0.2
    ux = unit(np.cross((0, 0, 1), vf))
    pts = [palm + (ux * np.cos(a) + np.array([0, 0, 1]) * np.sin(a)) * (0.15 + 0.32 * a) + vf * (0.12 * a)
           for a in np.linspace(0, 4.6 * np.pi / 2, 30)]
    sc.chain(pts, list(np.linspace(0.18, 0.07, 30)), HYP[1], k=0.04, sharp=1.0, mat="glow")
    sc.sphere(palm, 0.5, HYP[2], k=0.1, mat="glow")
    orc_face(sc, f, hair=None, paint=None, mouth=None, tusk=1.05)
    rd.manic_eyes(sc, f, iris=HYP[0], glow=True, size=1.1)
    hood_up(sc, f, G["CLOTH_DK"])
    return f


def orc_chaplain(sc):
    """War-priest roaring the litany: a horned beast skull worn as a war-crown, a bone-strung hide mantle, a tall
    totem raised high (a great tusked skull, horns and trophy bones on a crossbar) and a smoking iron brazier
    swung on a chain in the other fist."""
    seed = 19
    f = orc_body(sc, seed, OSTRIDE, drop=1.0, lean=0.05, twist=0.3, head_tilt=-0.25, head_turn=-0.15, build="heavy")
    gut(sc, f, cover=G["LEATHER_DK"])
    orc_kit(sc, f, plate=False, flap=False)
    loin_flap(sc, f, colour=G["FUR"], width=1.6, length=6.4)
    sc.torus(f.t(0, 0.35, 24.0), (0, 0.25 - f.lean, 1), 2.5, 0.85, Rv=2.1, colour=G["FUR"], k=0.4,
             noise=(0.05, 8, 1))  # hide mantle
    fw = front(f)
    for i, a in enumerate(np.linspace(-1.1, 1.1, 7)):  # finger-bone necklace hanging on the chest
        p = onto(sc, f.t(np.sin(a) * 2.0, -6, 23.0 - 1.1 * np.cos(a)), fw, off=0.1)
        sc.capsule(p, p - np.array([0, 0, 0.75]), 0.13, 0.1, G["BONE"], k=0.03)
    h = unit(rot(f, (-0.12, -0.12, 1)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.9, -1.2, 4.6)), h, rot(f, (1, 0, 0)), pole=(-1, 0.4, -0.4))
    g = f.J["gripR"]
    lo, hi = g - h * 8.5, g + h * 6.5
    sc.capsule(lo, hi, 0.32, 0.28, G["WOOD_DK"], k=0.04, noise=(0.03, 7, 1))
    for t in (-1.4, 1.4, 4.0):
        sc.torus(g + h * t, h, 0.36, 0.1, colour=G["IRON"], k=0.02)
    cb = hi - h * 1.2
    ex = unit(rot(f, (1, 0, 0)))
    sc.capsule(cb - ex * 2.4, cb + ex * 2.4, 0.22, None, G["WOOD_DK"], k=0.04)
    for e in (-1, 1):  # bones and a skull hung from the crossbar
        a0 = cb + ex * e * 2.1
        sc.capsule(a0, a0 - np.array([0, 0, 1.4]), 0.06, None, G["LEATHER_DK"], k=0.02)
        sc.capsule(a0 - np.array([0, 0, 1.3]), a0 - np.array([0, 0, 2.8]), 0.18, 0.15, G["BONE"], k=0.03)
        sc.sphere(a0 - np.array([0, 0, 2.85]), 0.28, G["BONE"], k=0.05)
    sk = hi + h * 0.9
    skull(sc, sk, fw, h, s=1.6, bone=G["BONE"], dark=G["BLACK"])
    sc.capsule(hi - h * 0.2, sk - h * 0.6, 0.3, None, G["WOOD_DK"], k=0.05)
    sx = unit(np.cross(fw, h))
    for e in (-1, 1):
        a0 = sk - h * 1.2 + fw * 1.2 + sx * e * 0.65
        sc.chain([a0, a0 + h * 1.0 + sx * e * 0.5 + fw * 0.4, a0 + h * 1.9 + sx * e * 0.6], [0.3, 0.2, 0.05], IVORY,
                 k=0.04, sharp=1.0)  # tusks
        hb = sk + h * 0.9 + sx * e * 1.1
        sc.chain([hb, hb + sx * e * 1.6 + h * 0.6, hb + sx * e * 2.0 + h * 2.2, hb + sx * e * 1.4 + h * 3.2],
                 [0.45, 0.36, 0.22, 0.06], "#3a3026", k=0.12, noise=(0.03, 10, 2))  # horns
    # brazier on a chain from the left fist
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.4, -3.2, -2.2)), rot(f, (0, -0.4, -1)), rot(f, (-1, 0, 0)), "fist",
               pole=(1, 0.3, -0.6))
    gL = f.J["gripL"]
    bw = gL + np.array([0.3, -0.6, -3.2])
    for e in (-1, 1):
        sc.capsule(gL - np.array([0, 0, 0.3]), bw + np.array([e * 0.8, 0, 0.6]), 0.07, None, G["IRON_LT"], k=0.02)
    sc.ellipsoid(bw, (1.0, 1.0, 0.7), G["IRON"], shell=0.12, k=0.05, sharp=0.95, clip=((0, 0, 1), bw + (0, 0, 0.3)),
                 clipk=0.05)
    sc.ellipsoid(bw + (0, 0, 0.2), (0.85, 0.85, 0.25), G["FIRE"], k=0.1, mat="glow")
    rng = np.random.default_rng(seed)
    pts = [bw + (0, 0, 0.4)]
    for i in range(6):  # smoke rising off the coals
        pts.append(pts[-1] + np.array([rng.uniform(-0.3, 0.5), rng.uniform(-0.2, 0.3), 0.85]))
    sc.chain(pts, [0.35, 0.5, 0.6, 0.65, 0.6, 0.5, 0.35], "#5e5a55", k=0.25, noise=(0.08, 4, 0))
    orc_arms(sc, f, spikes=4)
    orc_face(sc, f, hair="braids", paint="eyes", mouth="roar", tusk=1.3, hcol="#77726a")
    hz = unit(f.hp(0, 0, 1) - f.J["head"])
    fwh = unit(f.hp(0, -1, 0) - f.J["head"])
    crown = f.hp(0, -0.2, 1.5)
    skull(sc, crown, fwh, hz, s=1.45, bone=G["BONE"], dark=G["BLACK"])  # beast skull worn as a war-crown
    for e in (-1, 1):
        b = f.hp(e * 1.1, 0.0, 2.2)
        sc.chain([b, f.hp(e * 2.2, 0.3, 2.8), f.hp(e * 2.6, -0.4, 3.9), f.hp(e * 2.2, -1.2, 4.5)],
                 [0.42, 0.33, 0.2, 0.06], "#3a3026", k=0.12, noise=(0.03, 10, 2))
    return f


RITUAL = ("#3cff5a", "#a8ff9a", "#ff2a1a", "#ff8a6a")  # arcanist: ritual green, its hot core, blood red, ember


def crackle(sc, a, b, colour, seed=0, n=7, jag=0.35, r=0.09):
    """A jagged arc of glowing energy from a to b (both ends on something, so it never floats)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(seed)
    uu, vv = perp_frame(unit(b - a))
    pts = [a]
    for t in np.linspace(0, 1, n)[1:-1]:
        pts.append(a + (b - a) * t + (uu * rng.uniform(-1, 1) + vv * rng.uniform(-1, 1)) * jag)
    pts.append(b)
    sc.chain(pts, [r] * len(pts), colour, k=0.02, sharp=1.0, mat="glow")
    return pts


def orc_arcanist(sc):
    """War-shaman of the warband in full kit (scrap plate, spiked pauldron, loin flap, ochre paint) under a shaggy
    hide cloak, bone fetishes rattling at his neck and belt. He plants a great totem staff topped with a tusked
    skull, green and blood-red ritual lightning crackling between its tusks, and thrusts up his other palm with the
    same fire welling from it; the glow spills from his eyes in trailing wisps. Hand cannon holstered at the hip."""
    from horde import leaned_cape
    seed = 30
    GR, GRL, RD, RDL = RITUAL
    f = orc_body(sc, seed, OWIDE, drop=0.8, build="muscular", lean=0.08, twist=-0.2, head_tilt=-0.18,
                 head_turn=0.15)
    sc.material("glow", G["FIRE"], G["GLOW"], *RITUAL)
    leaned_cape(sc, f, G["FUR"], z0=5.6, r0=5.0, collar=False)  # the hide cloak
    orc_kit(sc, f)
    trophy_skulls(sc, f, 3, side=L)
    sc.torus(f.t(0, 0.35, 24.1), (0, 0.25 - f.lean, 1), 2.4, 0.8, Rv=2.0, colour=G["FUR"], k=0.4,
             noise=(0.05, 8, 1))  # shaggy hide mantle over the cloak
    fw = front(f)
    ex = unit(rot(f, (1, 0, 0)))
    for i, a in enumerate(np.linspace(-1.0, 1.0, 6)):  # bone fetishes strung across the plate
        p = onto(sc, f.t(np.sin(a) * 1.9, -6, 25.0 - 0.7 * np.cos(a)), fw, off=0.1)
        if i in (2, 3):
            sc.capsule(p, p - np.array([0, 0, 0.9]) - fw * 0.1, 0.15, 0.08, IVORY, k=0.03, sharp=1.0)  # tusk
        else:
            sc.capsule(p, p - np.array([0, 0, 0.7]), 0.13, 0.11, G["BONE"], k=0.03)
            sc.sphere(p - np.array([0, 0, 0.75]), 0.16, G["BONE"], k=0.03)
    # sidearm: hand cannon holstered on the right hip, barrel down, the grip jutting back
    hu = unit(rot(f, (0.05, -1, 0)))
    hd = unit(rot(f, (0, -0.15, -1)))
    gh = f.t(-3.5 * f.w + 0.2, 0.9, 16.6)
    hand_cannon(sc, gh, hu, hd)
    P0 = gh + hu * 0.75 * WS
    hv = np.cross(hd, hu)
    hc = P0 + hd * 2.6
    sc.box(hc, (0.8, 1.75, 0.85), 0.3, G["LEATHER"], axes=(hv, hd), k=0.08)
    sc.capsule(f.t(-3.0 * f.w, 0.3, 17.5), hc - hd * 1.4 - hu * 0.2, 0.2, None, G["LEATHER_DK"], k=0.04)  # belt loop
    sc.capsule(gh - hu * 0.3 + hd * 0.3, P0 + hd * 1.0 + hu * 0.75, 0.12, None, G["LEATHER_DK"], k=0.03)  # thumb strap
    # the totem staff, planted, the right fist high on it
    h = unit(rot(f, (-0.1, -0.12, 1)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-1.7, -2.2, 0.6)), h, rot(f, (1, 0.2, 0)), pole=(-1, 0.4, -0.5))
    g = f.J["gripR"]
    lo = g - h * ((g[2] - 3.1) / h[2])
    hi = g + h * 6.0
    sc.capsule(lo, hi, 0.36, 0.3, G["WOOD_DK"], k=0.04, noise=(0.03, 7, 1))
    for t in (-1.4, 1.3, 3.6):
        sc.torus(g + h * t, h, 0.4, 0.1, colour=G["IRON"], k=0.02)
    fwh = unit(rot(f, (0, -1, 0)))
    sx = unit(np.cross(fwh, h))
    sk = hi + h * 1.1
    skull(sc, sk, fwh, h, s=1.8, bone=G["BONE"], dark=GR)
    sc.capsule(hi - h * 0.2, sk - h * 0.7, 0.32, None, G["WOOD_DK"], k=0.05)
    tips = []
    for e in (-1, 1):  # great tusks curving up either side of the skull
        a0 = sk - h * 1.1 + fwh * 1.3 + sx * e * 0.8
        tip = a0 + h * 3.2 + sx * e * 1.6 + fwh * 0.3
        sc.chain([a0, a0 + h * 1.0 + sx * e * 1.1 + fwh * 0.7, tip], [0.42, 0.3, 0.06], IVORY, k=0.04, sharp=1.0)
        tips.append(tip)
        cb = hi - h * 0.9 + sx * e * 0.4  # little skulls and bones hung off a crossbar
        sc.capsule(hi - h * 0.9, cb + sx * e * 1.9, 0.2, None, G["WOOD_DK"], k=0.04)
        a1 = cb + sx * e * 1.7
        sc.capsule(a1, a1 - np.array([0, 0, 1.1]), 0.06, None, G["LEATHER_DK"], k=0.02)
        skull(sc, a1 - np.array([0, 0, 1.6]), fwh, (0, 0, 1), s=0.55, bone=G["BONE"], dark=RD)
        sc.capsule(a1 - sx * e * 0.6, a1 - sx * e * 0.6 - np.array([0, 0, 1.6]), 0.05, None, G["LEATHER_DK"], k=0.02)
        sc.capsule(a1 - sx * e * 0.6 - np.array([0, 0, 1.5]), a1 - sx * e * 0.6 - np.array([0, 0, 2.6]), 0.14,
                   0.1, IVORY, k=0.03, sharp=1.0)
    crown = sk + h * 1.85
    sc.sphere(sk + fwh * 0.5 - h * 0.6, 0.35, GRL, k=0.05, mat="glow")  # light in the jaws
    for i, (a_, b_, col) in enumerate(((tips[0], tips[1], GR), (tips[0], crown, RD), (crown, tips[1], RD),
                                       (tips[0], sk - h * 0.4 - sx * 1.25, GRL), (tips[1], sk - h * 0.4 + sx * 1.25, GR))):
        crackle(sc, a_, b_, col, seed=seed + i, jag=0.4 if i == 0 else 0.25, r=0.1)
    for i, e in enumerate((-1, 1)):  # arcs jumping off the tusk tips into the air, rooted at the tips
        crackle(sc, tips[i], tips[i] + sx * e * 1.3 + h * 1.4, (RD, GR)[i], seed=seed + 9 + i, n=5, jag=0.3, r=0.08)
    # the left palm thrust up at the enemy, ritual fire welling off it
    vf = unit(rot(f, (0.15, -1, 0.05)))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (2.4, -3.6, 3.4)), rot(f, (0.1, -0.15, 1)), vf, "open",
               pole=(1, 0.3, -1))
    orc_arms(sc, f, spikes=3)
    palm = f.J["gripL"] + vf * 0.15
    sc.sphere(palm, 0.55, RDL, k=0.1, mat="glow")
    sc.sphere(palm + vf * 0.35, 0.3, GRL, k=0.05, mat="glow")
    for i in range(4):
        a = i * np.pi / 2 + 0.4
        end = palm + vf * 1.6 + (ex * np.cos(a) + np.array([0, 0, 1]) * np.sin(a)) * 1.1 + np.array([0, 0, 0.8])
        wisp(sc, palm, end, (GR, RD)[i % 2], seed=seed + 20 + i, curl=0.3, r0=0.16, r1=0.05, n=9)
    crackle(sc, palm, palm + np.array([0, 0, 2.6]) + vf * 0.4, GRL, seed=seed + 30, n=6, jag=0.3, r=0.09)
    orc_face(sc, f, hair="topknot", paint="claw", mouth="roar", tusk=1.2)
    # the eyes burning green, the glow streaming back off them
    hx, hf, hz = unit(f.hp(1, 0, 0) - f.J["head"]), unit(f.hp(0, -1, 0) - f.J["head"]), unit(f.hp(0, 0, 1) - f.J["head"])
    for s_ in (-1, 1):
        q = sc.surface(f.hp(s_ * 0.52, -3.5, 0.02), -hf, reach=4)
        if q is None:
            continue
        sc.sphere(q, 0.3, GR, k=0.03, mat="glow")
        sc.sphere(q + hf * 0.15, 0.15, GRL, k=0.02, mat="glow")
        wisp(sc, q + hx * s_ * 0.15, q + hx * s_ * 1.3 + hz * 1.0 + hf * -1.6, (GR, RD)[s_ > 0], seed=seed + 40 + s_,
             curl=0.25, r0=0.16, r1=0.04, n=9)
    return f


def orc_bard(sc):
    """War drummer: a great hide drum slung at the belly, the tusked skull daubed on its head, rope-tensioned,
    beaten with two thighbone clubs, one raised high and one coming down; bare-chested and roaring the beat."""
    seed = 20
    f = orc_body(sc, seed, STRIDE, drop=1.0, lean=0.08, twist=-0.2, head_tilt=-0.15, head_turn=0.3, build="heavy")
    gut(sc, f)
    orc_kit(sc, f, plate=False, bare=True)
    fw = front(f)
    ex = unit(rot(f, (1, 0, 0)))
    n = unit(fw * 0.55 + np.array([0, 0, 1.0]))
    c = onto(sc, f.t(0, -6, 18.2), fw) + fw * 2.2 - np.array([0, 0, 0.4])
    R_, H_ = 2.7, 1.5
    sc.cylinder(c, n, R_, H_, 0.25, G["WOOD"], k=0.08, noise=(0.03, 6, 1))
    sc.cylinder(c + n * (H_ + 0.02), n, R_ - 0.1, 0.06, 0.03, "#a89270", k=0.03)  # hide head
    for e in (-1, 1):
        sc.torus(c + n * e * H_, n, R_ + 0.05, 0.16, colour=G["IRON"], k=0.03)
    u0, v0 = perp_frame(n)
    for i in range(12):  # zigzag tension ropes
        a0, a1 = 2 * np.pi * i / 12, 2 * np.pi * (i + 0.5) / 12
        pa = c + (u0 * np.cos(a0) + v0 * np.sin(a0)) * (R_ + 0.08) + n * H_ * 0.85
        pb = c + (u0 * np.cos(a1) + v0 * np.sin(a1)) * (R_ + 0.08) - n * H_ * 0.85
        sc.capsule(pa, pb, 0.07, None, G["RAG"], k=0.02)
    up_ = ortho(n, -fw)
    glyph(sc, c + n * (H_ + 0.08), n, up_, s=2.2, bone="#d8ccaa")
    sc.torus(f.t(0, 0.2, 21.4), unit(rot(f, (0.6, 0.02, 0.8))), 2.8 * f.w + 0.4, 0.2, Rv=2.1, colour=G["LEATHER_DK"],
             k=0.06)  # drum strap
    sc.capsule(onto(sc, f.t(-1.6, -6, 18.8), fw), c + ex * -R_ * 0.8 + n * 0.3, 0.2, None, G["LEATHER_DK"], k=0.05)
    head_c = c + n * (H_ + 0.1)
    # left club coming down onto the head
    hit = head_c + ex * 0.9 - fw * 0.4
    gpos = hit + n * 1.8 + ex * 1.2 + fw * 1.0 - (unit(hit - head_c) * 0)
    hL = unit(hit - gpos)
    grip_on(f, L, gpos, hL, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.6))
    hR = unit(rot(f, (0.15, 0.55, 0.8)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.6, -1.4, 3.8)), hR, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.5))
    orc_arms(sc, f, side=L, spikes=2)
    for sd, hh in ((L, hL), (R, hR)):
        g = f.J["grip" + sd]
        ln = np.linalg.norm(hit - g) - 0.35 if sd == L else 2.8
        sc.capsule(g - hh * 0.7, g + hh * ln, 0.24, 0.2, G["BONE"], k=0.04)
        sc.sphere(g + hh * (ln + 0.1), 0.48, G["BONE"], k=0.1)
        sc.sphere(g - hh * 0.85, 0.32, G["BONE"], k=0.06)
    orc_face(sc, f, hair="mohawk", paint="cheeks", mouth="roar", tusk=1.15)
    return f


def orc_druid(sc):
    """An old orc the wilds are taking back, his skin gone pale grey-sage: a stitched hide jerkin laced up the
    front, a fringed hide mantle hung with beads and little bones, a woven-grass baldric with herb pouches and a
    gourd, a carved wooden amulet and a boar's tooth on a cord, herbs stuck in his belt; bracket fungus and moss
    growing up his back, roots creeping out of his legs into the ground, vines winding his arms, toadstools sprouting
    from his scalp. He leans on a living root-staff crowned with glowing fungus; spores drift up off his palm."""
    seed = 21
    rng = np.random.default_rng(seed)
    f = orc_body(sc, seed, OWIDE, drop=1.5, lean=0.25, twist=0.2, head_tilt=0.1, head_turn=-0.2, build="avg",
                 skin="#93a07e")  # old and pale: the green gone grey-sage with age
    from characters2 import mantle
    HIDE, HIDE_DK, WEAVE, CORD, BEAD = "#7a5e40", "#54402c", "#9a8a5a", "#c2ad82", "#7a2e22"
    sc.material("glow", SPORE)
    sc.material("matte", *MOSS, FUNGUS, FUNGUS_LT, HIDE, HIDE_DK, WEAVE, CORD)
    sc.material("gloss", BEAD)
    orc_kit(sc, f, plate=False, shirt=G["CLOTH_DK"])  # undertunic, belt and loin flaps
    fw, bk = front(f), unit(rot(f, (0, 1, 0)))

    def on_front(x, z, off=0.0):
        return onto(sc, f.t(x, -7, z), tfront(f, z), reach=9, off=off)

    def on_back(x, z, off=0.0):
        return onto(sc, f.t(x, 7, z), -tfront(f, z), reach=9, off=off)
    # the torso, redone: a stitched hide jerkin over the tunic, laced up the front
    f.shirt(HIDE, thick=0.42, to_hips=False, sharp=0.93, noise=(0.03, 6, 1))
    for x in (-2.0, 2.0):  # stitched panel seams down the front and back
        for z in np.arange(18.6, 23.4, 0.42):
            for p_ in (on_front(x * f.w, z, 0.02), on_back(x * f.w, z, 0.02)):
                sc.capsule(p_ - np.array([0, 0, 0.13]), p_ + np.array([0, 0, 0.13]), 0.07, None, HIDE_DK, k=0.01,
                           sharp=1.0)
    eyes_ = {s_: [on_front(s_ * 0.5, z, 0.04) for z in (23.2, 22.3, 21.4, 20.5, 19.6, 18.8)] for s_ in (-1, 1)}
    for s_ in (-1, 1):  # eyelets either side of the slit, and the thong criss-crossing them
        sc.chain(eyes_[s_], [0.09] * 6, HIDE_DK, k=0.03)
        for p_ in eyes_[s_]:
            sc.torus(p_, tfront(f, p_[2]), 0.14, 0.06, colour=G["IRON_LT"], k=0.01, sharp=1.0)
    for i in range(5):
        a, b = eyes_[-1][i], eyes_[1][i + 1]
        c, d = eyes_[1][i], eyes_[-1][i + 1]
        sc.capsule(a + fw * 0.05, b + fw * 0.05, 0.08, None, CORD, k=0.02, sharp=1.0)
        sc.capsule(c + fw * 0.07, d + fw * 0.07, 0.08, None, CORD, k=0.02, sharp=1.0)
    t0 = eyes_[-1][0]  # the thong's loose ends hanging from the top
    sc.chain([t0, t0 + fw * 0.2 - np.array([0, 0, 0.7]), t0 + fw * 0.15 - np.array([0.2, 0, 1.5])], [0.08] * 3,
             CORD, k=0.02)
    # a short hide mantle over the shoulders, fringed with thongs tipped in beads and little bones
    mantle(sc, f, HIDE_DK, thick=0.32, noise=(0.03, 6, 1))
    for i, a in enumerate(np.linspace(-2.6, 2.6, 15)):
        q = on_back(a * 0.95 * f.w, 22.2 - 0.25 * abs(a))
        dn = unit(np.array([0, 0, -1.0]) + bk * 0.15)
        e = q + dn * (1.2 + 0.4 * (i % 3))
        sc.capsule(q, e, 0.09, None, HIDE_DK, k=0.02)
        if i % 3 == 0:
            sc.capsule(e, e + dn * 0.6, 0.12, 0.06, G["BONE"], k=0.02)
        else:
            sc.sphere(e, 0.17, BEAD if i % 2 else WEAVE, k=0.02)
    # a woven-grass baldric from the right shoulder down to the left hip, herb pouches and a gourd hung on it
    path = [(-2.3, 23.4), (-1.5, 22.3), (-0.6, 21.2), (0.3, 20.1), (1.2, 19.0), (2.0, 17.9)]
    bpts = [on_front(x * f.w, z, 0.1) for x, z in path]
    sc.chain(bpts, [0.3] * len(bpts), WEAVE, k=0.08, noise=(0.04, 10, 2))
    bpts_b = [on_back(x * f.w, z, 0.1) for x, z in ((-2.3, 23.4), (-1.2, 21.4), (0.2, 19.6), (1.6, 18.0))]
    sc.chain(bpts_b, [0.3] * len(bpts_b), WEAVE, k=0.08, noise=(0.04, 10, 2))
    sc.chain([bpts[0], f.J["shoulderR"] + np.array([0.3, 0, 0.75]), bpts_b[0]], [0.3] * 3, WEAVE, k=0.1)
    for j, k_ in enumerate((2, 4)):  # pouches of herbs, flap tied down, sprigs poking out
        p_ = bpts[k_] + fw * 0.35 - np.array([0, 0, 0.55])
        sc.ellipsoid(p_, (0.65, 0.4, 0.6), HIDE, axes=(rot(f, (1, 0, 0)), fw), k=0.15)
        sc.ellipsoid(p_ + fw * 0.12 + np.array([0, 0, 0.42]), (0.62, 0.3, 0.25), HIDE_DK, axes=(rot(f, (1, 0, 0)), fw),
                     k=0.06)
        for s_ in (-1, 1):
            sp = p_ + rot(f, (s_ * 0.3, 0, 0)) + np.array([0, 0, 0.55])
            sc.capsule(sp, sp + np.array([s_ * 0.2, 0, 0.9]) + fw * 0.2, 0.1, None, MOSS[1], k=0.02)
            sc.ellipsoid(sp + np.array([s_ * 0.25, 0, 1.0]) + fw * 0.22, (0.22, 0.1, 0.32), MOSS[j], k=0.02)
    gd = bpts[3] + fw * 0.5 - np.array([0, 0, 1.3])  # a little gourd flask on a thong
    sc.capsule(bpts[3] + fw * 0.15, gd + np.array([0, 0, 0.8]), 0.08, None, CORD, k=0.02)
    sc.ellipsoid(gd, (0.55, 0.55, 0.65), FUNGUS, k=0.1)
    sc.ellipsoid(gd + np.array([0, 0, 0.7]), (0.32, 0.32, 0.35), FUNGUS, k=0.1)
    sc.capsule(gd + np.array([0, 0, 0.95]), gd + np.array([0, 0, 1.15]), 0.14, None, G["WOOD_DK"], k=0.03)
    # a cord round the neck, a carved wooden disc on it: rings of growth, a boar's tooth hanging under
    nk = f.t(0, 0.2, 24.3)
    sc.torus(nk, unit(np.array([0, 0.3 - f.lean, 1])), 1.55, 0.09, Rv=1.35, colour=CORD, k=0.03)
    am = on_front(0.15, 22.9, 0.22)
    sc.cylinder(am, tfront(f, 22.9), 0.62, 0.1, 0.05, G["WOOD"], k=0.03)
    for rr in (0.22, 0.42):
        sc.torus(am + tfront(f, 22.9) * 0.1, tfront(f, 22.9), rr, 0.05, colour=G["WOOD_DK"], k=0.01, sharp=1.0)
    sc.capsule(am + np.array([0, 0, 0.55]), nk + fw * 1.3 - np.array([0, 0, 0.2]), 0.08, None, CORD, k=0.02)
    sc.capsule(am - np.array([0, 0, 0.6]), am - np.array([0, 0, 1.3]) + fw * 0.1, 0.16, 0.05, G["TEETH"], k=0.03)
    for x in (-1.4, 1.5):  # herb bundles stuck in the belt
        b_ = on_front(x * f.w, 17.5, 0.15)
        for i in range(5):
            o = rot(f, ((i - 2) * 0.13, 0, 0))
            sc.capsule(b_ - np.array([0, 0, 0.9]) + o, b_ + np.array([(i - 2) * 0.12, 0, 1.6]) + o + fw * 0.15, 0.1,
                       None, MOSS[i % 3] if x < 0 else FUNGUS_LT, k=0.02)
        sc.torus(b_, np.array([0, 0, 1.0]), 0.4, 0.09, colour=CORD, k=0.02)
    # roots out of the shins into the ground
    for sd in (R, L):
        an, kn = f.J["ankle" + sd], f.J["knee" + sd]
        for i in range(3):
            a = rng.uniform(0, 2 * np.pi)
            p0 = an + (kn - an) * rng.uniform(0.2, 0.55) + np.array([np.cos(a), np.sin(a), 0]) * 0.6
            p2 = np.array([an[0] + np.cos(a) * 2.6, an[1] + np.sin(a) * 2.6, 3.1])
            sc.chain([p0, (p0 + p2) / 2 + np.array([np.cos(a), np.sin(a), 0]) * 0.6, p2], [0.3, 0.22, 0.1],
                     G["WOOD_DK"], k=0.12, noise=(0.03, 8, 1))
    # moss creeping up the small of the back (kept well clear of the collar)
    for _ in range(14):
        x, z = rng.uniform(-2.4, 2.4), rng.uniform(18.0, 20.8)
        q = sc.surface(f.t(x, 7, z), -bk, reach=9)
        if q is not None:
            sc.ellipsoid(q, (rng.uniform(0.5, 0.9), rng.uniform(0.5, 0.9), 0.25), MOSS[rng.integers(3)], k=0.25,
                         noise=(0.08, 6, 1))
    # bracket fungus shelves stepping up the back and over the right shoulder
    for x, z in ((1.4, 18.6), (1.7, 19.8), (1.5, 21.0), (-1.6, 22.4), (-1.9, 23.4)):
        q = sc.surface(f.t(x, 7, z), -bk, reach=9)
        if q is not None:
            o = unit(bk + rot(f, (np.sign(x) * 0.5, 0, 0)))
            sc.ellipsoid(q + o * 0.45, (1.1, 0.75, 0.22), FUNGUS, axes=(np.cross(o, (0, 0, 1)), o), k=0.12,
                         noise=(0.03, 6, 0))
            sc.ellipsoid(q + o * 0.55 + np.array([0, 0, 0.12]), (0.95, 0.62, 0.12), FUNGUS_LT,
                         axes=(np.cross(o, (0, 0, 1)), o), k=0.06)
    # root-staff in the left hand, planted beside the foot
    hS = unit(rot(f, (0.05, -0.15, 1)))
    gS = f.J["shoulderL"] + rot(f, (1.4, -2.6, -0.6))
    grip_on(f, L, gS, hS, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.6))
    g = f.J["gripL"]
    t0 = (g[2] - 3.1) / hS[2]
    bot, top = g - hS * t0, g + hS * 7.5
    sc.chain([bot, g - hS * t0 * 0.5 + rot(f, (0.2, 0, 0)), g, g + hS * 4.0 + rot(f, (-0.2, 0, 0)), top],
             [0.38, 0.32, 0.3, 0.3, 0.28], G["WOOD_DK"], k=0.1, noise=(0.04, 7, 1))
    for i in range(4):  # gnarled root crown cradling the glowing fungus
        a = 2 * np.pi * i / 4
        o = np.array([np.cos(a), np.sin(a), 0])
        sc.chain([top - hS * 0.4, top + o * 1.0 + hS * 0.7, top + o * 0.6 + hS * 1.9], [0.22, 0.17, 0.07],
                 G["WOOD_DK"], k=0.08, noise=(0.03, 8, 1))
    sc.sphere(top + hS * 1.1, 0.75, SPORE, k=0.15, mat="glow")
    for i in range(3):
        a = 2 * np.pi * i / 3 + 0.5
        p = top + hS * 0.9 + np.array([np.cos(a), np.sin(a), 0]) * 0.55
        sc.capsule(p, p + np.array([np.cos(a), np.sin(a), 0]) * 0.6 + hS * 0.4, 0.14, None, FUNGUS_LT, k=0.05)
        sc.ellipsoid(p + np.array([np.cos(a), np.sin(a), 0]) * 0.65 + hS * 0.55, (0.45, 0.45, 0.18), FUNGUS, k=0.06)
    # right palm up, spores drifting off it
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-1.6, -3.8, -0.8)), rot(f, (-0.3, -1, 0)), (0, 0, 1), "open",
               pole=(-1, 0.3, -0.8))
    orc_arms(sc, f, side=None)
    for sd in (R, L):  # vines winding the arms
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        on_limb(sc, sh, el, [(t, 3.0 * t) for t in np.linspace(0.1, 1.0, 7)], MOSS[2], [0.14] * 7, sink=0.05)
        on_limb(sc, el, wr, [(t, 2.6 * t + 1.0) for t in np.linspace(0.0, 0.9, 6)], MOSS[2], [0.13] * 6, sink=0.05)
    pR = f.J["gripR"] - np.array([0, 0, 0.25])
    pts = [pR]
    for i in range(5):
        pts.append(pts[-1] + np.array([rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 0.8]))
    sc.chain(pts, [0.12, 0.1, 0.09, 0.08, 0.07, 0.06], SPORE, k=0.05, mat="glow")
    for p in pts[1:]:
        sc.sphere(p, 0.2, SPORE, k=0.05, mat="glow")
    orc_face(sc, f, hair="long", paint=None, mouth=None, tusk=1.1, hcol="#8e887a")  # lichen-grey: green hair vanished on green skin
    for x, y, sz in ((0.7, 0.2, 0.6), (-0.4, 0.9, 0.45), (0.2, -0.6, 0.38)):  # toadstools in the scalp
        b = f.hp(x, y, 1.6)
        hzv = unit(f.hp(x * 0.5, y * 0.5, 2) - f.J["head"])
        sc.capsule(b, b + hzv * sz * 1.8, 0.14 * sz / 0.5, None, FUNGUS_LT, k=0.05)
        sc.ellipsoid(b + hzv * sz * 1.9, (sz * 1.2, sz * 1.2, sz * 0.5), FUNGUS, k=0.06)
    for e in (-1, 1):  # twigs growing from the brow like antlers
        b = f.hp(e * 0.9, -0.6, 1.2)
        sc.chain([b, f.hp(e * 1.6, -0.2, 2.6), f.hp(e * 2.4, 0.2, 3.4)], [0.2, 0.13, 0.05], G["WOOD_DK"], k=0.06)
        sc.capsule(f.hp(e * 1.6, -0.2, 2.6), f.hp(e * 1.3, -0.6, 3.6), 0.1, 0.04, G["WOOD_DK"], k=0.04)
    return f


def orc_martial(sc):
    """Pit-fighter, bare-chested and scarred, fists wrapped: a straight punch thrown at full extension, the other
    fist guarding the jaw; his sawback cleaver strapped across his back."""
    seed = 22
    f = orc_body(sc, seed, LUNGE, drop=1.9, lean=0.15, twist=-0.5, head_tilt=0.08, head_turn=0.1, build="muscular")
    orc_kit(sc, f, plate=False, bare=True)
    bk = unit(rot(f, (0, 1, 0)))
    h = unit(rot(f, (-0.55, 0.12, 1)))
    gp = onto(sc, f.t(1.6, 6, 18.2), bk, off=-0.05)
    b = ortho(h, rot(f, (1, 0, 0.6)))
    cleaver(sc, gp, h, b, L=4.2, W=1.4, ws=1.45)
    sc.torus(f.t(0, 0.25, 21.4), unit(rot(f, (0.6, 0.02, 0.8))), 2.55 * f.w + 0.1, 0.17, Rv=1.75,
             colour=G["LEATHER_DK"], k=0.08)
    fw = unit(rot(f, (0, -1, 0)))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (0.8, -7.4, 0.6)), fw, (0, 0, -1), "fist", pole=(-1, 0.3, -0.6))
    place_hand(f, L, f.hp(1.3, -2.6, -1.4), (0, 0.1, 1), rot(f, (-0.4, 1, 0)), "fist", pole=(1, 0, -1))
    orc_arms(sc, f, side=None)
    for sd in (R, L):
        f.wraps(sd, G["RAG"], 0.75)
    for x0, z0, x1, z1 in ((-1.4, 22.8, 0.2, 21.2), (0.9, 20.6, 2.0, 19.4), (-0.6, 19.0, 0.6, 18.4)):  # scars
        a = onto(sc, f.t(x0, -6, z0), tfront(f, z0))
        c = onto(sc, f.t(x1, -6, z1), tfront(f, z1))
        sc.capsule(a, c, 0.08, None, shade(f.skin, 1.18), k=0.03)
    orc_face(sc, f, hair="topknot", paint="eyes", mouth="snarl", tusk=1.1)
    return f


def orc_bearer(sc):
    """Standard bearer striding with the warband's great banner: a tall iron-shod pole held two-handed, a big
    ragged ochre-and-black hide banner hung from a crossbar, the tusked skull huge across it, trophy skulls
    swinging from the bar ends and a horned skull crowning the pole."""
    seed = 23
    f = orc_body(sc, seed, OSTRIDE, drop=1.0, lean=0.1, twist=0.25, head_turn=-0.3, head_tilt=-0.2, build="heavy")
    orc_kit(sc, f)
    trophy_skulls(sc, f, 2, side=L)
    h = unit(rot(f, (-0.06, 0.05, 1)))
    A = f.J["shoulderR"] + rot(f, (-0.6, -2.6, -3.4))
    grip_on(f, R, A, h, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.6))
    gR = f.J["gripR"]
    grip_on(f, L, gR + h * 6.0 + rot(f, (0, -0.1, 0)), h, rot(f, (1, 0, 0)), pole=(1, 0.2, -0.6))
    orc_arms(sc, f, spikes=3)
    bot = gR - h * ((gR[2] - 3.3) / h[2])
    tp = gR + h * ((47.5 - gR[2]) / h[2])
    sc.capsule(bot, tp, 0.36, 0.32, G["WOOD_DK"], k=0.04, noise=(0.02, 7, 1))
    sc.capsule(bot, bot + h * 1.2, 0.42, 0.38, G["IRON"], k=0.03)
    for t in (0.25, 0.55, 0.85):
        sc.torus(bot + (tp - bot) * t, h, 0.4, 0.12, colour=G["IRON"], k=0.02)
    ex = unit(rot(f, (1, 0.12, 0)))
    fw = unit(np.cross((0, 0, 1), ex))
    if np.dot(fw, rot(f, (0, -1, 0))) < 0:
        fw = -fw
    cb = gR + h * ((46.2 - gR[2]) / h[2])
    W, Htop, Hbot = 5.8, 45.8, 30.8
    sc.capsule(cb - ex * (W + 0.6), cb + ex * (W + 0.6), 0.3, None, G["WOOD_DK"], k=0.05)
    for e in (-1, 1):
        sc.sphere(cb + ex * e * (W + 0.7), 0.45, G["IRON"], k=0.05)
    # the banner: wavy hide panels hung from the bar, ragged hem, a black border, the skull huge on it
    cc = cb + fw * 0.55
    xs = np.linspace(-W + 1.0, W - 1.0, 5)
    for i, x in enumerate(xs):
        y = 0.3 * np.sin(i * 1.7) if i in (0, 4) else 0.0
        c = cc + ex * x + fw * y
        c[2] = (Htop + Hbot) / 2
        sc.box(c, (1.35, 0.14, (Htop - Hbot) / 2), 0.08, "#6e2a1a", axes=(ex, fw), k=0.5, noise=(0.05, 3, 0))
    for i, x in enumerate(np.linspace(-W + 0.6, W - 0.6, 7)):  # ragged points along the hem
        p = cc + ex * x + fw * 0.28 * np.sin(i * 1.3)
        p[2] = Hbot + 0.6
        sc.capsule(p, p - np.array([0, 0, 1.6 + 0.6 * (i % 2)]), 0.55, 0.08, "#6e2a1a", k=0.3)
    for z in (Htop - 0.7, Hbot + 0.9):  # black border bands
        p = cc + fw * 0.05
        p[2] = z
        sc.box(p, (W - 0.3, 0.2, 0.35), 0.08, G["BLACK"], axes=(ex, fw), k=0.3, noise=(0.03, 4, 0))
    gq = cc + fw * 0.4
    gq[2] = (Htop + Hbot) / 2 + 0.6
    q = sc.surface(gq + fw * 3, -fw, reach=5)
    glyph(sc, q if q is not None else gq, fw, (0, 0, 1), s=6.0, bone="#d8ccaa")
    for e in (-1, 1):  # trophy skulls swinging from the bar ends
        a0 = cb + ex * e * (W + 0.4)
        sc.capsule(a0, a0 - np.array([0, 0, 2.2]), 0.07, None, G["LEATHER_DK"], k=0.02)
        skull(sc, a0 - np.array([0, 0, 2.8]), fw, (0, 0, 1), s=0.7, bone=G["BONE"], dark=G["BLACK"])
    sk = tp + h * 0.7
    skull(sc, sk, fw, h, s=1.15, bone=G["BONE"], dark=G["BLACK"])
    sx = unit(np.cross(fw, h))
    for e in (-1, 1):
        hb = sk + h * 0.6 + sx * e * 0.8
        sc.chain([hb, hb + sx * e * 1.3 + h * 0.5, hb + sx * e * 1.5 + h * 1.9], [0.35, 0.25, 0.05], "#3a3026",
                 k=0.1, noise=(0.03, 10, 2))
        a0 = sk - h * 0.85 + fw * 0.8 + sx * e * 0.45
        sc.chain([a0, a0 + h * 0.7 + sx * e * 0.35 + fw * 0.3, a0 + h * 1.3 + sx * e * 0.4], [0.22, 0.15, 0.04],
                 IVORY, k=0.04, sharp=1.0)
    orc_face(sc, f, hair=None, helm="spike", paint="claw", mouth="roar", tusk=1.2)
    return f


def burner(sc, P0, d, u, ws=WS):
    with sc.scaled(ws, pivot=P0):
        _burner(sc, P0, d, u)


def _burner(sc, P0, d, u):
    """Scrap flamer: a fat riveted iron tube with a flared bell nozzle and a pilot flame, a wooden pistol grip and
    fore-grip, a brass valve wheel on top, the hose plugged into the back."""
    d, u, v = frame(d, u)
    ax = (v, d)
    I, IL, W = G["IRON"], G["IRON_LT"], G["WOOD"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.27, 0.25, W, k=0.05)
    sc.capsule(P0 - d * 0.9 + u * 0.1, P0 + d * 3.6 + u * 0.1, 0.55, 0.5, I, k=0.05, sharp=1.0, noise=(0.02, 5, 0))
    for t in (0.0, 1.6, 3.0):
        sc.torus(P0 + d * t + u * 0.1, d, 0.57, 0.1, colour=G["RUST"], k=0.02)
    rivet_row(sc, P0 + d * -0.6 + u * 0.66, P0 + d * 3.2 + u * 0.66, 6)
    sc.cylinder(P0 + d * 4.1 + u * 0.1, d, 0.42, 0.5, 0.06, I, k=0.04)
    sc.cylinder(P0 + d * 4.75 + u * 0.1, d, 0.72, 0.2, 0.05, I, k=0.04)  # bell
    sc.cylinder(P0 + d * 4.9 + u * 0.1, d, 0.45, 0.2, 0.02, None, op="s", k=0.02)
    saw_teeth(sc, P0 + d * 4.75 - v * 0.6 - u * 0.55, P0 + d * 4.75 + v * 0.6 - u * 0.55, d, -u, 4, G["STEEL"],
              ln=0.4, r=0.12)
    sc.capsule(P0 + d * 4.2 - u * 0.4, P0 + d * 4.9 - u * 0.5, 0.1, None, IL, k=0.02)  # pilot tube
    sc.sphere(P0 + d * 5.05 - u * 0.5, 0.22, G["GLOW"], k=0.04, mat="glow")
    sc.capsule(P0 + d * 1.2 + u * 0.6, P0 + d * 1.2 + u * 1.05, 0.08, None, IL, k=0.02)
    sc.torus(P0 + d * 1.2 + u * 1.1, u, 0.4, 0.09, colour=G["BRASS"], k=0.02)
    for e in (d, v):  # spokes
        sc.capsule(P0 + d * 1.2 + u * 1.1 - e * 0.4, P0 + d * 1.2 + u * 1.1 + e * 0.4, 0.07, None, G["BRASS"], k=0.02)
    sc.box(P0 + d * 2.4 - u * 0.62, (0.4, 0.75, 0.3), 0.1, W, axes=ax, k=0.05)  # fore-grip
    sc.cylinder(P0 - d * 1.05 + u * 0.1, d, 0.35, 0.25, 0.05, G["BRASS"], k=0.03)  # hose union


def orc_flamer(sc):
    """Burna: braced and leaning into a roaring gout of flame from a fat riveted scrap flamer, two rusty fuel drums
    strapped on his back feeding it through a hose; visored helm, cheek bars."""
    from specialists import FIRE_LT
    seed = 24
    f = orc_body(sc, seed, BRACED, drop=1.0, lean=0.1, twist=-0.35, head_tilt=0.05, build="heavy")
    sc.material("glow", FIRE_LT, rd.K["FIRE"])
    orc_kit(sc, f)
    bk = unit(rot(f, (0, 1, 0)))
    ex = unit(rot(f, (1, 0, 0)))
    for i, x in enumerate((-1.15, 1.15)):  # fuel drums
        q = onto(sc, f.t(x, 7, 20.8), bk)
        c = q + bk * 0.85
        sc.cylinder(c, (0, 0, 1), 1.05, 2.5, 0.15, G["RUST"], k=0.08, noise=(0.03, 5, 0))
        for z in (-1.9, 0.0, 1.9):
            sc.torus(c + np.array([0, 0, z]), (0, 0, 1), 1.07, 0.12, colour=G["IRON"], k=0.02)
        sc.cylinder(c + np.array([0, 0, 2.65]), (0, 0, 1), 0.35, 0.2, 0.05, G["BRASS"], k=0.03)
        if i == 1:
            glyph(sc, onto(sc, c + bk * 3, bk), bk, (0, 0, 1), s=1.0)
    for z in (19.0, 22.2):
        sc.torus(f.t(0, 1.2, z), (0, -f.lean, 1), 2.9 * f.w + 0.3, 0.14, Rv=2.6, colour=G["LEATHER_DK"], k=0.05)
    P0, d, u = hip_ready(f, pitch=0.06)
    P0 = P0 + rot(f, (0.3, 0.0, 0.6))
    hold(f, P0, d, u, fore=2.4 * WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1), girth=0.55)
    burner(sc, P0, d, u)
    _, uu, _ = frame(d, u)
    sc.sphere(P0 + (d * 4.85 + uu * 0.1) * WS, 0.85, FIRE_LT, k=0.2, mat="glow")  # flame filling the bell
    fire_gout(sc, P0 + (d * 5.0 + uu * 0.1) * WS, d, uu, length=6.5, r1=1.9, seed=seed)
    tank = f.t(-1.15, 1.0, 18.0) + bk * 1.2
    sc.chain([q - ex * 2.3 - np.array([0, 0, 2.0]), tank - ex * 0.6 - np.array([0, 0, 1.0]),
              f.J["hipR"] + rot(f, (-1.6, 0.6, -0.6)), P0 - d * 1.2 * WS], [0.24] * 4, G["BLACK"], k=0.2)
    orc_arms(sc, f, spikes=3)
    orc_face(sc, f, hair=None, helm="visor", paint="cheeks", mouth="roar", tusk=1.15)
    return f


def scrap_barricade(sc, cy, seed=0):
    """Riveted scrap plates stood on edge behind a low run of sandbags, an oil drum at one end, a plank laid along
    the top for the gun's tripod. Returns the plank top."""
    rng = np.random.default_rng(seed)
    top = 12.3
    sandbag_wall(sc, cy + 1.2, 3, G["RAG"], width=8.0, seed=seed)
    for i, x in enumerate(np.linspace(-3.5, 3.5, 4)):
        hgt = top - 3.1 - rng.uniform(0, 0.5)
        yaw = rng.uniform(-0.12, 0.12)
        ax = ((np.cos(yaw), np.sin(yaw), 0), (-np.sin(yaw), np.cos(yaw), 0.08))
        c = np.array([x, cy + 0.05 * x * x, 3.1 + hgt / 2])
        sc.box(c, (1.3, 0.2, hgt / 2), 0.08, (G["IRON"], G["RUST"])[i % 2], axes=ax, k=0.1, noise=(0.04, 4, 0))
        for zz in (c[2] - hgt / 2 + 0.6, c[2] + hgt / 2 - 0.6):
            rivet_row(sc, c + np.array([-1.0, -0.25, zz - c[2]]), c + np.array([1.0, -0.25, zz - c[2]]), 4, r=0.14)
        if i % 2 == 0:
            saw_teeth(sc, c + np.array([-1.0, -0.22, hgt / 2 - 0.4]), c + np.array([1.0, -0.22, hgt / 2 - 0.4]),
                      (0, -1, 0), (0, 0, -1), 4, G["IRON_LT"], ln=0.45, r=0.14)
    glyph(sc, np.array([-1.2, cy - 0.32, 8.4]), (0, -1, 0), (0, 0, 1), s=2.4)
    sc.box((0, cy + 0.3, top + 0.22), (4.8, 0.95, 0.22), 0.06, G["WOOD"], k=0.05, noise=(0.03, 6, 1))
    d0 = np.array([-5.6, cy + 1.6, 5.7])
    sc.cylinder(d0, (0, 0, 1), 1.3, 2.6, 0.15, G["RUST"], k=0.08, noise=(0.03, 5, 0))
    for z in (-1.8, 1.8):
        sc.torus(d0 + (0, 0, z), (0, 0, 1), 1.32, 0.12, colour=G["IRON"], k=0.02)
    return top + 0.44


def orc_emplacement(sc):
    """Gunner hunkered on one knee behind a barricade of riveted scrap, both fists on the spade grips of a monster
    twin-barrelled gun on a tripod, the belt snaking up from a crate on the plank; roaring."""
    from specialists import man_the_gun, gun_frame
    seed = 25
    f = orc_body(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.22, head_tilt=0.25, kneel=True)
    orc_kit(sc, f, flap=False)
    top = scrap_barricade(sc, -8.9, seed)
    P0, d, u = gun_frame(f, top)
    s = 1.55
    man_the_gun(f, P0, d, u, s=s)
    orc_arms(sc, f, spikes=4)
    d, u, v = frame(d, u)
    with sc.scaled(s, pivot=P0):
        _heavy_gun(sc, P0 + d * 1.2, d, u, mounted=True)
        spade_grips(sc, P0, d, u, G["WOOD"], G["IRON"])
    tripod(sc, P0, d, u, top, G["IRON"], r=0.2, s=s)
    bx = np.array([2.8, P0[1] - 1.6, top + 0.6])
    sc.box(bx, (0.8, 1.0, 0.6), 0.1, G["WOOD"], k=0.06, noise=(0.03, 6, 1))
    sc.chain([P0 + (d * 2.4 - v * 0.95) * s, P0 + (d * 2.0 - v * 1.6 - u * 0.6) * s, bx + (0, 0.2, 0.7)], [0.24] * 3,
             G["BRASS"], k=0.1, mat="metal")
    orc_face(sc, f, hair=None, helm="pot", paint="cheeks", mouth="roar")
    return f


def orc_engineer(sc):
    """Tinkerer swinging a huge adjustable spanner two-handed over his shoulder to knock his smoking little scrap
    walker back into life; welding goggles down, a tool belt of hammers and pliers, rifle slung."""
    seed = 28
    f = orc_body(sc, seed, OWIDE, drop=1.4, lean=0.28, twist=0.35, head_tilt=0.25, head_turn=0.2, build="avg")
    orc_kit(sc, f, plate=False, flap=False)
    fw = front(f)
    ex = unit(rot(f, (1, 0, 0)))
    sc.box(f.t(0, -1.95, 17.4), (1.9, 0.14, 2.6), 0.2, G["LEATHER"], axes=(ex, fw), k=0.3, noise=(0.04, 5, 0))  # apron
    for x in (-1.9, 1.9):  # tool belt pouches and tools
        hf = tfront(f, 17.0)
        q = onto(sc, f.t(x, -6, 17.0), hf)
        sc.box(q + hf * 0.25 - np.array([0, 0, 0.5]), (0.55, 0.4, 0.65), 0.12, G["LEATHER_DK"],
               axes=(unit(np.cross(hf, (0, 0, -1))), hf), k=0.1)
    q = onto(sc, f.t(-2.4, 0, 17.0), rot(f, (-1, 0, 0)))
    sc.capsule(q, q - np.array([0, 0, 2.4]), 0.16, None, G["WOOD"], k=0.03)  # hammer in the belt
    sc.box(q - np.array([0, 0, 0.1]) + rot(f, (-0.2, 0, 0)), (0.3, 0.75, 0.3), 0.06, G["IRON"], k=0.03)
    q2 = onto(sc, f.t(2.3, 0.4, 17.0), rot(f, (1, 0, 0)))
    for e in (-1, 1):  # pliers
        sc.capsule(q2 + rot(f, (0, e * 0.12, 0.2)), q2 + rot(f, (0.1, e * 0.25, -1.8)), 0.1, None, G["IRON_LT"],
                   k=0.02)
    slung_rifle(sc, f, side=1)
    h = unit(rot(f, (0.4, 0.45, 0.8)))
    A = f.J["shoulderR"] + rot(f, (0.6, -0.4, 2.8))
    grip_on(f, R, A, h, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.6))
    grip_on(f, L, A + h * 1.3, h, rot(f, (1, 0, 0)), pole=(1, -0.2, -0.8))
    orc_arms(sc, f, spikes=2)
    g = f.J["gripR"]
    S = 1.0
    sc.capsule(g - h * 1.0, g + h * 6.6, 0.34, 0.3, G["IRON"], k=0.03, noise=(0.02, 5, 0))  # spanner shaft
    sp = np.cross(h, ex)
    sp = unit(sp - h * np.dot(sp, h))
    hd = g + h * 7.4
    sc.box(hd, (1.5 * S, 0.95, 0.42), 0.12, G["IRON"], axes=(sp, h), k=0.04, sharp=1.0)
    sc.box(hd + h * 0.75 + sp * 0.35, (0.55, 0.75, 0.6), 0.05, None, axes=(sp, h), op="s", k=0.03)  # jaw gap
    sc.cylinder(hd - h * 0.35 + sp * 0.4, sp, 0.32, 0.7, 0.05, G["BRASS"], k=0.03)  # worm screw
    sc.sphere(g - h * 1.1, 0.42, G["IRON_LT"], k=0.04)
    orc_face(sc, f, hair="topknot", paint=None, mouth="snarl", tusk=1.0)
    rd.goggles(sc, f, on_eyes=True)
    with sc.part("figure"):  # the scrap walker, smoking: tall enough to shape the profile
        c = np.array([4.2, -5.4, 7.2])
        sc.box(c, (1.6, 1.35, 1.25), 0.25, G["RUST"], k=0.1, noise=(0.04, 5, 0))
        sc.ellipsoid(c + (0, 0, 1.2), (1.5, 1.25, 0.7), G["IRON"], k=0.1, sharp=0.95)
        rivet_row(sc, c + (-1.4, -1.4, 0.9), c + (1.4, -1.4, 0.9), 5, r=0.14)
        sc.cylinder(c + (0, -1.4, -0.1), (0, -1, 0), 0.6, 0.15, 0.05, G["IRON_LT"], k=0.03)
        sc.cylinder(c + (0, -1.55, -0.1), (0, -1, 0), 0.42, 0.06, 0.02, G["GLOW"], k=0.02, mat="glow")  # lamp eye
        glyph(sc, c + (1.65, 0, -0.1), (1, 0, 0), (0, 0, 1), s=1.0)
        for a in (0.4, 2.5, 4.4):  # three stubby legs
            o = np.array([np.cos(a), np.sin(a), 0])
            k_ = c + o * 1.2 - (0, 0, 0.9)
            sc.chain([k_, k_ + o * 1.2 - (0, 0, 1.4), c + o * 2.4 - (0, 0, 4.0)], [0.32, 0.26, 0.24], G["IRON"],
                     k=0.06)
            sc.ellipsoid(c + o * 2.5 - (0, 0, 4.0), (0.6, 0.6, 0.18), G["IRON"], k=0.05)
        sc.torus(c + (-1.7, 0.4, 0.0), (1, 0, 0), 0.75, 0.18, colour=G["BRASS"], k=0.03)  # cog
        for i in range(8):
            a = 2 * np.pi * i / 8
            sc.box(c + (-1.75, 0.4 + np.cos(a) * 0.95, np.sin(a) * 0.95), (0.08, 0.15, 0.15), 0.03, G["BRASS"], k=0.02)
        st = c + (0.8, 0.6, 1.6)
        sc.capsule(st, st + (0.1, 0.2, 1.8), 0.3, 0.32, G["IRON"], k=0.04)
        rng = np.random.default_rng(seed)
        pts = [st + (0.1, 0.2, 2.0)]
        for i in range(6):
            pts.append(pts[-1] + np.array([rng.uniform(-0.6, 0.2), rng.uniform(0.0, 0.5), 0.9]))
        sc.chain(pts, [0.4, 0.55, 0.65, 0.7, 0.62, 0.5, 0.35], "#5e5a55", k=0.25, noise=(0.08, 4, 0))
        star_burst(sc, c + (-0.6, -1.0, 1.6), G["GLOW"], count=8, r_in=0.2, r_out=1.0, rad=0.08, seed=seed)  # sparks
    return f


# ---------------------------------------------------------------- cavalry: the war boar
def war_boar(sc, J0):
    """Massive bristle-backed war boar built over the horse rig (head=False): a deep low belly, a humped
    shoulder, a wedge head with a disc snout and great curling tusks, an iron face plate. Fills in J."""
    import mounts as mt
    COAT, BRISTLE = "#3e3328", "#1e1915"
    oy = mt.OY
    P = lambda x, y, z: np.array([x, y + oy, z])  # noqa: E731
    J = J0
    sc.ellipsoid(P(0, -0.5, 14.2), (4.0, 9.4, 4.4), COAT, k=0.9, noise=(0.05, 5, 1))  # deep belly
    for x in (-1, 1):  # heavy forearms and hams
        sc.capsule(P(x * 2.0, -7.2, 13.0), P(x * 1.9, -7.6, 7.4), 1.55, 1.0, COAT, k=0.6)
        sc.capsule(P(x * 2.3, 6.6, 13.0), P(x * 2.1, 8.4, 7.8), 1.8, 1.0, COAT, k=0.6)
    sc.ellipsoid(P(0, -5.6, 19.6), (2.8, 4.0, 2.8), COAT, k=0.9)                     # shoulder hump
    sc.ellipsoid(P(0, -9.0, 15.6), (3.2, 3.2, 3.6), COAT, k=0.9)                     # neck
    poll, snout = P(0, -11.2, 17.0), P(0, -16.4, 12.8)
    sc.capsule(P(0, -10.6, 16.0), snout, 2.5, 1.15, COAT, k=0.7)
    sc.ellipsoid(P(0, -12.0, 14.0), (2.2, 2.4, 1.8), COAT, k=0.6)                    # jowls
    sc.ellipsoid(P(0, -14.6, 12.0), (1.2, 2.0, 0.8), COAT, k=0.4)                    # lower jaw
    sd = unit(snout - poll)
    sc.cylinder(snout + sd * 0.2, sd, 1.15, 0.3, 0.12, "#5a463a", k=0.08)         # snout disc
    for e in (-1, 1):
        sc.sphere(snout + sd * 0.5 + np.array([e * 0.42, 0, 0.1]), 0.24, None, op="s", k=0.04)
        sc.sphere(P(e * 1.55, -12.9, 16.1), 0.3, "#141010", k=0.03, sharp=1.0, mat="gloss")
        sc.capsule(P(e * 1.4, -10.6, 18.0), P(e * 2.2, -9.6, 19.8), 0.55, 0.08, COAT, k=0.15)  # ears
        sc.chain([P(e * 1.0, -15.2, 12.4), P(e * 1.9, -16.4, 13.3), P(e * 2.3, -16.2, 15.0), P(e * 1.9, -15.4, 16.2)],
                 [0.42, 0.34, 0.2, 0.05], IVORY, k=0.05, sharp=1.0)  # tusks
    rng = np.random.default_rng(3)
    for t in np.linspace(0, 1, 14):  # bristle crest along the spine
        p = P(0, -10.2 + 10.0 * t, 19.0 + 3.6 * np.sin(np.pi * min(1.0, t * 1.6)) * (1 - 0.5 * t))
        q = sc.surface(p + (0, 0, 4), (0, 0, -1), reach=8)
        if q is not None:
            sc.capsule(q - (0, 0, 0.2), q + np.array([rng.uniform(-0.3, 0.3), 0.6, 1.2 + 0.5 * rng.uniform()]), 0.35,
                       0.05, BRISTLE, k=0.08, noise=(0.04, 8, 2))
    hf = sd
    hu = unit(np.cross(np.cross(hf, (0, 0, 1)), hf) * -1)
    J.update(poll=poll, muzzle=snout, hf=hf, hu=hu, head=P(0, -12.6, 15.4))
    v = np.cross(hf, hu)
    fp = P(0, -13.0, 16.2) + hu * 1.9  # riveted iron face plate
    sc.box(fp, (1.2, 2.0, 0.12), 0.06, G["IRON"], axes=(v, hf), k=0.08, noise=(0.03, 5, 0))
    rivet_row(sc, fp + v * 1.0 - hf * 1.7 + hu * 0.12, fp + v * 1.0 + hf * 1.7 + hu * 0.12, 4)
    rivet_row(sc, fp - v * 1.0 - hf * 1.7 + hu * 0.12, fp - v * 1.0 + hf * 1.7 + hu * 0.12, 4)
    glyph(sc, fp + hu * 0.14, hu, -hf, s=1.1)
    for x in (-1, 1):  # rusty side plates on the shoulders
        q = sc.surface(P(x * 8, -6.0, 15.4), (-x, 0, 0), reach=8)
        if q is not None:
            n = np.array([x, 0, 0.25])
            sc.box(q, (0.14, 2.2, 1.7), 0.08, G["RUST"], axes=((0, 1, 0), (0, 0, 1)), k=0.1, noise=(0.04, 4, 0))
            for zz in (-1.2, 0.0, 1.2):
                sc.capsule(q + (x * 0.15, 0, zz), q + (x * 0.15, 0, zz) + unit(n) * 1.0, 0.24, 0.03, G["IRON_LT"],
                           k=0.03)
    return J


def orc_cavalry(sc):
    """Boar-rider: a big orc on a massive bristle-backed war boar with an iron face plate and spiked shoulder
    plates, a bloody cleaver raised high, the reins wound in the other fist; trophy skulls on the saddle."""
    import mounts as mt
    from creatures import horse_body
    seed = 26
    materials(sc)
    mt.mount_base(sc, "#4a3e2e", "#5a5650", grass="#6a6038", tufts=False)
    J = horse_body(sc, "#3e3328", "#1e1915", oy=mt.OY, head=False, pose="stand", tail_col="#1e1915")
    J = war_boar(sc, J)
    mt.saddle(sc, J, G["LEATHER"], cloth=G["CLOTH_DK"])
    rings = mt.bridle(sc, J, G["LEATHER_DK"], G["IRON"])
    for e in (-1, 1):  # skulls hung off the saddle
        a0 = J["saddle"] + np.array([e * 3.0, 2.2, -1.6])
        skull(sc, a0 - np.array([0, 0, 0.9]), (e, -0.3, 0), (0, 0, 1), s=0.6, bone=G["BONE"], dark=G["BLACK"])
        sc.capsule(a0, a0 - np.array([0, 0, 0.5]), 0.08, None, G["LEATHER_DK"], k=0.02)
    skin = ORC_SKINS[seed % len(ORC_SKINS)]
    f = mt.rider(sc, J, skin, G["CLOTH"], G["LEATHER_DK"], iron=G["IRON"], build="heavy", nose=1.35, eye=ORC_EYE,
                 lean=0.1, twist=0.2, head_turn=-0.2, head_tilt=-0.15)
    f._seed, f._tc = seed, G["CLOTH"]
    f.torso(chest=False)
    sc.capsule(f.J["neck"] + (0, 0.15, -0.4), f.hp(0, 0.35, -1.3), 1.15 * min(f.m, 1.25), 0.95, skin, sharp=0.8,
               k=0.6)
    orc_kit(sc, f, flap=False)
    hc = unit((-0.2, 0.3, 1))
    grip_on(f, R, f.J["shoulderR"] + np.array([-1.4, 0.4, 4.4]), hc, (1, 0, 0), pole=(-1, 0.4, -0.3))
    hand = mt.rein_hand(f)
    orc_arms(sc, f, spikes=4)
    cleaver(sc, f.J["gripR"], hc, (0, -1, 0.2), L=4.4, W=1.5, ws=1.45, bloody=True, seed=seed)
    mt.reins(sc, rings, hand, G["LEATHER_DK"])
    orc_face(sc, f, hair="topknot", paint="claw", mouth="roar", tusk=1.2)
    return f




# ---------------------------------------------------------------- vehicles (no bases; front faces -Y, ground z = 0)
# Built like the lg_/sq_/rd_ vehicles in vehicles.py, at their drawing scale, then lifted by _mk (SCALE 1.7).
# Identity: blackened riveted iron with rusty scrap plates, a fanged jaw painted across every front, great ivory
# tusks and a spiked ram on the nose, the bone tusked skull on the flanks, oversized guns, smoking stacks.
from vehicles import (tyre, wheel_z, running_gear, track, slit, rivet_line, spike_row, rust_patches,
                      jerrycan, spare, body_box, slab, plate, fender, aim, ground_cut, _mk)
from vehicles import materials as v_materials
from characters2 import _beast_fig

OS = dict(body=G["IRON"], dark="#24221f", trim=G["RUST"], metal=G["IRON_LT"], glass=G["GLASS"], tyre="#1d1b19",
          accent=G["FIRE"], mark="#6e2a1a", light=G["GLOW"], spokes=False)
ZUP = np.array([0, 0, 1.0])
XV = np.array([1.0, 0, 0])
SMOKE = "#4a4744"


def ov_materials(sc):
    materials(sc)
    v_materials(sc, OS)


def emblem(sc, p, n, s=2.0, up=(0, 0, 1)):
    """The tusked skull on a vehicle face: probed in along -n from outside p."""
    n = unit(n)
    glyph(sc, onto(sc, np.asarray(p, float) + n * 3.0, n, reach=6.0), n, up, s=s)


def jaw(sc, c, lat, n, w, h, teeth=7):
    """A fanged jaw painted across a front plate: black mouth, ochre lips, bone teeth top and bottom."""
    lat, n = unit(lat), unit(n)
    up = np.cross(n, lat)
    up = up if up[2] >= 0 else -up
    c = np.asarray(c, float)
    sc.box(c + n * 0.04, (w, h, 0.1), 0.06, G["BLACK"], axes=(lat, up), k=0.03)
    for e in (-1, 1):
        sc.box(c + up * e * (h + 0.22) + n * 0.05, (w + 0.25, 0.26, 0.1), 0.06, OS["mark"], axes=(lat, up), k=0.03)
    xs = np.linspace(-w + 0.45, w - 0.45, teeth)
    dx = (xs[1] - xs[0]) / 2 if teeth > 1 else 0.0
    for x in xs:
        sc.capsule(c + lat * x + up * h + n * 0.14, c + lat * x + up * (h * 0.05) + n * 0.14, 0.34 * min(h, 1.2), 0.04,
                   G["BONE"], k=0.03, sharp=1.0)
        if x + dx < w - 0.3:
            sc.capsule(c + lat * (x + dx) - up * h + n * 0.14, c + lat * (x + dx) - up * (h * 0.1) + n * 0.14,
                       0.3 * min(h, 1.2), 0.04, G["BONE"], k=0.03, sharp=1.0)


def tusk_pair(sc, c, half, fwd=(0, -1, 0), s=1.0):
    """Two great ivory tusks bolted either side of the nose, curving forward and up."""
    c, fwd = np.asarray(c, float), unit(fwd)
    for e in (-1, 1):
        a0 = c + XV * e * half
        sc.cylinder(a0 - fwd * 0.2, fwd, 0.95 * s, 0.35, 0.1, G["IRON"], k=0.05)  # iron collar
        sc.chain([a0 - fwd * 0.5, a0 + fwd * 1.9 * s + XV * e * 0.5 * s - ZUP * 0.2 * s,
                  a0 + fwd * 3.3 * s + XV * e * 0.7 * s + ZUP * 1.4 * s, a0 + fwd * 3.6 * s + XV * e * 0.4 * s + ZUP * 3.0 * s],
                 [0.75 * s, 0.6 * s, 0.38 * s, 0.07], IVORY, k=0.06, sharp=1.0)


def stack(sc, base, h, r, seed=0, lean=(0, 0.15, 1)):
    """Exhaust stack with a lip, coughing a column of smoke."""
    base = np.asarray(base, float)
    d = unit(lean)
    top = base + d * h
    sc.capsule(base, top, r, r * 0.92, OS["dark"], k=0.05)
    sc.cylinder(top, d, r * 1.25, 0.18, 0.05, OS["metal"], k=0.03)
    sc.cylinder(top + d * 0.1, d, r * 0.7, 0.3, 0.03, None, op="s", k=0.02)
    rng = np.random.default_rng(seed)
    pts = [top + d * 0.4]
    for i in range(5):
        pts.append(pts[-1] + np.array([rng.uniform(-0.4, 0.4), 0.6 + rng.uniform(0, 0.5), 1.2]))
    sc.chain(pts, [r * f_ for f_ in (0.9, 1.3, 1.6, 1.8, 1.6, 1.2)], SMOKE, k=0.3, noise=(0.1, 3, 0))


def trophy_pole(sc, foot, h, seed=0, flag=True):
    """Iron pole with a skull on top and a ragged ochre flag bearing the emblem."""
    foot = np.asarray(foot, float)
    top = foot + ZUP * h
    sc.capsule(foot, top, 0.3, 0.26, G["IRON"], k=0.04)
    skull(sc, top + ZUP * 0.8, (0, -1, 0), ZUP, s=0.9, bone=G["BONE"], dark=G["BLACK"])
    if flag:
        c = top - ZUP * 2.4 + XV * 2.0
        sc.box(c, (1.9, 0.12, 1.6), 0.08, OS["mark"], axes=(XV, (0, 1, 0)), k=0.1, noise=(0.05, 4, 0))
        for i, x in enumerate((-1.2, 0.0, 1.2)):
            p = c + XV * x - ZUP * 1.5
            sc.capsule(p, p - ZUP * (0.9 + 0.4 * (i % 2)), 0.45, 0.06, OS["mark"], k=0.2)
        emblem(sc, c, (0, -1, 0), s=1.6)


def orc_tank_v(sc):
    """Orc battle tank: a blackened riveted hull hung with rusty scrap plates, a spiked dozer ram with a fanged jaw
    painted across it and two great ivory tusks, a boxy turret with a sawtooth crest carrying an enormous banded
    cannon and a twin big gun on a pintle, smoking stacks and a trophy pole."""
    S = OS
    ov_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.4, 3.4
    for x in (-8.8, 8.8):
        track(sc, x, -15.0, 15.5, r, w, S, n=6)
    hull_c = np.array([0, 0.3, 7.8])
    body_box(sc, hull_c, (7.2, 15.6, 2.7), 0.3, A, k=0.15, noise=(0.04, 3, 0))
    body_box(sc, hull_c + (0, -14.6, 0.4), (7.0, 3.6, 0.35), 0.2, A, slope=-0.55, k=0.15)
    top = hull_c[2] + 2.0
    for s in (-1, 1):
        body_box(sc, (s * 9.2, 0.3, 7.7), (2.5, 16.2, 0.22), 0.12, D, k=0.1)                        # fenders
        for i, y in enumerate(np.linspace(-11.0, 12.0, 5)):                                           # scrap plates
            plate(sc, (s * 7.35, y, 7.6), (2.3, 1.9), (s, 0, 0.05 * (i % 2)), S["trim"] if i % 2 else "#4a4743",
                  rivets=S["metal"], noise=(0.05, 4, 0))
        spike_row(sc, (s * 11.6, -14.0, 7.7), (s * 11.6, 14.0, 7.7), 8, (s, 0, 0.3), S["metal"], 1.6, 0.36)
        emblem(sc, (s * 7.6, -2.5, 7.6), (s, 0, 0), s=2.4)
        stack(sc, (s * 5.6, 13.6, top - 0.4), 6.5, 0.62, seed=3 + s)
    ram_n = unit((0, -1, 0.35))
    rc = np.array([0, -20.4, 3.4])
    sc.box(rc, (8.4, 0.6, 2.9), 0.2, D, axes=(XV, unit((0, 1, -0.35))), k=0.1, noise=(0.04, 4, 0))   # dozer ram
    for x in (-6.0, 6.0):
        sc.capsule((x, -20.0, 3.2), (x * 0.9, -14.5, 6.8), 0.55, 0.55, D, k=0.1)
    saw_teeth(sc, (-8.0, -20.2, 6.3), (8.0, -20.2, 6.3), (0, -1, 0), (0, 0, 1), 9, S["metal"], ln=0.9, r=0.38)
    jaw(sc, rc + ram_n * 0.62, XV, ram_n, 5.6, 1.25, teeth=9)
    spike_row(sc, (-7.0, -21.0, 1.0), (7.0, -21.0, 1.0), 6, (0, -1, -0.1), S["metal"], 1.6, 0.36)
    tusk_pair(sc, (0, -20.6, 3.6), 7.4, s=1.35)
    tc = np.array([0, 2.0, top + 2.6])
    body_box(sc, tc, (4.9, 5.6, 2.5), 0.4, A, k=0.2, noise=(0.04, 4, 0))                              # turret
    slab(sc, tc + (0, -5.6, -2.3), tc + (0, -7.2, 1.2), 4.6, 0.4, A, inset=1.4, k=0.15)              # sloped face
    saw_teeth(sc, tc + (0, -4.2, 2.4), tc + (0, 4.6, 2.4), (0, 0, 1), (0, 0, 1), 6, S["metal"], ln=1.0, r=0.4)
    for s in (-1, 1):
        rivet_line(sc, tc + (s * 4.95, -4.8, 1.8), tc + (s * 4.95, 4.8, 1.8), 9, S["metal"], r=0.18)
        rivet_line(sc, tc + (s * 4.95, -4.8, -1.8), tc + (s * 4.95, 4.8, -1.8), 9, S["metal"], r=0.18)
        emblem(sc, tc + (s * 5.0, 0.6, 0.0), (s, 0, 0), s=2.2)
    d = aim(0.45, 0.06)
    v = np.cross(d, ZUP)
    m = tc + d * 6.0 + ZUP * 0.2
    sc.box(m, (2.0, 1.0, 1.7), 0.35, D, axes=(v, d), k=0.12)                                         # mantlet
    sc.capsule(m, m + d * 13.0, 1.05, 0.95, S["metal"], k=0.05, sharp=1.0)                           # cannon
    for t in (3.0, 6.0, 9.0):
        sc.torus(m + d * t, d, 1.05, 0.24, colour=S["trim"], k=0.03)
    mb = m + d * 13.6
    sc.box(mb, (1.5, 1.2, 1.4), 0.15, D, axes=(v, d), k=0.05)                                         # muzzle brake
    for e in (-1, 1):
        sc.box(mb + v * e * 1.45, (0.2, 0.6, 0.7), 0.04, None, axes=(v, d), op="s", k=0.03)
    sc.cylinder(mb + d * 1.2, d, 0.6, 0.4, 0.03, None, op="s", k=0.02)
    saw_teeth(sc, mb - v * 1.3 + ZUP * 1.35, mb + v * 1.3 + ZUP * 1.35, d, (0, 0, 1), 4, S["metal"], ln=0.6, r=0.25)
    pin = tc + (2.6, 2.4, 2.5)
    gun = pin + ZUP * 3.2
    sc.capsule(pin, gun - ZUP * 0.6, 0.4, 0.35, D, k=0.05)
    heavy_gun(sc, gun, aim(0.2, 0.08), ZUP, ws=1.1)
    trophy_pole(sc, (-5.6, 14.6, top - 0.4), 11.0, seed=7)
    rust_patches(sc, hull_c + (0, 0, 2), 12, 18, 3)
    ground_cut(sc)
    return _beast_fig({"head": m + d * 3.0})


def orc_jeep_v(sc):
    """Orc war-buggy: an open riveted tub on fat tyres, a big engine bulging through the bonnet with stacks either
    side, a fanged grille, a spiked bumper with tusks, a spiked roll cage, a twin big gun on a post in the back,
    jerrycans and a spare."""
    S = OS
    ov_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.1, 2.6
    WY = (-10.5, 9.5)
    for x in (-6.7, 6.7):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S)
            fender(sc, (x, y, wheel_z(r)), r, w, D)
    running_gear(sc, 5.8, WY, wheel_z(r), 4.4, S)
    body_box(sc, (0, 1.0, 5.6), (5.0, 11.5, 1.8), 0.2, A, k=0.12, noise=(0.04, 3, 0))               # tub
    body_box(sc, (0, -9.6, 7.0), (4.4, 3.6, 1.3), 0.3, A, k=0.12)                                   # bonnet
    sc.box((0, -9.4, 9.0), (2.4, 2.4, 1.0), 0.2, D, k=0.08)                                          # engine block
    for y in np.linspace(-11.0, -7.8, 4):
        sc.box((0, y, 10.05), (2.0, 0.14, 0.12), 0.04, S["metal"], k=0.02)
    sc.box((0, -13.1, 7.0), (4.2, 0.25, 1.5), 0.1, D, k=0.06)                                        # grille plate
    jaw(sc, (0, -13.35, 7.0), XV, (0, -1, 0), 3.4, 0.9, teeth=6)
    sc.box((0, -14.0, 4.4), (6.4, 0.6, 0.9), 0.2, D, k=0.08)                                         # bumper
    spike_row(sc, (-5.6, -14.5, 4.4), (5.6, -14.5, 4.4), 5, (0, -1, 0.1), S["metal"], 1.8, 0.36)
    tusk_pair(sc, (0, -14.2, 4.6), 4.6, s=1.0)
    skull(sc, (0, -12.2, 9.0), (0, -1, 0), ZUP, s=0.9, bone=G["BONE"], dark=G["BLACK"])
    for s in (-1, 1):
        stack(sc, (s * 2.9, -8.6, 8.6), 3.6, 0.42, seed=10 + s, lean=(s * 0.15, 0.25, 1))
        emblem(sc, (s * 5.05, 1.5, 5.6), (s, 0, 0), s=2.0)
        rivet_line(sc, (s * 5.06, -8.5, 7.1), (s * 5.06, 12.0, 7.1), 12, S["metal"])
        sc.box((s * 2.3, -1.8, 7.6), (1.5, 1.4, 0.4), 0.3, G["LEATHER"], k=0.1)                     # seats
        sc.box((s * 2.3, -0.5, 8.8), (1.5, 0.35, 1.3), 0.3, G["LEATHER"], k=0.1)
        sc.capsule((s * 4.6, 2.6, 7.2), (s * 4.2, 2.6, 12.6), 0.3, None, S["metal"], k=0.05)         # roll cage
        sc.capsule((s * 4.6, -4.4, 7.2), (s * 4.2, 2.6, 12.6), 0.26, None, S["metal"], k=0.05)
        sc.capsule((s * 4.3, 2.6, 12.6), (s * 5.0, 2.9, 14.0), 0.3, 0.04, S["metal"], k=0.04, sharp=1.0)
    sc.capsule((-4.2, 2.6, 12.6), (4.2, 2.6, 12.6), 0.3, None, S["metal"], k=0.05)
    spike_row(sc, (-3.0, 2.6, 12.8), (3.0, 2.6, 12.8), 3, (0, 0, 1), S["metal"], 1.3, 0.3)
    post = np.array((-0.6, 6.6, 7.2))
    g = post + ZUP * 4.8
    sc.capsule(post, g - ZUP * 0.6, 0.42, 0.36, S["metal"], k=0.05)
    sc.cylinder(post + ZUP * 0.2, ZUP, 1.1, 0.2, 0.08, S["metal"], k=0.04)
    heavy_gun(sc, g, aim(0.6, 0.06), ZUP, ws=1.05)
    spare(sc, (-2.8, 12.85, 5.8), 2.4, 1.6, S)
    jerrycan(sc, (2.4, 13.2, 5.4), "#4a4a30")
    rust_patches(sc, (0, 0, 6), 11, 14, 12)
    ground_cut(sc)
    return _beast_fig({"head": g})


def orc_apc_v(sc):
    """Orc battle-wagon: a tall tracked box of riveted iron and rust, firing slits down the sides, a fanged jaw
    across the sloped nose over a spiked ram and tusks, a shielded big gun on the roof, a rear ramp, smoking
    stacks and a trophy pole with the warband's flag."""
    S = OS
    ov_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.0, 3.0
    for x in (-7.4, 7.4):
        track(sc, x, -14.0, 14.0, r, w, S, n=5)
    body_box(sc, (0, 1.0, 9.0), (6.6, 14.6, 3.8), 0.25, A, k=0.12, noise=(0.04, 3, 0))              # box hull
    sc.box((0, -15.6, 6.6), (6.5, 1.8, 2.2), 0.2, A, k=0.12)
    ga, gb = np.array((0, -18.0, 6.0)), np.array((0, -13.4, 12.8))
    gn = slab(sc, ga, gb, 6.6, 0.4, A, inset=3.0, k=0.12)
    jaw(sc, (ga + gb) / 2 + gn * 0.42, XV, gn, 4.8, 1.5, teeth=8)
    spike_row(sc, (-6.0, -18.6, 4.6), (6.0, -18.6, 4.6), 7, (0, -1, 0.1), S["metal"], 2.0, 0.4)
    sc.box((0, -18.4, 4.4), (6.8, 0.6, 0.9), 0.2, D, k=0.08)
    tusk_pair(sc, (0, -18.6, 4.6), 5.4, s=1.2)
    for s in (-1, 1):
        body_box(sc, (s * 9.0, 0.3, 6.2), (1.7, 15.0, 0.22), 0.12, D, k=0.1)                       # track guards
        spike_row(sc, (s * 10.6, -13.0, 6.2), (s * 10.6, 13.0, 6.2), 7, (s, 0, 0.25), S["metal"], 1.4, 0.32)
        for i, y in enumerate((-8.5, -1.0, 6.5)):
            plate(sc, (s * 6.7, y + 3.4, 8.0), (2.0, 2.4), (s, 0, 0), S["trim"] if i % 2 == 0 else "#4a4743",
                  rivets=S["metal"], noise=(0.05, 4, 0))
            slit(sc, (s * 6.75, y, 11.0), (s, 0, 0), 0.9, S)
        emblem(sc, (s * 6.7, -3.0, 7.2), (s, 0, 0), s=2.4)
        rivet_line(sc, (s * 6.7, -12.5, 12.4), (s * 6.7, 14.5, 12.4), 14, S["metal"], r=0.17)
        stack(sc, (s * 5.4, 14.0, 11.0), 5.0, 0.55, seed=20 + s)
    slab(sc, (0, 15.6, 3.0), (0, 15.8, 11.8), 5.0, 0.3, D, k=0.1)                                     # rear ramp
    rivet_line(sc, (-4.4, 16.2, 4.0), (-4.4, 16.2, 11.0), 6, S["metal"])
    rivet_line(sc, (4.4, 16.2, 4.0), (4.4, 16.2, 11.0), 6, S["metal"])
    cu = np.array((1.6, 1.0, 12.8))
    sc.cylinder(cu, ZUP, 2.0, 0.8, 0.2, D, k=0.08)                                                     # cupola
    d = aim(0.5, 0.06)
    v = np.cross(d, ZUP)
    g = cu + ZUP * 2.6
    sc.capsule(cu, g - ZUP * 0.6, 0.45, 0.4, S["metal"], k=0.05)
    heavy_gun(sc, g, d, ZUP, ws=1.15)
    sh = g + d * 1.6 - ZUP * 0.2
    sc.box(sh, (2.3, 0.18, 1.5), 0.08, S["trim"], axes=(v, d), k=0.05, noise=(0.04, 4, 0))           # gun shield
    saw_teeth(sc, sh - v * 2.0 + ZUP * 1.5, sh + v * 2.0 + ZUP * 1.5, -d, (0, 0, 1), 5, S["metal"], ln=0.7, r=0.25)
    trophy_pole(sc, (-4.8, 12.0, 12.6), 9.0, seed=5)
    rust_patches(sc, (0, 0, 9), 12, 18, 21)
    ground_cut(sc)
    return _beast_fig({"head": g})


def orc_car_v(sc):
    """Orc speed-wagon: an open frame on huge rear wheels, a monstrous supercharged engine up front with exhausts
    sweeping back past the single seat, a spiked wedge ram with a fanged jaw and tusks, a forward big gun bolted
    on the engine and a rear wing with the tusked skull on its end plates."""
    S = OS
    ov_materials(sc)
    A, D = S["body"], S["dark"]
    rf, rr = 2.6, 3.8
    zf, zr = wheel_z(rf), wheel_z(rr)
    for s in (-1, 1):
        tyre(sc, (s * 6.0, -10.0, zf), rf, 2.2, S)
        tyre(sc, (s * 6.8, 8.0, zr), rr, 3.2, S, treads=20)
        fender(sc, (s * 6.8, 8.0, zr), rr, 3.2, D)
        sc.capsule((s * 2.6, -12.5, 4.0), (s * 2.6, 12.0, 4.0), 0.6, 0.6, D, k=0.1)                # frame rails
    sc.capsule((-5.0, -10.0, zf), (5.0, -10.0, zf), 0.55, None, shade(S["metal"], 0.7), k=0.1)
    sc.capsule((-5.4, 8.0, zr), (5.4, 8.0, zr), 0.6, None, shade(S["metal"], 0.7), k=0.1)
    for y, z in ((-10.0, zf), (8.0, zr)):
        sc.box((0, y, 3.9), (2.9, 0.6, 0.5), 0.15, D, k=0.08)
        for s in (-1, 1):  # struts from the axle up into the frame rails
            sc.capsule((s * 2.6, y, z), (s * 2.6, y, 4.2), 0.55, None, D, k=0.1)
    body_box(sc, (0, 2.6, 5.4), (2.9, 5.0, 1.5), 0.3, A, k=0.12, noise=(0.04, 3, 0))                # seat tub
    sc.box((0, 3.4, 7.2), (1.6, 1.2, 0.5), 0.3, G["LEATHER"], k=0.1)
    sc.box((0, 4.6, 8.6), (1.6, 0.4, 1.5), 0.3, G["LEATHER"], k=0.1)
    ec = np.array((0, -6.2, 6.6))
    body_box(sc, ec, (2.8, 3.8, 2.2), 0.3, D, k=0.1, noise=(0.03, 4, 0))                             # engine
    for y in np.linspace(-9.0, -3.4, 6):
        sc.box((0, y, 8.85), (2.4, 0.16, 0.1), 0.04, S["metal"], k=0.02)
    sc.box(ec + (0, 0.6, 3.1), (1.6, 2.0, 0.9), 0.2, S["trim"], k=0.08)                             # supercharger
    sc.box(ec + (0, -0.8, 4.4), (1.2, 0.9, 0.6), 0.15, D, k=0.06)                                    # scoop
    saw_teeth(sc, ec + (-1.1, -1.75, 4.9), ec + (1.1, -1.75, 4.9), (0, -1, 0), (0, 0, 1), 4, S["metal"], ln=0.5, r=0.2)
    for s in (-1, 1):  # exhausts sweeping back
        for k_, z0 in enumerate((5.8, 7.2)):
            pts = [ec + (s * 2.7, -1.5 + k_, z0 - ec[2]), (s * 3.6, -1.0 + k_, z0 + 0.2), (s * 3.9, 6.0 + k_, z0 + 1.4),
                   (s * 3.9, 10.5 + k_, z0 + 4.4)]
            sc.chain([np.asarray(p, float) for p in pts], [0.42] * 4, S["dark"], k=0.1)
        stack(sc, (s * 3.9, 11.6, 10.6), 0.6, 0.45, seed=30 + s, lean=(0, 0.6, 1))
    nose = np.array([0, -13.6, 4.2])
    sc.box(nose, (3.6, 1.6, 1.5), 0.2, A, axes=(XV, unit((0, 1, 0.5))), k=0.1)                      # wedge ram
    jn = unit((0, -1, 0.9))
    jaw(sc, nose + jn * 1.0, XV, jn, 2.8, 0.75, teeth=6)
    spike_row(sc, (-3.0, -14.8, 3.2), (3.0, -14.8, 3.2), 4, (0, -1, 0), S["metal"], 1.8, 0.34)
    tusk_pair(sc, (0, -13.8, 3.6), 3.8, s=1.1)
    gun = ec + (1.4, -1.0, 4.2)
    sc.capsule(ec + (1.4, 0.0, 2.2), gun - ZUP * 0.6, 0.35, None, S["metal"], k=0.05)
    heavy_gun(sc, gun, (0, -1, 0.02), ZUP, ws=0.85)
    wc = np.array((0, 12.2, 11.4))
    sc.box(wc, (5.4, 1.6, 0.2), 0.1, S["trim"], axes=(XV, unit((0, 1, 0.15))), k=0.06, noise=(0.04, 4, 0))  # wing
    for s in (-1, 1):
        sc.capsule((s * 2.4, 9.5, 5.0), (s * 2.4, 12.0, 11.2), 0.3, None, D, k=0.05)
        sc.box((s * 5.5, 12.2, 10.6), (0.16, 1.8, 1.5), 0.08, D, k=0.05)
        emblem(sc, (s * 5.6, 12.2, 10.6), (s, 0, 0), s=1.5)
    sc.capsule((0, 6.0, 6.8), (0, 5.6, 11.8), 0.3, None, S["metal"], k=0.05)                      # roll hoop
    sc.capsule((-1.8, 5.6, 6.8), (0, 5.6, 11.8), 0.26, None, S["metal"], k=0.05)
    sc.capsule((1.8, 5.6, 6.8), (0, 5.6, 11.8), 0.26, None, S["metal"], k=0.05)
    skull(sc, (0, 5.6, 12.6), (0, -1, 0), ZUP, s=0.8, bone=G["BONE"], dark=G["BLACK"])
    rust_patches(sc, (0, 0, 6), 9, 10, 31)
    ground_cut(sc)
    return _beast_fig({"head": gun})


def orc_tanker_v(sc):
    """Orc fuel wagon: a rusty riveted tank on a six-wheel chassis, iron bands and the tusked skull on its flanks,
    an armoured cab with vision slits, a fanged grille, a spiked bumper and tusks, and a big burner on the cab roof
    fed straight from the tank, its pilot flame lit."""
    S = OS
    ov_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.2, 2.6
    WY = (-15.5, 8.5, 14.0)
    for x in (-7.0, 7.0):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S)
    running_gear(sc, 6.0, WY, wheel_z(r), 4.6, S)
    sc.box((0, -2.0, 4.6), (4.4, 20.5, 0.6), 0.2, D, k=0.1)                                            # chassis
    tc = np.array((0, 6.2, 10.6))
    sc.capsule(tc - (0, 9.2, 0), tc + (0, 9.2, 0), 4.5, None, S["trim"], k=0.1, noise=(0.04, 4, 0))   # tank
    for y in (-6.0, 0.0, 6.0):
        sc.torus(tc + (0, y, 0), (0, 1, 0), 4.55, 0.3, colour=A, k=0.04)
    for s in (-1, 1):
        rivet_line(sc, tc + (s * 4.5, -8.0, -1.8), tc + (s * 4.5, 8.0, -1.8), 14, S["metal"])
        emblem(sc, tc + (s * 4.5, 3.0, 0.6), (s, 0, 0), s=2.8)
    for y in (-2.0, 3.0, 9.0, 14.6):
        sc.box((0, y, 5.6), (4.4, 0.5, 1.2), 0.1, D, k=0.08)                                           # cradles
    saw_teeth(sc, tc + (0, -8.0, 4.4), tc + (0, 8.0, 4.4), (0, 0, 1), (0, 0, 1), 8, S["metal"], ln=0.9, r=0.35)
    sc.cylinder(tc + (0, -4.0, 4.4), ZUP, 1.0, 0.3, 0.1, D, k=0.05)                                    # filler cap
    cab = np.array((0, -13.6, 9.8))
    sc.box((0, -14.5, 5.6), (4.6, 5.5, 0.6), 0.1, D, k=0.08)
    body_box(sc, cab, (5.0, 2.8, 3.6), 0.25, A, k=0.12, noise=(0.04, 3, 0))                           # cab
    body_box(sc, (0, -19.8, 7.6), (3.8, 3.6, 1.6), 0.3, A, k=0.12)                                    # bonnet
    sc.box((0, -23.5, 7.4), (3.4, 0.25, 1.5), 0.08, D, k=0.05)
    jaw(sc, (0, -23.75, 7.4), XV, (0, -1, 0), 3.0, 0.95, teeth=6)
    sc.box((0, -24.0, 5.2), (6.0, 0.6, 0.8), 0.15, D, k=0.06)                                          # bumper
    spike_row(sc, (-5.2, -24.5, 5.2), (5.2, -24.5, 5.2), 5, (0, -1, 0.1), S["metal"], 1.8, 0.36)
    tusk_pair(sc, (0, -24.2, 5.4), 4.4, s=1.1)
    for s in (-1, 1):
        sc.box((s * 6.0, -17.5, 7.2), (2.4, 5.4, 0.2), 0.08, A, k=0.08)                                # fenders
        slit(sc, (s * 5.05, -13.6, 11.2), (s, 0, 0), 1.2, S)
        rivet_line(sc, cab + (s * 5.05, -2.4, -2.8), cab + (s * 5.05, 2.4, -2.8), 5, S["metal"])
        stack(sc, (s * 4.2, -10.0, 4.8), 11.0, 0.5, seed=40 + s)
    slit(sc, cab + (0, -2.85, 1.6), (0, -1, 0), 3.0, S)
    P0 = cab + (1.4, -0.6, 4.6)
    sc.capsule(cab + (1.4, 0.0, 3.4), P0 - ZUP * 0.8, 0.45, None, S["metal"], k=0.05)
    burner(sc, P0, (0, -1, 0.06), ZUP, ws=1.4)
    sc.chain([tc + (2.4, -8.6, 3.0), tc + (3.0, -10.6, 3.6), P0 + (0.6, 1.8, 0.4), P0 + (0, 1.45, 0.14)],
             [0.36] * 4, G["BLACK"], k=0.15)  # fuel hose from the tank to the burner
    spare(sc, (0, -10.3, 9.0), 2.6, 1.6, S)
    rust_patches(sc, (0, -2, 9), 16, 20, 15, zmin=4.0)
    ground_cut(sc)
    return _beast_fig({"head": np.array((0, -23.8, 7.6))})


ORC_VEHICLES = {"orc_tank": _mk(orc_tank_v), "orc_jeep": _mk(orc_jeep_v), "orc_apc": _mk(orc_apc_v),
                "orc_car": _mk(orc_car_v), "orc_tanker": _mk(orc_tanker_v)}


GREENSKINS = {
    "orc_officer": orc_officer, "orc_sergeant": orc_sergeant, "orc_rifleman": orc_rifleman,
    "orc_kneeling": orc_kneeling, "orc_gunner": orc_gunner, "orc_shotgunner": orc_shotgunner,
    "orc_sword_pistol": orc_sword_pistol, "orc_radio": orc_radio, "orc_scout": orc_scout, "orc_medic": orc_medic,
    "orc_sniper": orc_sniper, "orc_ghillie": orc_ghillie, "orc_grenadier": orc_grenadier,
    "orc_cursed_blade": orc_cursed_blade, "orc_psycho": orc_psycho, "orc_hypnotist": orc_hypnotist,
    "orc_chaplain": orc_chaplain, "orc_bard": orc_bard, "orc_druid": orc_druid, "orc_martial": orc_martial,
    "orc_bearer": orc_bearer, "orc_flamer": orc_flamer, "orc_emplacement": orc_emplacement,
    "orc_engineer": orc_engineer, "orc_cavalry": orc_cavalry, "orc_arcanist": orc_arcanist,
}
GREENSKINS.update(ORC_VEHICLES)
