"""Hostages: one captive per faction, for other factions to escort, guard or rescue in games. Each wears its army's
usual uniform and kit (built with that army's own helpers) but is disarmed (no weapons, holsters or ammo) and bound,
the binding different on each:
  lg_hostage   Legion: standing, slumped and blindfolded, wrists roped in front, a lead rope trailing on the ground
  sq_hostage   Squad: kneeling, wrists zip-tied behind the back, blindfolded and gagged
  rd_hostage   Raiders: lashed to a post on the base, arms round it, a black eye and a defiant snarl
  ma_hostage   Marines: tied to a chair, wrists behind its back and ankles to its legs, gagged, glaring
  ct_hostage   Cultists: kneeling in iron manacles chained to a ground stake, the mask torn off, terrified
  orc_hostage  Orcs: on both knees, wrists roped behind the back, chin up and snarling
Shared pieces: wrists_behind / wrists_front (pose the arms bound), wrist_rope / zip_ties / manacles (the bindings),
hug_loop (a rope or cloth band probed tight round whatever it encircles), gag / blindfold / sack_hood, post, chair,
stake, and faces: scared / defiant / exhausted."""
import numpy as np

from body import R, L, sgn
from scene import unit, shade
from squad import place_hand, hand_size, KNEEL, KNEEL_DROP

ROPE, ROPE_DK = "#8a7450", "#6a5838"
IRON, IRON_LT = "#3e3e42", "#5a5a5e"
WOOD, WOOD_DK = "#6a4a2e", "#4e3420"
RAG = "#b8ae96"
ZIP = "#d8d4c4"
BURLAP = "#8a7a56"
UP = np.array([0, 0, 1.0])


# ---------------------------------------------------------------- frames and rope
def _ax(f, z):
    """The torso's side (+X = figure's left) and back directions at height z, twist included."""
    o = f.t(0, 0, z)
    return unit(f.t(1, 0, z) - o), unit(f.t(0, 1, z) - o)


def _head_axes(f):
    h = f.J["head"]
    return unit(f.hp(1, 0, 0) - h), unit(f.hp(0, -1, 0) - h), unit(f.hp(0, 0, 1) - h)


def rope(sc, pts, r=0.15, colour=ROPE):
    pts = [np.asarray(p, float) for p in pts]
    sc.chain(pts, [r] * len(pts), colour, k=0.05, sharp=0.95, noise=(0.025, 12, 2))


def hug_loop(sc, c, a1, a2, colour=ROPE, r=0.15, n=30, reach=8.0, rope_like=True):
    """A band pulled tight round whatever surrounds c in the plane of a1/a2: each point is probed in from outside,
    so it rides over arms, posts and clothes alike."""
    a1, a2 = unit(a1), unit(a2)
    pts = []
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        dv = np.cos(a) * a1 + np.sin(a) * a2
        q = sc.surface(c + dv * reach, -dv, reach=reach + 1.0)
        if q is not None:
            pts.append(q + dv * r * 0.45)
    if len(pts) > 5:
        pts.append(pts[0])
        sc.chain(pts, [r] * len(pts), colour, k=0.05, sharp=0.95,
                 noise=(0.025, 12, 2) if rope_like else (0.03, 6, 0))
    return pts


# ---------------------------------------------------------------- bound arms
def wrists_behind(f, back_q, gap=0.36, out=0.75, z=None):
    """Both hands balled into fists behind the back, wrists side by side at back_q (a point on the back surface).
    Returns the tie centre and the forearm axis."""
    zz = back_q[2] if z is None else z
    sx, bk = _ax(f, zz)
    c = np.asarray(back_q, float) + bk * out
    hs = hand_size(f)
    for sd in (R, L):
        s = sgn(sd)
        wr = c + sx * s * gap
        fwd = unit(-UP + sx * s * 0.25 + bk * 0.2)
        n = -sx * s
        n = unit(n - fwd * np.dot(n, fwd))
        place_hand(f, sd, wr + fwd * 0.95 * hs + n * 0.42 * hs, fwd, n, "fist", pole=sx * s * 1.0 + bk * 1.3)
    return _tie_frame(f)


