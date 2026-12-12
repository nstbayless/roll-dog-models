"""Outriders and packrats for the raiders, cultists and orcs (lg/sq/mr have theirs in riders.py).
  rd_rider    chopper with ape-hanger bars, fender spikes, a skull headlamp and painted flames; the rider fires a
              sawn-off one-handed out to the side
  ct_rider    a black-and-brass road shrine: bone fairing with a mask's eye slits, candles burning on the bars, a
              censer smoking from the tail; the hooded rider levels a bolt rifle one-handed
  orc_rider   crude scrap war-bike: knobbly tyres, a big twin gun bolted over the front wheel, tusks and a fanged
              jaw on the nose, a smoking exhaust stack; the orc hunched over the bars, roaring
  rd_packrat  raider staggering under scavenged junk and biker kit: tyres, a car door, exhaust, helmet, beer, chain
  ct_packrat  cultist bowed under a reliquary, scroll cases, candles, a bundle of bones and a bell
  orc_packrat orc hauling loot: a barrel, a cooking pot, a string of stolen helmets and a whole roast boar leg
  rd_wounded  raider on one knee leaning on his planted rifle, a hand on the bloody rag round his thigh, a cracked lens
  ct_wounded  cultist on one knee in a torn robe, hand to his bleeding side, cracked mask, a snuffed candle dropped
  orc_wounded orc on one knee leaning on his war rifle, left arm bandaged, a tusk snapped off, snarling
  rd_flyer    raider mid-leap on a jet pack of two fire extinguishers and a leaking fuel can; chain and sawn-off
  ct_flyer    cultist swooping on huge tattered bat wings, a long scoped rifle shouldered
  orc_flyer   orc riding a huge crude rocket strapped to his back, whooping, swinging a cleaver
Flyers are mid-leap on the clear flight stand (body.flight_stand), thrust plumes rooted in their nozzles.
Riders sit on their machines with the base (bigger, radius 15) under the wheels; packrats carry their weapon slung.
Shared: wheel / bike (the machine, returning grips, pegs and lamp), rider_legs, pack_frame / lash, strap_hands."""
import numpy as np

from body import R, L, sgn, base, flight_stand
from scene import unit, shade, perp_frame, rot_point
from squad import place_hand, hold, KNEEL, KNEEL_DROP
from marines import grip_on, muzzle_flash

X, Y, Z = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])

# rider stance: knees forward and out round the tank, feet back on the pegs
RIDE = (((-2.6, -4.2, 12.4), (-2.5, -3.2, 7.3), (0, -1, -0.35)), ((2.6, -4.2, 12.4), (2.5, -3.2, 7.3), (0, -1, -0.35)))
RIDE_DROP = 4.1
LOAD_S = 2.0  # packrat loads are drawn this much bigger, about the top of the rucksack
STAGGER = (((-2.3, -1.8, 9.4), (-2.6, -0.6, 4.1), (-0.4, -1, 0)), ((2.2, 1.6, 9.3), (2.5, 3.6, 4.2), (0.3, -1, 0)))
TOES = {R: (0, -1, -0.35), L: (0, -1, -0.35)}


# ---------------------------------------------------------------- the machine
def wheel(sc, c, r, w, tyre, hub, knobs=18, knob=0.2, spokes=0):
    c = np.asarray(c, float)
    sc.cylinder(c, X, r, w / 2, min(w * 0.3, r * 0.3), tyre, k=0.1)
    for a in np.linspace(0, 2 * np.pi, knobs, endpoint=False):
        rr = np.array([0, np.cos(a), np.sin(a)])
        sc.box(c + rr * (r - 0.05), (w / 2 * 0.85, 0.3 * r / 3, knob), 0.07, tyre,
               axes=(X, (0, -np.sin(a), np.cos(a))), k=0.05)
    sc.cylinder(c, X, r * 0.6, w / 2 + 0.06, 0.1, hub, k=0.06)
    sc.cylinder(c, X, r * 0.22, w / 2 + 0.25, 0.08, shade(hub, 0.7), k=0.05)
    for i in range(spokes):
        a = i * 2 * np.pi / spokes
        rr = np.array([0, np.cos(a), np.sin(a)])
        for s in (-1, 1):
            sc.capsule(c + X * s * (w / 2 + 0.1) + rr * r * 0.2, c + X * s * (w / 2) + rr * r * 0.62, 0.07, None,
                       shade(hub, 0.85), k=0.02)


def bike(sc, C, yr=6.6, rr=3.3, yf=-11.0, rf=2.9, head=(0, -6.4, 12.4), seat_y=1.0, seat_z=10.6, bars="ape", w=1.5,
         knob=0.2, spokes=0, steer=0.0):
    """A motorbike, front toward -Y, wheels on the base top (z = 3). C: colours frame, tank, seat, metal, tyre.
    steer: the front wheel and forks turned this many radians about the steering axis (positive: toward +X).
    Returns a dict of anchor points: grips {R, L}, pegs {R, L}, head, lamp, front/rear axles, engine, tank,
    seat top, tail, steer (a context manager that turns whatever is drawn inside it with the front wheel)."""
    FR, TK, SE, MT, TY = C["frame"], C["tank"], C["seat"], C["metal"], C["tyre"]
    Rc, Fc, H = np.array([0, yr, 3.0 + rr]), np.array([0, yf, 3.0 + rf]), np.array(head, float)
    turned = lambda: sc.rotated(H - Fc, steer, pivot=Fc)  # noqa: E731
    wheel(sc, Rc, rr, w * 1.3, TY, MT, knob=knob, spokes=spokes)
    with turned():
        wheel(sc, Fc, rf, w, TY, MT, knob=knob, spokes=spokes)
        sc.capsule(Fc - X * 1.3, Fc + X * 1.3, 0.34, None, MT, k=0.03)
    piv = np.array([0, 2.4, 6.3])
    for s in (-1, 1):
        sc.capsule(Rc + X * s * 1.2, piv + X * s * 1.0, 0.48, 0.52, FR, k=0.06)  # swingarm
    sc.capsule(Rc - X * 1.45, Rc + X * 1.45, 0.36, None, MT, k=0.03)
    E =np.array([0, -0.9, 6.5])
    sc.box(E, (1.75, 2.4, 1.75), 0.55, MT, k=0.12)  # crankcase
    for s in (-1, 1):  # V-twin cylinders with fins
        ax = unit((0, s * 0.65, 1))
        c = E + np.array([0, s * 0.95, 1.55])
        sc.cylinder(c, ax, 1.05, 1.1, 0.25, MT, k=0.06)
        for t in np.linspace(-0.6, 0.6, 5):
            sc.cylinder(c + ax * t, ax, 1.35, 0.09, 0.04, shade(MT, 0.8), k=0.02)
    sr = np.array([0, seat_y + 2.4, seat_z - 0.5])
    sc.capsule(H, sr, 0.62, 0.55, FR, k=0.08)                                   # backbone
    sc.capsule(H, E + np.array([0, -2.2, -0.7]), 0.6, 0.55, FR, k=0.08)         # down tube
    sc.capsule(E + np.array([0, -2.2, -1.1]), piv, 0.5, None, FR, k=0.06)       # cradle under the engine
    sc.capsule(sr, piv, 0.52, None, FR, k=0.06)                                  # seat post
    fd = unit(Fc - H)
    with turned():
        for s in (-1, 1):
            sc.capsule(H + X * s * 0.95 - fd * 0.7, Fc + X * s * 0.95, 0.48, 0.4, MT, k=0.05)  # fork legs
        sc.box(H - fd * 0.5, (1.5, 0.65, 0.5), 0.2, FR, axes=(X, unit(np.cross(X, fd))), k=0.05)  # triple clamp
    tf = np.array([0, H[1] + 1.6, H[2] - 0.3])
    tb = np.array([0, seat_y - 1.7, seat_z + 0.35])
    tc = (tf + tb) / 2 + Z * 0.55
    sc.ellipsoid(tc, (1.45, np.linalg.norm(tb - tf) / 2 + 0.6, 1.05), TK, axes=(X, unit(tb - tf)), k=0.2)  # tank
    sc.box((0, seat_y, seat_z), (1.4, 2.0, 0.45), 0.4, SE, k=0.12)              # seat
    sc.ellipsoid(Rc + np.array([0, 0.3, 0.4]), (1.15, rr + 0.5, rr + 0.4), FR, shell=0.18, k=0.08,
                 clip=((0, 0, -1), Rc + np.array([0, 0, 0.6])), clipk=0.05)  # rear fender
    sc.sphere(Rc + np.array([0, -1.6, rr + 0.35]), 0.6, FR, k=0.15)             # fender bridge onto the seat post
    for s in (-1, 1):
        sc.capsule(E + np.array([s * 1.6, -0.6, -0.5]), np.array([s * 1.95, yr + 1.6, 5.5]), 0.45, 0.5, MT, k=0.05)
    pegs = {}
    for sd in (R, L):
        s = sgn(sd)
        p = np.array([s * 2.5, -3.3, 6.0])
        sc.capsule(np.array([s * 1.3, -3.0, 5.9]), p, 0.32, 0.34, MT, k=0.04)
        pegs[sd] = p
    grips = {}
    for sd in (R, L):
        s = sgn(sd)
        with turned():  # the bars turn with the forks
            if bars == "ape":
                g = H + np.array([s * 3.3, 0.9, 6.1])
                sc.chain([H + X * s * 0.6, H + X * s * 0.9 + Z * 4.6, H + np.array([s * 1.7, 0.6, 5.9]),
                          g + X * s * 0.4], [0.36, 0.32, 0.32, 0.32], MT, k=0.05)
            else:
                g = H + np.array([s * 3.0, 0.7, 1.5])
                sc.chain([H + X * s * 0.6, H + np.array([s * 1.6, 0.4, 1.2]), g + X * s * 0.4], [0.36, 0.34, 0.34],
                         MT, k=0.05)
            sc.capsule(g - X * s * 0.5, g + X * s * 0.55, 0.36, None, "#1a1a1a", k=0.04)  # rubber grip
        grips[sd] = rot_point(g, H - Fc, steer, Fc) if steer else g
    lamp = H + np.array([0, -1.4, -0.7])
    return dict(grips=grips, pegs=pegs, head=H, lamp=lamp, front=Fc, rear=Rc, engine=E, tank=tc,
                seat=np.array([0, seat_y, seat_z + 0.45]), tail=sr, fork=fd, steer=turned)


def hands_on_bars(f, grips, sides=(R, L)):
    for sd in sides:
        grip_on(f, sd, grips[sd] - X * sgn(sd) * 0.15, X, (0, -0.45, -1), pole=(sgn(sd), 0.7, -0.6))


def flames(sc, c, n_side, length=3.2, colours=("#d0501c", "#f0a830"), seed=0, rows=4, gap=0.3, r=0.22):
    """Hot-rod flames painted on a curved surface: tongues probed on from the side, licking back along +Y."""
    rng = np.random.default_rng(seed)
    for s in (-1, 1):
        for i in range(rows):
            z = c[2] - gap * (rows - 1) / 2 + i * gap
            y0 = c[1] - 1.3 + rng.uniform(-0.2, 0.2)
            ln = length * rng.uniform(0.55, 1.0)
            pts = []
            for t in np.linspace(0, 1, 7):
                y = y0 + t * ln
                zz = z + np.sin(t * 3.0 + i) * 0.18 * t
                q = sc.surface(np.array([s * 6.0, y, zz]), (-s, 0, 0), reach=7)
                if q is not None:
                    pts.append(q + X * s * 0.03)
            if len(pts) > 2:
                sc.chain(pts, list(np.linspace(r, 0.05, len(pts))), colours[i % 2], k=0.04, sharp=1.0)


# ---------------------------------------------------------------- packs
def strap_hands(sc, f, colour, hands=(R, L)):
    """Shoulder straps over the chest, fists gripping them."""
    for sd in (R, L):
        s = sgn(sd)
        top = f.J["shoulder" + sd] + np.array([-s * 0.9, 0.2, 0.75])
        bot = f.t(s * 2.0, -0.6, 17.9)
        fw = unit(f.t(0, -1, 21.4) - f.t(0, 0, 21.4))
        q = sc.surface(f.t(s * 1.4, -7, 21.4), -fw, reach=9)
        q = q if q is not None else f.t(s * 1.4, -1.8, 21.4)
        mid = q + fw * 0.18
        sc.chain([top, mid, bot], [0.2, 0.2, 0.2], colour, k=0.06)
        if sd in hands:
            place_hand(f, sd, mid + fw * 0.4, unit(Z + fw * 0.15), -fw, "fist", pole=(s, 0.3, -1.0))


