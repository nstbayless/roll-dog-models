"""Crewed vehicles and riderless bikes for the orc, power armour (pa), raider (rd) and squad (sq) armies.

<vehicle>_crewed: the army's own vehicle with its crew in place, built from the existing vehicle function; only crew
and the bits they need (a steering wheel, a seat, an open hatch, spade grips on a pintle gun) are added.
  sq_jeep    driver at the yoke, gunner on the cage gun        sq_car    gunner in a roof hatch on the pintle gun
  rd_jeep    driver at a scrap steering wheel, gunner leaning over the cage on the harpoon gun
  pa_jeep    driver at the wheel, gunner seated behind the pintle twin gun
  orc_jeep   driver at the wheel, gunner on the big gun        orc_car   driver hunched at the wheel
Only vehicles whose crew would show on the vehicle as built (open seats and gun positions) get a crewed variant:
none for tanks and APCs (crew behind closed hatches), tankers and closed-cab cars, the bus; already crewed: the
emplacements; unmanned: sq_turret, rust_turret, drill_walker.

<army>_bike: the rider's machine parked without him, leaning on its kickstand on the same base. The squad hover bike
is powered down: repulsor vents capped, resting on landing skids on the ground, no washes and no flight stand.

How crew are placed: a figure rig always builds at the origin and probes the scene while it dresses itself, so the
vehicle is built first and parked far off along X (`moved`), each crew member is built at the origin and moved into
its seat (`Seat.place`), then everything is moved back. The vehicle's own rows come back unchanged."""
from contextlib import contextmanager

import numpy as np

from body import R, L, sgn, Figure
from scene import unit, rot_point
from squad import place_hand
from marines import grip_on

X, Y, Z = np.eye(3)
OFF = np.array([150.0, 0.0, 0.0])  # where the vehicle waits while its crew are built at the origin
VS = 1.7  # vehicles._mk scale


# ---------------------------------------------------------------- placing
@contextmanager
def moved(sc, t):
    """Everything added inside is translated by t: two half turns about parallel axes make a translation."""
    t = np.asarray(t, float)
    with sc.rotated(Z, np.pi, pivot=(t[0] / 2, t[1] / 2, 0.0)), sc.rotated(Z, np.pi, pivot=(0.0, 0.0, 0.0)):
        with sc.rotated(X, np.pi, pivot=(0.0, 0.0, t[2] / 2)), sc.rotated(X, np.pi, pivot=(0.0, 0.0, 0.0)):
            yield


SIT_PV = (0.0, 0.1, 11.55)    # bottom of a seated figure's pelvis (drop 4.1)
HATCH_PV = (0.0, 0.1, 17.0)   # belt line of a figure standing in a hatch (drop 0.3)
STAND_PV = (0.0, 0.0, 3.0)    # soles of a standing figure


class Seat:
    """A crew position: the figure-local point `pivot` lands on world point `at`, the figure turned by yaw (its
    front, -Y, swung toward (sin yaw, -cos yaw)) and scaled by s about the pivot."""

    def __init__(self, at, yaw=0.0, s=0.85, pivot=SIT_PV):
        self.at, self.yaw, self.s, self.pv = np.asarray(at, float), yaw, s, np.asarray(pivot, float)
        c, s_ = np.cos(yaw), np.sin(yaw)
        self.Rm = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.0]])

    def local(self, p):
        return self.pv + self.Rm.T @ (np.asarray(p, float) - self.at) / self.s

    def ldir(self, d):
        return self.Rm.T @ np.asarray(d, float)

    @contextmanager
    def place(self, sc):
        with moved(sc, OFF + self.at - self.pv), sc.rotated(Z, self.yaw, pivot=self.pv), \
                sc.scaled(self.s, pivot=self.pv):
            yield


def yaw_of(d):
    """Seat yaw that turns a figure's front toward the horizontal part of d."""
    return float(np.arctan2(d[0], -d[1]))


@contextmanager
def vframe(sc, s=VS):
    """Draw in the vehicle's own (unscaled) coordinates while it is parked off at OFF."""
    with moved(sc, OFF), sc.scaled(s, pivot=(0.0, 0.0, 0.0)):
        yield


def crewed(vehicle_build, crew, s=VS):
    def build(sc):
        with moved(sc, -OFF):
            with moved(sc, OFF):
                fig = vehicle_build(sc)
            crew(sc, lambda p: np.asarray(p, float) * s)
        return fig
    build.__doc__ = (vehicle_build.__doc__ or "") + " Crewed."
    return build


# ---------------------------------------------------------------- legs and hands (figure-local)
LEGS = {
    "sit": dict(drop=4.1, knees=(-2.3, -5.2, 12.6), ankles=(-2.2, -5.6, 7.1), foot=(0, -1, -0.35)),
    "hatch": dict(drop=0.3, knees=(-1.5, -0.6, 10.3), ankles=(-1.6, 0.2, 4.7), foot=(0, -1, 0)),
    "stand": dict(drop=1.0, knees=(-1.8, -1.0, 9.6), ankles=(-1.9, 0.3, 4.1), foot=(0, -1, 0)),
    # half risen off the seat to see over something: thighs sloping down to the knees, feet braced low
    "perch": dict(drop=2.2, knees=(-2.3, -4.4, 11.0), ankles=(-2.2, -5.0, 3.6), foot=(0, -1, -0.2)),
}
PIVOT = {"sit": SIT_PV, "hatch": HATCH_PV, "stand": STAND_PV, "perch": SIT_PV}