def wrists_front(f, front_q, gap=0.34, out=0.9, droop=0.6):
    """Fists held together in front of the belly, wrists side by side just out from front_q."""
    sx, bk = _ax(f, front_q[2])
    fw = -bk
    c = np.asarray(front_q, float) + fw * out
    hs = hand_size(f)
    for sd in (R, L):
        s = sgn(sd)
        wr = c + sx * s * gap
        fwd = unit(fw * (1 - droop) - UP * droop - sx * s * 0.15)
        n = -sx * s
        n = unit(n - fwd * np.dot(n, fwd))
        place_hand(f, sd, wr + fwd * 0.95 * hs + n * 0.42 * hs, fwd, n, "fist", pole=sx * s * 1.0 + bk * 0.6 - UP * 0.4)
    return _tie_frame(f)


def _tie_frame(f):
    wR, wL = f.J["wristR"], f.J["wristL"]
    ax = unit((wR - f.J["elbowR"]) + (wL - f.J["elbowL"]))
    return (wR + wL) / 2, ax, unit(wL - wR)


def wrist_rope(sc, c, ax, sx, gap=0.36, girth=0.5, turns=3, tail=2.4, colour=ROPE):
    """Turns of rope round both wrists together, a knot and a hanging tail. Returns the knot."""
    v = np.cross(ax, sx)
    for i in range(turns):
        sc.torus(c - ax * (0.08 + 0.24 * i), ax, gap + girth, 0.13, Rv=girth - 0.02, u=sx, colour=colour, k=0.04,
                 noise=(0.02, 12, 2))
    sc.torus(c - ax * 0.32, sx, 0.42, 0.11, Rv=girth + 0.05, u=ax, colour=colour, k=0.04)  # cinch between the wrists
    knot = c - ax * 0.3 + v * (girth + 0.1)
    sc.sphere(knot, 0.27, ROPE_DK, k=0.06)
    if tail:
        e = knot + v * 0.3 - UP * tail + sx * 0.3
        rope(sc, [knot, knot + v * 0.3 - UP * tail * 0.5, e], 0.12, colour)
        sc.sphere(e, 0.17, ROPE_DK, k=0.04)
    return knot


def zip_ties(sc, c, ax, sx, gap=0.36, girth=0.52):
    """Plastic flex-cuffs: a thin loop round each wrist cinched to a lock block between them."""
    for s in (-1, 1):
        sc.torus(c + sx * s * gap - ax * 0.15, ax, girth, 0.08, colour=ZIP, k=0.03)
    sc.box(c - ax * 0.15, (gap * 0.9, 0.2, 0.16), 0.05, ZIP, axes=(sx, ax), k=0.03)
    sc.box(c - ax * 0.15 + np.cross(ax, sx) * 0.12, (0.22, 0.14, 0.2), 0.04, ZIP, axes=(sx, ax), k=0.02)


def manacles(sc, f, c, ax, sx):
    """Iron cuffs on both wrists and a short chain between them. Returns the middle link."""
    ends = []
    for sd in (R, L):
        wr, el = f.J["wrist" + sd], f.J["elbow" + sd]
        a = unit(wr - el)
        sc.cylinder(wr - a * 0.3, a, 0.66, 0.28, 0.1, IRON, k=0.05)
        sc.torus(wr - a * 0.3, a, 0.66, 0.07, colour=IRON_LT, k=0.02)
        ends.append(wr - a * 0.3 + np.cross(a, sx) * 0.7)
    mid = (ends[0] + ends[1]) / 2 - UP * 0.5
    for a_, b_ in ((ends[0], mid), (mid, ends[1])):
        link_chain(sc, a_, b_, 0.24)
    return mid


def link_chain(sc, a, b, r=0.26, colour=IRON):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    p0 = unit(np.cross(d, UP)) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
    p1 = np.cross(d, p0)
    n = int(np.linalg.norm(b - a) / (r * 1.5)) + 1
    for i in range(n):
        sc.torus(a + (b - a) * i / max(n - 1, 1), p0 if i % 2 else p1, r, r * 0.32, u=d, colour=colour, k=0.03,
                 mat="metal")


