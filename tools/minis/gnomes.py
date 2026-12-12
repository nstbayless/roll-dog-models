"""Gnomes (demihuman category): small, stocky folk, about half a man's height, with big heads and big noses.
  gnome_mystic  an old gnome sage: a long white beard, a tall soft star-sewn hat, slate robes and a moss shawl,
                a gnarled staff crowned with a violet crystal wound by a wisp of light; a curl of lilac light and
                teal motes rising off his open palm; a satchel of herbs; a toad among the mushrooms on a mossy base
  gnome_magnum  a frontier gnome with a revolver far too big for him: both hands on the grip, arms locked, leaning
                back on braced legs, the long barrel tipping down under its weight, one eye screwed shut; red
                waistcoat, rolled sleeves, a felt pointed cap with brass goggles, mutton chops and an empty holster
Built in sc.scaled(S) with a nested head scale (see NOTES.md: scaled folk)."""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L
from scene import unit, perp_frame, shade
from characters2 import std_material, pointy_ears, mantle
from squad import place_hand
import horde
import druids as dr

S = 0.55        # gnome scale: about half a man
HEAD = 1.45     # big heads


def yaw(v, a):
    c, s = np.cos(a), np.sin(a)
    return np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]])


def head_up(f):
    return unit(f.hp(0, 0, 1) - f.J["head"])


def star(sc, c, n, size, colour):
    """A painted five-pointed star on the surface seen from c looking along n (paint only)."""
    n = unit(n)
    u, v = perp_frame(n)
    offs = [(0.0, 0.0)]
    for i in range(5):
        a = np.pi / 2 + i * 2 * np.pi / 5
        for t in (0.35, 0.7, 1.0):
            offs.append((np.cos(a) * size * t, np.sin(a) * size * t))
    for i in range(5):  # fill the pentagon core
        a = np.pi / 2 + (i + 0.5) * 2 * np.pi / 5
        offs.append((np.cos(a) * size * 0.3, np.sin(a) * size * 0.3))
    for x, y in offs:
        q = sc.surface(c + u * x + v * y, n, reach=6)
        if q is not None:
            sc.point(q - n * 0.01, colour, 1.0)


