"""Embedded war correspondents: a civilian journalist with each army, in that army's issued helmet and body armour,
marked PRESS front and back, with a lanyard press card, a notepad, camera gear, and a weapon carried but not in use.

sq_reporter: with the sci-fi squad. Kneeling behind a broken barrier, doing a piece to camera for her press drone
(on a clear flight stand), mic up to her mouth and the drone's controller in her other hand; a carbine slung muzzle
down across her back.
ma_reporter: with the marines. Striding along, head down, scribbling in a reporter's notebook; a camera with a
long lens swings from a strap at his hip and a pistol sits in a drop-leg holster.
Read NOTES.md first."""
import numpy as np

from body import Figure, R, L, sgn, flight_stand
from scene import unit
import squad as sq
import marines as mr

PALE, INK = "#e6e3da", "#1b1d22"  # the press marking: pale panels, near-black raised letters (kept by every scheme)
CARD_PHOTO, LANYARD = "#6a6e78", "#2a63a8"

# block capitals in a 0.62 x 1 cell: bars from (x, y) to (x, y)
_P = [((0, 0), (0, 1)), ((0, 1), (0.62, 1)), ((0.62, 1), (0.62, 0.5)), ((0, 0.5), (0.62, 0.5))]
FONT = {"P": _P, "R": _P + [((0.28, 0.5), (0.62, 0))],
        "E": [((0, 0), (0, 1)), ((0, 1), (0.62, 1)), ((0, 0.5), (0.5, 0.5)), ((0, 0), (0.62, 0))],
        "S": [((0.62, 1), (0, 1)), ((0, 1), (0, 0.5)), ((0, 0.5), (0.62, 0.5)), ((0.62, 0.5), (0.62, 0)),
              ((0.62, 0), (0, 0))]}


def press_letters(sc, c, out, u, h, colour=INK, w=None, relief=0.18, text="PRESS", gap=0.22):
    """Raised block letters centred on c, read by a viewer looking along -out with u to their right. Each bar is
    probed onto the surface under it, so the lettering follows a curved plate or tabard."""
    out = unit(out)
    u = unit(np.asarray(u, float) - out * np.dot(u, out))
    v = np.cross(out, u)
    w = w or 0.26 * h  # bars fat enough to survive the 0.1 mm mesh and its vertex colours
    W = (len(text) * 0.62 + (len(text) - 1) * gap) * h
    with sc.dense(2.5), sc.detail(0.04):
        for i, ch in enumerate(text):
            x0 = -W / 2 + i * (0.62 + gap) * h
            for p, q in FONT[ch]:
                p, q = np.array(p, float), np.array(q, float)
                m = (p + q) / 2
                e = unit(u * (q - p)[0] + v * (q - p)[1])
                o = c + u * (x0 + m[0] * h) + v * ((m[1] - 0.5) * h) + out * 0.6
                s = sc.surface(o, -out, reach=1.6)
                if s is None:
                    continue
                half = (np.linalg.norm(q - p) * h / 2 + w / 2, w / 2, relief / 2 + 0.06)
                sc.box(s + out * (relief / 2 - 0.06), half, 0.03, colour, axes=(e, np.cross(out, e)), k=0.02,
                       sharp=1.0, mat="matte")


def torso_axes(f, z):
    """Right-to-left, up and forward unit vectors of the (twisted, leaning) torso at height z."""
    ex = unit(f.t(1, 0, z) - f.t(0, 0, z))
    ez = unit(f.t(0, 0, z + 1) - f.t(0, 0, z))
    ez = unit(ez - ex * np.dot(ez, ex))
    return ex, ez, np.cross(ex, ez)