# ---------------------------------------------------------------- props
def post(sc, x, y, top=26.5, r=0.95):
    """A rough timber post standing on the base, a few nails and a split near the top."""
    sc.capsule((x, y, 2.6), (x, y, top), r, r * 0.92, WOOD, k=0.1, noise=(0.04, 6, 1))
    sc.cylinder((x, y, 2.9), UP, r * 1.6, 0.35, 0.3, "#4a4234", k=0.3, noise=(0.05, 5, 0))  # earth banked round it
    for z, a in ((top - 2.0, 0.6), (top - 4.5, 2.4)):
        d = np.array([np.cos(a), np.sin(a), 0])
        sc.capsule(np.array([x, y, z]) + d * (r - 0.2), np.array([x, y, z]) + d * (r + 0.25), 0.09, None, IRON, k=0.02)


def chair(sc, seat_z, y0, y1, half_w=2.8, back_h=8.0, back_y=None):
    """Plain wooden chair: seat from y0 (front) to y1 (back), four legs to the ground, two uprights and two slats.
    Returns the front-leg and back-upright centres."""
    t = 0.32
    cy = (y0 + y1) / 2
    sc.box((0, cy, seat_z - t), (half_w, (y1 - y0) / 2, t), 0.1, WOOD, k=0.08, noise=(0.03, 6, 1))
    legs = {}
    for sx in (-1, 1):
        for yy, key in ((y0 + 0.4, "front"), (y1 - 0.4, "back")):
            x = sx * (half_w - 0.4)
            sc.box((x, yy, (seat_z - 2 * t + 2.9) / 2), (0.32, 0.32, (seat_z - 2 * t - 2.9) / 2 + 0.1), 0.06, WOOD_DK,
                   k=0.05)
            legs[(key, sx)] = np.array([x, yy])
        x = sx * (half_w - 0.4)
        sc.box((x, y1 - 0.4, seat_z + back_h / 2), (0.3, 0.3, back_h / 2), 0.08, WOOD_DK, k=0.05)  # uprights
        sc.box((x, (y0 + y1) / 2, 4.2), (0.18, (y1 - y0) / 2 - 0.4, 0.18), 0.05, WOOD_DK, k=0.04)  # side stretchers
    for z in (seat_z + back_h - 0.7, seat_z + back_h - 2.2):  # slats high up: the arms go back under them
        sc.box((0, y1 - 0.4, z), (half_w - 0.3, 0.22, 0.55), 0.1, WOOD, k=0.05, noise=(0.03, 6, 1))
    return legs


def stake(sc, x, y, h=1.8):
    """Iron ground stake with a ring at the top. Returns the ring centre."""
    sc.capsule((x, y, 2.4), (x, y, 3.0 + h), 0.32, 0.24, IRON, k=0.05, mat="metal")
    sc.cylinder((x, y, 3.0 + h), UP, 0.45, 0.15, 0.06, IRON, k=0.04, mat="metal")
    ring = np.array([x, y, 3.0 + h + 0.55])
    sc.torus(ring, (1, 0, 0), 0.45, 0.12, colour=IRON_LT, k=0.03, mat="metal")
    return ring


# ---------------------------------------------------------------- heads and faces
def gag(sc, f, colour=RAG):
    """A cloth gag: a wad in the mouth and a band knotted behind the head, tails hanging."""
    rt, fw, up = _head_axes(f)
    hp = f.hp
    sc.ellipsoid(hp(0, -1.6, -1.0), (0.5, 0.3, 0.3), colour, axes=(rt, fw), k=0.08, sharp=0.97)
    hug_loop(sc, hp(0, 0.1, -0.98), rt, fw, colour, r=0.2, n=32, reach=4.0, rope_like=False)
    k_ = sc.surface(hp(0, 4, -0.85), -fw, reach=5)
    if k_ is not None:
        sc.sphere(k_ - fw * 0.15, 0.3, colour, k=0.05)
        for s in (-1, 1):
            rope(sc, [k_ - fw * 0.2, k_ - fw * 0.4 + rt * s * 0.35 - up * 0.9, k_ - fw * 0.35 + rt * s * 0.5 - up * 1.8],
                 0.13, colour)