def pack_frame(sc, f, colour, wood, along=0.0):
    """A rucksack on the back with a pole frame rising from it. Returns (anchor on top of the rucksack, side,
    back, up). along (0..1) tips the whole pack forward to lie along a leaning spine."""
    o = f.t(0, 0, 21.0)
    sx, bk = unit(f.t(1, 0, 21.0) - o), unit(f.t(0, 1, 21.0) - o)
    up = unit(Z + bk * 0.12)
    if along:
        spine = unit(f.t(0, 0, 23.0) - f.t(0, 0, 17.0))
        up = unit(up * (1 - along) + spine * along)
        bk = unit(np.cross(sx, up))
        bk = bk if np.dot(bk, unit(f.t(0, 1, 21.0) - o)) > 0 else -bk
    q0 = f.t(0, 0, 20.6) + bk * 8 if along else f.t(0, 8, 20.6)
    q = sc.surface(q0, -bk, reach=9)
    q = q if q is not None else f.t(0, 0, 20.6) + bk * 2.0
    c = q + bk * 1.25
    sc.box(c, (2.1, 1.35, 3.1), 0.6, colour, axes=(sx, bk), k=0.25, noise=(0.04, 4, 0))
    for s in (-1, 1):
        sc.capsule(c + sx * s * 2.0 + bk * 0.9 - up * 3.4, c + sx * s * 2.0 + bk * 0.9 + up * 3.4, 0.24, 0.22, wood, k=0.05)
    return c + up * 3.1, sx, bk, up


def upper_poles(sc, a, sx, bk, up, wood, h=3.2):
    """The frame poles above the rucksack: drawn inside the load's scaled block so the load stays lashed to them."""
    for s in (-1, 1):
        sc.capsule(a + sx * s * 2.0 / LOAD_S + bk * 0.9 / LOAD_S - up * 0.2, a + sx * s * 2.0 / LOAD_S + bk * 0.9 / LOAD_S
                   + up * h, 0.2, 0.18, wood, k=0.05)
    sc.capsule(a - sx * 2.0 / LOAD_S + bk * 0.9 / LOAD_S + up * h * 0.9, a + sx * 2.0 / LOAD_S + bk * 0.9 / LOAD_S
               + up * h * 0.9, 0.18, None, wood, k=0.05)


KIT_RD = dict(sack="#6a5e48", roll="#4a5a6a", pot="#3a3a3a", metal="#9a9ca0", leather="#2e1e16", rope="#8a7450",
              glass="#ffd070")
KIT_CT = dict(sack="#5a1a1e", roll="#3e1014", pot="#7a5e28", metal="#a8843a", leather="#1a1414", rope="#8a7450",
              glass="#ffb040")
KIT_ORC = dict(sack="#6a5a3e", roll="#4e3522", pot="#1d1b19", metal="#5a5a5e", leather="#2e1f15", rope="#8a7450",
               glass="#ffc060")


def overload(sc, a, sx, bk, up, wood, K, seed=0, h=3.2, span=2.7):
    """The classic overloaded-pack silhouette, drawn inside the load's scaled block: bulging bundles out past both
    shoulders, a bedroll, and a crossbar at the top of the frame with pots, a mug, a lantern, a boot and a coil of
    rope swinging off it on cords."""
    rng = np.random.default_rng(seed)
    pb = bk * 0.9 / LOAD_S
    for s in (-1, 1):  # big bundles bulging out either side
        c = a + sx * s * 2.1 + bk * 0.55 + up * 0.35
        sc.ellipsoid(c, (1.15, 1.0, 1.5), K["sack"], axes=(sx, bk), k=0.3, noise=(0.05, 4, 0))
        sc.torus(c + up * 0.4, up, 0.9, 0.1, Rv=0.8, u=sx, colour=K["rope"], k=0.03)
        sc.ellipsoid(c + sx * s * 0.2 + up * 1.55, (0.75, 0.7, 0.55), K["sack"], axes=(sx, bk), k=0.25,
                     noise=(0.05, 4, 0))
    br = a + up * 0.15 + bk * 1.5  # bedroll strapped across the back of the heap
    sc.capsule(br - sx * 2.8, br + sx * 2.8, 0.75, None, K["roll"], k=0.1)
    for e in (-1.8, 1.8):
        sc.torus(br + sx * e, sx, 0.8, 0.09, colour=K["leather"], k=0.03)
    top = a + up * h * 0.92 + pb
    sc.capsule(top - sx * span, top + sx * span, 0.17, None, wood, k=0.05)  # crossbar
    kinds = ("pot", "mug", "lantern", "boot", "coil", "pot")
    xs = np.linspace(-span + 0.25, span - 0.25, len(kinds))
    for kind, x in zip(kinds, xs):
        if abs(x) < 1.0 and kind != "lantern":
            x = 1.0 * np.sign(x) if x else 1.0
        hang = top + sx * x + bk * 0.25
        ln = rng.uniform(0.9, 1.6)
        sw = sx * rng.uniform(-0.25, 0.25) + bk * rng.uniform(0.0, 0.3)
        end = hang - up * ln + sw
        sc.capsule(hang, end, 0.06, None, K["rope"], k=0.02)
        if kind == "pot":
            c = end - up * 0.55
            sc.ellipsoid(c, (0.6, 0.6, 0.45), K["pot"], axes=(sx, bk), k=0.06, mat="metal")
            sc.torus(c + up * 0.3, up, 0.6, 0.06, colour=K["pot"], k=0.02)
            sc.capsule(end, c + up * 0.3 + sx * 0.6, 0.05, None, K["metal"], k=0.02)
            sc.capsule(end, c + up * 0.3 - sx * 0.6, 0.05, None, K["metal"], k=0.02)
        elif kind == "mug":
            c = end - up * 0.4
            sc.cylinder(c, up, 0.32, 0.36, 0.05, K["metal"], k=0.03, mat="metal")
            sc.torus(c + sx * 0.36, bk, 0.2, 0.06, colour=K["metal"], k=0.02)
        elif kind == "lantern":
            c = end - up * 0.55
            sc.box(c, (0.32, 0.32, 0.42), 0.06, K["metal"], axes=(sx, bk), k=0.03, mat="metal")
            sc.sphere(c, 0.26, K["glass"], k=0.03, mat="glow")
            sc.cylinder(c + up * 0.5, up, 0.25, 0.1, 0.04, K["metal"], k=0.02)
            sc.torus(c + up * 0.7, bk, 0.18, 0.05, colour=K["metal"], k=0.02)
        elif kind == "boot":
            c = end - up * 0.7
            sc.capsule(end, c - up * 0.3, 0.3, 0.32, K["leather"], k=0.08)
            sc.ellipsoid(c - up * 0.45 + bk * 0.35, (0.3, 0.6, 0.25), K["leather"], axes=(sx, bk), k=0.1)
        else:  # coil of rope
            c = end - up * 0.5
            for j in range(3):
                sc.torus(c + bk * (0.08 * j - 0.08), bk, 0.55, 0.1, colour=K["rope"], k=0.03, noise=(0.02, 12, 2))


def lash(sc, c, a1, a2, rx, ry, colour="#8a7450", r=0.14):
    sc.torus(c, np.cross(a1, a2), rx, r, Rv=ry, u=a1, colour=colour, k=0.04, noise=(0.02, 12, 2))


# ---------------------------------------------------------------- raiders
def rd_rider(sc):
    """Raider on a chopper: ape-hanger bars, a skull headlamp with glowing sockets, flames licking back along the
    tank, spikes along both fenders. Left fist on the bar, he leans out and fires a sawn-off one-handed."""
    import raiders as rd
    K = rd.K
    SKIN = "#8a5a3e"
    LAMP = "#ffd070"
    rd.materials(sc)
    sc.material("glow", LAMP, "#fff1b8")
    rd.waste_base(sc, 31, 15.0)
    C = dict(frame="#1d1c1c", tank="#5a1a14", seat=K["LEATHER_DK"], metal=K["CHROME"], tyre=K["RUBBER"])
    # in motion: banked into a left-hand bend about the tyres' contact line, the front wheel turned into it
    LEAN_, STEER = 0.2, 0.3
    with sc.rotated(Y, LEAN_, pivot=(0, 0, 3.0)):
        B = bike(sc, C, yr=7.0, rr=3.3, yf=-11.6, rf=2.8, head=(0, -6.6, 12.8), bars="ape", spokes=10,
                 steer=STEER)
        flames(sc, B["tank"], 1, seed=3)
        flames(sc, B["rear"] + np.array([0, -1.0, 2.7]), 1, length=4.2, seed=4, rows=3, gap=0.5, r=0.26)  # fender
        rd_skull = __import__("bards").skull
        with B["steer"]():
            rd_skull(sc, B["lamp"] + np.array([0, -0.3, 0]), (0, -1, 0.1), Z, s=1.1, dark=LAMP)
            sc.capsule(B["head"] - Z * 0.3, B["lamp"] + Y * 0.4, 0.3, None, C["frame"], k=0.05)
        for c_, rr_ in ((B["rear"], 3.3),):
            for a in np.linspace(0.35, 2.4, 6):  # spikes along the rear fender
                n = np.array([0, np.cos(a), np.sin(a)])
                p = c_ + np.array([0, 0.3, 0.4]) + n * (rr_ + 0.5)
                sc.capsule(p - n * 0.2, p + n * 1.0, 0.24, 0.03, K["CHROME"], k=0.03, sharp=1.0)
        with B["steer"]():  # the front fender turns with the wheel
            fc = B["front"]
            sc.ellipsoid(fc + np.array([0, 0, 0.3]), (0.95, 3.4, 3.2), C["frame"], shell=0.16, k=0.06,
                         clip=((0, 0, -1), fc + np.array([0, 0, 1.6])), clipk=0.05)  # front fender over the tyre
            for a in (0.9, 1.5, 2.1):
                n = np.array([0, np.cos(a), np.sin(a)])
                p = fc + np.array([0, 0, 0.3]) + n * 3.3
                sc.capsule(p - n * 0.2, p + n * 0.9, 0.22, 0.03, K["CHROME"], k=0.03, sharp=1.0)
            sc.capsule(fc + X * 0.9 + Z * 1.6, fc + X * 0.85 + Z * 3.0, 0.2, None, C["frame"], k=0.04)  # fender stays
            sc.capsule(fc - X * 0.9 + Z * 1.6, fc - X * 0.85 + Z * 3.0, 0.2, None, C["frame"], k=0.04)
        # the rider
        f = rd.RFigure(sc, SKIN, build="muscular", drop=RIDE_DROP, lean=0.2, twist=-0.25, head_turn=-0.55,
                       head_tilt=-0.05)
        for sd, (kn, an, ft) in zip((R, L), RIDE):
            f.leg(sd, kn, an, foot=ft, grounded=False)
        f.trousers("#2e2a26", thick=0.24)
        rd.boots(f, K["LEATHER_DK"], height=0.5, cuff=K["CHROME"], free=TOES)
        f.torso()
        rd.biker_cut(sc, f, K["LEATHER_DK"])
        f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.45)
        hands_on_bars(f, B["grips"], sides=(L,))
        d = unit((-1, -0.3, 0.06))
        from greenskins import pistol_hand
        pistol_hand(f, R, f.J["shoulderR"] + np.array([-5.6, -1.4, -0.2]), d, pole=(0, 0.5, -1))
        for sd in (R, L):
            rd.spiked_band(sc, f, sd, K["LEATHER_DK"], at=0.3, n=5)
        g, ga = f.J["gripR"], unit(f.J["gripaxisR"])
        with sc.scaled(1.55, pivot=g):
            rd.sawn_off(sc, g, ga, d)
        muzzle_flash(sc, g + (ga * 0.65 + d * 3.1) * 1.55, d, seed=31)
        f.head()
        rd.knit_brows(sc, f, "#1a1210", 1.0)
        rd.bared_teeth(sc, f, gape=0.25, width=0.5)
        rd.mohawk(sc, f, "#7a1e16", tall=1.2)
        rd.goggles(sc, f, on_eyes=False)
    f.J = {k: (v if np.shape(v) != (3,) else rot_point(v, Y, LEAN_, (0, 0, 0) if "axis" in k else (0, 0, 3.0)))
           for k, v in f.J.items()}
    return f