def press_card(sc, f, card_at, fw, ex, ez, neck_z=24.2):
    """A press card on a bright lanyard round the neck, the card lying flat on the chest at card_at."""
    with sc.detail(0.06):
        top = card_at + ez * 0.45
        for s_ in (-1, 1):
            pts = [f.t(s_ * 0.95, 0.35, neck_z + 0.35)]
            for t in (0.35, 0.7):
                o = pts[0] + (top + ex * s_ * 0.18 - pts[0]) * t
                q = sc.surface(o + fw * 3, -fw, reach=5)
                pts.append(q + fw * 0.04 if q is not None else o)
            pts.append(top + ex * s_ * 0.18)
            sc.chain(pts, [0.1] * len(pts), LANYARD, k=0.05, sharp=1.0)
        sc.box(card_at, (0.42, 0.56, 0.07), 0.04, PALE, axes=(ex, ez), k=0.04, sharp=1.0)
        sc.box(card_at + ez * 0.12 + fw * 0.07, (0.17, 0.2, 0.02), 0.02, CARD_PHOTO, axes=(ex, ez), k=0.01, sharp=1.0)
        for z_ in (-0.22, -0.36):  # name lines
            sc.box(card_at + ez * z_ + fw * 0.07, (0.3, 0.035, 0.02), 0.01, INK, axes=(ex, ez), k=0.01, sharp=1.0)
        sc.box(card_at + ez * 0.47 + fw * 0.03, (0.14, 0.06, 0.06), 0.02, sq.P["GUN_LT"], axes=(ex, ez), k=0.01)


# ---------------------------------------------------------------- the squad's correspondent
SQ_SKIN, SQ_HAIR = "#a8764e", "#1c120c"
SQ_TROUSERS, SQ_JACKET, SQ_BOOTS = "#5e5a50", "#7f735e", "#3a2e24"
KNEEL_L = (((-1.7, -1.9, 3.9), (-1.7, 3.4, 4.2), (0, 1, -0.2)), ((1.9, -4.6, 9.4), (2.1, -4.9, 4.1), (0.2, -1, 0)))


def _barrier(sc):
    """A broken slab of concrete barrier ahead and to her left, rebar poking from the snapped end."""
    with sc.part("base"):
        a = 0.25
        ax = (np.array([np.cos(a), np.sin(a), 0.0]), np.array([-np.sin(a), np.cos(a), 0.0]))
        c = np.array([2.6, -7.3, 5.6])
        D = "#5a5650"  # the squad base's debris grey, so schemes repaint it with the ground
        sc.box(c, (3.0, 0.85, 2.7), 0.25, D, axes=ax, k=0.1, noise=(0.05, 3, 0))
        sc.box(c + ax[0] * 0.2 + (0, 0, -2.2), (3.3, 1.35, 0.6), 0.25, D, axes=ax, k=0.2)  # the wide foot
        sc.sphere(c + ax[0] * 3.1 + (0, 0, 2.4), 1.5, None, op="s", k=0.3)                  # snapped corner
        for dz, dy in ((1.2, -0.3), (0.3, 0.35)):
            b = c + ax[0] * 2.4 + ax[1] * dy + (0, 0, dz)
            sc.capsule(b, b + ax[0] * 1.6 + (0, 0, 0.5 + dz * 0.3), 0.12, None, "#6a4a32", k=0.03, mat="metal")
        sc.box(np.array([-1.5, -7.6, 3.3]), (0.7, 0.5, 0.35), 0.15, D, axes=ax, k=0.1)       # a loose chunk


def _drone(sc, c, look):
    """A small press quadcopter facing `look`, on a clear flight stand: dark body with a pale PRESS band, a gimbal
    camera with a cyan lens, rotors in guard rings."""
    look = unit(np.asarray(look, float) * (1, 1, 0))
    side = np.cross((0, 0, 1), look)
    G, AD = sq.P["GUN"], sq.P["ARMOR_DK"]
    flight_stand(sc, c - (0, 0, 0.1))
    with sc.scaled(1.35, pivot=c):
        _drone_body(sc, c, look, side)


def _drone_body(sc, c, look, side):
    G, AD = sq.P["GUN"], sq.P["ARMOR_DK"]
    sc.box(c, (0.85, 0.65, 0.32), 0.2, AD, axes=(side, look), k=0.1, sharp=0.97)
    sc.box(c + (0, 0, 0.05), (0.87, 0.2, 0.3), 0.06, PALE, axes=(side, look), k=0.03, sharp=1.0)  # press band
    for sx in (-1, 1):
        for sy in (-1, 1):
            r = c + side * sx * 1.55 + look * sy * 1.2 + (0, 0, 0.2)
            sc.capsule(c + side * sx * 0.5 + look * sy * 0.4, r, 0.14, 0.12, G, k=0.05)
            sc.cylinder(r, (0, 0, 1), 0.22, 0.12, 0.05, G, k=0.04)
            sc.torus(r + (0, 0, 0.05), (0, 0, 1), 0.78, 0.1, colour=AD, k=0.04)
            sc.capsule(r + side * 0.05 + (0, 0, 0.05), r + side * 0.7 + (0, 0, 0.05), 0.11, None, G, k=0.03)
            sc.capsule(r - side * 0.05 + (0, 0, 0.05), r - side * 0.7 + (0, 0, 0.05), 0.11, None, G, k=0.03)
    g = c + look * 0.75 - (0, 0, 0.45)
    sc.sphere(g, 0.42, G, k=0.08)                                                          # gimbal ball
    sc.cylinder(g + look * 0.35, look, 0.25, 0.1, 0.04, sq.P["LENS"], k=0.02, mat="glow")
    sc.sphere(c - look * 0.75 + (0, 0, 0.3), 0.1, "#ff4a3a", k=0.01, mat="glow")              # recording light