def blindfold(sc, f, colour=RAG):
    rt, fw, up = _head_axes(f)
    hp = f.hp
    with sc.detail(0.08):  # a flat strip of cloth: two thin bands side by side read as one band, not a fur roll
        for dz in (0.16, 0.0, -0.16):
            pts = []
            for a in np.linspace(0, 2 * np.pi, 40, endpoint=False):
                dv = np.cos(a) * rt + np.sin(a) * fw
                q = sc.surface(hp(0, 0.1, dz) + dv * 4.0, -dv, reach=5.0)
                if q is not None:
                    pts.append(q + dv * 0.06)
            if len(pts) > 5:
                pts.append(pts[0])
                sc.chain(pts, [0.12] * len(pts), colour, k=0.06, sharp=0.97)
    k_ = sc.surface(hp(0, 4, 0.0), -fw, reach=5)
    if k_ is not None:
        sc.sphere(k_ - fw * 0.15, 0.32, colour, k=0.05)
        for s in (-1, 1):
            rope(sc, [k_ - fw * 0.2, k_ - fw * 0.45 + rt * s * 0.3 - up * 1.0, k_ - fw * 0.4 + rt * s * 0.45 - up * 2.0],
                 0.14, colour)


def sack_hood(sc, f, colour=BURLAP):
    """A sandbag pulled over the head: lumpy burlap with the bag's corners poking up, drawn tight round the neck
    with a cord."""
    hp = f.hp
    rt, fw, up = _head_axes(f)
    sc.material("matte", colour)
    sc.ellipsoid(hp(0, -0.15, 0.05), (1.95, 2.2, 2.3), colour, axes=(rt, fw), k=0.3, sharp=0.95, noise=(0.07, 5, 0))
    sc.capsule(hp(0, 0.1, -1.6), f.J["neck"] + up * 0.2, 1.35, 1.15, colour, k=0.4, sharp=0.95, noise=(0.05, 5, 0))
    sc.capsule(hp(-1.25, 0.0, 1.95), hp(1.25, 0.0, 1.95), 0.32, None, colour, k=0.35, sharp=0.95)  # sewn top seam
    for t in np.linspace(-1.1, 1.1, 8):
        q = sc.surface(hp(t, -0.3, 4.0), -up, reach=4)
        if q is not None:
            sc.point(q, shade(colour, 0.7))
    with sc.detail(0.08):  # faded stencil band round the bag
        for a in np.linspace(-1.0, 1.0, 14):
            q = sc.surface(hp(1.9 * np.sin(a), -4 * np.cos(a), 0.6), unit(f.J["head"] - hp(np.sin(a), -np.cos(a), 0.6)), reach=5)
            if q is not None:
                sc.point(q, "#5a4e36")
    for z in np.linspace(-1.6, 2.0, 7):  # weave seams
        q = sc.surface(hp(0, -4, z), -fw, reach=5)
        if q is not None:
            sc.point(q, shade(colour, 0.75))
    nk = f.J["neck"] + up * 0.25
    sc.torus(nk, up, 1.2, 0.12, colour=ROPE_DK, k=0.04)
    rope(sc, [nk + fw * 1.25, nk + fw * 1.4 - up * 0.9 + rt * 0.2, nk + fw * 1.3 - up * 1.8 + rt * 0.1], 0.1, ROPE_DK)


def worried_brows(sc, f, colour, bushy=1.0):
    """Inner ends pulled up and together: fear."""
    with sc.dense(1.8):
        for s in (-1, 1):
            sc.capsule(f.hp(s * 0.18, -1.6, 0.66), f.hp(s * 0.98, -1.38, 0.38), 0.11 * bushy, 0.08 * bushy, colour,
                       sharp=0.97, k=0.06)


def heavy_lids(sc, f):
    """Exhaustion: upper lids drooping half over the eyes, dark hollows under them."""
    hp = f.hp
    fw = unit(f.J["head"] - hp(0, -1, 0))
    with sc.detail(0.05):
        for s in (-1, 1):
            for dx in np.linspace(-0.22, 0.22, 7):
                for dz in (0.02, 0.07, 0.12):
                    q = sc.surface(hp(s * 0.52 + dx, -3.5, dz), fw, reach=5)
                    if q is not None:
                        sc.point(q, shade(f.skin, 0.9))
                for dz in (-0.2, -0.27):
                    q = sc.surface(hp(s * 0.52 + dx * 0.9, -3.5, dz), fw, reach=5)
                    if q is not None:
                        sc.point(q, shade(f.skin, 0.68))