def legs(f, pose, grounded=False):
    lg = LEGS[pose]
    for sd in (R, L):
        m = np.array([sgn(sd) * -1.0, 1, 1])
        f.leg(sd, np.array(lg["knees"]) * m, np.array(lg["ankles"]) * m, foot=lg["foot"], grounded=grounded)


def wheel_hands(f, seat, c, n, rad):
    """Both hands on a steering wheel (world centre c, face normal n, rim radius rad), at a quarter to three."""
    n = unit(n)
    e1 = unit(np.cross(n, (0, 1.0, 0)))  # across the wheel, about +X
    e1 = e1 if e1[0] > 0 else -e1
    e2 = unit(np.cross(n, e1))
    for sd in (R, L):
        s_ = -1 if sd == R else 1
        g = np.asarray(c, float) + e1 * s_ * rad * 0.98
        grip_on(f, sd, seat.local(g), seat.ldir(e2), seat.ldir(-e1 * s_ + n * 0.3),
                pole=(sgn(sd), 0.3, -0.8))


def spade_hands(f, seat, P0, d, u, gs):
    """Both fists on the spade grips of a pintle gun (world P0 at the back of the receiver, drawn at scale gs)."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d)); v = np.cross(d, u)
    for sd, s_ in ((R, 1), (L, -1)):
        gp = np.asarray(P0, float) + (-d * 0.6 + v * s_ * 0.7 - u * 0.35) * gs
        place_hand(f, sd, seat.local(gp), seat.ldir(d), seat.ldir(-v * s_), "grip", pole=(sgn(sd), 0.4, -0.7))


def pistol_fore_hands(f, seat, P0, d, u, ws):
    """Right fist on the pistol grip, left on the fore grip of the orc big gun (gs.heavy_gun, scaled ws about P0)."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    g = unit(u - d * 0.25)
    pg = np.asarray(P0, float) + (-g * 0.7) * ws
    fg = np.asarray(P0, float) + (d * 3.0 - u * 1.0) * ws
    grip_on(f, R, seat.local(pg), seat.ldir(g), seat.ldir(d), pole=(-1, 0.4, -0.7))
    grip_on(f, L, seat.local(fg), seat.ldir(u), seat.ldir(d - u * 0.2), pole=(1, 0.2, -0.9))


# ---------------------------------------------------------------- vehicle bits (vehicle coordinates)
def steering_wheel(sc, c, n, rad, rim, col, to):
    c = np.asarray(c, float)
    n = unit(n)
    sc.torus(c, n, rad, 0.14, colour=rim, k=0.03)
    e1 = unit(np.cross(n, Y))
    for s_ in (-1, 1):
        sc.capsule(c, c + e1 * s_ * rad, 0.1, None, col, k=0.03)
    sc.capsule(c, c - unit(np.cross(n, e1)) * rad * 0.9, 0.1, None, col, k=0.03)
    sc.capsule(c, np.asarray(to, float), 0.15, None, col, k=0.04)


def wicked_wheel(sc, c, n, rad, to, rim, metal, bone):
    """A raider's steering wheel: a black rim wrapped in barbed wire and bristling with spikes, three bent
    spokes, a little skull bolted on the boss facing the driver (along n), and its column down to `to`."""
    from bards import skull
    c, n = np.asarray(c, float), unit(n)
    e1 = unit(np.cross(n, Y))
    e2 = np.cross(n, e1)
    sc.torus(c, n, rad, 0.16, colour=rim, k=0.03)
    for i in range(8):  # spikes standing out of the rim
        a = 2 * np.pi * (i + 0.5) / 8
        o = e1 * np.cos(a) + e2 * np.sin(a)
        sc.capsule(c + o * (rad + 0.08), c + o * (rad + 0.6) + n * 0.1, 0.11, 0.01, metal, k=0.02, sharp=1.0)
    pts = []
    for t in np.linspace(0, 2 * np.pi, 97):  # barbed wire wound round the rim
        o = e1 * np.cos(t) + e2 * np.sin(t)
        pts.append(c + o * (rad + 0.2 * np.cos(14 * t)) + n * 0.2 * np.sin(14 * t))
    sc.chain(pts, [0.04] * len(pts), metal, k=0.01)
    for a in np.radians((0, 120, 240)):  # bent spokes
        o = e1 * np.cos(a + 1.57) + e2 * np.sin(a + 1.57)
        sc.chain([c, c + o * rad * 0.5 - n * 0.15, c + o * rad], [0.11, 0.1, 0.1], rim, k=0.03)
    sc.capsule(c, np.asarray(to, float), 0.16, None, rim, k=0.04)
    top = unit(e2 if e2[2] > 0 else -e2)
    skull(sc, c + n * 0.25, n, top, s=0.42, bone=bone)


def hatch(sc, c, r, back, rim, lid, ring=True):
    """An open hatch: a ring at c and its lid standing up behind on a hinge, toward `back`."""
    c = np.asarray(c, float)
    back = unit((back[0], back[1], 0))
    if ring:
        sc.torus(c, Z, r, 0.22, colour=rim, k=0.04)
    h = c + back * (r + 0.05) + Z * 0.15
    sc.capsule(h - np.cross(Z, back) * r * 0.5, h + np.cross(Z, back) * r * 0.5, 0.18, None, rim, k=0.03)
    up = unit(Z - back * 0.25)
    sc.cylinder(h + up * (r * 0.92) + back * 0.12, unit(back + Z * 0.25), r * 0.92, 0.12, 0.05, lid, k=0.04)