# ================================================================ the sage
def gnome_mystic(sc):
    SKIN, BEARD, EYE = "#6e4630", "#e6e2d8", "#3a2a1e"
    ROBE, ROBE_DK, SHAWL, SHAWL_LT = "#3a4868", "#2a3450", "#566238", "#7a8650"
    HAT, HAT_BAND, STAR = "#2c2858", "#46407a", "#d8dcea"
    ROPE, BOOT, BAG = "#b49a6a", "#3a2a1e", "#7a5a36"
    CRYSTAL, WISP, MOTE, CORE = "#9a5cff", "#b88aff", "#7ff0e0", "#e4d8ff"
    rng = np.random.default_rng(31)
    std_material(sc)
    dr.materials(sc)
    sc.material("glow", CRYSTAL, WISP, MOTE, CORE)
    sc.material("satin", HAT, HAT_BAND, BEARD)
    sc.material("leather", BOOT, BAG)
    base(sc, ground="#4e4a30", grass="#5d7a33", rocks=[(7.0, 4.5, 1.6, 1.3, 0.7)],
         tufts=[(-7.0, 3.0, 6, 1.3), (6.5, -5.5, 5, 1.1)])
    with sc.part("base"):  # moss cushions and mushrooms, a toad
        for (x, y, r) in ((-4.5, 5.0, 1.6), (4.0, 6.5, 1.3), (-7.5, -2.5, 1.2), (2.0, -7.5, 1.1), (7.8, 0.5, 1.0)):
            sc.ellipsoid((x, y, 3.0), (r, r * 0.8, 0.35), dr.MOSS, k=0.25, noise=(0.05, 8, 0))
            sc.ellipsoid((x + 0.3, y - 0.2, 3.15), (r * 0.55, r * 0.45, 0.3), dr.MOSS_LT, k=0.2, noise=(0.04, 9, 0))
        for (x, y, h, r, cap) in ((-6.2, -4.6, 1.3, 0.75, "#a8452f"), (-5.3, -5.6, 0.8, 0.5, "#a8452f"),
                                  (-6.9, -5.6, 0.6, 0.4, "#c8a060"), (5.6, 3.2, 1.0, 0.6, "#c8a060"),
                                  (6.4, 2.4, 0.6, 0.4, "#c8a060")):
            dr.shroom(sc, (x, y, 3.0), (0, 0, 1), h=h, r=r, cap=cap, spots="#efe6d2" if cap == "#a8452f" else None)
        for (x, y, h) in ((-3.6, 6.9, 0.7), (-2.9, 7.4, 0.5), (3.3, 6.0, 0.6)):  # tiny glowing caps in the moss
            dr.shroom(sc, (x, y, 3.2), (0, 0, 1), h=h, r=0.35, cap=MOTE, mat="glow")
        dr.toad(sc, (4.9, -4.3, 3.0), (-0.4, -1, 0), s=0.85, col="#5e6a34", belly="#c0b47c", eye="#d0a030")
    with sc.scaled(S):
        f = Figure(sc, SKIN, build="heavy", nose=2.1, lean=0.14, drop=2.2, head_tilt=0.05, head_turn=0.25,
                   twist=0.12, eye=EYE)
        f.hand_mult = 1.2
        for s in (R, L):
            f.J["shoulder" + s] = f.t(sgn(s) * 2.65 * f.w, 0.3, 23.4)
        for s, (x, y) in ((R, (-1.4, -0.7)), (L, (1.5, 0.5))):
            f.J["ankle" + s], f.J["foot" + s] = np.array([x, y, 4.0]), unit((0.3 * np.sign(x), -1, 0))
            f.foot(s, BOOT, 1.25)
            an = f.J["ankle" + s]  # curled toes on the boots
            sc.capsule(an + (0.35 * np.sign(x), -2.3, -0.5), an + (0.45 * np.sign(x), -2.9, 0.1), 0.32, 0.18,
                       BOOT, k=0.15)
        # robe: falls from inside the chest to just above the ground, so the boots show
        horde.skirt(sc, f, ROBE, 3.6, 19.5, 4.3, 2.3, folds=8, famp=0.45, k=0.45, noise=(0.03, 5, 1))
        f.torso(colour=ROBE, chest=False)
        f.shirt(ROBE, thick=0.2)
        mantle(sc, f, SHAWL, thick=0.34, noise=(0.04, 8, 0))
        c = f.belt(18.3, ROPE, None, thick=0.3, rw=2.75, ry=2.05)
        knot = f.t(0.8, -2.2, 18.2)
        sc.sphere(knot, 0.42, ROPE, k=0.1)
        for dx in (0.0, 0.5):  # rope ends
            sc.chain([knot, knot + (dx, -0.25, -1.4), knot + (dx + 0.2, -0.15, -2.8)], [0.24, 0.22, 0.2], ROPE,
                     k=0.06)
        # herb satchel on the left hip, its strap over the right shoulder
        bag = f.t(2.7, -0.3, 15.9)
        sc.box(bag, (0.55, 1.05, 1.0), 0.3, BAG, k=0.12)
        sc.box(bag + (0.12, -0.05, 0.8), (0.48, 1.1, 0.25), 0.15, shade(BAG, 0.8), k=0.08)  # flap
        sc.torus(f.t(0, 0.15, 20.6), unit(yaw((-0.6, 0.02, 0.8), f.twist)), 3.2, 0.17, Rv=2.15, colour=BAG, k=0.06)
        for i, (dx, dy) in enumerate(((-0.1, -0.6), (0.1, 0.0), (-0.05, 0.6))):  # herbs poking out
            p = bag + (dx, dy, 0.9)
            o = unit((0.2 * (i - 1), -0.2 + 0.2 * i, 1))
            sc.capsule(p, p + o * 1.0, 0.1, 0.08, dr.VINE, k=0.03)
            dr.leaf(sc, p + o * 0.8, unit(o + (0.4, 0, 0)), (0, -1, 0), 0.9, dr.LEAVES[i])
            dr.leaf(sc, p + o * 0.6, unit(o - (0.4, 0.1, 0)), (0, -1, 0), 0.75, dr.LEAVES[(i + 1) % 3])
        # staff in the right hand, planted beside the right foot; left palm up, light rising from it
        z = np.array([0, 0, 1.0])
        g = f.J["shoulderR"] + yaw((-1.5, -2.6, -0.6), f.twist)
        bottom = np.array([g[0] - 0.4, g[1] - 0.6, 2.95])
        d = unit(g - bottom)
        dr.hold_shaft(f, R, g, d, (1, 0.2, 0), pole=(-1, 0.5, -0.6))
        place_hand(f, L, f.J["shoulderL"] + yaw((0.3, -4.6, -1.6), f.twist), (-0.35, -1, 0.15), (0, 0, 1), "open",
                   pole=(1, 0.4, -0.9))
        for s in (R, L):
            f.sleeve(s, ROBE, thick=0.24, flare=0.55, to=0.78, cuff=ROBE_DK)
        gR = f.J["gripR"]
        top = gR + d * 13.5
        dr.branch(sc, bottom, gR, top, 0.62, 0.5, dr.OAK, rng, wobble=0.3, knots=3)
        u, v = perp_frame(d)
        for kk in range(4):  # root tines clawing round the crystal
            a = kk * np.pi / 2 + 0.3
            o = u * np.cos(a) + v * np.sin(a)
            sc.chain([top - d * 0.3, top + o * 0.85 + d * 0.8, top + o * 0.9 + d * 1.9, top + o * 0.35 + d * 2.6],
                     [0.44, 0.34, 0.26, 0.17], dr.OAK, k=0.1, noise=(0.03, 7, 1))
        cry = top + d * 2.4
        with sc.dense(1.4):
            sc.octa(cry, 1.3, 2.0, CRYSTAL, k=0.08, mat="glow")
            sc.octa(cry + u * 0.75 + d * -0.4, 0.45, 1.8, CRYSTAL, k=0.06, mat="glow")  # a smaller shard beside it
        # a wisp of light winding up round the crystal, beaded with motes
        pts = []
        for t in np.linspace(0, 1, 14):
            a = 0.5 + t * 2 * np.pi * 1.4
            rr = 1.55 + 0.5 * np.sin(t * 5)
            pts.append(cry - d * 1.6 + d * 4.4 * t + (u * np.cos(a) + v * np.sin(a)) * rr)
        sc.capsule(top + d * 0.2 + u * 0.4, pts[0], 0.22, 0.22, WISP, k=0.05, mat="glow")
        sc.chain(pts, list(np.linspace(0.26, 0.2, len(pts))), WISP, k=0.05, mat="glow")
        for j in (3, 7, 11, 13):
            sc.sphere(pts[j], 0.42 if j < 13 else 0.32, MOTE, k=0.06, mat="glow")
        # the palm: a lopsided ribbon of light spiralling up and forward off it, shedding motes, a small bright
        # flame at its head
        gL = f.J["gripL"]
        fw = unit(yaw((0.3, -1, 0), f.twist))
        side = np.cross(fw, z)
        curl = []
        for t in np.linspace(0, 1, 12):
            a = 0.4 + t * 2 * np.pi * 1.6
            rr = 0.25 + 0.75 * np.sin(np.pi * min(t * 1.3, 1.0))
            curl.append(gL + z * 4.6 * t + fw * 1.8 * t * t + (side * np.cos(a) + fw * np.sin(a)) * rr)
        sc.chain(curl, list(np.linspace(0.32, 0.2, len(curl))), WISP, k=0.06, mat="glow")
        with sc.dense(1.3):
            sc.sphere(curl[-1] + z * 0.35, 0.6, CORE, k=0.12, mat="glow")
            sc.capsule(curl[-1] + z * 0.35, curl[-1] + z * 1.4 + fw * 0.5, 0.45, 0.08, CORE, k=0.1, mat="glow")
        for j, o, ln in ((3, side + z * 0.3, 1.1), (5, -side + fw * 0.5, 1.2), (7, fw + side * 0.4, 1.0),
                         (8, -side - fw * 0.3 + z * 0.4, 1.3), (10, side + z, 0.9)):
            o = unit(o)
            end = curl[j] + o * ln + z * 0.4
            sc.chain([curl[j], curl[j] + o * ln * 0.5 + z * 0.3, end], [0.2, 0.2, 0.2], WISP, k=0.05, mat="glow")
            sc.sphere(end, 0.3, MOTE, k=0.05, mat="glow")
        with sc.scaled(HEAD, pivot=f.J["head"]):
            f.head(ears=False)
            pointy_ears(sc, f, SKIN, 0.7)
            f.brows(BEARD, 1.6)
            f.hair("short", BEARD)
            f.beard("long", BEARD, length=1.05)
            for s in (-1, 1):  # drooping moustache over the beard
                sc.chain([f.hp(s * 0.1, -1.85, -0.75), f.hp(s * 0.65, -1.75, -1.15), f.hp(s * 0.85, -1.6, -1.9)],
                         [0.22, 0.2, 0.13], BEARD, k=0.1, sharp=0.975)
            # the tall soft hat: a crown fitted over the cranium, rim higher at the front so the face shows,
            # then a long cone that bends back and slumps over to his left
            up = head_up(f)
            back = unit(f.hp(0, 1, 0) - f.J["head"])
            n_cut = unit(-up - back * 0.35)
            rim_c = f.hp(0, 0.15, 0.55)
            sc.ellipsoid(f.hp(0, 0.15, 0.45), (1.78, 1.98, 1.85), HAT, sharp=0.95, k=0.15, clip=(n_cut, rim_c),
                         clipk=0.1)
            sc.torus(rim_c, -n_cut, 1.78, 0.26, Rv=1.98, colour=HAT_BAND, k=0.1)
            axis = [f.hp(0, 0.2, 1.4), f.hp(0.05, 0.35, 3.0), f.hp(0.2, 0.8, 4.6), f.hp(0.6, 1.6, 5.9),
                    f.hp(1.3, 2.5, 6.5), f.hp(2.0, 3.2, 6.0)]
            radii = [1.7, 1.42, 1.08, 0.72, 0.44, 0.22]
            sc.chain(axis, radii, HAT, k=0.4, sharp=0.95, noise=(0.04, 4.0, 0))
            with sc.detail(0.1):
                for i, a, sz in ((0, -1.7, 0.42), (1, -0.6, 0.34), (1, 1.9, 0.38), (2, -2.4, 0.3), (2, 0.7, 0.32),
                                 (3, -1.3, 0.26), (0, 0.9, 0.36), (3, 2.6, 0.24), (1, -2.9, 0.3)):
                    c0 = (axis[i] + axis[i + 1]) / 2
                    ax_ = unit(axis[i + 1] - axis[i])
                    hu, hv = perp_frame(ax_)
                    o = hu * np.cos(a) + hv * np.sin(a)
                    star(sc, c0 + o * 5.0, -o, sz, STAR)
    scale_joints(f, S)
    return f