def black_eye(sc, f, side=1):
    hp = f.hp
    fw = unit(f.J["head"] - hp(0, -1, 0))
    with sc.detail(0.05):
        for a in np.linspace(0, 2 * np.pi, 16, endpoint=False):
            for rr in (0.3, 0.38):
                q = sc.surface(hp(side * 0.52 + rr * np.cos(a) * 1.2, -3.5, -0.03 + rr * np.sin(a)), fw, reach=5)
                if q is not None:
                    sc.point(q, "#4a2a3a")
        sc.ellipsoid(hp(side * 0.62, -1.4, -0.32), (0.35, 0.2, 0.18), f.skin, k=0.15)  # swelling


# ---------------------------------------------------------------- the hostages
def lg_hostage(sc):
    """Legion prisoner of war: stood swaying, shoulders dropped and head hung, a dirty rag tied over his eyes,
    wrists roped together in front with the lead rope trailing off across the flagstones. Helmet, belt kit and
    armband gone; the empty frog of his bayonet still on the belt."""
    import legion as lg
    C = lg.C
    LEGS = (((-1.9, -0.9, 10.0), (-2.2, 0.6, 4.1), (-0.3, -1, 0)), ((1.8, -1.6, 10.1), (2.4, -1.2, 4.1), (0.3, -1, 0)))
    f = lg.soldier(sc, 41, legs=LEGS, drop=0.5, skin=2, lean=0.14, head_tilt=0.42, head_turn=0.12, twist=0.08)
    b = lg.dress_body(sc, f, cross_strap=False, pouches=False)
    sx, bk = _ax(f, 18.8)
    q = sc.surface(f.t(0, -8, 18.8), bk, reach=9)
    c, ax, sxw = wrists_front(f, q if q is not None else f.t(0, -1.6, 18.8), out=0.95, droop=0.65)
    lg.dress_arms(sc, f, armband=None)
    knot = wrist_rope(sc, c, ax, sxw, girth=0.55, tail=0)
    fw = -bk
    lead = [knot, knot - UP * 1.6 + fw * 0.3, knot - UP * 4.0 + fw * 0.9 - sx * 0.6,
            np.array([knot[0] - 1.8, knot[1] - 3.2, 3.2]), np.array([knot[0] - 3.6, knot[1] - 4.6, 3.17]),
            np.array([knot[0] - 6.0, knot[1] - 4.2, 3.17]), np.array([knot[0] - 7.4, knot[1] - 2.4, 3.17])]
    for p in lead[3:]:  # keep the trailing end on the base
        rr = np.hypot(p[0], p[1])
        if rr > 9.3:
            p[:2] *= 9.3 / rr
    rope(sc, lead, 0.16)
    sc.sphere(lead[-1], 0.22, ROPE_DK, k=0.04)
    sc.box(b + np.array([-2.0, -0.3, -0.9]), (0.18, 0.3, 0.8), 0.08, C["LEATHER"], k=0.05)  # empty bayonet frog
    f.head()
    f.brows(C["HAIR"], 0.9)
    f.hair("short", C["HAIR"])
    blindfold(sc, f, "#9a8e74")
    hp = f.hp
    fwh = unit(f.J["head"] - hp(0, -1, 0))
    for x, z in ((0.9, 1.1), (1.1, 0.85), (1.0, 0.6)):  # dried blood from a scalp cut over the blindfold
        q_ = sc.surface(hp(x, -3.5, z), fwh, reach=5)
        if q_ is not None:
            sc.point(q_, "#5a1a14")
    with sc.part("base"):
        p = np.array([5.6, 3.8, 3.0])
        c_ = p + (0, 0, 1.05)  # his helmet, knocked off and lying upside down: the bowl's inside and the brim show
        sc.ellipsoid(c_, (1.85, 1.95, 1.2), C["HELM"], shell=0.14, k=0.12, sharp=0.97, clip=((0, 0, 1), c_), clipk=0.05)
        sc.torus(c_, UP, 2.05, 0.24, Rv=2.15, colour=C["HELM"], k=0.08)  # brim rolled onto the bowl's rim
        sc.chain([c_ + (1.9, 0.4, 0), c_ + (2.6, 1.6, -0.95), c_ + (1.0, 2.6, -1.0)], [0.1] * 3, C["LEATHER"], k=0.03)
    return f