def bench(sc, c, half, back_h, col):
    """A crew seat with a low back (+Y side), cushion top at c."""
    c = np.asarray(c, float)
    sc.box(c - Z * 0.35, (half[0], half[1], 0.35), 0.2, col, k=0.08)
    sc.box(c + np.array([0, half[1] - 0.25, back_h / 2]), (half[0], 0.25, back_h / 2), 0.2, col, k=0.08)


# ---------------------------------------------------------------- army crews
def rd_crew(sc, seat, pose, arms, seed=0, skin="#b37650", look="mohawk", hair="#7a1e16", **kw):
    import raiders as rd
    K = rd.K
    rd.materials(sc)
    with seat.place(sc):
        f = rd.RFigure(sc, skin, build=kw.pop("build", "muscular"), drop=LEGS[pose]["drop"], **kw)
        stand = pose == "stand"
        legs(f, pose, grounded=stand)
        f.trousers(("#2e2a26", "#4a4034", "#3a3a30")[seed % 3], thick=0.24)
        rd.boots(f, K["LEATHER_DK"], height=0.5, cuff=K["CHROME"],
                 free=None if stand else {R: LEGS[pose]["foot"], L: LEGS[pose]["foot"]})
        f.torso()
        rd.biker_cut(sc, f, (K["LEATHER_DK"], K["LEATHER"])[seed % 2])
        f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.45)
        arms(f)
        for sd in (R, L):
            rd.spiked_band(sc, f, sd, K["LEATHER_DK"], at=0.3, n=5)
        f.head()
        if look == "stoned":  # slack face, lids drooped half over the eyes, a smoke burning down in his lips
            x_, fw_, up_ = rd._head_axes(f)
            with sc.dense(1.6), sc.detail(0.05):
                for s_ in (-1, 1):
                    q = sc.surface(f.hp(s_ * 0.52, -3.5, 0.06), -fw_)
                    if q is not None:
                        sc.ellipsoid(q + up_ * 0.1 - fw_ * 0.06, (0.36, 0.2, 0.2), f.skin, axes=(x_, fw_), k=0.05)
                        sc.capsule(q + up_ * 0.38 - x_ * s_ * 0.3, q + up_ * 0.5 + x_ * s_ * 0.3, 0.07, 0.06,
                                   "#1a1210", k=0.03, sharp=0.97)  # brows raised, unbothered
                m = sc.surface(f.hp(0.2, -3.5, -0.78), -fw_)
                if m is not None:
                    tip = m + fw_ * 0.9 + x_ * 0.45 - up_ * 0.25
                    sc.capsule(m - fw_ * 0.05, tip, 0.08, 0.08, "#e8e0d0", k=0.02, sharp=1.0)
                    sc.sphere(tip + (tip - m) * 0.06, 0.09, "#ff7a2a", k=0.01, sharp=1.0, mat="glow")
            rd.mohawk(sc, f, hair, tall=0.75)
            rd.goggles(sc, f, on_eyes=False)
            return f
        rd.knit_brows(sc, f, "#1a1210", 1.0)
        if look == "bandana":
            rd.bandana(sc, f, "#6a2a1e", over_face=True)
            rd.goggles(sc, f, on_eyes=True)
        else:
            rd.bared_teeth(sc, f, gape=0.2, width=0.5)
            rd.mohawk(sc, f, hair, tall=1.1)
            rd.goggles(sc, f, on_eyes=(look == "goggles"))
    return f


def orc_crew(sc, seat, pose, arms, seed=35, hair="mohawk", helm=None, mouth="roar", paint="cheeks", **kw):
    import greenskins as gs
    import raiders as rd
    G = gs.G
    gs.materials(sc)
    skin = gs.ORC_SKINS[seed % len(gs.ORC_SKINS)]
    with seat.place(sc):
        f = rd.RFigure(sc, skin, build="muscular", drop=LEGS[pose]["drop"], nose=1.35, eye=gs.ORC_EYE, **kw)
        tc = (G["CLOTH"], G["CLOTH_DK"], "#4e4636")[seed % 3]
        f._seed, f._plate, f._tc = seed, False, tc
        stand = pose == "stand"
        legs(f, pose, grounded=stand)
        f.trousers(tc, thick=0.28)
        rd.boots(f, G["LEATHER_DK"], height=0.5, cuff=G["IRON"],
                 free=None if stand else {R: LEGS[pose]["foot"], L: LEGS[pose]["foot"]})
        f.torso(chest=False)
        sc.capsule(f.J["neck"] + (0, 0.15, -0.4), f.hp(0, 0.35, -1.3), 1.15 * min(f.m, 1.25), 0.95, skin,
                   sharp=0.8, k=0.6)
        gs.orc_kit(sc, f, plate=True)
        arms(f)
        gs.orc_arms(sc, f, side=L)
        gs.orc_face(sc, f, hair=hair, helm=helm, paint=paint, mouth=mouth, tusk=1.1)
    return f