def _open_helmet(sc, f):
    """The squad's helmet shell in navy, its face cut open, the dark visor pushed up onto the brow, a pale press
    band round it."""
    A, AD, P = sq.P["ARMOR"], sq.P["ARMOR_DK"], sq.P
    hp, hc = f.hp, f.J["head"]
    hf, hu = unit(hp(0, -1, 0) - hc), unit(hp(0, 0, 1) - hc)
    face = unit(hf * 0.8 - hu * 0.6)
    with sc.dense(1.6):
        sc.ellipsoid(hp(0, 0.2, 0.4), (1.95, 2.15, 2.0), A, k=0.2, sharp=0.95, clip=(-hu, hp(0, 0, -0.95)),
                     clip2=(face, hp(0, -1.35, 0.75)), clipk=0.08)
        sc.ellipsoid(hp(0, 0.95, -1.05), (1.65, 1.05, 0.85), A, k=0.3, sharp=0.95)
        with sc.detail(0.08):  # the visor, raised
            sc.ellipsoid(hp(0, 0.05, 1.05), (2.08, 2.3, 0.42), P["VISOR"], k=0.04, sharp=1.0,
                         clip=(-hf, hp(0, -0.6, 0)), clipk=0.05)
        for sx in (-1, 1):
            sc.cylinder(hp(sx * 1.92, 0.15, -0.1), hp(sx, 0, 0) - hc, 0.52, 0.12, 0.1, AD, k=0.06)
            sc.capsule(hp(sx * 1.75, 0.0, -0.4), hp(sx * 0.8, -0.7, -1.9), 0.08, None, AD, k=0.02)  # chin strap
        sc.capsule(hp(-1.3, 0.6, 1.75), hp(1.3, 0.6, 1.75), 0.15, None, AD, k=0.1, sharp=0.95)  # crest rail
        for sx in (-1, 1):  # pale press patches on both sides of the shell and one on the back
            n = unit(hp(sx, 0.35, 0.3) - hc)
            q = sc.surface(hc + n * 4, -n, reach=4)
            if q is not None:
                sc.box(q - n * 0.03, (0.55, 0.32, 0.08), 0.05, PALE, axes=(np.cross(hu, n), hu), k=0.05, sharp=1.0)
        n = unit(hp(0, 1, 0.7) - hc)
        q = sc.surface(hc + n * 4, -n, reach=4)
        if q is not None:
            sc.box(q, (0.8, 0.45, 0.1), 0.06, PALE, axes=(np.cross(n, hu), hu), k=0.04, sharp=1.0)
        q = sc.surface(hp(-1.55, 0.1, 1.0) + (hp(-1, 0, 0) - hc) * 3, hc - hp(-1, 0, 0), reach=4)
        if q is not None:  # helmet lamp on the right
            n = unit(hp(-1, 0, 0) - hc)
            sc.cylinder(q + n * 0.15, hf, 0.25, 0.3, 0.06, P["GUN"], k=0.04)
            sc.cylinder(q + n * 0.15 + hf * 0.32, hf, 0.17, 0.02, 0.02, P["LAMP"], k=0.02, mat="glow")