def sq_hostage(sc):
    """Squad trooper taken alive: forced down on one knee, gauntlets and vambraces stripped, wrists cinched
    behind the back in white flex-cuffs, blindfolded and gagged with dark cloth, slumped forward."""
    import squad as sq
    f = sq.soldier(sc, 43, legs=KNEEL, drop=KNEEL_DROP, lean=0.22, head_tilt=0.3, head_turn=-0.2, twist=-0.1)
    sx, bk = _ax(f, 18.2)
    q = sc.surface(f.t(0, 8, 18.2), -bk, reach=9)
    c, ax, sxw = wrists_behind(f, q if q is not None else f.t(0, 2.0, 18.2), out=0.8)
    sq.kit(sc, f, pack="std", bare=(R, L))
    zip_ties(sc, c, ax, sxw, girth=0.55)
    hair = "#2a2018"
    sq.skin_head(sc, f, "#b5815e", hair, "short")  # bare skin: the face reads round the blindfold and gag
    f.brows(hair, 0.9)
    blindfold(sc, f, "#2e3134")  # dark field-dressing cloth over the eyes and a matching gag
    gag(sc, f, "#3a3d40")
    return f


def rd_hostage(sc):
    """Raider lashed to a stake: arms dragged back round a timber post and roped at the wrists, more rope round
    his chest and belly, cut torn open where the patch was ripped off his back. Black eye, split lip, and still
    snarling at whoever comes near."""
    import raiders as rd
    K = rd.K
    SKIN = "#a8765a"
    f = rd.raider(sc, 44, SKIN, legs=sq_wide(), build="avg", head_turn=0.25, head_tilt=-0.12)
    f.trousers(K["CLOTH"], thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.45)
    f.torso(colour=K["CLOTH"])
    f.shirt(K["CLOTH"], thick=0.18, noise=(0.07, 4, 0))
    rd.biker_cut(sc, f, K["LEATHER_DK"], patch=False)
    f.belt(17.5, K["LEATHER_DK"], K["SCRAP"])
    sx, bk = _ax(f, 20.0)
    q = sc.surface(f.t(0, 8, 20.0), -bk, reach=9)
    q = q if q is not None else f.t(0, 1.9, 20.0)
    pc = q + bk * 0.85
    post(sc, pc[0], pc[1], top=27.5)
    # each wrist pulled round its own side of the post, roped there
    hs = hand_size(f)
    zw = 18.0
    for sd in (R, L):
        s = sgn(sd)
        wr = np.array([pc[0], pc[1], zw]) + sx * s * 1.05 + bk * 0.35
        fwd = unit(-UP * 0.8 - sx * s * 0.5 + bk * 0.2)
        n = unit(-sx * s - fwd * np.dot(-sx * s, fwd))
        place_hand(f, sd, wr + fwd * 0.95 * hs + n * 0.42 * hs, fwd, n, "fist", pole=sx * s * 1.0 + bk * 1.0)
    for sd in (R, L):
        f.sleeve(sd, K["CLOTH"], thick=0.18, to=0.55, noise=(0.07, 4, 0))
    hug_loop(sc, np.array([pc[0], pc[1], zw + 0.05]), sx, bk, r=0.16, reach=6.0)
    hug_loop(sc, np.array([pc[0], pc[1], zw - 0.35]), sx, bk, r=0.16, reach=6.0)
    for z in (21.6, 16.4):  # round the chest (pinning the arms) and the belly, against the post
        m = (f.t(0, 0, z) + np.array([pc[0], pc[1], z])) / 2
        m[2] = z - f.drop
        hug_loop(sc, m, sx, bk, r=0.17, reach=8.0)
    k_ = np.array([pc[0], pc[1], zw]) + bk * 1.0
    sc.sphere(k_, 0.3, ROPE_DK, k=0.05)
    rope(sc, [k_, k_ + bk * 0.2 - UP * 1.4, k_ + bk * 0.1 - UP * 2.6 + sx * 0.4], 0.13)
    f.head()
    rd.knit_brows(sc, f, "#1a1210", 1.1)
    rd.bared_teeth(sc, f, gape=0.05, width=0.5)
    rd.mohawk(sc, f, "#2a1a12", tall=0.9)
    black_eye(sc, f, side=1)
    hp = f.hp
    fwh = unit(f.J["head"] - hp(0, -1, 0))
    for x, z in ((0.3, -1.25), (0.32, -1.4), (0.3, -1.55)):  # blood from the split lip
        q_ = sc.surface(hp(x, -3.5, z), fwh, reach=5)
        if q_ is not None:
            sc.point(q_, "#6a1612")
    # the torn patch: a raw rectangle of paler leather where the colours were cut off the back of the cut
    q2 = sc.surface(f.t(0.9, 8, 22.6), -bk, reach=9)
    if q2 is not None:
        sc.box(q2 - bk * 0.02, (0.9, 0.06, 0.7), 0.04, "#5a4232", axes=(sx, UP), k=0.02)
    return f