def sq_crew(sc, seat, pose, arms, **kw):
    import squad as sq
    from characters2 import std_material
    P = sq.P
    sq.materials(sc); std_material(sc)
    with seat.place(sc):
        f = Figure(sc, P["UNDER"], build="muscular", drop=LEGS[pose]["drop"], **kw)
        sc.material("matte", P["UNDER"])
        stand = pose == "stand"
        legs(f, pose)
        f.torso(chest=False)
        arms(f)
        sq.kit(sc, f, feet=stand)
        if not stand:
            for sd in (R, L):
                an, fd = f.J["ankle" + sd], unit(f.J["foot" + sd])
                sc.ellipsoid(an + fd * 0.9 - (0, 0, 0.45), (0.68, 1.45, 0.58), P["ARMOR_DK"],
                             axes=(unit(np.cross(fd, Z)), unit(fd)), k=0.3, sharp=0.9)
        sq.helmet(sc, f)
    return f


def pa_crew(sc, seat, pose, arms, seed=28, **kw):
    import powerarmour as pa
    A = pa.A
    pa.materials(sc)
    with seat.place(sc):
        f = Figure(sc, pa.SKINS[seed % len(pa.SKINS)], build="heavy", drop=LEGS[pose]["drop"], **kw)
        f._seed, f._face = seed, f.skin
        f.skin = A["UNDER"]
        legs(f, pose)
        for sd in (R, L):
            pa.boot(sc, f, sd, pose != "stand", None, LEGS[pose]["foot"] if pose != "stand" else None)
        f.torso(colour=A["UNDER"], chest=False)
        f.skin = A["PLATE_DK"]
        arms(f)
        pa.finish(sc, f, tabard=False)
    return f


# ---------------------------------------------------------------- squad
def _sq_jeep_crew(sc, W):
    import vehicles as vh
    S = vh.STYLE["sq"]
    bc = np.array([0, 0, 5.4])
    # driver at the yoke (bucket seat on the left, x = +1.9)
    yoke, yn = bc + (2.3, -2.4, 3.4), unit((0, -0.7, 1))
    st = Seat(W(bc + (1.9, -1.0, 2.25)), 0.0)
    sq_crew(sc, st, "sit", lambda f: wheel_hands(f, st, W(yoke), yn, 0.9 * VS), lean=0.15, head_turn=-0.2)
    # gunner standing in the back on the cage gun, half crouched behind it
    g = bc + (0, 5.0, 7.3)
    d = vh.aim(0.6, 0.08)
    fw = unit((d[0], d[1], 0))
    P0 = g + Z * 0.9 - d * 1.1
    gs_ = 0.8
    with vframe(sc), sc.scaled(gs_, pivot=P0):
        from specialists import spade_grips
        spade_grips(sc, P0, d, Z, S["dark"], S["metal"])
    gun = Seat(W(g - fw * 3.0 + (0, 0, 1.4 - g[2] + bc[2])), yaw_of(fw), pivot=STAND_PV)
    sq_crew(sc, gun, "stand", lambda f: spade_hands(f, gun, W(P0), d, Z, gs_ * VS), lean=0.3, head_tilt=0.1)


def _sq_car_crew(sc, W):
    import vehicles as vh
    S = vh.STYLE["sq"]
    rc = np.array([0, 5.0, 11.4])
    d = vh.aim(0.5)
    fw = unit((d[0], d[1], 0))
    g = rc + Z * 1.9
    P0 = g - d * 0.95
    gs_ = 0.8
    hc = rc - fw * 2.6 + Z * -0.25
    from specialists import spade_grips
    with vframe(sc):
        hatch(sc, hc, 1.1, -fw, S["dark"], S["body"])
        with sc.scaled(gs_, pivot=P0):
            spade_grips(sc, P0, d, Z, S["dark"], S["metal"])
    st = Seat(W(hc - Z * 0.3), yaw_of(fw), s=0.8, pivot=HATCH_PV)
    sq_crew(sc, st, "hatch", lambda f: spade_hands(f, st, W(P0), d, Z, gs_ * VS), lean=0.05, head_tilt=0.05)