def rd_packrat(sc):
    """Raider scavenger bent double under a teetering heap of salvage and biker kit lashed to a pole frame: two
    tyres, a car door, a hubcap, a jerrycan, a toaster, a chrome exhaust pipe, a skull-painted helmet, a crate of
    beer, oil cans and a coil of heavy chain. Scrap SMG slung at his hip."""
    import raiders as rd
    K = rd.K
    SKIN = "#b08060"
    f = rd.raider(sc, 32, SKIN, legs=STAGGER, build="avg", drop=1.3, lean=0.55, head_tilt=-0.5, head_turn=0.3,
                  twist=0.1)
    f.trousers(K["CLOTH"], thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.45)
    f.torso(colour=K["CLOTH"])
    f.shirt(K["CLOTH"], thick=0.18, noise=(0.07, 4, 0))
    c_belt = f.belt(17.5, K["LEATHER_DK"], K["SCRAP"])
    a, sx, bk, up = pack_frame(sc, f, "#5a5040", K["WOOD"])
    strap_hands(sc, f, K["LEATHER_DK"])
    for sd in (R, L):
        f.sleeve(sd, K["CLOTH"], thick=0.18, to=0.55, noise=(0.07, 4, 0))
        f.wraps(sd, K["LEATHER"], 0.6)
    jc = a - up * 3.1 + bk * 1.8 - up * 0.6  # jerrycan strapped to the back of the rucksack
    sc.box(jc, (1.2, 0.65, 1.4), 0.2, "#4a5a3a", axes=(sx, bk), k=0.08)
    sc.capsule(jc + up * 1.5 - sx * 0.5, jc + up * 1.5 + sx * 0.5, 0.15, None, "#4a5a3a", k=0.04)
    # the heap, bottom to top, each piece resting on the last
    with sc.scaled(LOAD_S, pivot=a):  # a towering, comical load
        upper_poles(sc, a, sx, bk, up, K["WOOD"])
        overload(sc, a, sx, bk, up, K["WOOD"], KIT_RD, seed=2)
        T = K["RUBBER"]
        t1 = a + up * 0.65 + bk * 0.5
        for i, tc in enumerate((t1, t1 + up * 1.25 + sx * 0.25 + bk * 0.2)):
            sc.torus(tc, up, 2.3, 0.62, colour=T, k=0.1)
            for j in range(12):
                ang = j * 2 * np.pi / 12
                rr = np.cos(ang) * sx + np.sin(ang) * bk
                sc.box(tc + rr * 2.9, (0.18, 0.3, 0.55), 0.05, T, axes=(np.cross(up, rr), rr), k=0.04)
        lash(sc, t1 + up * 0.6, sx, bk, 2.5, 2.2, r=0.13)
        top_t = t1 + up * 1.9 + sx * 0.25 + bk * 0.2
        sc.box(top_t + up * 1.6, (1.6, 1.5, 1.6), 0.4, "#6a6460", axes=(sx, bk), k=0.15)  # crate of parts
        tq = top_t + up * 3.2 + bk * -0.1
        sc.box(tq + up * 0.75, (1.2, 0.75, 0.8), 0.3, K["CHROME"], axes=(sx, bk), k=0.1)  # toaster
        for e in (-0.4, 0.4):
            sc.box(tq + up * 1.5 + sx * e, (0.12, 0.5, 0.1), 0.03, None, axes=(sx, bk), op="s", k=0.02)
        sc.capsule(tq + sx * 1.2 + up * 0.8, tq + sx * 1.5 + up * 0.8, 0.12, None, "#1a1a1a", k=0.02)  # lever
        sc.chain([tq + bk * 0.7 + up * 0.4, tq + bk * 1.3 + up * 0.2 - sx * 0.6, tq + bk * 1.5 - up * 1.2 - sx * 1.0],
                 [0.1, 0.1, 0.1], "#1a1a1a", k=0.04)  # dangling flex
        # biker kit jammed into the heap: a chrome exhaust pipe sticking out, a skull-painted lid on a cord, a
        # crate of beer bottles, oil cans, a coil of heavy chain over it all
        ex0 = top_t + up * 2.0 - sx * 1.1 + bk * 0.5
        ex1 = ex0 + unit(up * 1.0 - sx * 0.7 + bk * 0.2) * 3.6
        sc.chain([ex0, (ex0 + ex1) / 2 + sx * 0.25, ex1], [0.42, 0.4, 0.4], K["CHROME"], k=0.08, mat="metal")
        ed = unit(ex1 - (ex0 + ex1) / 2)
        sc.cylinder(ex1 + ed * 0.35, ed, 0.6, 0.45, 0.1, K["CHROME"], k=0.05)  # flared tip
        sc.cylinder(ex1 + ed * 0.6, ed, 0.42, 0.3, 0.02, None, op="s", k=0.02)
        sc.box((ex0 + ex1) / 2 + sx * 0.25 + ed * 0.2, (0.55, 0.75, 0.08), 0.04, "#1a1a1a",
               axes=(unit(np.cross(ed, bk)), ed), k=0.03)  # heat shield
        hc = top_t + up * 1.6 + sx * 1.9 + bk * -0.9  # helmet swinging off the crate on a strap
        sc.ellipsoid(hc, (0.95, 1.05, 0.85), "#151515", axes=(sx, bk), k=0.1, mat="gloss",
                     clip=(-up, hc - up * 0.25), clipk=0.08)
        sc.torus(hc - up * 0.2, up, 0.98, 0.1, colour=K["CHROME"], k=0.03)
        sc.ellipsoid(hc - bk * 0.88 + up * 0.25, (0.42, 0.12, 0.42), "#d8d0b8", axes=(sx, bk), k=0.03)  # skull
        for e in (-0.16, 0.16):
            sc.sphere(hc - bk * 0.98 + up * 0.3 + sx * e, 0.11, "#151515", k=0.02)
        sc.capsule(hc + up * 0.4, top_t + up * 2.6 + sx * 1.4 - bk * 0.6, 0.08, None, K["LEATHER_DK"], k=0.02)
        bx = top_t + up * 2.4 + sx * 0.9 + bk * 0.9  # beer crate wedged behind the toaster, bottle necks up
        sc.box(bx, (0.95, 0.75, 0.5), 0.1, "#7a2a1a", axes=(sx, bk), k=0.05)
        for i_ in range(3):
            for j_ in range(2):
                q_ = bx + sx * (i_ - 1) * 0.6 + bk * (j_ - 0.5) * 0.7 + up * 0.5
                sc.capsule(q_, q_ + up * 0.65, 0.22, 0.1, ("#3a5a2a", "#5a3a1a")[(i_ + j_) % 2], k=0.06, mat="gloss")
                sc.cylinder(q_ + up * 0.8, up, 0.12, 0.08, 0.02, K["BRASS"], k=0.02)
        for e, h_ in ((-0.6, 1.0), (0.5, 0.8)):  # oil cans
            oc = a + up * 0.3 - sx * (2.1 + e * 0.2) - bk * (0.9 - e)
            sc.cylinder(oc, up, 0.45, h_ * 0.5, 0.06, "#2a4a6a" if e < 0 else "#8a2a1a", k=0.04, mat="gloss")
            sc.capsule(oc + up * h_ * 0.5, oc + up * (h_ * 0.5 + 0.35) + sx * 0.1, 0.1, 0.07, K["CHROME"], k=0.02)
        from hostages import link_chain
        cp = [top_t + up * 0.6 + sx * 2.3 + bk * 0.2, top_t + up * 1.2 + sx * 0.6 - bk * 0.9,
              top_t + up * 0.9 - sx * 1.1 - bk * 0.9, top_t + up * 0.0 - sx * 2.4 + bk * 0.1]
        for p_, q_ in zip(cp[:-1], cp[1:]):
            link_chain(sc, p_, q_, r=0.28, colour=K["CHROME"])
        door_c = a + sx * 2.9 + bk * 0.8 + up * 2.0  # car door strapped up one side
        dn = unit(sx + bk * 0.15)
        dt = unit(np.cross(dn, up))
        sc.box(door_c, (0.22, 2.4, 2.0), 0.2, "#6a7a74", axes=(dn, dt), k=0.08)
        sc.box(door_c + up * 0.9 + dn * 0.05, (0.24, 1.9, 0.85), 0.1, "#3a4a4a", axes=(dn, dt), k=0.05, mat="gloss")
        sc.box(door_c - up * 0.3 + dn * 0.25 - dt * 1.4, (0.1, 0.35, 0.1), 0.05, K["CHROME"], axes=(dn, dt), k=0.02)
        rust = door_c - up * 1.0 + dn * 0.23 + dt * 0.9
        sc.ellipsoid(rust, (0.05, 0.7, 0.45), K["RUST"], axes=(dn, dt), k=0.03)
        hub_c = a - sx * 3.15 + bk * 0.5 + up * 0.65  # hubcap tied on the other side
        hn = unit(-sx + bk * 0.2)
        sc.cylinder(hub_c, hn, 1.3, 0.15, 0.12, K["CHROME"], k=0.05)
        sc.sphere(hub_c + hn * 0.25, 0.4, K["CHROME"], k=0.05)
        tc_ = tq + up * 1.5
        sc.capsule(tc_, tc_ + up * 2.4 + sx * 0.4, 0.95, 0.12, "#c8601e", k=0.08)  # traffic cone jammed on top
        sc.torus(tc_ + up * 1.1 + sx * 0.18, unit(up + sx * 0.17), 0.58, 0.12, colour="#d8d4c4", k=0.03)
        lash(sc, a + up * 0.2 + bk * 0.6, sx, bk, 2.9, 2.0, r=0.14)
    # scrap SMG slung on a strap at the right hip, muzzle down
    from raiders import scrap_smg
    P0 = c_belt + np.array([-2.6, -0.6, -1.2])
    d_ = unit((0.1, -0.35, -1))
    scrap_smg(sc, P0, d_, unit((-1, 0, 0.05)))
    sc.chain([P0 + np.array([0.1, 0.4, 0.6]), f.J["shoulderL"] + np.array([-0.6, -1.0, 0.7])], [0.13, 0.13],
             K["LEATHER_DK"], k=0.04)
    f.head()
    f.brows("#2a1a12", 1.0)
    f.hair("short", "#2a1a12")
    rd.goggles(sc, f, on_eyes=False)
    return f


# ---------------------------------------------------------------- cultists
def ct_big_base(sc, seed, radius=15.0):
    import cultists as ct
    C = ct.C
    rng = np.random.default_rng(700 + seed)
    base(sc, ground="#3a3230", rock="#4e4642", grass="#4a4a34", radius=radius,
         rocks=[(rng.uniform(-7, 7), rng.choice([-1, 1]) * rng.uniform(6, 8), 1.2, 1.0, 0.4)])
    a0 = rng.uniform(0, 2 * np.pi)
    for i in range(60):
        a = a0 + i * 0.045
        sc.point((12.0 * np.cos(a), 12.0 * np.sin(a), 3.25), C["CHALK"])
    with sc.part("base"):
        for k in range(3):
            a = a0 + 0.8 + k * 0.9
            p = np.array([13.0 * np.cos(a), 13.0 * np.sin(a), 3.1])
            sc.ellipsoid(p, (1.0, 0.9, 0.2), C["WAX"], k=0.2)
            sc.cylinder(p + Z * 0.6, Z, 0.32, 0.6, 0.08, C["WAX"], k=0.1)
            sc.capsule(p + Z * 1.2, p + Z * 1.8, 0.15, 0.02, C["FLAME"], k=0.05, mat="glow")