def sq_wide():
    return (((-2.4, -0.6, 9.9), (-2.9, 0.2, 4.1), (-0.4, -1, 0)), ((2.4, -0.9, 9.9), (2.9, -0.5, 4.1), (0.4, -1, 0)))


def ma_hostage(sc):
    """Marine tied to a chair: wrists roped behind the chair back, ankles lashed to its front legs, a rag gag
    knotted round the head. Helmet, webbing and vambraces taken; sat bolt upright and glaring."""
    import marines as mr
    M = mr.M
    seed = 45
    drop = 7.6
    SIT = (((-2.1, -5.6, 9.2), (-2.5, -4.6, 4.2), (-0.2, -1, 0)), ((2.1, -5.4, 9.1), (2.6, -4.8, 4.2), (0.2, -1, 0)))
    f = mr.marine(sc, seed, SIT, drop=drop, lean=-0.06, head_turn=-0.3, head_tilt=-0.1, build="muscular")
    hip_z = 16.3 - drop
    seat = hip_z - 0.9
    legs = chair(sc, seat, -5.0, 2.3, half_w=3.3, back_h=7.8)
    sx, bk = _ax(f, 12.0)
    back_y = 2.3 - 0.4
    zw = seat + 2.4
    hs = hand_size(f)
    for sd in (R, L):
        s = sgn(sd)
        wr = np.array([s * 0.4, back_y + 0.75, zw])
        fwd = unit(-UP + sx * s * 0.2 + bk * 0.25)
        n = unit(-sx * s - fwd * np.dot(-sx * s, fwd))
        place_hand(f, sd, wr + fwd * 0.95 * hs + n * 0.42 * hs, fwd, n, "fist", pole=sx * s * 1.0 + bk * 0.9)
    c, ax, sxw = _tie_frame(f)
    mr.sleeves(sc, f, rolled=True)
    mr.camo(sc, f, seed)
    mr.armour(sc, f, knees=True, vambraces=False)
    f.belt(17.4, M["WEB"], M["GUN_LT"], thick=0.4)
    wrist_rope(sc, c, ax, sxw, girth=0.5, tail=1.6)
    hug_loop(sc, np.array([0, 0.9, seat + 7.8 - 2.2]), (1, 0, 0), (0, 1, 0), r=0.16, reach=7.0)  # chest to the chair back
    for s in (-1, 1):  # a rope from the wrists up to each upright
        rope(sc, [c - ax * 0.4, c - ax * 0.4 + np.array([s * 1.2, 0.2, 1.0]), np.array([s * 2.9, back_y, zw + 1.6])], 0.13)
    for s, key in ((-1, R), (1, L)):  # ankles to the front legs
        an = f.J["ankle" + key]
        lx, ly = legs[("front", s)]
        m = np.array([(an[0] + lx) / 2, (an[1] + ly) / 2, an[2] + 0.9])
        hug_loop(sc, m, (1, 0, 0), (0, 1, 0), r=0.14, reach=4.0)
        hug_loop(sc, m - UP * 0.4, (1, 0, 0), (0, 1, 0), r=0.14, reach=4.0)
    f.head()
    hair = mr.HAIRS[seed % len(mr.HAIRS)]
    import raiders as rd
    rd.knit_brows(sc, f, hair, 1.0)
    f.hair("short", hair)
    gag(sc, f, "#6a6a52")
    return f