# ---------------------------------------------------------------- raiders
def _rd_jeep_crew(sc, W):
    import vehicles as vh
    from wasteland import P as WP
    bc = np.array([0, 0, 5.8])
    with vframe(sc):  # footwells cut into the tub in front of both seats, a rubber mat and pedals in the driver's
        for x in (-2.2, 2.2):
            sc.box(bc + (x, -3.5, 0.65), (1.35, 1.15, 1.05), 0.2, None, op="s", k=0.15)
            sc.box(bc + (x, -3.55, -0.42), (1.2, 1.05, 0.05), 0.04, WP["BLACK"], k=0.03)
        for x in (1.75, 2.75):
            sc.box(bc + (x, -4.3, 0.0), (0.22, 0.08, 0.32), 0.04, WP["STEEL"],
                   axes=((1, 0, 0), unit((0, 1, 0.6))), k=0.02)
    wc, wn = np.array([2.2, -3.0, 10.4]), unit((0, -0.7, 1))
    with vframe(sc):
        wicked_wheel(sc, wc, wn, 0.95, (2.2, -4.5, 7.8), WP["BLACK"], WP["STEEL"], WP["BONE"])
    # the driver down in his seat, feet in the well, both fists on the spiked wheel
    st = Seat(W(bc + (2.2, -1.0, 2.5)), 0.0)
    rd_crew(sc, st, "sit", lambda f: wheel_hands(f, st, W(wc), wn, 0.95 * VS), seed=1, skin="#9a6a4a",
            look="goggles", hair="#d8b030", lean=0.25, head_turn=0.15, head_tilt=0.05)

    # beside him a passenger out of his skull: slumped right back over the top of his seat, the body near flat,
    # the head straight back with the face to the sky, the right arm hanging limp down over the side, the other
    # hand slack on his belly, oblivious
    def slack(f):
        place_hand(f, R, f.J["shoulderR"] + np.array([-0.5, 0.3, -6.7]), (0.05, 0.05, -1), (1, 0, 0), "relaxed",
                   pole=(-0.3, 1, 0))
        place_hand(f, L, f.t(0.5, -2.3, 18.4), (-1, -0.2, 0.0), (0, 0.4, -1),
                   "relaxed", pole=(1, 0.3, -0.6))
    st2 = Seat(W(bc + (-2.2, -1.0, 2.5)), 0.0)
    rd_crew(sc, st2, "sit", slack, seed=3, skin="#c08a66", look="stoned", hair="#3a6a2a", lean=-1.05,
            head_tilt=-0.5, head_turn=0.0, build="avg")
    # harpoon gunner standing in the bed, leaning over the cage's rear bar
    g = bc + (0, 5.4, 8.6)
    d = vh.aim(0.5, 0.12)
    fw = unit((d[0], d[1], 0))
    P0 = g + Z * 0.8 - d * 1.75
    gs_ = 0.8
    from specialists import spade_grips
    with vframe(sc), sc.scaled(gs_, pivot=P0):
        spade_grips(sc, P0, d, Z, WP["LEATHER"], WP["DK"])
    gp = g - fw * 3.4
    gun = Seat(W((gp[0], gp[1], 7.35)), yaw_of(fw), pivot=STAND_PV)
    rd_crew(sc, gun, "stand", lambda f: spade_hands(f, gun, W(P0), d, Z, gs_ * VS), seed=2, look="bandana",
            lean=0.35, head_tilt=0.1)


# ---------------------------------------------------------------- power armour
PA_S = 0.85 * 1.12


def _pa_jeep_crew(sc, W):
    import powerarmour as pa
    A = pa.A
    import vehicles as vh
    wc, wn = np.array([2.2, -4.0, 11.0]), unit((0, -0.7, 1))
    with vframe(sc):
        bench(sc, (2.2, -2.4, 9.0), (1.5, 1.3), 1.6, A["PLATE_DK"])
        steering_wheel(sc, wc, wn, 0.95, A["GUN"], A["GUN"], (2.2, -5.3, 9.6))
    st = Seat(W((2.2, -2.3, 8.95)), 0.0, s=PA_S)
    pa_crew(sc, st, "sit", lambda f: wheel_hands(f, st, W(wc), wn, 0.95 * VS), seed=28, lean=0.15, head_turn=-0.15)
    # gunner on a seat behind the post
    g = np.array((0.0, 2.0, 12.1))
    d = vh.aim(0.6, 0.06)
    fw = unit((d[0], d[1], 0))
    P0 = g - d * 1.7
    gs_ = 0.85
    sp = g - fw * 3.6
    from specialists import spade_grips
    with vframe(sc):
        bench(sc, (sp[0], sp[1], 9.0), (1.4, 1.2), 1.4, A["PLATE_DK"])
        with sc.scaled(gs_, pivot=P0):
            spade_grips(sc, P0, d, Z, A["GUN_LT"], A["GUN"])
    gun = Seat(W((sp[0], sp[1] - 0.2, 8.95)), yaw_of(fw), s=PA_S)
    pa_crew(sc, gun, "sit", lambda f: spade_hands(f, gun, W(P0), d, Z, gs_ * VS), seed=29, lean=0.3)


# ---------------------------------------------------------------- orcs
def _orc_jeep_crew(sc, W):
    import greenskins as gs
    import vehicles as vh
    S = gs.OS
    # the wheel sits in the middle, and the two orcs either side of it are still arguing over whose turn it is
    # to drive: each has a fist on his own side of the rim, hauling, faces shoved at each other, roaring, the
    # other hand flung about (one shaking a fist over his head, the other thrown out wide: "MY turn!")
    wc, wn = np.array([0.0, -3.8, 10.4]), unit((0, -0.7, 1))
    with vframe(sc):
        steering_wheel(sc, wc, wn, 1.0, S["dark"], S["metal"], (0.0, -5.6, 8.6))
    rad = 1.0 * VS
    n_ = unit(wn)
    e1 = unit(np.cross(n_, (0, 1.0, 0)))
    e1 = e1 if e1[0] > 0 else -e1
    e2 = unit(np.cross(n_, e1))

    def haul(f, seat, sd, s_):  # one fist on the rim at its +X (s_=1) or -X (s_=-1) side
        g = W(wc) + e1 * s_ * rad * 0.98
        grip_on(f, sd, seat.local(g), seat.ldir(e2), seat.ldir(-e1 * s_ + n_ * 0.3), pole=(sgn(sd), 0.3, -0.8))

    def lefty(f):  # seated on the left (+X): right fist on the rim, left fist shaken high over his head
        haul(f, st, R, 1)
        place_hand(f, L, f.J["shoulderL"] + np.array([1.3, -0.6, 4.0]), (0.1, -0.2, 1), (-1, -0.3, 0), "fist",
                   pole=(1, 0.2, -0.6))

    def righty(f):  # seated on the right (-X): left fist on the rim, right hand flung out wide, palm up
        haul(f, st2, L, -1)
        place_hand(f, R, f.J["shoulderR"] + np.array([-3.4, -2.0, 1.2]), (-0.7, -0.5, 0.3), (0.1, 0.2, 1), "open",
                   pole=(-1, 0.5, -0.6))

    st = Seat(W((2.3, -2.0, 8.0)), 0.0)
    orc_crew(sc, st, "sit", lefty, seed=37, hair="mohawk", lean=0.3, twist=-0.3, head_tilt=-0.1, head_turn=-0.75)
    st2 = Seat(W((-2.3, -2.0, 8.0)), 0.0)
    orc_crew(sc, st2, "sit", righty, seed=40, hair="topknot", lean=0.3, twist=0.3, head_tilt=-0.15, head_turn=0.75)
    g = np.array((-0.6, 6.6, 12.0))
    d = vh.aim(0.6, 0.06)
    fw = unit((d[0], d[1], 0))
    gp = g - fw * 3.2
    gun = Seat(W((gp[0], gp[1], 7.4)), yaw_of(fw), pivot=STAND_PV)
    orc_crew(sc, gun, "stand", lambda f: pistol_fore_hands(f, gun, W(g), d, Z, 1.05 * VS), seed=38, hair=None,
             helm="pot", mouth="snarl", lean=0.3)