def ct_rider(sc, rider=True):
    """Cultist outrider on a black-and-brass machine dressed as a road shrine: a black headlamp cowl with a brass
    bezel; brass candle cups burning on both bars; a censer on a crooked
    pole off the tail trailing incense smoke. The masked rider levels a bolt rifle one-handed, its butt under his arm."""
    import cultists as ct
    C = ct.C
    ct.materials(sc)
    ct_big_base(sc, 33)
    Cb = dict(frame="#1a1414", tank=C["ROBE_DK"], seat=C["ROBE"], metal=C["BRASS_DK"], tyre="#141010")
    B = bike(sc, Cb, yr=6.6, rr=3.2, yf=-10.6, rf=2.9, head=(0, -6.2, 12.4), bars="flat", spokes=8)
    H, lamp = B["head"], B["lamp"]
    # a plain black-and-brass headlamp cowl over the headstock, the lamp burning in a brass bezel
    fc = H + np.array([0, -1.3, 0.2])
    fw = unit((0, -1, 0.25))
    sc.ellipsoid(fc, (2.0, 1.2, 1.8), Cb["frame"], axes=(X, fw), shell=0.2, k=0.1, sharp=0.97,
                 clip=(-fw, fc - fw * 0.1), clipk=0.05, mat="gloss")
    sc.capsule(H, fc + fw * 0.4, 0.4, None, Cb["frame"], k=0.08)
    lc = fc + fw * 1.05
    sc.torus(lc, fw, 0.85, 0.16, colour=C["BRASS"], k=0.04)  # bezel
    sc.ellipsoid(lc + fw * 0.05, (0.8, 0.3, 0.8), C["FLAME"], axes=(X, fw), k=0.05, mat="glow")  # the lamp
    for sd in (R, L):  # candle cups on the bars, outboard of the grips
        g = B["grips"][sd] + X * sgn(sd) * 1.0
        sc.capsule(B["grips"][sd] + X * sgn(sd) * 0.4, g, 0.18, None, C["BRASS"], k=0.03)
        sc.cylinder(g + Z * 0.25, Z, 0.5, 0.18, 0.06, C["BRASS"], k=0.04)
        sc.cylinder(g + Z * 1.1, Z, 0.3, 0.7, 0.08, C["WAX"], k=0.08)
        sc.capsule(g + Z * 1.8, g + Z * 2.5, 0.16, 0.02, C["FLAME"], k=0.05, mat="glow")
        sc.chain([g + Z * 1.6 + X * sgn(sd) * 0.3, g + Z * 0.9 + X * sgn(sd) * 0.42, g + Z * 0.6 + X * sgn(sd) * 0.4],
                 [0.12, 0.1, 0.08], C["WAX"], k=0.05)  # wax run
    # censer on a crooked pole off the tail, smoking
    tl = B["tail"]
    pt = tl + np.array([0.0, 2.4, 4.0])
    sc.chain([tl, tl + np.array([0, 1.4, 2.2]), pt], [0.25, 0.22, 0.2], Cb["frame"], k=0.05)
    sc.capsule(pt, pt + np.array([0, 1.3, 0]), 0.18, None, Cb["frame"], k=0.04)
    ct.censer(sc, pt + np.array([0, 1.3, 0]), pt + np.array([0, 1.6, -2.2]))
    for s in (-1, 1):  # smoke from the pipes too
        e = np.array([s * 1.75, B["rear"][1] + 1.6, 5.5])
        sc.chain([e, e + np.array([s * 0.2, 1.0, 0.6]), e + np.array([s * 0.1, 1.8, 1.6])], [0.35, 0.55, 0.7],
                 "#8a8480", k=0.3, noise=(0.1, 3, 0))
    if not rider:  # the machine alone (crews_a.ct_bike parks it): its anchor points
        return B
    # the rider
    # cultist() would add its own small base: the same body, built by hand on the big base
    from body import Figure
    f = Figure(sc, ct.SKINS[33 % len(ct.SKINS)], build="avg", drop=RIDE_DROP, lean=0.15, twist=-0.3,
               head_turn=-0.35)
    f._seed = 33
    for sd, (kn, an, ft) in zip((R, L), RIDE):
        f.leg(sd, kn, an, foot=ft, grounded=False)
    f.trousers(C["UNDER"], thick=0.26)
    ct.ct_boots(sc, f, {R: TOES[R], L: TOES[L]})
    f.torso(chest=False)
    f.shirt(C["ROBE"], thick=0.26, noise=(0.04, 5, 0))
    ct.rope_belt(sc, f)
    hands_on_bars(f, B["grips"], sides=(L,))
    # an old bolt rifle levelled one-handed, its butt clamped under the right arm
    d = unit((-0.55, -1, 0.04))
    P0 = f.J["shoulderR"] + np.array([-1.2, -3.6, -1.6])
    hold(f, P0, d, Z, left=False, poleR=(-1, 0.4, -0.6))
    ct.scaled_gun(sc, __import__("legion").rifle, P0, d, Z)
    ct.finish(sc, f)
    return f


def ct_packrat(sc):
    """Cultist porter bowed under the order's travelling shrine: a gilt reliquary on a pole frame, scroll cases, a
    bundle of bones, bundled candles stood in a wax-brimming brass dish and a hand bell swinging from the top.
    Blunderbuss slung at the hip."""
    import cultists as ct
    C = ct.C
    f = ct.cultist(sc, 34, STAGGER, drop=1.3, lean=0.55, head_tilt=-0.3, head_turn=-0.25, twist=-0.1)
    a, sx, bk, up = pack_frame(sc, f, C["ROBE_DK"], "#3a2a1e", along=0.8)  # laid along the hunched back
    strap_hands(sc, f, C["ROPE"])
    with sc.scaled(LOAD_S, pivot=a):  # a towering, comical load
        upper_poles(sc, a, sx, bk, up, "#3a2a1e")
        overload(sc, a, sx, bk, up, "#3a2a1e", KIT_CT, seed=2)
        # reliquary: a gilt casket with a peaked lid and a red seal
        rc = a + up * 1.3 + bk * 0.5
        sc.box(rc, (1.9, 1.3, 1.3), 0.2, C["BRASS"], axes=(sx, bk), k=0.08, mat="metal")
        for s in (-1, 1):
            sc.box(rc + up * 1.55 + bk * s * 0.55, (2.0, 0.75, 0.12), 0.08, C["BRASS_DK"],
                   axes=(sx, unit(bk * s * 0.6 + up)), k=0.05, mat="metal")
        sc.cylinder(rc - bk * 1.32, -bk, 0.45, 0.06, 0.03, C["SEAL"], k=0.02)
        sc.sphere(rc - bk * 1.36, 0.16, C["SIGIL"], k=0.01, mat="glow")
        # scroll cases stacked across the casket lid
        for i, (x, h) in enumerate(((-0.8, 2.15), (0.6, 2.25), (-0.1, 2.95))):
            p = rc + up * h + sx * x * 0.3
            ax_ = unit(sx + bk * (0.2 if i % 2 else -0.2))
            sc.capsule(p - ax_ * 2.0, p + ax_ * 2.0, 0.42, None, C["PARCH"] if i < 2 else "#6a4a2e", k=0.06)
            for e in (-1, 1):
                sc.cylinder(p + ax_ * e * 2.05, ax_, 0.5, 0.15, 0.05, C["BRASS_DK"], k=0.03)
        # candles: a fat bundle tied on top, standing truly upright however the pack tilts, some lit
        cb = rc + up * 3.0
        zv = np.array([0, 0, 1.0])
        hx = unit(sx - zv * np.dot(sx, zv))
        hy = np.cross(zv, hx)
        for i in range(7):
            ang = i * 2 * np.pi / 7
            p = cb + (np.cos(ang) * hx + np.sin(ang) * hy) * 0.6
            h = 1.4 + 0.5 * ((i * 3) % 4)
            sc.capsule(p - zv * 0.5, p + zv * h, 0.3, 0.28, C["WAX"], k=0.06)
            for j in range(2):  # wax runs down the sides of each candle
                o = np.cos(ang + 1.3 * j) * hx + np.sin(ang + 1.3 * j) * hy
                t0 = h * (0.45 + 0.3 * j)
                sc.capsule(p + o * 0.27 + zv * t0, p + o * 0.3 + zv * (t0 - 0.8), 0.09, 0.12, C["WAX"], k=0.05)
            if i % 2 == 0:
                sc.capsule(p + zv * (h + 0.3), p + zv * (h + 0.9), 0.14, 0.02, C["FLAME"], k=0.04, mat="glow")
        lash(sc, cb + zv * 0.6, hx, hy, 1.05, 1.05, colour=C["ROPE"], r=0.13)
        # the bundle stands in a brass pricket dish: the wax pools inside its rim and spills over in places
        dish = cb - zv * 0.5
        sc.cylinder(dish, zv, 1.6, 0.14, 0.06, C["BRASS_DK"], k=0.04, mat="metal")
        sc.torus(dish + zv * 0.16, zv, 1.6, 0.13, colour=C["BRASS"], k=0.03, mat="metal")
        sc.cylinder(dish - zv * 0.3, zv, 0.55, 0.2, 0.05, C["BRASS_DK"], k=0.05, mat="metal")  # short foot
        sc.ellipsoid(dish + zv * 0.2, (1.45, 1.45, 0.18), C["WAX"], axes=(hx, hy), k=0.12)  # wax pooled in the dish
        for ang, ln in ((0.7, 1.1), (2.6, 0.7), (4.4, 0.9)):  # spilling over the rim, hardening into drips
            e = np.cos(ang) * hx + np.sin(ang) * hy
            r0 = dish + e * 1.55 + zv * 0.28
            sc.chain([r0, dish + e * 1.82 + zv * 0.05, dish + e * 1.86 - zv * ln], [0.2, 0.15, 0.11], C["WAX"],
                     k=0.05)
            sc.sphere(dish + e * 1.86 - zv * ln, 0.15, C["WAX"], k=0.03)
        # bundle of long bones lashed across the side of the frame
        bc = a + sx * 1.6 + bk * 0.55 + up * 1.2
        for j, o in enumerate((-0.35, 0.0, 0.35)):
            ax_ = unit(up * 1.0 + bk * 0.3 * (j - 1))
            p = bc + bk * o
            sc.capsule(p - ax_ * 2.2, p + ax_ * 2.2, 0.24, None, "#d8ccb0", k=0.05)
            for e in (-1, 1):
                for s2 in (-1, 1):
                    sc.sphere(p + ax_ * e * 2.3 + bk * s2 * 0.15, 0.27, "#d8ccb0", k=0.05)
        lash(sc, bc, bk, unit(np.cross(up, bk)), 0.9, 0.55, colour=C["ROPE"], r=0.12)
        # a skull wedged in beside the casket
        from bards import skull
        skull(sc, a + up * 1.0 - sx * 2.5 + bk * 0.5, unit(-sx - bk * 0.4), up, s=1.0, bone="#d8ccb0")
        # a hand bell swinging from a crook at the top of the frame
        tp = a + up * 2.9 + bk * 0.9 / LOAD_S + sx * 2.0 / LOAD_S
        crook = tp + up * 0.8 + bk * 1.3
        sc.chain([tp, tp + up * 0.9 + bk * 0.4, crook], [0.22, 0.2, 0.18], "#3a2a1e", k=0.05)
        bell = crook - up * 1.5
        sc.capsule(crook, bell + up * 0.6, 0.08, None, C["BRASS_DK"], k=0.02)
        sc.ellipsoid(bell + up * 0.1, (0.65, 0.65, 0.8), C["BRASS"], axes=(sx, bk), k=0.1, mat="metal")
        sc.cylinder(bell - up * 0.55, up, 0.95, 0.15, 0.06, C["BRASS"], k=0.08, mat="metal")
        sc.cylinder(bell - up * 0.72, up, 0.75, 0.25, 0.04, None, op="s", k=0.02)
        sc.sphere(bell - up * 0.85, 0.22, C["IRON"], k=0.03)
    # blunderbuss slung at the left hip, muzzle down
    c_ = f.t(2.7, -0.2, 16.6)
    dd = unit((0.15, -0.25, -1))
    ct.blunderbuss(sc, c_, dd, unit((1, 0, 0.1)))
    sc.chain([c_ + np.array([0.1, 0.4, 1.2]), f.J["shoulderR"] + np.array([0.6, -1.1, 0.8])], [0.13, 0.13],
             C["ROPE"], k=0.04)
    ct.finish(sc, f)
    wax_drips(sc, f, a + (cb - a) * LOAD_S, C["WAX"])
    return f


def wax_drips(sc, f, cb, wax):
    """Candle wax dripping off the load onto the porter below: runs spilling over the edges under the candle
    bundle that harden into hanging drips, and splashes of wax on the hood and shoulders, each with a short run
    trickling down."""
    zv = np.array([0, 0, 1.0])
    hd = f.J["head"]
    tw = hd - cb
    tw = unit(np.array([tw[0], tw[1], 0]) + 1e-6)
    side = np.cross(zv, tw)
    for o in (-0.7, 0.0, 0.75):  # walk from under the bundle towards the head until the surface drops away: an edge
        last = None
        for t in np.arange(1.2, 6.0, 0.15):  # starting clear of the candles themselves
            q = sc.surface(cb + tw * t + side * o + zv * 1.0, -zv, reach=3.0)
            if q is None or (last is not None and last[2] - q[2] > 0.5):
                break
            last = q
        if last is None:
            continue
        ln = 1.0 + 0.4 * abs(o)
        sc.capsule(last + tw * 0.05 + zv * 0.1, last + tw * 0.12 - zv * ln, 0.2, 0.07, wax, k=0.06)  # icicle drip
        sc.sphere(last + tw * 0.12 - zv * ln, 0.13, wax, k=0.04)
    hits = []
    for x, y in ((0.45, 0.1), (-0.55, 0.5), (0.05, -0.75), (-0.2, -1.1)):  # splashes on the crown of the hood/mask
        p = f.hp(x, y, 4.0)
        q = sc.surface(p, hd - p, reach=4.0)
        if q is not None:
            hits.append(q)
    for p in (f.J["shoulderR"] + zv * 3.0, f.J["shoulderL"] + zv * 3.0 + tw * 0.3):  # and on the shoulders
        q = sc.surface(p, -zv, reach=4.5)
        if q is not None and q[2] < p[2] - 1.2:  # hit the porter, not the load
            hits.append(q)
    for q in hits:
        n_ = unit(q - hd)
        sc.ellipsoid(q, (0.6, 0.5, 0.16), wax, axes=perp_frame(n_), k=0.12)
        run = [q]
        out = unit(np.array([q[0] - hd[0], q[1] - hd[1], 0]) + 1e-6)
        for t in (0.5, 1.0, 1.5):  # trickle down the outside of the hood or sleeve, ending in a bead
            r_ = sc.surface(q + out * 2.0 - zv * t * 0.8, -out, reach=2.5)
            if r_ is None or np.linalg.norm(r_ - run[-1]) > 1.2:
                break
            run.append(r_ + out * 0.03)
        if len(run) > 1:
            sc.chain(run, [0.2, 0.16, 0.14, 0.13][:len(run)], wax, k=0.06)
            sc.sphere(run[-1] + out * 0.05, 0.19, wax, k=0.05)