def sq_reporter(sc):
    """Embedded with the squad: kneeling behind a broken barrier, turned to her press drone, giving her report
    into a hand mic, the drone's controller in her right hand. Civilian field jacket and cargo trousers under
    an issued navy plate carrier and open-faced helmet; PRESS front and back; a carbine slung muzzle down across
    her back."""
    sq.materials(sc)
    sc.material("matte", PALE, INK, SQ_TROUSERS, SQ_JACKET, LANYARD, CARD_PHOTO)
    sc.material("leather", SQ_BOOTS)
    sq.squad_base(sc, 41, rocks=[(-5.5, 6.0, 1.3, 1.0, 0.5)])
    _barrier(sc)
    f = Figure(sc, SQ_SKIN, build="avg", female=True, drop=sq.KNEEL_DROP, lean=0.12, twist=-0.4,
               head_turn=-0.3, head_tilt=0.05, eye="#2a1a12")
    for side, (kn, an, ft) in zip((R, L), KNEEL_L):
        f.leg(side, kn, an, foot=ft)
    sc.ellipsoid(np.array(KNEEL_L[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), SQ_TROUSERS, k=0.4)  # shin on the ground
    f.trousers(SQ_TROUSERS, thick=0.26)
    f.boots(SQ_BOOTS, height=0.4)
    f.torso(colour=SQ_JACKET, chest=False)
    f.shirt(SQ_JACKET, thick=0.24)

    A, AD, G = sq.P["ARMOR"], sq.P["ARMOR_DK"], sq.P["GUN"]
    # plate carrier: flat front and back plates, shoulder straps, a cummerbund with pouches
    ex, ez, fw = torso_axes(f, 21.6)
    zc = 21.4
    q = sc.surface(f.t(0, -6, zc), fw * -1, reach=8)
    cf = q + fw * 0.12
    sc.box(cf, (2.05, 2.0, 0.38), 0.3, A, axes=(ex, ez), k=0.08, sharp=0.97)
    q = sc.surface(f.t(0, 6, zc), fw, reach=8)
    cb = q - fw * 0.12
    sc.box(cb, (2.0, 2.0, 0.38), 0.3, A, axes=(ex, ez), k=0.08, sharp=0.97)
    for s_ in (-1, 1):
        sh = f.J["shoulder" + (L if s_ > 0 else R)]
        top = sh - ex * s_ * 1.5 + ez * 0.75
        sc.chain([cf + ex * s_ * 1.2 + ez * 1.85, top, cb + ex * s_ * 1.2 + ez * 1.85], [0.32, 0.36, 0.32], AD, k=0.1,
                 sharp=0.97)
    cz = f.t(0, 0.1, 19.0)
    sc.torus(cz, ez, 2.25, 0.42, Rv=1.75, colour=AD, k=0.15, sharp=0.97)
    for x in (-1.7, 1.7, 2.3):
        p_ = sc.surface(cz + ex * x - fw * 0.1 + fw * 4, -fw, reach=5)
        if p_ is not None:
            sc.box(p_ + fw * 0.25, (0.42, 0.55, 0.3), 0.12, AD, axes=(ex, ez), k=0.08)
    pad = sc.surface(cz + ex * 1.7 + fw * 4, -fw, reach=5)  # her notepad and pencil stuffed in the left pouch
    if pad is not None:
        sc.box(pad + fw * 0.25 + ez * 0.65, (0.32, 0.45, 0.07), 0.04, PALE, axes=(ex, ez), k=0.03, sharp=1.0)
        sc.capsule(pad + fw * 0.35 + ez * 0.4 + ex * 0.25, pad + fw * 0.35 + ez * 1.35 + ex * 0.3, 0.07, None, "#c89a3a",
                   k=0.02)
    # PRESS: a pale patch on each plate, raised letters on it
    pf = cf + fw * 0.38 - ez * 0.7
    pb = cb - fw * 0.38 + ez * 0.8
    with sc.dense(2.0), sc.detail(0.05):
        sc.box(pf, (1.98, 0.72, 0.1), 0.08, PALE, axes=(ex, ez), k=0.04, sharp=1.0)
        sc.box(pb, (1.95, 0.72, 0.1), 0.08, PALE, axes=(ex, ez), k=0.04, sharp=1.0)
    press_letters(sc, pf, fw, ex, 0.92)
    press_letters(sc, pb, -fw, -ex, 0.92)
    press_card(sc, f, cf + fw * 0.45 + ez * 1.15 + ex * 0.85, fw, ex, ez)

    hp, hc = f.hp, f.J["head"]
    mouth = hp(0, -1.95, -1.15)
    g = hp(0.35, -3.0, -2.6)  # mic in the left fist, head up at the chin
    d = unit(mouth - g)
    mr.grip_on(f, L, g, -d, (-1, 0.2, 0), pole=(1, -0.3, -1))
    ex, ez, fw = torso_axes(f, 20.0)
    gr = f.t(-0.6, -3.7, 18.4)  # the controller at her belly
    sq.place_hand(f, R, gr, unit(ex * 0.9 + fw * 0.2), ez, pole=(-1, 0.4, -0.6))
    for sd in (R, L):
        f.sleeve(sd, SQ_JACKET, thick=0.24, to=0.9, cuff=SQ_JACKET)

    # the slung carbine, muzzle down from her left shoulder to her right hip, its grip against the back plate
    du = unit(-ex * 0.55 - ez)
    P0 = cb - fw * 1.0 + ex * 0.2 - ez * 0.3
    sq.gun(sc, P0, du, -fw, "carbine")
    sgrip = P0 - unit(-fw - du * np.dot(-fw, du) - du * 0.25) * 0.85
    S = sq.GUN_SCALE["carbine"]
    butt = sgrip + (P0 - du * 3.3 - sgrip) * S
    muz = sgrip + (P0 + du * 4.6 - sgrip) * S
    sc.chain([butt, f.J["shoulderL"] + ez * 0.9 - fw * 0.2, cf + ex * 1.6 + ez * 1.6 + fw * 0.2], [0.13] * 3, AD,
             k=0.05)  # sling over the left shoulder
    sc.capsule(muz - du * 1.5 + fw * 0.1, cb - ex * 1.9 - ez * 1.6 - fw * 0.2, 0.13, None, AD, k=0.05)

    # mic: shaft through the fist, foam head at the mouth, pale press flag
    sc.capsule(g - d * 0.7, g + d * 1.0, 0.17, 0.2, G, k=0.04)
    sc.sphere(g + d * 1.45, 0.45, "#2c2e33", k=0.08, noise=(0.03, 9, 0))
    sc.box(g + d * 0.75, (0.33, 0.33, 0.3), 0.05, PALE, axes=(ex, d), k=0.03, sharp=1.0)
    # drone controller: a slab with stub antennae and a lit screen
    gc = f.J["gripR"] + ex * 0.75 + ez * 0.1
    sc.box(gc, (0.95, 0.55, 0.16), 0.12, G, axes=(ex, unit(fw + ez * 0.6)), k=0.06)
    sc.box(gc + unit(ez - fw * 0.6) * 0.15, (0.55, 0.38, 0.05), 0.03, sq.P["LENS"], axes=(ex, unit(fw + ez * 0.6)),
           k=0.02, mat="glow")
    for sx in (-0.7, 0.7):
        sc.capsule(gc + ex * sx + fw * 0.3, gc + ex * sx * 1.1 + fw * 0.55 + ez * 0.9, 0.1, None, G, k=0.03)

    sq.bare_head(sc, f, SQ_SKIN, SQ_HAIR, "braid")
    _open_helmet(sc, f)
    _drone(sc, np.array([-4.6, -6.0, 20.2]), hc - np.array([-4.6, -6.0, 20.2]))
    return f


# ---------------------------------------------------------------- the marines' correspondent
MR_SKIN, MR_HAIR = "#e0b48e", "#7a6a5a"
MR_CHINOS, MR_SHIRT, MR_BOOTS, MR_BELT, STRAP = "#8f7f5c", "#5b6f8c", "#4a3424", "#3e2c1e", "#1d1d1f"
NOTE_INK = "#2c3a6a"


def ma_reporter(sc):
    """Embedded with the marines: striding along with the column, head down, scribbling in a reporter's notebook.
    Chambray shirt with rolled sleeves and chinos under the marines' issued composite armour and a camo-covered
    steel pot with a pale press band; a PRESS tabard front and back, a camera with a long lens and a shotgun mic
    swinging on a strap at the hip, a pistol in a drop-leg holster."""
    mr.materials(sc)
    sc.material("matte", PALE, INK, MR_CHINOS, MR_SHIRT, LANYARD, CARD_PHOTO, NOTE_INK)
    sc.material("leather", MR_BOOTS, MR_BELT, STRAP)
    mr.marine_base(sc, 31)
    f = Figure(sc, MR_SKIN, build="avg", drop=1.1, lean=0.16, twist=0.18, head_turn=0.05, head_tilt=0.22,
               eye="#3a4a5a")
    f._seed = 31
    for side, (kn, an, ft) in zip((R, L), mr.STRIDE):
        f.leg(side, kn, an, foot=ft)
    f.trousers(MR_CHINOS, thick=0.24)
    f.boots(MR_BOOTS, height=0.32)
    f.torso(chest=False)
    f.shirt(MR_SHIRT, thick=0.22)

    ex, ez, fw = torso_axes(f, 21.0)
    # notebook in the left hand, tilted up to his eyes; pen in the right, its tip on the page
    nb = f.t(0.7, -4.3, 19.6)
    nn = unit(ez * 0.75 - fw * 0.65)        # the page faces up and back toward his face
    nup = unit(np.cross(nn, ex))           # the notebook's top edge, away from him
    sq.place_hand(f, L, nb - nn * 0.55 + ex * 0.35, unit(-ex + nup * 0.2), nn, "relaxed", pole=(1, 0.4, -1))
    tip = nb + nn * 0.14 + ex * -0.15 + nup * 0.1
    pd = unit(nn * 1.0 - ex * 0.45 - nup * 0.35)  # pen leaning back toward his right hand
    g = tip + pd * 1.05
    mr.grip_on(f, R, g, pd, unit(ex - pd * 0.2), pole=(-1, 0.3, -0.8), style="grip")
    for sd in (R, L):
        f.sleeve(sd, MR_SHIRT, thick=0.2, to=0.55, cuff=MR_SHIRT)

    mr.armour(sc, f, knees=False, elbows=False, collar=True, hips=False, vambraces=False)
    c = f.belt(17.4, MR_BELT, mr.M["GUN_LT"], thick=0.36)

    # tabard: a pale cloth cap over the chest plate and one over the back plate, tied at the shoulders
    ch = f.J["chest"]
    for o in (1, -1):
        n = fw * o
        q = sc.surface(ch + n * 2.9, -n, reach=3)  # the plate's crown: the tabard stands 0.2 proud of it
        cc = (q if q is not None else ch + n * 2.2) - n * 2.35 - ez * 0.15
        sc.ellipsoid(cc, (3.2, 2.55, 3.0), PALE, axes=(ex, ez), k=0.06, sharp=0.99,
                     clip=(-n, cc + n * 1.25), clip2=(ez, cc + ez * 1.95), clipk=0.05)
        for s_ in (-1, 1):
            sh = f.J["shoulder" + (L if s_ > 0 else R)]
            sc.capsule(cc + n * 1.7 + ex * s_ * 1.5 + ez * 1.75, sh - ex * s_ * 1.0 + ez * 0.95, 0.2, None, PALE,
                       k=0.08, sharp=0.99)
    q = sc.surface(ch + fw * 2.9 - ez * 0.55, -fw, reach=3)
    if q is not None:
        press_letters(sc, q, fw, ex, 0.95)
    q = sc.surface(ch - fw * 2.9 + ez * 0.2, fw, reach=3)
    if q is not None:
        press_letters(sc, q, -fw, -ex, 0.95)
    q = sc.surface(ch + fw * 2.9 + ez * 1.25 + ex * 1.05, -fw, reach=3)
    if q is not None:
        press_card(sc, f, q + fw * 0.08, fw, ex, ez)

    # the notebook and pen
    with sc.detail(0.06):
        sc.box(nb, (0.8, 1.05, 0.14), 0.05, PALE, axes=(ex, nup), k=0.03, sharp=1.0)
        sc.box(nb - nn * 0.16, (0.82, 1.07, 0.04), 0.03, "#7a3a2a", axes=(ex, nup), k=0.02, sharp=1.0)  # card back
        for i in range(4):  # spiral binding along the top
            sc.torus(nb + nup * 1.06 + ex * (-0.55 + 0.37 * i), ex, 0.1, 0.05, colour=mr.M["GUN_LT"], k=0.01)
        for z_ in (0.45, 0.2, -0.05, -0.3):  # lines of notes
            sc.box(nb + nn * 0.14 + nup * z_ + ex * 0.05, (0.55 - 0.15 * (z_ < 0), 0.04, 0.02), 0.01, NOTE_INK,
                   axes=(ex, nup), k=0.01, sharp=1.0)
    sc.capsule(tip, tip + pd * 2.1, 0.08, 0.12, "#202024", k=0.02)

    # camera on a strap over the right shoulder, swinging at the right hip: body, grip, long lens, shotgun mic
    cam = f.t(-2.75, -0.7, 17.3)
    cd = unit(fw * 0.9 - ez * 0.45)
    cx = unit(np.cross(cd, (0, 0, 1)))
    G, GL = mr.M["GUN"], mr.M["GUN_LT"]
    with sc.scaled(1.3, pivot=cam - cx * 0.3):  # heroic size, scaled about its side against the hip
        sc.box(cam, (0.5, 0.55, 0.7), 0.15, G, axes=(cx, cd), k=0.06)
        sc.box(cam + cd * 0.1 - cx * 0.45 - (0, 0, 0.1), (0.2, 0.4, 0.55), 0.12, G, axes=(cx, cd), k=0.05)
        sc.cylinder(cam + cd * 1.3, cd, 0.5, 0.85, 0.08, G, k=0.05)
        sc.torus(cam + cd * 1.0, cd, 0.5, 0.08, colour=GL, k=0.02)
        sc.cylinder(cam + cd * 2.2, cd, 0.56, 0.1, 0.05, G, k=0.04)
        sc.cylinder(cam + cd * 2.26, cd, 0.4, 0.06, 0.03, mr.M["BOOT"], k=0.02)
        sc.capsule(cam + (0, 0, 0.85) - cd * 0.1, cam + (0, 0, 0.85) + cd * 1.5, 0.15, None, GL, k=0.03)  # shotgun mic
        sc.capsule(cam + (0, 0, 0.55), cam + (0, 0, 0.8), 0.1, None, G, k=0.02)
        sc.sphere(cam - cd * 0.55 + (0, 0, 0.45), 0.1, mr.M["LENS"], k=0.01, mat="glow")
    shR = f.J["shoulderR"]
    sc.chain([cam + cx * -0.3 + (0, 0, 0.6), f.t(-2.3, -1.5, 21.0), shR + ez * 0.95 + ex * 0.5,
              f.t(-2.0, 2.3, 21.0), cam - cd * 0.4 + (0, 0, 0.6)], [0.13] * 5, STRAP, k=0.08)

    # pistol in a drop-leg holster on the left thigh, butt back and up
    hip, kn = f.J["hipL"], f.J["kneeL"]
    a = unit(kn - hip)
    ux = unit(np.cross(a, (0, 0, 1)) * -1)  # outward (+x) across the thigh
    uf = unit(np.cross(ux, a))              # forward
    p = hip + (kn - hip) * 0.32 + ux * 1.45
    HO = mr.M["ARMOR"]  # moulded composite holster, dark against the chinos
    P0s = p - a * 1.45
    gp = P0s - uf * 1.3
    with sc.scaled(1.25, pivot=gp):
        mr.mr_pistol(sc, gp, uf, a)
    sc.box(p, (1.4, 0.72, 0.45), 0.15, HO, axes=(a, uf), k=0.06)
    sc.box(p - a * 1.25 + ux * 0.05, (0.18, 0.76, 0.5), 0.06, HO, axes=(a, uf), k=0.04)  # holster mouth
    for t in (0.15, 0.55):
        sc.torus(hip + (kn - hip) * t + (0, 0, -0.2), a, 1.62, 0.13, colour=mr.M["WEB"], k=0.05)
    sc.capsule(c + np.array([1.9, -0.6, -0.2]), p - a * 1.0, 0.12, None, mr.M["WEB"], k=0.05)

    f.head()
    f.hair("short", MR_HAIR)
    f.brows(MR_HAIR, 1.0)
    f.beard("short", MR_HAIR)
    from chainsaws import pushed_back
    with pushed_back(f, -0.62):  # the pot tipped up off his brow so he can see out from under it
        mr.helmet(sc, f, 31, monocle=False, band_item=False)
        hp, hc = f.hp, f.J["head"]
        sc.torus(hp(0, 0.15, 0.45), unit(hp(0, 0, 1) - hc), 2.02, 0.17, Rv=2.22, colour=PALE, k=0.04, sharp=1.0)
    return f


CORRESPONDENTS = {"sq_reporter": sq_reporter, "ma_reporter": ma_reporter}