def _orc_car_crew(sc, W):
    import greenskins as gs
    S = gs.OS
    wc, wn = np.array([0.0, 0.4, 10.0]), unit((0, -0.6, 1))
    with vframe(sc):
        steering_wheel(sc, wc, wn, 1.1, S["dark"], S["metal"], (0, -2.6, 8.8))
    st = Seat(W((0, 3.3, 7.65)), 0.0)
    orc_crew(sc, st, "sit", lambda f: wheel_hands(f, st, W(wc), wn, 1.1 * VS), seed=39, hair="mohawk",
             lean=0.45, head_tilt=-0.3)


# ---------------------------------------------------------------- riderless bikes
LEAN = 0.13  # parked on the kickstand, leaning toward +X (the bike's left)
PV3 = np.array([0, 0, 3.0])


def kickstand(sc, top, colour, foot_out=1.2, lean=LEAN, pivot=PV3):
    """Stand from a frame point (bike-local, before the lean) down and out to the ground on the bike's left."""
    t = rot_point(np.asarray(top, float), Y, lean, pivot)
    b = np.array([t[0] + foot_out, t[1] + 1.0, pivot[2] + 0.12])
    sc.capsule(t, b, 0.2, 0.18, colour, k=0.04)
    sc.ellipsoid(b + Z * 0.02, (0.4, 0.55, 0.14), colour, k=0.04)


def rd_bike(sc):
    """The raider's chopper parked without him on its kickstand: ape-hangers, skull lamp, flames, fender spikes."""
    import raiders as rd
    from outriders import bike, flames
    K = rd.K
    LAMP = "#ffd070"
    rd.materials(sc)
    sc.material("glow", LAMP, "#fff1b8")
    rd.waste_base(sc, 31, 15.0)
    C = dict(frame="#1d1c1c", tank="#5a1a14", seat=K["LEATHER_DK"], metal=K["CHROME"], tyre=K["RUBBER"])
    with sc.rotated(Y, LEAN, pivot=PV3):
        B = bike(sc, C, yr=7.0, rr=3.3, yf=-11.6, rf=2.8, head=(0, -6.6, 12.8), bars="ape", spokes=10)
        flames(sc, B["tank"], 1, seed=3)
        flames(sc, B["rear"] + np.array([0, -1.0, 2.7]), 1, length=4.2, seed=4, rows=3, gap=0.5, r=0.26)
        __import__("bards").skull(sc, B["lamp"] + np.array([0, -0.3, 0]), (0, -1, 0.1), Z, s=1.1, dark=LAMP)
        sc.capsule(B["head"] - Z * 0.3, B["lamp"] + Y * 0.4, 0.3, None, C["frame"], k=0.05)
        for a in np.linspace(0.35, 2.4, 6):
            n = np.array([0, np.cos(a), np.sin(a)])
            p = B["rear"] + np.array([0, 0.3, 0.4]) + n * (3.3 + 0.5)
            sc.capsule(p - n * 0.2, p + n * 1.0, 0.24, 0.03, K["CHROME"], k=0.03, sharp=1.0)
        fc = B["front"]
        sc.ellipsoid(fc + np.array([0, 0, 0.3]), (0.95, 3.4, 3.2), C["frame"], shell=0.16, k=0.06,
                     clip=((0, 0, -1), fc + np.array([0, 0, 1.6])), clipk=0.05)
        for a in (0.9, 1.5, 2.1):
            n = np.array([0, np.cos(a), np.sin(a)])
            p = fc + np.array([0, 0, 0.3]) + n * 3.3
            sc.capsule(p - n * 0.2, p + n * 0.9, 0.22, 0.03, K["CHROME"], k=0.03, sharp=1.0)
        for s_ in (-1, 1):
            sc.capsule(fc + X * s_ * 0.9 + Z * 1.6, fc + X * s_ * 0.85 + Z * 3.0, 0.2, None, C["frame"], k=0.04)
        # his goggles slung over the bar end
        g = B["grips"][L] + X * 0.2 - Z * 0.55
        for s_ in (-1, 1):
            sc.torus(g + Y * s_ * 0.45, X, 0.32, 0.1, colour=K["CHROME"], k=0.02)
            sc.sphere(g + Y * s_ * 0.45, 0.27, "#2e3a34", k=0.02)
        sc.capsule(B["grips"][L] + X * 0.2, g, 0.07, None, K["LEATHER_DK"], k=0.02)
    kickstand(sc, B["engine"] + np.array([1.5, 0.4, -1.2]), C["frame"])
    return _fig(B["head"], 1.0)