# ================================================================ the gunslinger
def gnome_revolver(sc, F, d, u, k, grip_r):
    """A frontier revolver, frame at F, bore along d, top toward u, scaled by k; the grip keeps a hand-sized girth
    (grip_r) so the fingers can still close on it. Returns (muzzle, grip axis from the frame down to the butt,
    grip top)."""
    d = unit(d)
    u = unit(np.asarray(u, float) - d * np.dot(u, d))
    s = np.cross(d, u)
    BL, BL_DK, WOOD, BRASS, STEEL = "#3a3c42", "#24262a", "#6a3e22", "#c49a3a", "#8a8c90"
    sc.box(F, (0.34 * k, 0.6 * k, 0.95 * k), 0.12 * k, BL, axes=(s, u), k=0.05 * k)  # frame
    cyl = F + d * 0.6 * k + u * 0.12 * k
    sc.cylinder(cyl, d, 0.66 * k, 0.58 * k, 0.12 * k, STEEL, k=0.05 * k)  # the big cylinder
    for i in range(6):  # flutes
        a = i * np.pi / 3 + np.pi / 6
        sc.capsule(cyl + (s * np.cos(a) + u * np.sin(a)) * 0.68 * k - d * 0.42 * k,
                   cyl + (s * np.cos(a) + u * np.sin(a)) * 0.68 * k + d * 0.42 * k, 0.11 * k, None, None, op="s",
                   k=0.02 * k)
    sc.capsule(cyl - d * 0.7 * k, cyl + d * 0.7 * k, 0.12 * k, None, BL_DK, k=0.02 * k)  # pin
    b0 = F + d * 1.1 * k + u * 0.32 * k
    muzzle = b0 + d * 3.7 * k
    sc.capsule(b0, muzzle, 0.3 * k, 0.28 * k, BL, k=0.05 * k)  # barrel
    sc.box(b0 + d * 1.85 * k + u * 0.24 * k, (0.13 * k, 0.1 * k, 1.8 * k), 0.04 * k, BL, axes=(s, u), k=0.03 * k)
    sc.capsule(b0 + d * 0.2 * k - u * 0.28 * k, b0 + d * 1.6 * k - u * 0.28 * k, 0.16 * k, 0.12 * k, BL_DK,
               k=0.04 * k)  # ejector rod housing
    sc.capsule(muzzle - d * 0.3 * k + u * 0.3 * k, muzzle - d * 0.12 * k + u * 0.46 * k, 0.07 * k, None, BL,
               k=0.02 * k)  # front sight
    sc.sphere(muzzle + d * 0.08 * k, 0.17 * k, None, op="s", k=0.02 * k)  # bore
    sc.capsule(F - d * 0.55 * k + u * 0.5 * k, F - d * 0.95 * k + u * 0.95 * k, 0.14 * k, 0.09 * k, BL_DK,
               k=0.03 * k)  # hammer
    gax = unit(-u * 0.85 - d * 0.45)  # grip, raked back
    gtop = F - d * 0.35 * k - u * 0.35 * k
    butt = gtop + gax * 2.5 * k
    sc.capsule(gtop - gax * 0.3 * k, butt, grip_r, grip_r * 1.12, WOOD, k=0.06 * k, noise=(0.02, 6, 1))
    sc.box(gtop + gax * 0.9 * k, (grip_r * 0.55, grip_r * 1.25, 0.9 * k), 0.15, BL, axes=(s, unit(np.cross(gax, s))),
           k=0.05)  # backstrap
    sc.sphere(butt, grip_r * 1.15, BRASS, k=0.05 * k)  # brass butt cap
    sc.torus(F + d * 0.2 * k - u * 0.9 * k, s, 0.42 * k, 0.08 * k, colour=BL, k=0.02 * k)  # trigger guard
    sc.capsule(F + d * 0.1 * k - u * 0.6 * k, F + d * 0.22 * k - u * 0.92 * k, 0.07 * k, None, BL, k=0.02 * k)
    return muzzle, gax, gtop