# ---------------------------------------------------------------- orcs
def orc_rider(sc):
    """Orc war-bike: a crude scrap machine on knobbly tyres, a big twin gun bolted over the front wheel with an
    ammo box, tusks and a fanged jaw on the nose plate, a stack belching smoke from behind the seat. The orc
    hunches over the bars, roaring, the whole machine reared up in a wheelie on its back tyre and leaning into a
    turn, front wheel turned."""
    import greenskins as gs
    gs.materials(sc)
    gs.ov_materials(sc)
    gs.gs_base(sc, 35, radius=15.0)
    ax, ct = np.array([0, 6.8, 6.6]), np.array([0, 6.8, 3.0])  # rear axle; rear tyre's contact with the ground
    with sc.rotated(Y, OR_ROLL, pivot=ct), sc.rotated(X, OR_WHEELIE, pivot=ax):
        f = _orc_ride(sc, gs)
    for k_, v_ in f.J.items():
        if np.shape(v_) == (3,):
            pv0 = (0, 0, 0) if "axis" in k_ else None
            v_ = rot_point(v_, X, OR_WHEELIE, pv0 if pv0 is not None else ax)
            f.J[k_] = rot_point(v_, Y, OR_ROLL, pv0 if pv0 is not None else ct)
    return f


OR_WHEELIE, OR_ROLL, OR_STEER = -0.26, 0.14, 0.18  # front reared up off the ground, leaning into a turn


def _orc_ride(sc, gs):
    G = gs.G
    Cb = dict(frame=gs.OS["dark"], tank=G["IRON"], seat=G["LEATHER_DK"], metal=G["IRON_LT"], tyre="#1d1b19")
    B = bike(sc, Cb, yr=6.8, rr=3.6, yf=-10.6, rf=3.3, head=(0, -6.0, 12.2), bars="flat", w=2.0, knob=0.4,
             steer=OR_STEER)
    H, fc = B["head"], B["front"]
    # nose plate over the front wheel: jaw, tusks, rivets
    npc = H + np.array([0, -1.8, -0.6])
    nf = unit((0, -1, 0.35))
    sc.box(npc, (2.2, 0.35, 1.9), 0.2, G["IRON"], axes=(X, nf), k=0.08, noise=(0.03, 4, 0))
    sc.capsule(H, npc + nf * -0.3, 0.45, None, Cb["frame"], k=0.08)
    gs.jaw(sc, npc + nf * 0.36 - unit(np.cross(X, nf)) * 0.6, X, nf, 1.6, 0.55, teeth=5)
    gs.tusk_pair(sc, npc + nf * 0.4 - Z * 1.2, 1.9, fwd=(0, -1, 0.15), s=0.75)
    for x in (-1.8, 1.8):
        for z in (-1.4, 1.4):
            sc.sphere(npc + X * x + unit(np.cross(X, nf)) * z + nf * 0.36, 0.13, G["IRON_LT"], k=0.02)
    # big twin gun bolted above the nose plate, firing forward
    gp = H + np.array([0, -0.6, 1.9])
    sc.box(gp - Z * 0.9, (0.5, 0.5, 0.9), 0.1, Cb["frame"], k=0.05)
    gs.heavy_gun(sc, gp, (0, -1, 0.02), Z, ws=1.45)
    sc.box(gp + np.array([1.8, 0.8, -0.6]), (0.6, 0.9, 0.7), 0.1, G["IRON"], k=0.05)  # ammo box
    with B["steer"]():  # front mudguard and spikes, turned with the wheel
        sc.ellipsoid(fc + Z * 0.3, (1.3, 3.8, 3.6), Cb["frame"], shell=0.18, k=0.06,
                     clip=((0, 0, -1), fc + Z * 1.8), clipk=0.05)
        for s in (-1, 1):
            sc.capsule(fc + X * s * 1.2 + Z * 1.8, fc + X * s * 1.15 + Z * 3.4, 0.22, None, Cb["frame"], k=0.04)
    # exhaust stack behind the seat, smoking
    gs.stack(sc, B["tail"] + np.array([1.5, 0.6, -1.2]), 6.5, 0.55, seed=35, lean=(0.1, 0.35, 1))
    sc.capsule(B["engine"] + np.array([1.3, 0.6, 0.6]), B["tail"] + np.array([1.5, 0.6, -1.0]), 0.42, None,
               Cb["frame"], k=0.06)
    gs.emblem(sc, B["tank"] + X * 1.4, X, s=1.4)
    gs.emblem(sc, B["tank"] - X * 1.4, -X, s=1.4)
    # the orc
    skin = gs.ORC_SKINS[35 % len(gs.ORC_SKINS)]
    import raiders as rd
    f = rd.RFigure(sc, skin, build="muscular", drop=RIDE_DROP - 0.3, lean=0.42, nose=1.35, eye=gs.ORC_EYE,
                   head_tilt=-0.35, head_turn=0.15)
    f._seed, f._plate, f._tc = 35, False, G["CLOTH_DK"]
    for sd, (kn, an, ft) in zip((R, L), RIDE):
        f.leg(sd, kn, an, foot=ft, grounded=False)
    f.trousers(G["CLOTH_DK"], thick=0.28)
    rd.boots(f, G["LEATHER_DK"], height=0.5, cuff=G["IRON"], free=TOES)
    f.torso(chest=False)
    sc.capsule(f.J["neck"] + (0, 0.15, -0.4), f.hp(0, 0.35, -1.3), 1.15 * min(f.m, 1.25), 0.95, skin, sharp=0.8,
               k=0.6)
    gs.orc_kit(sc, f, plate=True)
    hands_on_bars(f, B["grips"])
    gs.orc_arms(sc, f, side=L)
    gs.orc_face(sc, f, hair="mohawk", paint="cheeks", mouth="roar", tusk=1.15)
    return f


def orc_packrat(sc):
    """Orc looter staggering under the warband's plunder: a barrel, a battered cooking pot, a whole roast boar leg
    jutting out of the top, a sack of loot, and a string of stolen helmets clanking down the side (a brimmed
    trench helmet, a navy assault helmet, a camo-covered pot and a spiked one). War rifle slung at his hip."""
    import greenskins as gs
    G = gs.G
    f = gs.orc_body(sc, 36, STAGGER, drop=1.3, lean=0.55, head_tilt=-0.45, head_turn=0.3, twist=0.12)
    gs.orc_kit(sc, f, plate=False)
    a, sx, bk, up = pack_frame(sc, f, G["LEATHER"], G["WOOD_DK"])
    strap_hands(sc, f, G["LEATHER_DK"])
    gs.orc_arms(sc, f, side=L)
    with sc.scaled(LOAD_S, pivot=a):  # a towering, comical load
        upper_poles(sc, a, sx, bk, up, G["WOOD_DK"])
        overload(sc, a, sx, bk, up, G["WOOD_DK"], KIT_ORC, seed=3)
        # barrel lying across the top of the rucksack
        bc = a + up * 1.2 + bk * 0.6
        sc.cylinder(bc, sx, 1.4, 2.0, 0.3, G["WOOD"], k=0.1, noise=(0.03, 6, 1))
        for e in (-1.4, 0.0, 1.4):
            sc.torus(bc + sx * e, sx, 1.45 + 0.08 * (e == 0), 0.11, colour=G["IRON"], k=0.03)
        lash(sc, bc, bk, up, 1.6, 1.6, r=0.14)
        # cooking pot on the barrel, upside down like a lid, a ladle stuck through the handle
        pc = bc + up * 2.1
        sc.ellipsoid(pc, (1.6, 1.6, 1.0), G["BLACK"], axes=(sx, bk), shell=0.18, k=0.08,
                     clip=((0, 0, -1), pc - up * 0.05), clipk=0.05, mat="metal")
        sc.torus(pc, up, 1.6, 0.15, colour=G["IRON"], k=0.03)
        for s in (-1, 1):
            sc.torus(pc + sx * s * 1.75, bk, 0.35, 0.09, colour=G["IRON"], k=0.02)
        # roast boar leg standing up out of the top
        lg_ = pc + up * 0.7 + bk * 0.2
        la = unit(up + sx * 0.35 - bk * 0.15)
        sc.capsule(lg_, lg_ + la * 2.4, 1.05, 0.75, "#8a4a22", k=0.2, noise=(0.05, 5, 0))  # roast meat
        sc.capsule(lg_ + la * 2.0, lg_ + la * 4.0, 0.32, 0.3, G["BONE"], k=0.06)
        for s in (-1, 1):
            sc.sphere(lg_ + la * 4.1 + unit(np.cross(la, bk)) * s * 0.25, 0.36, G["BONE"], k=0.06)
        for t in (0.6, 1.4):
            q = lg_ + la * t
            sc.torus(q, la, 1.0 - 0.12 * t, 0.07, colour="#5a2a12", k=0.02)  # crisped skin bands
        # loot sack slumped against the barrel on the left
        sk = a + sx * 2.4 + bk * 0.8 + up * 0.2
        sc.ellipsoid(sk, (1.2, 1.1, 1.7), G["RAG"], axes=(sx, bk), k=0.3, noise=(0.05, 4, 0))
        sc.torus(sk + up * 1.4, up, 0.45, 0.12, colour=G["LEATHER_DK"], k=0.03)
        sc.sphere(sk + up * 1.85, 0.5, G["RAG"], k=0.15)
        sc.cylinder(sk + up * 1.9 + bk * 0.2, unit(up + sx * 0.3), 0.35, 0.3, 0.05, G["BRASS"], k=0.03)  # goblet out the top
        # a rope of stolen helmets down the right side
        top = a - sx * 2.3 + bk * 1.0 + up * 2.6
        sc.capsule(a - sx * 2.0 / LOAD_S + bk * 0.9 / LOAD_S + up * 1.5, top, 0.22, None, G["WOOD_DK"], k=0.05)  # peg off the frame
        helms = (("#5a5040", "brim"), ("#22315a", "pot"), ("#56633a", "pot"), ("#3e3e42", "spike"))
        prev = top
        for i, (col, kind) in enumerate(helms):
            hc = top - up * (1.3 + 1.75 * i) - sx * (0.45 + 0.25 * (i % 2)) + bk * (0.2 * (i % 2))
            sc.capsule(prev, hc + up * 0.85, 0.11, None, "#8a7450", k=0.03)
            hn = unit(up * 0.4 - sx + bk * (0.3 if i % 2 else -0.2))
            sc.ellipsoid(hc, (1.05, 1.15, 0.85), col, axes=(np.cross(hn, bk), unit(np.cross(hn, np.cross(hn, bk)))),
                         k=0.1, sharp=0.97)
            if kind == "brim":
                sc.torus(hc - hn * 0.25, hn, 1.55, 0.1, colour=col, k=0.05)
            elif kind == "spike":
                sc.capsule(hc + hn * 0.7, hc + hn * 1.7, 0.25, 0.03, G["IRON_LT"], k=0.03, sharp=1.0)
            prev = hc - up * 0.7
    # war rifle slung at the right hip, muzzle down
    c_ = f.t(-2.9, -0.4, 16.8)
    dd = unit((-0.1, -0.3, -1))
    gs.war_rifle(sc, c_, dd, unit((-1, 0, 0.1)), bayonet=False)
    sc.chain([c_ + np.array([0, 0.3, 1.0]), f.J["shoulderL"] + np.array([-0.4, -1.2, 0.8])], [0.14, 0.14],
             G["LEATHER_DK"], k=0.04)
    gs.orc_face(sc, f, hair="topknot", paint="eyes", mouth="snarl", tusk=1.0)
    return f


# ---------------------------------------------------------------- the wounded
def limb_r(sc, c, ax, probe, default=1.0):
    """Radius of a limb (or body) at c around axis ax, probed in from direction `probe`."""
    ax = unit(ax)
    p = np.asarray(probe, float)
    p = unit(p - ax * np.dot(p, ax))
    q = sc.surface(c + p * 4.0, -p, reach=4.0)
    return default if q is None else float(np.linalg.norm(q - c))