def ct_hostage(sc):
    """Cultist in chains: down on one knee in iron manacles, the chain run to a stake hammered into the floor,
    hood pushed back and the bone mask torn off and lying cracked on the chalk circle. Hunched over with the head
    bowed, hiding the bare face in both shackled hands for shame."""
    import cultists as ct
    C = ct.C
    f = ct.cultist(sc, 46, KNEEL, drop=KNEEL_DROP, lean=0.3, head_tilt=0.5, head_turn=0.2, female=True,
                   candles=False)  # no candles on the floor for the captive
    rt, fw, up = _head_axes(f)
    for sd in (R, L):  # open palms pressed over the face, fingers up over the brow
        s_ = sgn(sd)
        place_hand(f, sd, f.hp(s_ * 0.5, -2.05, -0.15), unit(up - rt * s_ * 0.25), -fw, "open",
                   pole=(s_ * 1.0, -0.2, -1.0))
    c, ax, sxw = _tie_frame(f)
    ct.sleeves(sc, f, flare=0.2)
    mid = manacles(sc, f, c, ax, sxw)
    ring = stake(sc, -5.2, -5.4)
    g1 = np.array([(mid[0] + ring[0]) / 2 + 0.6, (mid[1] + ring[1]) / 2 - 0.2, 3.3])
    link_chain(sc, mid, g1, 0.24)
    link_chain(sc, g1, ring, 0.24)
    ct.hood(sc, f)
    worried_brows(sc, f, "#2a1a12")
    with sc.part("base"):  # the torn-off mask, cracked, lying face up
        p = np.array([4.8, -3.6, 3.0])
        a = np.array([np.cos(0.7), np.sin(0.7), 0])
        b = np.cross(UP, a)
        sc.ellipsoid(p + UP * 0.1, (1.5, 1.85, 0.75), C["MASK"], axes=(a, b), shell=0.16, k=0.1, sharp=0.97,
                     clip=((0, 0, -1), p + UP * 0.12), clipk=0.05, mat="gloss")
        for s in (-1, 1):
            sc.box(p + a * s * 0.55 + b * 0.3 + UP * 0.8, (0.34, 0.12, 0.4), 0.03, None, axes=(a, b), op="s", k=0.03)
        sc.box(p + b * -0.4 + UP * 0.75, (0.05, 0.8, 0.4), 0.02, None, axes=(unit(a + b * 0.3), b), op="s", k=0.02)
        sc.sphere(p + b * 0.95 + UP * 0.78, 0.13, C["SIGIL"], k=0.01, mat="glow")
    return f


def orc_hostage(sc):
    """Orc captive forced down on both knees, wrists roped behind his back and his pauldron's spikes snapped off,
    chest thrown out, chin up and tusks bared at his captors."""
    import greenskins as gs
    KNEEL2 = (((-1.9, -1.1, 3.9), (-2.0, 4.1, 4.2), (0, 1, -0.2)), ((1.9, -0.8, 3.9), (2.1, 4.3, 4.2), (0, 1, -0.2)))
    f = gs.orc_body(sc, 47, KNEEL2, drop=6.5, lean=-0.06, head_tilt=-0.2, head_turn=-0.25, twist=0.1)
    for sd, (kn, an, ft) in zip((R, L), KNEEL2):
        sc.ellipsoid(np.array(kn) + (0, 1.2, -0.25), (0.9, 2.6, 0.5), f._tc, k=0.4)
    gs.orc_kit(sc, f, plate=False)
    sx, bk = _ax(f, 18.2)
    q = sc.surface(f.t(0, 8, 18.2), -bk, reach=9)
    c, ax, sxw = wrists_behind(f, q if q is not None else f.t(0, 2.2, 18.2), out=0.85, gap=0.42)
    gs.orc_arms(sc, f, side=L, spikes=0)
    wrist_rope(sc, c, ax, sxw, gap=0.42, girth=0.62, tail=2.6)
    gs.orc_face(sc, f, hair="topknot", paint="claw", mouth="snarl", tusk=1.15)
    return f


HOSTAGES = {"lg_hostage": lg_hostage, "sq_hostage": sq_hostage, "rd_hostage": rd_hostage, "ma_hostage": ma_hostage,
            "ct_hostage": ct_hostage, "orc_hostage": orc_hostage}