def gnome_magnum(sc):
    SKIN, HAIR, EYE = "#ecbc9c", "#b2561e", "#3a6a7a"
    SHIRT, VEST, VEST_DK, TROUSERS = "#e8dcc4", "#7a2420", "#561814", "#5a4c3c"
    CAP, CAP_BAND, BOOT, BELT = "#3e5a32", "#2c4024", "#2e2018", "#5a3a22"
    BRASS, LENS = "#c49a3a", "#7ab0c0"
    std_material(sc)
    sc.material("metal", "#3a3c42", "#24262a", "#8a8c90", BRASS)
    sc.material("satin", CAP, CAP_BAND, VEST, VEST_DK)
    sc.material("leather", BOOT, BELT)
    sc.material("gloss", LENS)
    base(sc, ground="#7a6448", grass="#7a7a3a", rocks=[(-7.2, 4.0, 1.7, 1.3, 0.7), (7.5, 5.0, 1.2, 1.0, 0.5)],
         tufts=[(6.5, -4.0, 5, 1.1), (-6.0, -6.0, 4, 1.0)])
    with sc.part("base"):  # spent brass on the ground
        for (x, y, a) in ((-4.0, -6.5, 0.4), (-3.0, -7.4, 2.0), (5.0, 2.0, 1.1)):
            o = np.array([np.cos(a), np.sin(a), 0.0])
            sc.capsule((x, y, 3.25), (x + o[0] * 1.1, y + o[1] * 1.1, 3.25), 0.3, 0.27, BRASS, k=0.05, mat="metal")
    with sc.scaled(S):
        f = Figure(sc, SKIN, build="heavy", nose=2.3, lean=-0.4, drop=3.6, twist=0.18, head_turn=-0.05,
                   head_tilt=-0.12, eye=EYE)
        f.hand_mult = 1.2
        for s in (R, L):
            f.J["shoulder" + s] = f.t(sgn(s) * 2.65 * f.w, 0.3, 23.4)
        # braced: left foot forward, right foot set back and wide, knees bent
        f.leg(R, (-2.8, 1.4, 7.6), (-3.4, 3.6, 4.1), foot=(-0.45, -1, 0))
        f.leg(L, (2.6, -2.6, 7.8), (2.9, -3.0, 4.1), foot=(0.3, -1, 0))
        f.trousers(TROUSERS, thick=0.34)
        f.boots(BOOT, height=0.42, cuff=shade(BOOT, 1.4))
        f.torso(colour=SHIRT, chest=False)
        f.shirt(VEST, thick=0.22, to_hips=False)
        horde.skirt(sc, f, VEST, 15.2 - f.drop, 18.4, 2.45, 2.3, folds=0, famp=0.0, k=0.3)  # waistcoat points
        sc.ellipsoid(f.t(0, -0.55, 18.9), (2.35, 1.95, 2.2), VEST, sharp=0.9, k=0.6)  # a gnome's pot belly
        sc.torus(f.t(0, 0.2, 24.0), (0, 0.2, 1), 1.35, 0.32, Rv=1.2, colour=VEST_DK, k=0.15)  # neckerchief
        q = sc.surface(f.t(-0.2, -5, 23.4), (0, 1, 0))
        if q is not None:
            sc.box(q + (0, -0.1, -0.4), (0.4, 0.12, 0.55), 0.1, VEST_DK, k=0.1)
        for z in np.arange(18.3, 22.6, 0.85):  # brass buttons
            q = sc.surface(f.t(0.2, -5, z), (0, 1, 0))
            if q is not None:
                sc.sphere(q, 0.2, BRASS, k=0.02, sharp=1.0, mat="metal")
        c = f.belt(17.0, BELT, BRASS, thick=0.4)
        for i, a in enumerate(np.linspace(-2.4, -0.7, 6)):  # cartridge loops round the belt
            p = c + np.array([np.cos(a) * 2.75, np.sin(a) * 1.95, 0])
            sc.capsule(p + (0, 0, -0.3), p + (0, 0, 0.55), 0.2, 0.18, BRASS, k=0.03, mat="metal")
        hol = f.t(-2.7, -0.2, 15.6)  # the empty holster on his right hip: the gun is plainly out of it
        sc.box(hol, (0.35, 0.75, 1.3), 0.25, BELT, axes=((1, 0, 0), unit((0, 1, 0.25))), k=0.1)
        sc.cylinder(hol + (0, -0.35, 1.2), (0, 0, 1), 0.45, 0.18, 0.08, None, op="s", k=0.05)
        # the gun: held out at arm's length, arms locked, the long barrel tipping down under its weight
        K = 2.6
        d = unit(yaw((0.0, -1, -0.5), f.twist * 0.6))
        u = np.array([0, 0, 1.0])
        F = f.t(-0.4, -7.4, 21.0)
        muzzle, gax, gtop = gnome_revolver(sc, F, d, u, K, grip_r=0.62)
        gpR = gtop + gax * 1.05
        gpL = gtop + gax * 2.6
        up = -gax
        place_hand(f, R, gpR, d, np.cross(up, d), "grip", pole=(-1, 0.2, -0.6))
        place_hand(f, L, gpL, d, np.cross(d, up), "grip", pole=(1, 0.2, -0.6))
        for s in (R, L):  # sleeves rolled to the elbow
            f.sleeve(s, SHIRT, thick=0.2, to=0.18, cuff=SHIRT)
        with sc.scaled(HEAD, pivot=f.J["head"]):
            f.head(ears=False)
            pointy_ears(sc, f, SKIN, 0.8)
            hp = f.hp
            # left eye screwed shut against the sight; brow crushed down over it, the other brow up
            sc.capsule(hp(0.25, -1.62, 0.02), hp(0.8, -1.5, 0.08), 0.13, 0.12, SKIN, k=0.06)
            sc.capsule(hp(0.25, -1.73, 0.0), hp(0.8, -1.6, 0.06), 0.05, None, "#3a2420", k=0.02)
            sc.capsule(hp(-0.2, -1.55, 0.58), hp(-0.95, -1.35, 0.78), 0.16, 0.12, HAIR, k=0.08, sharp=0.97)
            sc.capsule(hp(0.2, -1.6, 0.4), hp(0.95, -1.45, 0.3), 0.17, 0.13, HAIR, k=0.08, sharp=0.97)
            sc.capsule(hp(-0.3, -1.66, -1.02), hp(0.32, -1.64, -1.08), 0.06, None, "#f0e8d8", k=0.02)  # gritted teeth
            # mutton chops and a bristling moustache
            for s in (-1, 1):
                sc.capsule(hp(s * 1.35, 0.0, -0.3), hp(s * 1.05, -0.85, -1.35), 0.4, 0.46, HAIR, k=0.25,
                           noise=(0.06, 9, 1), sharp=0.97)
                sc.chain([hp(0, -1.82, -0.72), hp(s * 0.7, -1.72, -0.95), hp(s * 1.25, -1.45, -0.75)],
                         [0.24, 0.24, 0.12], HAIR, k=0.12, sharp=0.975, noise=(0.04, 9, 1))
            f.hair("short", HAIR)
            # felt pointed cap, the tip flopping forward over his right; brass goggles pushed up on the band
            hu = head_up(f)
            back = unit(f.hp(0, 1, 0) - f.J["head"])
            n_cut = unit(-hu - back * 0.25)
            rim_c = f.hp(0, 0.15, 0.7)
            sc.ellipsoid(f.hp(0, 0.15, 0.55), (1.72, 1.92, 1.75), CAP, sharp=0.95, k=0.15, clip=(n_cut, rim_c),
                         clipk=0.1)
            sc.torus(rim_c, -n_cut, 1.74, 0.24, Rv=1.94, colour=CAP_BAND, k=0.1)
            sc.chain([f.hp(0, 0.25, 1.5), f.hp(0, 0.45, 2.9), f.hp(-0.3, 0.3, 4.0), f.hp(-0.8, -0.4, 4.4),
                      f.hp(-1.2, -1.0, 4.0)], [1.6, 1.15, 0.75, 0.42, 0.22], CAP, k=0.35, sharp=0.95,
                     noise=(0.04, 4, 0))
            sc.sphere(f.hp(-1.25, -1.05, 3.85), 0.3, CAP_BAND, k=0.08)  # felt bobble on the tip
            for s in (-1, 1):  # goggles on the front of the band
                gc = f.hp(s * 0.62, -1.9, 1.05)
                n = unit(f.hp(s * 0.25, -1, 0.35) - f.J["head"])
                sc.cylinder(gc, n, 0.46, 0.2, 0.06, BRASS, k=0.04, mat="metal")
                sc.cylinder(gc + n * 0.2, n, 0.34, 0.06, 0.03, LENS, k=0.02)
            sc.capsule(f.hp(-0.25, -2.0, 1.1), f.hp(0.25, -2.0, 1.1), 0.1, None, BRASS, k=0.03, mat="metal")
    scale_joints(f, S)
    return f


GNOMES = {"gnome_mystic": gnome_mystic, "gnome_magnum": gnome_magnum}