def _fig(head, s, pivot=PV3):
    from characters2 import _beast_fig
    return _beast_fig({"head": rot_point(pivot + s * (np.asarray(head, float) - pivot), Y, LEAN, pivot)})


def orc_bike(sc):
    """The orc war-bike parked without its rider on a kickstand: twin gun over the front wheel, fanged nose plate,
    smoking stack, his spiked pot helmet hung on the bars."""
    import greenskins as gs
    from outriders import bike
    G = gs.G
    gs.materials(sc)
    gs.ov_materials(sc)
    gs.gs_base(sc, 35, radius=15.0)
    Cb = dict(frame=gs.OS["dark"], tank=G["IRON"], seat=G["LEATHER_DK"], metal=G["IRON_LT"], tyre="#1d1b19")
    with sc.rotated(Y, LEAN, pivot=PV3):
        B = bike(sc, Cb, yr=6.8, rr=3.6, yf=-10.6, rf=3.3, head=(0, -6.0, 12.2), bars="flat", w=2.0, knob=0.4)
        H, fc = B["head"], B["front"]
        npc = H + np.array([0, -1.8, -0.6])
        nf = unit((0, -1, 0.35))
        sc.box(npc, (2.2, 0.35, 1.9), 0.2, G["IRON"], axes=(X, nf), k=0.08, noise=(0.03, 4, 0))
        sc.capsule(H, npc + nf * -0.3, 0.45, None, Cb["frame"], k=0.08)
        gs.jaw(sc, npc + nf * 0.36 - unit(np.cross(X, nf)) * 0.6, X, nf, 1.6, 0.55, teeth=5)
        gs.tusk_pair(sc, npc + nf * 0.4 - Z * 1.2, 1.9, fwd=(0, -1, 0.15), s=0.75)
        for x in (-1.8, 1.8):
            for z in (-1.4, 1.4):
                sc.sphere(npc + X * x + unit(np.cross(X, nf)) * z + nf * 0.36, 0.13, G["IRON_LT"], k=0.02)
        gp = H + np.array([0, -0.6, 1.9])
        sc.box(gp - Z * 0.9, (0.5, 0.5, 0.9), 0.1, Cb["frame"], k=0.05)
        gs.heavy_gun(sc, gp, (0, -1, 0.02), Z, ws=1.45)
        sc.box(gp + np.array([1.8, 0.8, -0.6]), (0.6, 0.9, 0.7), 0.1, G["IRON"], k=0.05)
        sc.ellipsoid(fc + Z * 0.3, (1.3, 3.8, 3.6), Cb["frame"], shell=0.18, k=0.06,
                     clip=((0, 0, -1), fc + Z * 1.8), clipk=0.05)
        for s in (-1, 1):
            sc.capsule(fc + X * s * 1.2 + Z * 1.8, fc + X * s * 1.15 + Z * 3.4, 0.22, None, Cb["frame"], k=0.04)
        gs.stack(sc, B["tail"] + np.array([1.5, 0.6, -1.2]), 6.5, 0.55, seed=35, lean=(0.1, 0.35, 1))
        sc.capsule(B["engine"] + np.array([1.3, 0.6, 0.6]), B["tail"] + np.array([1.5, 0.6, -1.0]), 0.42, None,
                   Cb["frame"], k=0.06)
        gs.emblem(sc, B["tank"] + X * 1.4, X, s=1.4)
        gs.emblem(sc, B["tank"] - X * 1.4, -X, s=1.4)
        # spiked pot helmet on the seat
        hc = B["seat"] + Z * 0.15
        sc.ellipsoid(hc, (1.35, 1.45, 1.2), G["IRON"], k=0.08, clip=((0, 0, -1), hc + Z * 0.05), clipk=0.05)
        sc.torus(hc + Z * 0.12, Z, 1.38, 0.16, colour=G["IRON_LT"], k=0.03)
        sc.capsule(hc + Z * 1.0, hc + Z * 2.0, 0.28, 0.03, G["IRON_LT"], k=0.03, sharp=1.0)
    kickstand(sc, B["engine"] + np.array([1.6, 0.4, -1.2]), Cb["frame"])
    return _fig(B["head"], 1.0)