def bandage(sc, a, b, t0, t1, colour, n=3, r=0.17, blood=None, probe=(0, -1, 0), seed=0):
    """Strips of cloth wound round the limb a->b between fractions t0..t1, each turn a little skewed; blood
    soaking through on the `probe` side."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = unit(b - a)
    sx_, sy_ = perp_frame(ax)
    rng = np.random.default_rng(seed)
    cs = []
    for i, t in enumerate(np.linspace(t0, t1, n)):
        c = a + (b - a) * t
        rr = limb_r(sc, c, ax, probe)
        nrm = unit(ax + (sx_ * rng.uniform(-0.25, 0.25) + sy_ * rng.uniform(-0.25, 0.25)))
        sc.torus(c, nrm, rr + 0.04, r, colour=colour, k=0.06, noise=(0.03, 6, i))
        cs.append(c)
    if blood:
        p = unit(np.asarray(probe, float) - ax * np.dot(probe, ax))
        side = np.cross(ax, p)
        for i in range(14):
            c = cs[0] + (cs[-1] - cs[0]) * rng.uniform(0.1, 0.9)
            o = unit(p + side * rng.uniform(-0.6, 0.6))
            q = sc.surface(c + o * 4, -o, reach=4)
            if q is not None:
                sc.point(q + o * 0.02, blood)
    return cs


def blood_run(sc, start, d, colour="#6e0f0f", n=6, step=0.45, seed=0, drop=None):
    """A trickle of blood probed down the surface from `start` (a point just off it, probing along d)."""
    rng = np.random.default_rng(seed)
    d = unit(d)
    p = np.asarray(start, float)
    q_last = None
    for i in range(n):
        q = sc.surface(p - d * 2.0, d, reach=4.0)
        if q is not None:
            sc.point(q - d * 0.02, colour)
            sc.sphere(q - d * 0.04, 0.13 - 0.008 * i, colour, k=0.03, mat="gloss")
            q_last = q
        p = p + np.array([rng.uniform(-0.12, 0.12), 0, -step])
    if drop is not None and q_last is not None:  # a drop falling off the end
        sc.ellipsoid(q_last - np.array([0, 0, 0.6]), (0.13, 0.13, 0.2), colour, k=0.02, mat="gloss")
    return q_last


def flank_hand(sc, f, side, x, y, z, fwd=(0, -1, -0.5), pole=None, sink=0.1, to=None):
    """Press the open hand flat to the body, probing in from torso-space (x, y, z) toward `to` (default the
    centre line at that height), fingers along fwd: clutching a wound."""
    o, c = f.t(x, y, z), f.t(*(to or (0, y, z)))
    din = unit(c - o)
    q = sc.surface(o - din * 3, din, reach=6)
    q = c - din * 1.8 if q is None else q
    fw = np.asarray(fwd, float)
    fw = unit(fw - din * np.dot(fw, din))
    place_hand(f, side, q + din * sink, fw, din, "open",
               pole=pole if pole is not None else (sgn(side), 0.8, -0.6))
    return q, din


def rd_wounded(sc):
    """Raider down on one knee, leaning on his long rifle planted butt-first in the dirt like a crutch; the other
    hand clamped over a bloody rag knotted round his thigh. One goggle lens starred with cracks, teeth gritted in
    a grin through the pain."""
    import raiders as rd
    K = rd.K
    SKIN = "#a87858"
    RAG = "#b8ab90"
    BLOOD = "#7a1010"
    f = rd.raider(sc, 41, SKIN, legs=KNEEL, drop=KNEEL_DROP, lean=0.34, twist=-0.15, head_tilt=0.1,
                  head_turn=-0.25)
    sc.ellipsoid(np.array(KNEEL[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), "#3a3430", k=0.4)  # shin in the dirt
    f.trousers("#3a3430", thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.45)
    f.torso(colour=K["CLOTH"])
    f.shirt(K["CLOTH"], thick=0.18, noise=(0.07, 4, 0))
    rd.biker_cut(sc, f, K["LEATHER_DK"])
    f.belt(17.4, K["LEATHER_DK"], K["SCRAP"])
    # bloody rag round the raised (left) thigh, knotted on top, two tails hanging
    hp_, kn = f.J["hipL"], f.J["kneeL"]
    ax = unit(kn - hp_)
    cs = bandage(sc, hp_, kn, 0.52, 0.66, RAG, n=2, r=0.24, blood=BLOOD, probe=(0, -0.3, 1), seed=41)
    c = (cs[0] + cs[-1]) / 2
    top = c + Z * limb_r(sc, c, ax, Z)
    sc.ellipsoid(top + Z * 0.15, (0.42, 0.3, 0.26), RAG, axes=(X, ax), k=0.05)  # knot
    for s in (-1, 1):
        sc.chain([top + Z * 0.1, top + X * s * 0.5 - Z * 0.1 - ax * 0.2, top + X * s * 0.75 - Z * 0.8],
                 [0.16, 0.14, 0.1], RAG, k=0.05)
    for i, s in enumerate((-1, 1, 0)):  # blood seeping out from under the rag down the outside of the leg
        blood_run(sc, c + X * (1.2 + 0.3 * s) + ax * 0.3 * s, -X, BLOOD, n=4, step=0.4, seed=i)
    # left hand clamped over the rag
    place_hand(f, L, top + Z * 0.25 - ax * 0.35, unit(ax - Z * 0.2), (0, 0, -1), "open", pole=(1, 0.5, -0.3))
    # long rifle planted butt-down by the kneeling leg, right fist on the barrel
    d = unit((0.12, 0.06, 1))
    u = unit((-0.25, -1, 0))
    P0 = np.array([-4.9, -2.6, 3 + 3.4 * d[2] + 0.05])
    rd.long_rifle(sc, P0, d, u, stock=3.3, seed=41)
    from marines import grip_on
    grip_on(f, R, P0 + d * 6.0, d, (1, 0.2, 0), pole=(-1, 0.5, -0.6))
    for sd in (R, L):
        f.sleeve(sd, K["CLOTH"], thick=0.18, to=0.6, noise=(0.07, 4, 0))
    rd.spiked_band(sc, f, R, K["LEATHER_DK"], at=0.3, n=5)
    f.wraps(L, K["LEATHER"], 0.55)
    f.head()
    rd.knit_brows(sc, f, "#2a1a12", 1.0)
    rd.bared_teeth(sc, f, gape=0.0, width=0.6)  # clenched grin
    rd.mohawk(sc, f, "#c8a040", tall=1.0)
    rd.goggles(sc, f, on_eyes=True)
    # the right lens starred with cracks, a chip knocked out of the rim
    hp = f.hp
    fwd = unit(hp(0, -1, 0) - f.J["head"])
    cc = hp(-0.55, -1.9, 0.0)
    for a in np.linspace(0.3, 2 * np.pi + 0.3, 6, endpoint=False):
        e = hp(-0.55 + 0.27 * np.cos(a), -1.9, 0.27 * np.sin(a))
        m = (cc + e) / 2 + unit(np.cross(fwd, e - cc)) * 0.04  # a kink in each crack
        sc.chain([cc, m, e], [0.03, 0.03, 0.025], "#dfe8e4", k=0.01)
    sc.sphere(cc, 0.05, "#dfe8e4", k=0.01)
    sc.sphere(hp(-0.78, -1.95, 0.2), 0.14, None, op="s", k=0.02)
    # a smear of blood across the cheek under the cracked lens
    for t in np.linspace(0, 1, 6):
        q = sc.surface(hp(-0.85 + 0.25 * t, -4, -0.45 - 0.35 * t), -fwd, reach=5)
        if q is not None:
            sc.point(q + fwd * 0.02, BLOOD)
    with sc.part("base"):  # spatters in the dirt under the leg
        rng = np.random.default_rng(41)
        for i in range(6):
            p = np.array([3.4 + rng.uniform(-0.8, 0.8), -3.2 + rng.uniform(-1.5, 1.5), 3.0])
            sc.ellipsoid(p, (rng.uniform(0.2, 0.45), rng.uniform(0.2, 0.4), 0.07), BLOOD, k=0.02, mat="gloss")
    return f


def ct_wounded(sc):
    """Cultist sunk to one knee in a torn robe, propping himself on his blunderbuss planted muzzle-down; his other
    hand pressed to his side with blood running between the fingers and dripping down the robe. The mask is
    cracked through one eye slit; the candle he carried lies snuffed in the dirt, a last thread of smoke rising."""
    import cultists as ct
    C = ct.C
    BLOOD = "#6e0c0c"
    seed = 44
    f = ct.cultist(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.3, twist=0.2, head_tilt=0.25, head_turn=0.2,
                   skirt=False)
    # right hand pressed hard to the right side under the ribs
    q, din = flank_hand(sc, f, R, -4.0, -0.6, 19.2, fwd=(0.2, -0.6, -1), pole=(-1, 0.4, -0.8))
    # blunderbuss planted muzzle-down at the left, the left hand on the stock wrist
    d = unit((0.1, 0.12, -1))
    u = unit((-1, -0.25, 0))
    s = ct.WS * 1.1
    tip = np.array([5.0, -2.2, 3.1])
    P0 = tip - d * 5.2 * s
    ct.blunderbuss(sc, P0, d, u)
    from marines import grip_on
    grip_on(f, L, P0 - d * 1.0 * s - u * 0.6 * s, d, (-1, 0, 0), pole=(1, 0.4, -0.8))
    ct.finish(sc, f)
    # robe torn: ragged strips hanging off the hem and a rip down the side
    rng = np.random.default_rng(seed)
    for i, a in enumerate(np.linspace(-2.6, 0.4, 6)):
        o = f.t(3.6 * np.cos(a), 2.4 * np.sin(a), 14.8)
        cdir = unit(o - f.t(0, 0, 14.8))
        q_ = sc.surface(o + cdir * 3, -cdir, reach=4)
        if q_ is None:
            continue
        ln = rng.uniform(0.9, 1.8)
        sc.chain([q_ + Z * 0.4, q_ - Z * ln * 0.5 + cdir * 0.15, q_ - Z * ln + cdir * 0.05 + X * rng.uniform(-0.2, 0.2)],
                 [0.22, 0.18, 0.09], C["ROBE_DK"], k=0.06, noise=(0.03, 6, i))
    # the rip and the wound under the hand
    for t in np.linspace(0, 1, 5):
        o = f.t(-4.2, -0.3 - 0.3 * t, 20.3 - 1.8 * t)
        q_ = sc.surface(o - din * 2, din, reach=4)
        if q_ is not None:
            sc.sphere(q_ + din * 0.12, 0.22, None, op="s", k=0.04)
            sc.point(q_ + din * 0.16, "#3a1010")
    for i in range(3):  # blood between the fingers, running down the robe and dripping off
        st = q + np.array([0.15 * (i - 1), -0.3 * (i - 1), -0.9])
        blood_run(sc, st, din, BLOOD, n=7, step=0.5, seed=i, drop=True)
    # the mask cracked from the left slit down across the cheek, a chip broken off the jaw
    hp = f.hp
    fwd = unit(hp(0, -1, 0) - f.J["head"])
    pts = [(0.6, 0.35), (0.72, 0.0), (0.58, -0.4), (0.8, -0.8), (0.66, -1.2), (0.95, -1.55)]
    cq = []
    for x, z in pts:
        qq = sc.surface(hp(x, -4, z), -fwd, reach=5)
        if qq is not None:
            cq.append(qq + fwd * 0.01)
    if len(cq) >= 2:
        sc.chain(cq, [0.05] * len(cq), "#2a2420", k=0.01)
        sc.chain([cq[2], cq[2] + (hp(0.25, 0, -0.25) - f.J["head"]) * 1.0], [0.04, 0.03], "#2a2420", k=0.01)
    qq = sc.surface(hp(1.05, -4, -1.6), -fwd, reach=5)
    if qq is not None:
        sc.sphere(qq, 0.3, None, op="s", k=0.03)
    with sc.part("base"):
        # the candle he dropped, snuffed out on its side, a thread of smoke curling up from the wick
        cb = np.array([-3.4, -5.6, 3.35])
        ca = unit((1, -0.35, 0))
        sc.capsule(cb, cb + ca * 2.0, 0.34, 0.32, C["WAX"], k=0.05)
        sc.cylinder(cb - ca * 0.05, ca, 0.5, 0.08, 0.04, C["BRASS"], k=0.03)  # drip pan rolled with it
        wk = cb + ca * 2.25
        sc.capsule(cb + ca * 1.95, wk + Z * 0.05, 0.06, None, "#1a1410", k=0.01)
        sc.ellipsoid(cb + ca * 1.0 - Z * 0.3, (1.3, 0.7, 0.06), C["WAX"], axes=(ca, np.cross(Z, ca)), k=0.03)
        pts = [wk + Z * 0.05]
        for i in range(5):
            pts.append(pts[-1] + np.array([0.25 * np.sin(i * 1.7), 0.18 * np.cos(i * 1.3), 0.7]))
        sc.chain(pts, [0.07, 0.1, 0.13, 0.16, 0.18, 0.2], "#8a8480", k=0.1, noise=(0.05, 4, 0))
        rng = np.random.default_rng(seed + 1)
        for i in range(5):  # blood in the dirt under the wound
            p = np.array([-3.8 + rng.uniform(-0.9, 0.9), -1.0 + rng.uniform(-1.2, 1.2), 3.0])
            sc.ellipsoid(p, (rng.uniform(0.2, 0.45), rng.uniform(0.2, 0.4), 0.07), BLOOD, k=0.02, mat="gloss")
    return f


def orc_wounded(sc):
    """Orc dropped to one knee, leaning his weight on his war rifle planted butt-down; his left arm bound in
    blood-soaked bandages, the hand pressed to his gut. One tusk snapped off short; he snarls through it."""
    import greenskins as gs
    G = gs.G
    BAND = "#d4cdb8"
    BLOOD = "#6e0f0f"
    seed = 45
    f = gs.orc_body(sc, seed, KNEEL, drop=KNEEL_DROP, lean=0.3, twist=0.15, head_tilt=0.05, head_turn=-0.2,
                    kneel=True)
    gs.orc_kit(sc, f, plate=False)
    # war rifle planted butt-down by the kneeling leg, the right fist round the barrel
    d = unit((0.1, 0.05, 1))
    u = unit((0, -1, 0))
    P0 = np.array([-5.4, -2.4, 3 + 3.25 * gs.WS * d[2] + 0.05])
    gs.war_rifle(sc, P0, d, u, bayonet=True)
    from marines import grip_on
    grip_on(f, R, P0 + d * 2.6 * gs.WS, d, (1, 0.2, 0), pole=(-1, 0.5, -0.6))
    # left hand pressed to the gut, the forearm across the belly
    flank_hand(sc, f, L, 1.0, -4.5, 18.6, fwd=(-1, -0.2, -0.3), pole=(1, 0.3, -1), to=(1.0, 0, 18.6))
    gs.orc_arms(sc, f, side=R, wraps=False)
    f.wraps(R, G["LEATHER"], 0.55)
    # bandages round the left upper arm and forearm, blood soaking through
    sh, el, wr = f.J["shoulderL"], f.J["elbowL"], f.J["wristL"]
    bandage(sc, sh, el, 0.35, 0.8, BAND, n=4, r=0.2, blood=BLOOD, probe=(1, -0.4, 0), seed=seed)
    bandage(sc, el, wr, 0.15, 0.7, BAND, n=4, r=0.18, blood=BLOOD, probe=(0.3, -1, 0.3), seed=seed + 1)
    a = unit(wr - el)
    c = el + (wr - el) * 0.7
    sc.chain([c + Z * 0.5, c + Z * 0.1 + a * 0.2 - Z * 0.9, c + a * 0.5 - Z * 1.6], [0.15, 0.12, 0.08], BAND, k=0.04)
    gs.orc_face(sc, f, hair="mohawk", paint="claw", mouth="snarl", tusk=1.15)
    # the right tusk snapped off short, a jagged stump
    hp = f.hp
    tip = hp(-0.8, -2.12, -0.27)
    sc.sphere(tip + (hp(0, 0, -0.05) - f.J["head"]), 0.34, None, op="s", k=0.02)
    sc.sphere(hp(-0.68, -2.25, -0.85), 0.11, gs.IVORY, k=0.02)  # the jagged break
    with sc.part("base"):
        sc.capsule(np.array([-3.4, -6.3, 3.15]), np.array([-2.7, -6.1, 3.3]), 0.17, 0.05, gs.IVORY, k=0.03)  # the tip, lying in the dirt
        rng = np.random.default_rng(seed)
        for i in range(5):
            p = np.array([2.6 + rng.uniform(-0.9, 0.9), -3.4 + rng.uniform(-1.4, 1.4), 3.0])
            sc.ellipsoid(p, (rng.uniform(0.2, 0.45), rng.uniform(0.2, 0.4), 0.07), BLOOD, k=0.02, mat="gloss")
    return f


# ---------------------------------------------------------------- flyers
# mid-leap: the right knee driven up and forward, the left leg trailing, toes pointed (hips about z 20)
LEAP = (((-1.6, -5.0, 15.8), (-1.8, -2.5, 10.8), (0, -0.3, -1)), ((1.8, 1.5, 13.8), (2.0, 5.8, 10.6), (0, 0.6, -1)))
LEAP_DROP = -4.0
LEAP_TOES = {R: (0, -0.3, -1), L: (0, 0.7, -1)}
SMOKE = ("#6e6a66", "#8a8480", "#a8a29a")


def back_frame(f):
    """Axes on the leaning back: sideways, out of the back, up the spine."""
    ex = unit(f.t(1, 0, 20) - f.t(0, 0, 20))
    up = unit(f.t(0, 0, 24) - f.t(0, 0, 18))
    bk = unit(np.cross(ex, up))
    return ex, -bk if np.dot(-bk, f.t(0, 1, 20) - f.t(0, 0, 20)) > 0 else bk, up


def band(sc, f, z, colour, h=0.3, y=0.2):
    """A strap cinched round the torso at torso-space height z: a flat disc sized to the body by probing."""
    c = f.t(0, y, z)
    ex = unit(f.t(1, y, z) - c)
    up = unit(f.t(0, y, z + 1) - c)
    fw = np.cross(up, ex)
    rx = max(limb_r(sc, c, up, ex), limb_r(sc, c, up, -ex))
    ry = max(limb_r(sc, c, up, fw), limb_r(sc, c, up, -fw))
    rx, ry = min(rx, 2.3 * f.w + 0.5), min(ry, 2.2)  # an arm in the way would read too wide
    sc.ellipsoid(c, (rx + 0.18, ry + 0.18, h), colour, axes=(ex, fw), k=0.05)


def plume(sc, noz, d, length=4.0, r=0.6, flame=("#ff7a1a", "#ffd070"), smoke=SMOKE[1], seed=0, puffs=4):
    """Thrust from a nozzle along d: a flame cone with a hot core, then smoke billowing out and drifting."""
    noz, d = np.asarray(noz, float), unit(d)
    rng = np.random.default_rng(seed)
    end = noz + d * length * 0.55
    sc.capsule(noz, end, r, r * 0.35, flame[0], k=0.1, mat="glow", noise=(0.05, 5, seed))
    sc.capsule(noz, noz + d * length * 0.3, r * 0.55, r * 0.2, flame[1], k=0.05, mat="glow")
    pts, rad = [end - d * 0.3], [r * 0.5]
    u, v = perp_frame(d)
    for i in range(puffs):
        pts.append(pts[-1] + d * length * 0.2 + (u * rng.uniform(-1, 1) + v * rng.uniform(-1, 1)) * 0.3
                   + np.array([0, 0.25, 0.1]))
        rad.append(r * (0.8 + 0.35 * i))
    sc.chain(pts, rad, smoke, k=0.3, noise=(0.12, 3, seed))
    return pts[-1]


def rd_flyer(sc):
    """Raider rocketeer mid-leap on a scrap jet pack: two old fire extinguishers strapped to his back, nozzles
    roaring flame and coughing black smoke, a dented fuel can lashed between them dribbling fuel down his leg. In
    his biker cut and goggles, he whoops, a chain whirling overhead in one fist and a sawn-off levelled in the other."""
    import raiders as rd
    from hostages import link_chain
    K = rd.K
    rd.materials(sc)
    rd.waste_base(sc, 51, 10.5)
    f = rd.RFigure(sc, "#9a6a4a", build="avg", drop=LEAP_DROP, lean=0.35, twist=0.15, head_tilt=-0.15,
                   head_turn=0.1)
    for sd, (kn, an, ft) in zip((R, L), LEAP):
        f.leg(sd, kn, an, foot=ft, grounded=False)
    f.trousers("#2e2a26", thick=0.24)
    rd.boots(f, K["LEATHER_DK"], height=0.5, cuff=K["CHROME"], free=LEAP_TOES)
    f.torso()
    rd.biker_cut(sc, f, K["LEATHER_DK"])
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.45)
    ex, bk, up = back_frame(f)
    q = sc.surface(f.t(0, 6, 20.5), -bk, reach=6)
    q = f.t(0, 2.0, 20.5) if q is None else q
    sc.box(q + bk * 0.25, (2.6, 0.22, 2.4), 0.15, K["SCRAP_DK"], axes=(ex, up), k=0.08)  # backplate
    for s in (-1, 1):  # harness straps over the shoulders and round the waist
        sh = f.J["shoulder" + (L if s > 0 else R)]
        sc.chain([q + ex * s * 1.4 + up * 2.0, sh + bk * 0.6 + up * 0.5, sh - bk * 1.6 + up * 0.2,
                  f.t(s * 1.5, -2.4, 19.5)], [0.2] * 4, K["LEATHER_DK"], k=0.05)
    band(sc, f, 18.6, K["LEATHER_DK"])
    for s in (-1, 1):  # the extinguishers
        c = q + bk * 1.35 + ex * s * 1.3 + up * 0.4
        sc.capsule(c - up * 2.0, c + up * 2.0, 0.95, None, "#a8241c", k=0.08, mat="gloss")
        sc.torus(c + up * 1.0, up, 0.98, 0.1, colour=K["SCRAP"], k=0.03)
        sc.torus(c - up * 1.2, up, 0.98, 0.1, colour=K["SCRAP"], k=0.03)
        sc.cylinder(c + up * 3.1, up, 0.32, 0.3, 0.05, K["BRASS"], k=0.03)  # valve head
        sc.capsule(c + up * 3.3, c + up * 3.3 + ex * s * 0.9 + bk * 0.2, 0.12, None, K["BRASS"], k=0.02)  # lever
        sc.chain([c + up * 3.0 + bk * 0.3, c + up * 3.6 + bk * 1.0, c + up * 1.5 + bk * 1.4 + ex * s * 0.3],
                 [0.14, 0.14, 0.14], K["RUBBER"], k=0.04)  # hose
        sc.box(c + bk * 0.9, (0.5, 0.05, 0.6), 0.03, "#d8d0b8", axes=(ex, up), k=0.02)  # peeling label
        noz = c - up * 2.6
        sc.capsule(c - up * 1.8, noz, 0.5, 0.42, K["SCRAP_DK"], k=0.06)
        sc.cylinder(noz - up * 0.25, up, 0.6, 0.3, 0.06, K["RUST"], k=0.04)  # bell nozzle
        sc.cylinder(noz - up * 0.45, up, 0.42, 0.25, 0.02, None, op="s", k=0.02)
        plume(sc, noz - up * 0.5, -up + bk * 0.7 + ex * s * 0.25, length=7.5, r=0.72,
              smoke=SMOKE[0], seed=51 + s, puffs=4)
        for i in range(3):  # spat-out sparks along the flame (rooted in it)
            a = noz - up * (1.4 + 0.8 * i) + bk * (0.9 + 0.5 * i)
            sc.capsule(a, a + ex * s * (0.7 + 0.2 * i) + up * 0.4, 0.08, 0.02, K["FIRE"], k=0.02, mat="glow")
    # the leaky fuel can between them, lashed on, dribbling down
    cc = q + bk * 1.25 + up * 0.0
    sc.box(cc, (0.5, 0.5, 1.2), 0.12, "#4a5a3a", axes=(ex, up), k=0.06)
    sc.capsule(cc + up * 1.2, cc + up * 1.75 + bk * 0.2, 0.18, None, "#4a5a3a", k=0.03)
    sc.torus(cc, up, 0.55, 0.08, Rv=0.6, colour=K["ROPE"] if "ROPE" in K else "#8a7450", k=0.03)
    drip = [cc - up * 1.25 + bk * 0.3]
    for i in range(4):
        drip.append(drip[-1] + np.array([0.05, 0.1 * i, -0.75]))
    sc.chain(drip, [0.12, 0.1, 0.09, 0.08, 0.12], "#2a2418", k=0.04, mat="gloss")
    # sawn-off levelled forward-down in the right fist
    from greenskins import pistol_hand
    d = unit((-0.25, -1, -0.45))
    pistol_hand(f, R, f.J["shoulderR"] + np.array([-1.6, -5.2, -1.8]), d, pole=(-1, 0.3, -1))
    g, ga = f.J["gripR"], unit(f.J["gripaxisR"])
    with sc.scaled(1.45, pivot=g):
        rd.sawn_off(sc, g, ga, d)
    # the chain whirled overhead in the left fist
    gl_ = f.J["shoulderL"] + np.array([2.2, 0.8, 5.2])
    grip_on(f, L, gl_, unit((-0.3, 0, 1)), (0, -1, 0), pole=(1, 0.5, -0.5))
    gl = f.J["gripL"]
    arc = [gl + np.array([0, 0, 0.4])]
    for a in np.linspace(0.2, 2.6, 7):
        arc.append(gl + np.array([0, 0, 0.4]) + np.array([np.cos(a) * 2.6 - 2.6, np.sin(a) * 2.6, 0.5 * a]))
    for a_, b_ in zip(arc[:-1], arc[1:]):
        link_chain(sc, a_, b_, r=0.22, colour=K["CHROME"])
    sc.sphere(arc[-1], 0.38, K["SCRAP"], k=0.05)  # a padlock weight on the end
    for sd in (R, L):
        rd.spiked_band(sc, f, sd, K["LEATHER_DK"], at=0.3, n=5)
    f.head()
    rd.knit_brows(sc, f, "#1a1210", 0.9)
    rd.bared_teeth(sc, f, gape=0.45, width=0.6)
    rd.mohawk(sc, f, "#2a7a2a", tall=1.3)
    rd.goggles(sc, f, on_eyes=True)
    flight_stand(sc, f.J["pelvis"] + np.array([0, 0.3, 0.0]), foot=(0.0, 0.8))
    return f


def bat_wing(sc, root, out, up, n_back, colour, rib, seed=0, span=5.5, ribs=4):
    """A tattered bat-wing cloak panel: ribs fanning out from root, a thin membrane between, scalloped hem and
    torn holes."""
    root = np.asarray(root, float)
    out, up = unit(out), unit(up)
    rng = np.random.default_rng(seed)
    tips = []
    g = max(1.0, span / 8.0)  # big wings get sturdier ribs
    for i, a in enumerate(np.linspace(0.75, -0.55, ribs)):  # from up-and-out to down-and-out
        dd = unit(out * np.cos(a) + up * np.sin(a))
        tip = root + dd * span * (1.0 - 0.12 * abs(i - 0.6))
        mid = root + dd * span * 0.5 + up * 0.35 * g
        sc.chain([root, mid, tip], [0.2 * g, 0.15 * g, 0.08 * g], rib, k=0.04)
        tips.append(tip)
    for i in range(len(tips) - 1):  # membrane between neighbouring ribs, scalloped toward the root
        a, b = tips[i], tips[i + 1]
        c = (root + a + b) / 3
        e1 = unit((a + b) / 2 - root)
        e2 = unit(np.cross(n_back, e1))
        L_ = np.linalg.norm((a + b) / 2 - root)
        sc.ellipsoid(c + e1 * 0.1, (np.linalg.norm(a - b) * 0.62, L_ * 0.66, 0.08 * g), colour, axes=(e2, e1),
                     k=0.08, noise=(0.03, 6, i))
        hem = c + e1 * (0.1 + L_ * 0.66)  # the membrane's outer edge between the rib tips
        sc.sphere(hem + e1 * 0.15, np.linalg.norm(a - b) * 0.3, None, op="s", k=0.05)  # scallop the hem
        for _ in range(1 if g == 1.0 else 2):
            if rng.uniform() < 0.7:  # a ragged tear, slit along the membrane
                r_ = rng.uniform(0.2, 0.35) * min(g, 1.3)
                td = unit(e1 * rng.uniform(0.5, 1) + e2 * rng.uniform(-1, 1))
                sc.ellipsoid(c + (e2 * rng.uniform(-0.5, 0.5) + e1 * rng.uniform(-0.4, 0.7)) * g, (r_ * 2.2, r_ * 0.7, 1.0),
                             None, axes=(td, np.cross(n_back, td)), op="s", k=0.03, noise=(0.08, 6, 1))
    return tips


def ct_flyer(sc):
    """Cultist swooping on huge tattered blood-red bat wings spread from his shoulders on bone ribs (wings only: no
    thrusters, which the user found redundant with wings). He sights a long brass-scoped rifle down at the enemy,
    shouldered in both hands."""
    import cultists as ct
    from body import Figure
    C = ct.C
    ct.materials(sc)
    ct.ct_base(sc, 52)
    f = Figure(sc, ct.SKINS[52 % len(ct.SKINS)], build="avg", drop=LEAP_DROP, lean=0.3, twist=-0.15,
               head_tilt=0.1, head_turn=-0.1)
    f._seed = 52
    for sd, (kn, an, ft) in zip((R, L), LEAP):
        f.leg(sd, kn, an, foot=ft, grounded=False)
    f.trousers(C["UNDER"], thick=0.26)
    ct.ct_boots(sc, f, LEAP_TOES)
    f.torso(chest=False)
    f.shirt(C["ROBE"], thick=0.26, noise=(0.04, 5, 0))
    ct.rope_belt(sc, f)
    ex, bk, up = back_frame(f)
    # a long scoped rifle shouldered in both hands, sighted down and forward at the enemy below
    from marines import shouldered
    P0, d, u = shouldered(f, pitch=-0.3, ws=ct.WS)
    hold(f, P0, d, u, fore=2.9 * ct.WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    ct.scaled_gun(sc, ct.long_rifle, P0, d, u)
    ct.finish(sc, f)
    # bat wings: a huge one off each shoulder blade, swept up and back
    for s, sd in ((1, L), (-1, R)):
        root = f.J["shoulder" + sd] + bk * 0.9 + up * 0.3 - ex * s * 0.4
        out = unit(ex * s * 1.0 + bk * 0.5 + up * (0.35 if s > 0 else 0.45))
        bat_wing(sc, root, out, up, bk, C["ROBE_DK"], "#2a1a1a", seed=52 + s, span=16.0 if s > 0 else 15.0,
                 ribs=5)
    flight_stand(sc, f.J["pelvis"] + np.array([0, 0.3, 0.0]), foot=(0.0, 0.8))
    return f


def orc_flyer(sc):
    """Orc riding a huge crude rocket strapped to his back, its warhead jutting over his head with a jaw of teeth
    painted on, fins at his heels and a filthy plume of fire and black smoke pouring out of it. He whoops, one fist
    clinging to a strap, the other swinging his sawback cleaver overhead."""
    import greenskins as gs
    G = gs.G
    seed = 53
    gs.materials(sc)
    gs.gs_base(sc, seed)
    skin = gs.ORC_SKINS[seed % len(gs.ORC_SKINS)]
    import raiders as rd
    f = rd.RFigure(sc, skin, build="muscular", drop=LEAP_DROP, nose=1.35, eye=gs.ORC_EYE, lean=0.3, twist=0.1,
                   head_tilt=-0.25, head_turn=0.15)
    f._seed = seed
    for sd, (kn, an, ft) in zip((R, L), LEAP):
        f.leg(sd, kn, an, foot=ft, grounded=False)
    f.trousers(G["CLOTH"], thick=0.28)
    rd.boots(f, G["LEATHER_DK"], height=0.5, cuff=G["IRON"], free=LEAP_TOES)
    f.torso(chest=False)
    sc.capsule(f.J["neck"] + (0, 0.15, -0.4), f.hp(0, 0.35, -1.3), 1.15 * min(f.m, 1.25), 0.95, skin, sharp=0.8,
               k=0.6)  # bull neck
    f._tc = G["CLOTH"]
    gs.orc_kit(sc, f)
    ex, bk, up = back_frame(f)
    q = sc.surface(f.t(0, 6, 20.5), -bk, reach=6)
    q = f.t(0, 2.2, 20.5) if q is None else q
    # the rocket: a fat riveted tube along the back, warhead above the head, fins below
    ax_ = unit(up + bk * 0.15)
    rc = q + bk * 2.0 + ax_ * 1.0
    RL = 5.2
    sc.capsule(rc - ax_ * RL, rc + ax_ * RL, 1.55, None, G["IRON_LT"], k=0.08, noise=(0.02, 6, 1))
    for t in (-3.6, -1.0, 1.8):
        sc.torus(rc + ax_ * t, ax_, 1.6, 0.12, colour=G["RUST"], k=0.03)
    wh = rc + ax_ * RL
    sc.capsule(wh - ax_ * 0.5, wh + ax_ * 2.6, 1.6, 0.25, G["OCHRE"], k=0.1, sharp=0.95)  # red warhead
    for e in range(7):  # painted teeth round the warhead
        a = -1.2 + e * 0.4
        o = -bk * np.cos(a) + ex * np.sin(a)
        p = wh + ax_ * 0.1 + o * 1.62
        sc.box(p, (0.16, 0.05, 0.3), 0.02, G["WHITE"], axes=(np.cross(ax_, o), o), k=0.02)
    q2 = sc.surface(wh + ax_ * 0.9 + bk * 5, -bk, reach=6)
    if q2 is not None:
        gs.glyph(sc, q2, bk, ax_, s=0.9)
    for a in np.linspace(0, 2 * np.pi, 4, endpoint=False) + np.pi / 4:  # fins
        o = ex * np.cos(a) + bk * np.sin(a)
        fc = rc - ax_ * (RL - 0.9) + o * 2.0
        sc.box(fc, (0.1, 1.2, 1.5), 0.05, G["RUST"], axes=(np.cross(ax_, o), o), k=0.03)
    noz = rc - ax_ * (RL + 0.3)
    sc.cylinder(noz, ax_, 1.25, 0.6, 0.1, G["BLACK"], k=0.06, mat="metal")
    sc.cylinder(noz - ax_ * 0.4, ax_, 0.95, 0.5, 0.05, None, op="s", k=0.03)
    plume(sc, noz - ax_ * 0.6, -ax_ + bk * 0.5, length=9.0, r=1.2, smoke=SMOKE[0], seed=seed, puffs=4)
    for i in range(3):  # sparks and scrap bolts shaken loose, rooted in the flame
        a = noz - ax_ * (1.2 + 0.9 * i) + bk * (0.4 + 0.5 * i)
        sc.capsule(a, a + ex * (1.0 if i % 2 else -1.0) * (0.9 + 0.2 * i), 0.1, 0.03, G["FIRE"], k=0.02, mat="glow")
    sc.chain([rc + ax_ * 2.0 + ex * 1.3, rc + ax_ * 2.4 + ex * 1.9 + bk * 1.0, rc + ax_ * 1.6 + ex * 2.1 + bk * 1.6],
             [0.1, 0.1, 0.1], "#8a7450", k=0.03)  # a dangling fuse
    for t in (-0.6, 2.2):  # straps round the orc and the rocket
        band(sc, f, 20.0 + t, G["LEATHER_DK"])
        sc.capsule(q + up * t * 0.7 + bk * 0.2, rc + ax_ * (t * 0.7 - 1.0), 0.3, None, G["LEATHER_DK"], k=0.05)
    for s in (-1, 1):
        sh = f.J["shoulder" + (L if s > 0 else R)]
        sc.chain([rc + ex * s * 1.2 + ax_ * 1.5, sh + bk * 0.8 + up * 0.6, sh - bk * 1.6 + up * 0.2,
                  f.t(s * 1.6, -2.6, 19.0)], [0.22] * 4, G["LEATHER_DK"], k=0.05)
    # left fist clinging to the shoulder strap, the right swinging the cleaver overhead
    shL = f.J["shoulderL"]
    place_hand(f, L, shL - bk * 1.9 + up * 0.1 - ex * 0.6, unit(-ex + up * 0.2), bk, "grip", pole=(1, 0.3, -1))
    hc = unit((-0.3, 0.4, 1))
    grip_on(f, R, f.J["shoulderR"] + np.array([-1.6, 0.6, 5.0]), hc, (1, 0, 0), pole=(-1, 0.3, -0.6))
    gs.cleaver(sc, f.J["gripR"], hc, (0, -1, 0.3), L=4.0, W=1.5, ws=1.35)
    gs.orc_arms(sc, f, spikes=3)
    gs.orc_face(sc, f, hair="mohawk", paint="cheeks", mouth="roar", tusk=1.2)
    flight_stand(sc, f.J["pelvis"] + np.array([0, 0.3, 0.0]), foot=(0.0, 0.8), r=0.5)
    return f


OUTRIDERS = {"rd_rider": rd_rider, "rd_packrat": rd_packrat, "ct_rider": ct_rider, "ct_packrat": ct_packrat,
             "orc_rider": orc_rider, "orc_packrat": orc_packrat,
             "rd_wounded": rd_wounded, "ct_wounded": ct_wounded, "orc_wounded": orc_wounded,
             "rd_flyer": rd_flyer, "ct_flyer": ct_flyer, "orc_flyer": orc_flyer}