def pa_bike(sc):
    """The power-armour outrider's heavy bike parked without him on its kickstand, the chevron lit on its nose."""
    import powerarmour as pa
    A = pa.A
    pa.materials(sc)
    pa.pa_base(sc, 28, radius=15, slabs=False)
    with sc.scaled(pa.PS):
        with sc.rotated(Y, LEAN, pivot=PV3):
            bars, pegs = pa.bike(sc)
            for e in (-1, 1):  # the footpegs hung off the rider's boots: brace them to the engine block
                sc.capsule((e * 1.5, -2.2, 7.2), (e * 2.1, -3.4, 6.1), 0.3, None, A["GUN"], k=0.05)
            for e in (-1, 1):
                pts = []
                for t in np.linspace(0, 1.8, 6):
                    q = sc.surface(np.array([e * t * 0.8, -12.0, 13.4 - t * 0.35]), (0, 1, 0), reach=8)
                    if q is not None:
                        pts.append(q)
                if len(pts) > 1:
                    with sc.detail(0.06):
                        sc.chain(pts, [0.15] * len(pts), A["CHEV"], k=0.03, sharp=1.0, mat="glow")
        kickstand(sc, (1.7, 0.2, 6.6), A["GUN"], foot_out=1.3)
    return _fig((0, -7.3, 12.6), pa.PS)


def sq_bike(sc):
    """The squad hover-bike powered down: no repulsor wash, the vents capped, set down on its landing skids on the
    ground (no flight stand); the rider's helmet left on the seat."""
    import squad as sq
    from riders import hover_bike, S_SQ, PV, BASE_R
    from characters2 import std_material
    P = sq.P
    sq.materials(sc); std_material(sc)
    sq.squad_base(sc, 42, radius=BASE_R, rocks=[(9.5, 6.0, 1.3, 1.0, 0.5), (-9.0, -7.5, 1.1, 0.9, 0.4)])
    DROP = 1.7
    AD, G, GL = P["ARMOR_DK"], P["GUN"], P["GUN_LT"]
    with sc.scaled(S_SQ, pivot=PV):
        with moved(sc, (0, 0, -DROP)):
            hover_bike(sc)
            for y in (-5.6, 4.6):  # vent caps over the dark repulsor rings
                sc.cylinder((0, y, 5.8), Z, 1.75, 0.32, 0.12, AD, k=0.06)
                for a in np.linspace(0, np.pi, 4, endpoint=False):
                    sc.capsule((1.3 * np.cos(a), y + 1.3 * np.sin(a), 5.5), (-1.3 * np.cos(a), y - 1.3 * np.sin(a), 5.5),
                               0.07, None, GL, k=0.02)
            for s_ in (-1, 1):  # the foot boards hung off the rider's boots: brace them to the keel
                for dy in (-1.0, 0.4):
                    sc.capsule((s_ * 0.9, -2.3 + dy, 7.2), (s_ * 1.9, -2.3 + dy, 6.6), 0.22, None, G, k=0.04)
            # helmet left on the seat, visor forward
            hc = np.array([0, 1.3, 10.6])
            sc.ellipsoid(hc, (0.95, 1.1, 0.95), P["ARMOR"], k=0.1, clip=((0, 0, -1), hc - Z * 0.45), clipk=0.05)
            sc.ellipsoid(hc + (0, -0.15, 0.05), (1.0, 1.05, 0.32), P["VISOR"], k=0.03,
                         clip=((0, 1, 0), hc + (0, -0.35, 0)), clipk=0.03, mat="gloss")
            sc.capsule(hc + (0, -0.4, 0.9), hc + (0, 0.9, 0.85), 0.12, None, P["STRIPE"], k=0.03)
        # landing skids: struts from the pods down to two rails on the ground
        zt = 6.5 - 0.75 - DROP + 0.3
        for s_ in (-1, 1):
            sc.capsule((s_ * 1.7, -8.0, 3.3), (s_ * 1.7, 7.0, 3.3), 0.3, None, G, k=0.05)
            for y in (-8.0, 7.0):
                sc.capsule((s_ * 1.7, y, 3.3), (s_ * 1.6, y + (-0.6 if y < 0 else 0.6), 3.7), 0.28, 0.24, G, k=0.05)
            for y in (-5.6, 4.6):
                for dy in (-0.7, 0.7):
                    sc.capsule((s_ * 0.9, y + dy, zt), (s_ * 1.7, y + dy, 3.35), 0.24, None, GL, k=0.05)
                sc.box((s_ * 1.7, y, 3.32), (0.45, 1.3, 0.14), 0.08, AD, k=0.04)  # foot pads
    from characters2 import _beast_fig
    return _beast_fig({"head": np.array(PV + S_SQ * (np.array([0, -5.8, 9.2 - DROP]) - PV))})


# ---------------------------------------------------------------- registry
def _crewed_all():
    import vehicles as vh
    import wasteland as wl
    import greenskins as gs
    import powerarmour as pa
    V = vh.VEHICLES
    return {
        "sq_jeep_crewed": crewed(V["sq_jeep"], _sq_jeep_crew),
        "sq_car_crewed": crewed(V["sq_car"], _sq_car_crew),
        "rd_jeep_crewed": crewed(wl.WASTELAND["rd_jeep"], _rd_jeep_crew),
        "pa_jeep_crewed": crewed(pa.POWER_ARMOUR["pa_jeep"], _pa_jeep_crew),
        "orc_jeep_crewed": crewed(gs.ORC_VEHICLES["orc_jeep"], _orc_jeep_crew),
        "orc_car_crewed": crewed(gs.ORC_VEHICLES["orc_car"], _orc_car_crew),
    }


CREWS_B = dict(_crewed_all(), rd_bike=rd_bike, orc_bike=orc_bike, pa_bike=pa_bike, sq_bike=sq_bike)
