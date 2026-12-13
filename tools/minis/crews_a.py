"""Crewed vehicles and riderless bikes (batch A): the cult (ct), the elven host (elf), the fae, the kobolds, the
Legion (lg) and the Marines (mr), plus the feudal catapult.

<vehicle>_crewed  the army's vehicle exactly as built by its own function, with that army's own soldiers put in
                  open seats and at the guns. Only vehicles whose crew would show as built: none for tanks and APCs
                  (closed hatches), tankers or closed-cab cars.
<army>_bike       the rider's machine without its rider, parked on the same base: on its kickstand, leaning a
                  little, front wheel turned, the rider's helmet left on the saddle (the sidecar rig just stands).

How a crewman is placed: he is built at the origin in the usual figure frame (feet on z = 3, facing -Y), with the
vehicle's rows hidden so his surface probes only see him (`isolated`), then moved into place by one similarity
transform (`xform`): a frame point (the seat contact, the waist, a gun's grips) goes to a world point, turned to
face `yaw`, scaled by s. Hands are aimed at world points (wheel rims, gun grips, hatch rims) mapped back into the
frame first. Crew are added last, after the vehicle's own carving, and always touch or overlap the hull.

Skipped (see the report): emplacements (each already has its gunner), ma_turret (a crewless sentry gun)."""
from contextlib import contextmanager

import numpy as np

from body import Figure, R, L, sgn
from scene import unit, shade
from sdf import PRM, T_ELLIP, T_CAPS, T_BOX, T_TORUS, T_CONE, T_BRIM, T_OCTA, T_CYL
from characters2 import std_material, _beast_fig
from squad import place_hand, STAND
from marines import grip_on
import vehicles as veh
import marines as mr
import cultists as ct
import fae
import elfarmy as ea
import kobolds as kb
import legion as lg
import riders as rdr
import outriders as otr
import wanderers as wdr

X, Y, Z = np.eye(3)
VS = veh.SCALE  # the vehicle builders' scale: builder point p is at VS * p in the world
CREW_S = 0.85  # crew are drawn a little under figure scale: the vehicles are toy-sized next to 28 mm figures

# frame anchor points (figure frame: feet on z = 3, facing -Y)
SEAT_DROP = 5.4
SEAT_LEGS = (((-1.7, -6.0, 11.3), (-1.8, -6.7, 5.4), (-0.1, -1, -0.15)),
             ((1.7, -6.0, 11.3), (1.8, -6.7, 5.4), (0.1, -1, -0.15)))
SEAT_REF = np.array([0.0, 0.4, 10.0])   # where the seat of the trousers meets the seat (with SEAT_DROP)
WAIST_REF = np.array([0.0, 0.2, 16.6])  # the waist, at a hatch rim (standing legs, drop 0)
FEET_REF = np.array([0.0, 0.0, 3.0])    # between the feet


def V(*p):
    """A builder-space point of a vehicle drawn small and scaled by veh.SCALE."""
    return np.asarray(p if len(p) == 3 else p[0], float) * VS


# ---------------------------------------------------------------- scene plumbing
@contextmanager
def isolated(sc):
    """Rows added inside are built as if the scene held nothing else (probes only see them), then appended."""
    rows0, rg0, n0 = sc.rows, sc.row_group, len(sc.samples)
    sc.rows, sc.row_group = [], []
    try:
        yield
    finally:
        n = len(rows0)
        for i in range(n0, len(sc.samples)):
            idx, *rest = sc.samples[i]
            sc.samples[i] = (idx + n, *rest)
        sc.rows, sc.row_group = rows0 + sc.rows, rg0 + sc.row_group


def _rotm(axis, angle):
    k = unit(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * K @ K


def xform(sc, rows, Rm, s, t, extras=()):
    """Apply x -> s * Rm @ x + t to the given row indices (their paint samples follow) and extra-point indices.
    Cones, brims and octahedra are axis-locked (as in Scene.rotated): only their centres move."""
    P = lambda q: s * (Rm @ np.asarray(q, float)) + t  # noqa: E731
    rows = set(rows)
    for i in rows:
        row = sc.rows[i]
        ty, q = int(row[0]), row[PRM:]
        row[3:6] = P(row[3:6]); row[6] *= s; row[2] *= s; row[7] *= s
        if row[8]:
            row[8] /= s
        for j in (10, 14):  # clip planes n.x + d = 0: keep the distance scaled
            n = row[j:j + 3].astype(float)
            if np.any(n):
                n2 = Rm @ n
                row[j:j + 3] = n2
                row[j + 3] = s * row[j + 3] - n2.dot(t)
        row[18] *= s; row[19] *= s
        if ty in (T_ELLIP, T_BOX):
            o = 6 if ty == T_ELLIP else 7
            q[0:3] = P(q[0:3])
            u, v = q[o:o + 3].astype(float), q[o + 3:o + 6].astype(float)
            if not np.any(u):
                u, v = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
            q[o:o + 3], q[o + 3:o + 6] = Rm @ u, Rm @ v
            if ty == T_ELLIP:
                q[3:6] *= s
            else:
                q[3:7] *= s
        elif ty == T_CAPS:
            q[0:3] = P(q[0:3]); q[3:6] = P(q[3:6]); q[6:8] *= s
        elif ty == T_TORUS:
            q[0:3] = P(q[0:3]); q[3:6] = Rm @ q[3:6]; q[6:9] = Rm @ q[6:9]; q[9:12] *= s
        elif ty == T_CYL:
            q[0:3] = P(q[0:3]); q[3:6] = Rm @ q[3:6]; q[6:9] *= s
        elif ty == T_BRIM:
            q[0:3] = P(q[0:3]); q[3:5] *= s; q[5] /= s; q[6] *= s
        elif ty == T_OCTA:
            q[0:3] = P(q[0:3]); q[3] *= s
        elif ty == T_CONE:
            zm = (q[2] + q[3]) / 2
            c = P([q[0], q[1], zm])
            q[0], q[1] = c[0], c[1]
            q[2], q[3] = c[2] + s * (q[2] - zm), c[2] + s * (q[3] - zm)
            q[4:6] *= s; q[9] *= s; q[11:13] *= s
    for i in range(len(sc.samples)):
        idx, pts, *rest = sc.samples[i]
        if idx in rows:
            sc.samples[i] = (idx, (s * (pts.astype(float) @ Rm.T) + t).astype(np.float32), *rest)
    for i in extras:
        x = sc.extra[i]
        sc.extra[i] = (*P(x[:3]), *x[3:])


@contextmanager
def nobase():
    """The army body builders lay their own small base: inside, they don't."""
    saved = [(m, n, getattr(m, n)) for m, n in ((mr, "marine_base"), (ct, "ct_base"), (fae, "fae_base"),
                                                (ea, "elf_base"), (lg, "legion_base"), (kb, "kb_base"))]
    for m, n, _ in saved:
        setattr(m, n, lambda *a, **k: None)
    try:
        yield
    finally:
        for m, n, fn in saved:
            setattr(m, n, fn)


class Place:
    """Maps the figure frame to the world: frame point `ref` -> world point `at`, facing yaw (0 = -Y), scale s."""

    def __init__(self, ref, at, yaw=0.0, s=CREW_S, tilt=None):
        self.ref, self.at, self.s = np.asarray(ref, float), np.asarray(at, float), s
        self.Rm = _rotm(Z, yaw)
        if tilt is not None:  # (world axis, angle): the whole body pitched about `at` (a man hiking out)
            self.Rm = _rotm(tilt[0], tilt[1]) @ self.Rm
        self.t = self.at - s * (self.Rm @ self.ref)

    def w(self, p):  # frame -> world
        return self.s * (self.Rm @ np.asarray(p, float)) + self.t

    def f(self, p):  # world -> frame
        return self.Rm.T @ ((np.asarray(p, float) - self.t) / self.s)

    def fd(self, d):  # world direction -> frame
        return self.Rm.T @ np.asarray(d, float)


def yaw_of(d):
    """The yaw that turns a figure (facing -Y) to face the horizontal part of d."""
    return float(np.arctan2(d[0], -d[1]))


# ---------------------------------------------------------------- the armies' crewmen
def _legs_to(legs, want, drop):
    """Seated legs re-aimed at frame points: want {side: (knee, ankle)}; the bone lengths of `legs` are kept, the
    knee laid along hip->knee and the ankle along knee->ankle."""
    out = list(legs)
    for i, sd in enumerate((R, L)):
        if sd not in want:
            continue
        kn0, an0, toe = legs[i]
        hip = np.array([sgn(sd) * 1.2, 0.1, 16.3 - drop])
        l1, l2 = np.linalg.norm(np.subtract(kn0, hip)), np.linalg.norm(np.subtract(an0, kn0))
        kn = hip + unit(np.asarray(want[sd][0], float) - hip) * l1
        an = kn + unit(np.asarray(want[sd][1], float) - kn) * l2
        out[i] = (tuple(kn), tuple(an), toe)
    return tuple(out)


def _body(sc, army, seed, pose, kw):
    """The army's body on a seat (legs bent, feet free) or standing; arms not yet posed."""
    seat = pose == "seat"
    legs, drop = (SEAT_LEGS, SEAT_DROP) if seat else (STAND, 0.0)
    if seat and kw.get("_legs"):
        legs = _legs_to(legs, kw["_legs"], drop)
    kw.pop("_legs", None)
    toes = {R: (-0.1, -1, -0.15), L: (0.1, -1, -0.15), **kw.pop("_toes", {})}
    if army == "mr":
        if seat:
            f = Figure(sc, mr.SKINS[seed % len(mr.SKINS)], build="muscular", drop=drop, **kw)
            f._seed = seed
            rdr.seated(f, {R: legs[0][0], L: legs[1][0]}, {R: legs[0][1], L: legs[1][1]}, toes)
            f.trousers(mr.M["OLIVE"], thick=0.26)
            rdr.riding_boots(sc, f, mr.M["BOOT"])
            f.torso(chest=False)
            f.shirt(mr.M["OLIVE"], thick=0.22)
        else:
            f = mr.marine(sc, seed, legs, drop=0.4, **kw)
    elif army == "ct":
        if seat:
            f = Figure(sc, ct.SKINS[seed % len(ct.SKINS)], build="avg", drop=drop, **kw)
            f._seed = seed
            for sd, (kn, an, ft) in zip((R, L), legs):
                f.leg(sd, kn, an, foot=ft, grounded=False)
            f.trousers(ct.C["UNDER"], thick=0.26)
            ct.ct_boots(sc, f, toes)
            f.torso(chest=False)
            f.shirt(ct.C["ROBE"], thick=0.26, noise=(0.04, 5, 0))
            ct.rope_belt(sc, f)
        else:
            f = ct.cultist(sc, seed, legs, drop=0.4, **kw)
    elif army == "fae":
        if seat:
            f = wdr.fae_seated(sc, seed, legs, drop=drop, **kw)
        else:
            f = fae.fern_soldier(sc, seed, legs, drop=0.4, **kw)
    elif army == "elf":
        if seat:
            f = ea.elf(sc, seed, legs, drop=drop, lifted=(R, L), toes=toes, skirt_=False, **kw)
        else:
            f = ea.elf(sc, seed, legs, drop=0.4, skirt_=False, **kw)
    elif army == "kobold":
        f = kb.kobold(sc, seed, legs, drop=drop if seat else 0.8, grounded=not seat,
                      kit=dict(pouches=2, rope=False, coil=False), tail_dir=(0.3, 1, -0.6) if seat else None,
                      lean=kw.get("lean", 0.1), twist=kw.get("twist", 0.0), turn=kw.get("head_turn", 0.0),
                      tilt=kw.get("head_tilt", 0.0))
        if seat:
            for sd, (_, _, ft) in zip((R, L), legs):
                kb.free_foot(sc, f, sd, ft)
    elif army == "lg":
        C = lg.C
        if seat:
            f = Figure(sc, C["SKIN"][seed % len(C["SKIN"])], build="avg", drop=drop, **kw)
            rdr.seated(f, {R: legs[0][0], L: legs[1][0]}, {R: legs[0][1], L: legs[1][1]}, toes)
            f.trousers(C["TROUSERS"], thick=0.22)
            rdr.riding_boots(sc, f, C["BOOT"])
            f.torso(colour=C["WOOL"], chest=False)
            f.shirt(C["WOOL"], thick=0.2, noise=(0.025, 4, 0))
            _lg_seated_tunic(sc, f)
        else:
            f = lg.soldier(sc, seed, legs, drop=0.0, skin=seed, **kw)
            lg.dress_body(sc, f, pouches=False)
        f._seed = seed
    elif army == "feudal":
        f = Figure(sc, FEUDAL["SKIN"][seed % len(FEUDAL["SKIN"])], build="avg", drop=0.4 if not seat else drop, **kw)
        f._seed = seed
        for sd, (kn, an, ft) in zip((R, L), legs):
            f.leg(sd, kn, an, foot=ft, grounded=not seat)
        f.trousers(FEUDAL["HOSE"], thick=0.24)
        f.boots(FEUDAL["BOOT"], height=0.35)
        f.torso(chest=False)
        f.shirt(FEUDAL["GAMBESON"], thick=0.34, noise=(0.03, 5, 1))
        s0, s1 = f.t(0, 0.1, 13.8), f.t(0, 0.1, 17.6)  # the padded coat's skirts
        sc.cone(s0[0], s0[1], s0[2], s1[2], 2.6, 2.3, FEUDAL["GAMBESON"], folds=6, famp=0.1, shell=0.2, expo=1.0,
                k=0.3, lean=(s1[0] - s0[0], s1[1] - s0[1]))
        f.belt(17.3, FEUDAL["LEATHER"], "#8a8478", thick=0.36)
    else:
        raise ValueError(army)
    return f


def _lg_seated_tunic(sc, f):
    """The Legion tunic's kit on a seated man (as lg.dress_body draws it standing): high collar with red tabs, brass
    buttons, breast pocket flaps, Sam Browne belt and cross strap, belt pouches and khaki puttees. Points come from
    f.t with standing heights, so they follow the seated drop, lean and twist."""
    C = lg.C
    W, WD = C["WOOL"], C["WOOL_DK"]
    sc.torus(f.t(0, 0.3, 24.3), (0, 0.15, 1), 1.0, 0.32, Rv=0.95, colour=W, k=0.2)
    for sx in (-1, 1):
        sc.box(f.t(sx * 0.6, -0.55, 24.2), (0.22, 0.08, 0.17), 0.05, C["RED"], k=0.05, sharp=1.0)

    def front(x, z, out=0.0):
        a = f.t(x, -5, z)
        q = sc.surface(a, unit(f.t(x, 0, z) - a))
        return None if q is None else q + unit(a - f.t(x, 0, z)) * out
    for z in (23.0, 21.8, 20.6, 19.4, 18.3):
        q = front(0.0, z, 0.02)
        if q is not None:
            sc.sphere(q, 0.15, C["BRASS"], sharp=1.0, k=0.03)
    for sx in (-1, 1):
        q = front(sx * 1.25, 22.4, 0.05)
        if q is not None:
            sc.box(q, (0.6, 0.1, 0.26), 0.06, WD, k=0.06)
            sc.sphere(q + f.t(0, -0.1, -0.05) - f.t(0, 0, 0), 0.12, C["BRASS"], sharp=1.0, k=0.03)
    c = f.belt(17.6, C["LEATHER"], C["BRASS"], thick=0.34)
    sc.torus(f.t(0, 0.2, 21.0), unit((-0.6, 0.02 - f.lean * 0.6, 0.8)), 2.95, 0.12, Rv=1.95, colour=C["LEATHER"],
             k=0.08)
    for p in ((-1.6, -1.25, -0.45), (1.6, -1.25, -0.45)):
        sc.box(c + p, (0.42, 0.28, 0.42), 0.12, C["LEATHER"], k=0.08)
        sc.sphere(c + p + (0, -0.3, 0.25), 0.07, C["BRASS"], sharp=1.0, k=0.03)
    for sd in (R, L):  # puttees wound up the shins
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        ax = unit(kn - an)
        side = unit(np.cross(ax, (0, 1.0, 0)))
        for t in np.linspace(0.15, 0.78, 7):
            sc.torus(an + (kn - an) * t, unit(ax + side * (0.18 if (t * 10) % 2 < 1 else -0.18)), 0.62 + 0.3 * t,
                     0.13, colour=C["KHAKI"], sharp=0.85, k=0.12)


def _finish(sc, f, army, seed, head=None):
    """The army's own finish after the arms are posed: sleeves, armour, kit and headgear."""
    if army == "mr" and head == "pushed":  # the steel pot shoved back off the brow, eyes in the open
        from chainsaws import pushed_back
        mr.sleeves(sc, f, False)
        mr.camo(sc, f, seed)
        mr.armour(sc, f, knees=False, hips=False)
        mr.webbing(sc, f, pouches=2, canteen=False)
        f.head()
        with pushed_back(f, -0.5):
            mr.helmet(sc, f, seed)
        f.brows(mr.HAIRS[seed % len(mr.HAIRS)], 1.0)
    elif army == "mr":
        mr.finish(sc, f, seed, armour_kw=dict(knees=False, hips=False), web_kw=dict(pouches=2, canteen=False))
    elif army == "ct":
        ct.finish(sc, f)
    elif army == "fae":
        fae.finish(sc, f, seed, fruit=False, wind=False)
    elif army == "elf":
        ea.finish(sc, f, seed, head=head or "helm", cloak_=False, tab=False)
    elif army == "kobold":
        kb.uniform(sc, f)
        kb.cap(sc, f, head or "candle", seed=seed, mouth="open" if seed % 2 else "closed")
    elif army == "lg":
        lg.dress_arms(sc, f)
        if head == "cap":
            lg.cap(sc, f)
        elif isinstance(head, float):  # a helmet seated on a tipped head, pushed back by `head` radians
            lg.helmet(sc, f, tip=head)
        else:
            lg.helmet(sc, f)
    elif army == "feudal":
        for sd in (R, L):
            f.sleeve(sd, FEUDAL["GAMBESON"], thick=0.3, to=0.85, cuff=shade(FEUDAL["GAMBESON"], 0.8))
        f.head()
        f.brows(FEUDAL["HAIR"][seed % 2], 1.0)
        f.beard("short" if seed % 2 else "full", FEUDAL["HAIR"][seed % 2])
        hc = f.hp(0, 0.15, 1.2)  # kettle hat, worn high enough that the brim clears the brows
        up = unit(f.hp(0, 0, 1) - f.J["head"])
        sc.ellipsoid(hc + up * 0.2, (1.9, 2.0, 1.45), FEUDAL["IRON"], k=0.12, sharp=0.97,
                     clip=(-up, hc - up * 0.25), clipk=0.05)
        sc.brim(hc - up * 0.1, 2.8, 0.1, droop=0.07, wave=0.0, colour=FEUDAL["IRON"], k=0.1)


FEUDAL = dict(SKIN=("#c99a72", "#a87a56", "#e0b48e"), HAIR=("#3a2a1a", "#6a4a2a"), HOSE="#5a4a3a",
              BOOT="#3a2a1e", GAMBESON="#a89a78", LEATHER="#4a3324", IRON="#6a6866")

KOBOLD_S = kb.KS / CREW_S  # kobold crew: the kobold rig is a human rig drawn at KS


def crew(sc, army, seed, pose, ref, at, yaw=0.0, s=CREW_S, hands=None, arms=None, head=None, tilt=None, **kw):
    """One crewman of `army`, built in the figure frame and moved so frame point ref lands on world point at.
    pose: "seat" (legs bent, feet free) or "stand" (also used for hatches: the legs are hidden in the hull).
    hands: {side: spec} in world space, spec one of
        ("bar", grip, h, palm)       fist closed round a bar running along h through grip, palm toward palm
        ("hand", grip, fwd, palm, style)   a hand placed with place_hand
    arms(f, P): optional callback posing anything else (P maps frame<->world); runs after `hands` and before the
        resting arms and the finish, so an arm it places is not also drawn resting.
    tilt: optional (world axis, angle) pitching the whole crewman about `at`.
    Returns (f, P)."""
    if army == "kobold":
        s = s * KOBOLD_S
    P = Place(ref, at, yaw, s, tilt)
    if kw.get("legs"):  # {side: (knee, ankle)} in world space -> the frame
        kw["_legs"] = {sd: (P.f(k_), P.f(a_)) for sd, (k_, a_) in kw.pop("legs").items()}
    if kw.get("feet_dir"):  # opt-in {side: world toe direction} for seated feet (elf only)
        kw["_toes"] = {sd: P.fd(unit(t_)) for sd, t_ in kw.pop("feet_dir").items()}
    r0, e0 = len(sc.rows), len(sc.extra)
    with isolated(sc), nobase():
        f = _body(sc, army, seed, pose, kw)
        for sd, spec in (hands or {}).items():
            pole = (sgn(sd), 0.5, -0.8)
            if spec[0] == "bar":
                _, g, h, n = spec[:4]
                grip_on(f, sd, P.f(g), P.fd(h), P.fd(n), pole=spec[4] if len(spec) > 4 else pole)
            else:
                _, g, fwd, palm, style = spec[:5]
                place_hand(f, sd, P.f(g), P.fd(fwd), P.fd(palm), style,
                           pole=spec[5] if len(spec) > 5 else pole)
        if arms is not None:  # before the resting arms, so an arm it poses is not drawn twice
            arms(f, P)
        for sd in (R, L):  # any arm left unposed rests its hand on the thigh / belt
            if "wrist" + sd not in f.J:
                if pose == "seat":
                    g = f.t(sgn(sd) * 1.9, -4.2, 12.0)
                    place_hand(f, sd, g, (sgn(sd) * 0.1, -1, -0.2), (0, 0, -1), "relaxed",
                               pole=(sgn(sd), 0.6, -0.8))
                else:
                    place_hand(f, sd, f.t(sgn(sd) * 2.6, -0.9, 17.6), (0, -0.3, -1), (-sgn(sd), 0, 0), "relaxed",
                               pole=(sgn(sd), 0.8, -0.5))
        _finish(sc, f, army, seed, head)
    xform(sc, range(r0, len(sc.rows)), P.Rm, P.s, P.t, range(e0, len(sc.extra)))
    return f, P


def seated(sc, army, seed, seat, yaw=0.0, s=CREW_S, **kw):
    """A crewman sitting on world point `seat` (top of the cushion)."""
    return crew(sc, army, seed, "seat", SEAT_REF, seat, yaw, s, **kw)


def in_hatch(sc, army, seed, rim, yaw=0.0, s=CREW_S, depth=0.0, hands=None, rim_r=None, **kw):
    """A crewman standing up in a hatch: waist at world point rim (raised by depth for a taller show). Unless
    hands are given, both rest on the hatch rim (radius rim_r) ahead of him, palms down."""
    rim = np.asarray(rim, float)
    sk = s * (KOBOLD_S if army == "kobold" else 1.0)
    rr = min(rim_r or 2.6 * sk, 2.6 * sk)
    Rm = _rotm(Z, yaw)
    rest = {}
    for sd in (R, L):  # hands not given rest on the rim, ahead and out to the side, palms down
        a = sgn(sd) * 0.75 + np.pi / 2
        p = rim + Rm @ np.array([-np.cos(a) * rr, -np.sin(a) * rr, 0.0]) + Z * 0.45 * sk
        fwd = Rm @ unit((sgn(sd) * 0.35, -1, -0.15))
        rest[sd] = ("hand", p, fwd, -Z, "relaxed", (sgn(sd), 0.9, -0.4))
    rest.update(hands or {})
    return crew(sc, army, seed, "stand", WAIST_REF, rim + Z * depth, yaw, s, hands=rest, **kw)


def placement(army, ref, at, yaw=0.0, s=CREW_S):
    """The Place a crew() call with these arguments will use (to fit stools and fittings first)."""
    return Place(ref, at, yaw, s * (KOBOLD_S if army == "kobold" else 1.0))


GUN_REF = np.array([0.0, -4.4, 17.2])  # seated: where a gun's grips sit, before the chest


def gun_seat(sc, army, seed, P0, d, floor_z, stool, hands, s=CREW_S, **kw):
    """A crewman seated behind a mounted gun whose grips are at P0 (pointing d), on a stool down to floor_z."""
    yaw = yaw_of(d)
    P = placement(army, GUN_REF, P0, yaw, s)
    st = P.w(SEAT_REF)
    sk = P.s
    h = (st[2] - floor_z) / 2
    sc.cylinder(np.array([st[0], st[1], floor_z + h - 0.1]), Z, 1.5 * sk, h + 0.1, 0.2, stool, k=0.1)
    return crew(sc, army, seed, "seat", GUN_REF, P0, yaw, s, hands=hands, **kw)


def leg_ik(P, feet):
    """Seated legs reaching world ankles: feet {side: (ankle, pole)} -> crew(legs=) {side: (knee, ankle)}, the
    knee bent toward `pole` (2-bone IK with SEAT_LEGS' bone lengths, hips as a seated crewman placed by P)."""
    out = {}
    for sd, (ank, pole) in feet.items():
        i = 0 if sd == R else 1
        hip0 = np.array((sgn(sd) * 1.2, 0.1, 16.3 - SEAT_DROP))
        hip = P.w(hip0)
        l1 = np.linalg.norm(np.subtract(SEAT_LEGS[i][0], hip0)) * P.s
        l2 = np.linalg.norm(np.subtract(SEAT_LEGS[i][1], SEAT_LEGS[i][0])) * P.s
        dv = np.asarray(ank, float) - hip
        dl = min(np.linalg.norm(dv), l1 + l2 - 1e-3)
        a = (l1 ** 2 - l2 ** 2 + dl ** 2) / (2 * dl)
        pole = np.asarray(pole, float)
        up = unit(pole - unit(dv) * np.dot(pole, unit(dv)))
        out[sd] = (hip + unit(dv) * a + up * np.sqrt(max(l1 ** 2 - a ** 2, 0.0)), np.asarray(ank, float))
    return out


# ---------------------------------------------------------------- fittings the crew need
def wheel_grips(c, n, r):
    """Two hands on a steering wheel at c (normal n toward the driver's chest, radius r): grips at 10 and 2."""
    n = unit(n)
    side = unit(np.cross(Z, n)) if abs(n[2]) < 0.95 else X
    side = side if side[0] < 0 else -side  # toward the driver's right (-X when facing -Y)
    up = unit(np.cross(n, side))
    up = up if up[2] > 0 else -up
    hands = {}
    for sd, sg in ((R, 1), (L, -1)):
        g = c + (side * sg * 0.85 + up * 0.5) * r
        h = unit(np.cross(n, g - c))
        hands[sd] = ("bar", g, h, -n + up * 0.2)
    return hands


def steering_wheel(sc, c, n, r, colour, column_to, metal):
    """A steering wheel facing the driver (normal n toward him), three spokes and a column down into the dash."""
    n = unit(n)
    sc.torus(c, n, r, r * 0.13, colour=colour, k=0.03)
    a = unit(np.cross(n, X))
    b = np.cross(n, a)
    for ang in (0.0, 2.1, 4.2):
        sc.capsule(c, c + (a * np.cos(ang) + b * np.sin(ang)) * r, r * 0.08, None, metal, k=0.02)
    sc.capsule(c, column_to, r * 0.13, None, metal, k=0.03)


def grips_for(sc, P0, d, colour, bar, s=1.6):
    """Spade grips added at the back of a mounted gun (bore point P0, along d); returns world grip specs."""
    d = unit(d)
    u = unit(Z - d * np.dot(Z, d))
    v = np.cross(d, u)
    with sc.scaled(s, pivot=P0):
        from specialists import spade_grips
        spade_grips(sc, P0, d, u, colour, bar)
    out = {}
    for sd, s_ in ((R, 1), (L, -1)):
        gp = P0 + (-d * 0.6 + v * s_ * 0.7 - u * 0.35) * s
        out[sd] = ("hand", gp, d, -v * s_, "grip", (sgn(sd), 0.4, -0.7))
    return out


# ---------------------------------------------------------------- riderless bikes
def _fig_rows(sc, r0=0):
    return [i for i in range(r0, len(sc.rows)) if sc.row_group[i] == "figure"]


def _fig_extras(sc, e0=0):
    return [i for i in range(e0, len(sc.extra)) if sc.extra_group[i] == "figure"]


def park(sc, head, front, wheel_r, turn=0.45, lean=0.12, stand_side=1, r0=0, e0=0, pv=None):
    """Turn the front end (rows centred ahead of the steering head, or on the front wheel) about the steering
    axis, then lean the whole machine over toward +X about its tyre contact line. Returns the lean map."""
    head, front = np.asarray(head, float), np.asarray(front, float)
    rows = _fig_rows(sc, r0)
    def front_end(c):
        if abs(c[0]) > 4.6:  # a sidecar, not the forks
            return False
        return (c[1] < head[1] + 0.6 or np.linalg.norm(c - front) < wheel_r + 0.3
                or (c[2] > head[2] - 0.5 and c[1] < head[1] + 1.6))  # the bars
    fr = [i for i in rows if front_end(sc.rows[i][3:6])]
    ax = unit(head - front)
    Rt = _rotm(ax, turn)
    xform(sc, fr, Rt, 1.0, head - Rt @ head)
    pv = np.array([0.0, 0.0, 3.0]) if pv is None else np.asarray(pv, float)
    Rl = _rotm(Y, lean * stand_side)
    xform(sc, rows, Rl, 1.0, pv - Rl @ pv, _fig_extras(sc, e0))
    lean_map = lambda p: Rl @ (np.asarray(p, float) - pv) + pv  # noqa: E731
    return lean_map


def kickstand(sc, top, colour, side=1, foot=None):
    """A kickstand from a frame point down and out to a pad on the base."""
    top = np.asarray(top, float)
    foot = np.asarray(foot if foot is not None else top + np.array([side * 2.3, 1.6, 0.0]), float)
    foot[2] = 3.15
    sc.capsule(top, foot + Z * 0.15, 0.22, 0.2, colour, k=0.04)
    sc.cylinder(foot, Z, 0.45, 0.12, 0.05, colour, k=0.04)


def on_surface(sc, p, reach=8.0):
    """The first surface straight below p."""
    q = sc.surface(np.asarray(p, float) + Z * reach * 0.5, (0, 0, -1), reach=reach)
    return q if q is not None else np.asarray(p, float)


# ================================================================ Marines
def ma_jeep_crewed(sc):
    """The Marine jeep with a rifleman, a gunner on the pedestal gun and the driver slumped back in his seat, one
    hand on top of the wheel, the other fist closed hard on its rim, chewing a lit cigar, his helmet shoved back
    so he can see. The man riding shotgun points out to the front right, where the gun is laid. Their legs drop
    into footwells in the tub (vehicles.ma_jeep); the gunner gets his own, cut through the bench end."""
    fig = veh.VEHICLES["ma_jeep"](sc)
    S, M = veh.STYLE["mr"], mr.M
    wc, n = V(2.4, -4.1, 10.5), unit((0, 1, 0.75))
    steering_wheel(sc, wc, n, 1.9, "#1c1c1a", V(2.4, -5.6, 8.0), S["metal"])
    up = unit(Z - n * n[2])
    top = {R: ("bar", wc + up * 1.9 + X * 0.2, X, unit(-n - up), (-1, 0.4, -0.5)),
           L: wheel_grips(wc, n, 1.9)[L]}   # lounging, but the left fist is closed firmly on the rim

    def cigar(f, P):  # a fat cigar clenched in the corner of the mouth, lit
        a, b = f.hp(0.4, -1.5, -1.02), f.hp(1.0, -3.2, -1.35)
        sc.capsule(a, b, 0.24, 0.22, "#4a2e1c", k=0.04)
        sc.torus(b + (a - b) * 0.25, unit(b - a), 0.22, 0.06, colour="#a8843a", k=0.02)  # the band
        sc.capsule(b, b + unit(b - a) * 0.22, 0.2, None, "#8a8580", k=0.02)                    # ash
        sc.sphere(b + unit(b - a) * 0.3, 0.15, "#ff5a1e", k=0.02, mat="glow")                  # ember

    post = np.array((-1.0, 6.4, 7.2))
    g = post + (0, 0, 5.0)
    d = veh.aim(0.6, 0.06)
    # the gunner's footwell: the tub and the bench end hollowed out where his shins and boots go, turned with him
    ax_ = np.array([np.cos(yaw_of(d)), np.sin(yaw_of(d)), 0.0])
    sc.box(V(0.15, 7.9, 6.6), (1.8 * VS, 1.25 * VS, 1.15 * VS), 0.25, None, axes=(ax_, np.cross(Z, ax_)), op="s",
           k=0.1)
    sc.box(V(0.15, 7.9, 5.47), (1.6 * VS, 1.05 * VS, 0.08 * VS), 0.05, S["dark"], axes=(ax_, np.cross(Z, ax_)),
           k=0.05)  # a rubber mat on its floor

    def shotgun(f, P):  # riding shotgun: his right arm thrust out at the front right, where the gun is laid
        fd = P.fd(unit(d + np.array([-0.25, 0.0, 0.35])))
        place_hand(f, R, f.J["shoulderR"] + fd * 6.0, fd, (0, 0, -1), "fist", pole=(-1, 0.2, -0.8))
        nn = unit(np.array([0, 0, -1.0]) - fd * -fd[2])
        b_ = f.J["gripR"] - nn * 0.4 + np.cross(fd, nn) * 0.3
        sc.capsule(b_ - fd * 0.2, b_ + fd * 1.3, 0.14, 0.11, f.skin, k=0.05, sharp=0.97)  # pointing index finger

    seated(sc, "mr", 51, V(2.4, -1.85, 8.1), hands=top, arms=cigar, head="pushed", lean=-0.3, head_tilt=-0.2,
           head_turn=0.15)
    seated(sc, "mr", 52, V(-2.4, -1.5, 8.1), yaw=0.15, arms=shotgun, head_turn=-0.55, head_tilt=0.1, twist=-0.25)
    hands = grips_for(sc, V(g - d * 2.9), d, M["BLACK"], S["metal"])
    gun_seat(sc, "mr", 53, V(g - d * 2.9), d, V(0, 0, 7.4)[2], S["metal"], hands, head_tilt=0.1)
    veh.ground_cut(sc)
    return fig


# ---------------------------------------------------------------- shared vehicle helpers (need the scene)
# ================================================================ the cult
def ct_jeep_crewed(sc):
    """The cult tourer and three of the faithful: the driver lounging back, one fist on top of the wheel and the
    other on its rim, boots on the footwell mat behind the dash; beside him a zealot half stood up off his seat, boots
    planted in the footwell, hunched over the windscreen with one fist on its rail,
    a wavy kris brandished high in the other and a rifle slung across his back; and behind them a demure acolyte,
    knees together, hands folded in her lap over a flintlock, her masked head bowed."""
    fig = veh.VEHICLES["ct_jeep"](sc)
    S, C = veh.STYLE["ct"], ct.C
    wc, n = V(2.1, -4.3, 9.6), unit((0, 1, 0.8))
    steering_wheel(sc, wc, n, 1.9, "#1a1414", V(2.1, -5.2, 8.0), C["BRASS"])
    up = unit(Z - n * n[2])
    top = {R: ("bar", wc + up * 1.9 + X * 0.3, X, unit(-n - up), (-1, 0.4, -0.5)),
           L: wheel_grips(wc, n, 1.9)[L]}   # still lounging back, but the left fist is closed on the rim too

    # the driver sat back against the seat back, thighs level over the cushion's front edge and shins straight down
    # in the footwell behind the dash, boots flat on the mat, toes in under the dash
    at = V(2.1, -1.4, 7.9)
    legs = leg_ik(placement("ct", SEAT_REF, at), {sd: (V(2.1 + sgn(sd) * 0.65, -4.75, 5.45), (0, -0.2, 1))
                                                  for sd in (R, L)})
    seated(sc, "ct", 61, at, hands=top, lean=-0.4, head_tilt=-0.25, head_turn=0.3, legs=legs)

    def brandish(f, P):  # right fist up over the head with the kris, point skyward and shaking
        g = f.J["shoulderR"] + np.array([-1.3, -2.6, 5.2])
        h = unit((-0.25, -0.45, 1))
        grip_on(f, R, g, h, (1, 0, 0), pole=(-1, 0.5, -0.4))
        ct.kris(sc, g, h, length=3.8)
        # an old bolt rifle slung across his back on a rope sling, muzzle up over the left shoulder
        lg.rifle(sc, f.t(0.4, 2.5, 19.6), unit(mr.rot(f, (0.7, 0.05, 0.72))), mr.rot(f, (0, 1, 0)), T=lg.RIFLE_T)
        sc.torus(f.t(0, 0.2, 21.0), unit(mr.rot(f, (0.6, 0.02, 0.8))), 2.95, 0.16, Rv=1.95, colour=C["ROPE"],
                 k=0.06)

    rail = {L: ("bar", V(-0.9, -5.4, 10.6), X, unit((0, -0.5, -1)), (1, 0.6, -0.4))}
    # half stood up off the cushion, boots planted on the footwell mat, knees bent and a little apart behind the dash
    at = V(-2.1, -2.45, 10.0)
    legs = leg_ik(placement("ct", SEAT_REF, at), {R: (V(-3.1, -4.35, 5.45), (-0.5, -1, 0.3)),
                                                  L: (V(-1.1, -4.35, 5.45), (0.5, -1, 0.3))})
    seated(sc, "ct", 62, at, hands=rail, arms=brandish, lean=0.5, twist=0.2, head_tilt=0.15, head_turn=-0.25,
           legs=legs)

    def demure(f, P):  # hands folded in the lap, one over the other, resting on a flintlock laid across it
        # frame points (f.t would take the seated drop off again and sink them under the thighs)
        place_hand(f, R, np.array([-0.2, -3.8, 12.75]), (1, -0.3, -0.1), (0, 0, -1), "relaxed", pole=(-1, 0.5, -0.6))
        place_hand(f, L, np.array([0.35, -4.2, 13.15]), (-1, -0.3, -0.1), (0, 0, -1), "relaxed", pole=(1, 0.5, -0.6))
        g, d = np.array([-1.5, -4.9, 12.45]), unit((1, -0.2, 0))
        with sc.rotated(d, -np.pi / 2, pivot=g):  # laid flat on its side across both thighs
            ct.flintlock(sc, g, d, s=1.3)

    seated(sc, "ct", 63, V(1.9, 4.4, 7.9), arms=demure, lean=0.22, head_tilt=0.65, head_turn=-0.1, female=True)
    veh.ground_cut(sc)
    return fig


# ================================================================ the elven host
def elf_jeep_crewed(sc):
    """The elven runabout under fire: a driver with one hand on the silver wheel and the other clapped over his eyes
    in a face-palm; the passenger beside her ducked down low in
    her seat, one hand clamped on her helm, looking up in worry; and the third crewman stood up at the back,
    swung right out over the left flank as a counterweight, both fists locked on the bucking rifle's stock to
    hold the gun down."""
    fig = ea.ELF_ARMY["elf_jeep"](sc)
    E = ea.E
    wc, n = V(1.55, -2.0, 7.5), unit((0, 1, 0.8))
    steering_wheel(sc, wc, n, 1.6, E["SILVER"], V(1.55, -2.5, 6.4), E["SILVER_DK"])
    def facepalm(f, P):  # the driver's left palm clapped over his eyes, fingers up across the brow, head sagging
        hd = f.J["head"]
        p = f.hp(0.2, -2.05, 0.3)
        place_hand(f, L, p, unit(f.hp(-0.15, -1.9, 1.6) - p), unit(hd - p), "open", pole=(1, 0.1, -0.9))

    grips = wheel_grips(wc, n, 1.6)

    def footwell(x, hy):  # thighs sloping down under the dash lip, shins and boots buried in the cowl below the glass
        return {sd: (V(x + sgn(sd) * 0.62, hy - 3.05, 6.1), V(x + sgn(sd) * 0.6, hy - 5.3, 4.2)) for sd in (R, L)}

    def dash_cut(r0):  # cut the front crew's legs off at a plane hidden under the dash lip / cockpit floor, so the
        # buried shins and boots leave no paint on the cowl (clip slot of each union part added since r0)
        cn, cp = unit((0, -1, -1.2)), V(0, -2.4, 6.6)
        for row in sc.rows[r0:]:
            if row[1] != 0:
                continue
            for j in (10, 14):
                if not np.any(row[j:j + 3]):
                    row[j:j + 3], row[j + 3] = cn, -cn.dot(cp)
                    break

    # the driver sat right back against his seat's leaf back
    r0 = len(sc.rows)
    seated(sc, "elf", 71, V(1.55, 0.15, 6.05), hands={R: grips[R]}, arms=facepalm, head_tilt=0.35, head_turn=0.1,
           lean=-0.18, legs=footwell(1.55, 0.0))

    def duck(f, P):  # right hand pressed flat on the top of her helm
        hd = f.J["head"]
        top = f.hp(-0.35, 0.35, 2.05)
        place_hand(f, R, top, unit(f.hp(0.6, 0.6, 1.6) - f.hp(-0.35, 0.35, 2.05)), unit(hd - f.hp(0, 0.2, 1)), "open",
                   pole=(-1, 0.3, 0.2))

    seated(sc, "elf", 72, V(-1.55, -0.3, 6.05), lean=0.55, head_tilt=-0.65, head_turn=-0.15, arms=duck,
           legs=footwell(-1.55, -0.45))
    dash_cut(r0)
    # a dash lip carried back from the cowl under the glass: the front crew's thighs run in under it, the footwell
    # a shadowed recess below
    sc.box(V(0, -2.15, 6.7), V(2.0, 0.5, 0.25), 0.2 * VS, E["IVORY"], k=0.15)
    # the rifle's stock on its arch (as drawn by elfarmy.elf_jeep_b): mid-stock and butt, in world space
    arch = ea.bez((-3.9, 2.2, 4.6), (-3.8, 1.8, 12.8), (3.8, 1.8, 12.8), (3.9, 2.2, 4.6), n=15)
    yoke = arch[7] + np.array([0, 0.3, 1.2])
    d = veh.aim(0.45, 0.05)
    P0 = yoke - d * 0.5
    Gm = V(ea.scaled_pt(P0, d * -2.0 + Z * -0.5, d, Z, ws=1.3))
    Gb = V(ea.scaled_pt(P0, d * -3.3 + Z * -0.55, d, Z, ws=1.3))
    # hiking out like a dinghy sailor: sat on the left deck edge behind the cockpit facing in, knees hooked over
    # the coaming, the whole body swung out over the flank, arms straight to the stock
    th = 0.5
    yaw = -np.pi / 2  # facing in toward the gun (-X)
    seat = V(2.5, (Gm[1] + Gb[1]) / 2 / VS, 6.15)
    hb = unit(Gb - Gm)
    palm = unit((-0.7, 0, -0.7))
    hands = {R: ("bar", Gb, -hb, palm, (-1, 0.2, -0.6)), L: ("bar", Gm, hb, palm, (1, 0.2, -0.6))}
    # straddling the left rear seat's leaf back: the left boot planted flat on the far rear seat's cushion (top
    # z 6.05), the right one on the rear deck behind the seat backs (z ~6.7); knees bent up between (2-bone IK)
    Pg = Place(SEAT_REF, seat, yaw, CREW_S, (Y, th))
    gl = {}
    for sd, ank, pole in ((L, V(-1.0, 3.9, 6.45), (0, -0.3, 1)), (R, V(-0.3, 7.2, 7.1), (0, 0.3, 1))):
        i = 0 if sd == R else 1
        hip = Pg.w((sgn(sd) * 1.2, 0.1, 16.3 - SEAT_DROP))
        l1 = np.linalg.norm(np.subtract(SEAT_LEGS[i][0], (sgn(sd) * 1.2, 0.1, 16.3 - SEAT_DROP))) * Pg.s
        l2 = np.linalg.norm(np.subtract(SEAT_LEGS[i][1], SEAT_LEGS[i][0])) * Pg.s
        dv = ank - hip
        dl = min(np.linalg.norm(dv), l1 + l2 - 1e-3)
        a = (l1 ** 2 - l2 ** 2 + dl ** 2) / (2 * dl)
        up = unit(np.asarray(pole, float) - unit(dv) * np.dot(pole, unit(dv)))
        gl[sd] = (hip + unit(dv) * a + up * np.sqrt(max(l1 ** 2 - a ** 2, 0.0)), ank)
    seated(sc, "elf", 73, seat, yaw=yaw, hands=hands, tilt=(Y, th), lean=-0.1, head_tilt=0.2, female=True,
           legs=gl, feet_dir={L: (-1, -0.15, 0), R: (-1, 0.25, 0)})
    veh.ground_cut(sc)
    return fig


# ================================================================ the fae
def fmr_jeep_crewed(sc):
    """The beetle with three fern soldiers riding its howdah, every one sat on its rim with her legs hanging off the
    side: the gunner on the front corner working the thorn crossbow, her boots over the front, and one on each side
    rail, sat well back with legs over the flanks, keeping watch; every boot rests on the beetle's shell."""
    fig = veh.VEHICLES["fmr_jeep"](sc)
    bc = np.array((0, 3.4, 11.6))
    g = bc + (0, -3.6, 1.4) + Z * 1.5
    d = veh.aim(0.6, 0.08)
    hands = {R: ("bar", V(g - d * 0.5), d, unit(np.cross(d, Z)), (-1, 0.4, -0.8)),
             L: ("bar", V(g + d * 1.0), d, -Z, (1, 0.2, -0.9))}

    def shell_z(x, y):  # the top of the beetle's elytra (vehicles.fmr_jeep: centre (0, 3, 7.6), radii (5, 8.2, 3.4))
        f_ = np.sqrt(max(0.0, 1 - ((y - 3.0) / 8.2) ** 2))
        return 7.6 + 3.4 * f_ * np.sqrt(max(0.0, 1 - (x / max(5.0 * f_, 1e-3)) ** 2))

    def dangle(seat, yaw, reach=2.85, foot=0.45, spread=0.75):
        """Legs over the howdah rim, knees just past it and boots resting on the shell below (builder space)."""
        fw = np.array([np.sin(yaw), -np.cos(yaw), 0.0])
        rt = np.cross(fw, Z)
        out = {}
        for sd, sg in ((R, 1), (L, -1)):
            kn = np.asarray(seat, float) + fw * reach + rt * sg * spread - Z * 0.7
            an = kn - fw * foot + rt * sg * 0.1
            an[2] = shell_z(an[0], an[1]) + 0.5
            out[sd] = (V(kn), V(an))
        return out

    s81, y81 = bc + (2.0, -2.8, 1.75), yaw_of(d)
    seated(sc, "fae", 81, V(s81), yaw=y81, hands=hands, head_tilt=0.1, legs=dangle(s81, y81, foot=0.2))
    # the two on the side rails sit well back on the rim, over the widest part of the shell
    s82, y82 = bc + (1.9, 1.0, 1.7), np.pi / 2 - 0.2
    seated(sc, "fae", 82, V(s82), yaw=y82, head_turn=0.45, lean=0.1, legs=dangle(s82, y82))
    s84, y84 = bc + (-1.9, 1.0, 1.7), -np.pi / 2 + 0.25
    seated(sc, "fae", 84, V(s84), yaw=y84, head_turn=-0.3, twist=0.15, legs=dangle(s84, y84))
    veh.ground_cut(sc)
    return fig


# ================================================================ the kobolds
def kobold_jeep_crewed(sc):
    """The ore-cart buggy with a kobold on the plank seat, a claw on the volley gun's stock."""
    fig = kb.KOBOLDS["kobold_jeep"](sc)
    g = np.array([-2.6, -2.5, 13.3])
    dd = veh.aim(0.6, 0.06)
    hands = {R: ("bar", V(g - dd * 2.0 - Z * 0.35), dd, unit(np.cross(dd, Z)), (-1, 0.4, -0.7))}
    seated(sc, "kobold", 91, V(0.3, 0.6, 10.7), yaw=-0.25, hands=hands, head_turn=-0.2)
    veh.ground_cut(sc)
    return fig


def kobold_car_crewed(sc):
    """The pump-trolley with two kobolds working the see-saw beam: one sat on the bench, one stood at the back."""
    fig = kb.KOBOLDS["kobold_car"](sc)
    piv = np.array([0, 0, 10.8])
    beam = unit((0, 1.0, 0.22))
    fb, rb = piv - beam * 6.0, piv + beam * 6.0
    hf = {sd: ("bar", V(fb + X * sgn(sd) * -1.1), X, (0, 1, -0.6)) for sd in (R, L)}
    seated(sc, "kobold", 92, V(0, -7.4, 6.9), yaw=np.pi, hands=hf, lean=0.3)
    hr = {sd: ("bar", V(rb + X * sgn(sd) * 1.1), X, (0, -1, -0.6)) for sd in (R, L)}
    crew(sc, "kobold", 93, "stand", FEET_REF, V(0, 7.6, 5.15), yaw=0.0, hands=hr, lean=0.25)
    veh.ground_cut(sc)
    return fig


# ================================================================ the Legion
def lg_jeep_crewed(sc):
    """The Legion staff car in a nervous muddle. The man behind the wheel (right) has turned right round in his
    seat, one arm over the bench back, the other hand talking, to chatter at the back seat, so the officer beside
    him leans across to steer, both hands on the far side of the wheel, talking back at him over his shoulder.
    Behind them a rifleman leans out over the left side, shouldering his rifle at something far off, while the
    spotter beside him puts an arm round his shoulders and a hand on his arm to steady and comfort him."""
    from squad import hold
    fig = veh.VEHICLES["lg_jeep"](sc)
    bc = np.array([0, 0, 5.4])
    wc = V(bc + (2.4, -3.0, 3.1))  # the wheel as vehicles.jeep draws it
    n, rr = unit((0, 0.75, 1)), 1.35 * VS
    up = unit(np.cross(X, n))
    up = up if up[2] > 0 else -up

    def rim(th):  # a grip on the rim at angle th (0 = toward +X, pi/2 = top) and its tangent
        g = wc + (X * np.cos(th) + up * np.sin(th)) * rr
        return g, unit(np.cross(n, g - wc))

    # the driver, twisted round to face the back seat over his right shoulder
    def talk(f, P):  # left hand up, open, palm up, mid-sentence
        place_hand(f, L, f.t(1.6, -3.6, 20.2), unit((0.2, -1, 0.35)), (0.1, 0.2, 1), "open", pole=(1, 0.4, -1))

    rest = {R: ("hand", V(0.4, 0.75, 9.95), unit((-0.5, 0.8, -0.1)), -Z, "relaxed", (-1, 0.4, 0.2))}
    # knees spread wide either side of the wheel and column, so the rim clears his trousers
    seated(sc, "lg", 101, V(2.6, -0.6, 7.75), yaw=-0.45, hands=rest, arms=talk, twist=-0.55, head_turn=-0.75,
           head_tilt=-0.05, legs={L: ((8.4, -4.8, 13.3), (6.9, -6.2, 9.9)), R: ((0.4, -4.6, 13.3), (0.5, -6.0, 9.9))})
    # the officer leaning right across to take the wheel, both fists on its near (left) side
    gR, hR = rim(np.pi * 1.05)
    gL, hL = rim(np.pi * 0.62)
    steer = {R: ("bar", gR, hR, unit(-n * 0.4 + X * 0.9), (-1, 0.3, -0.8)),
             L: ("bar", gL, hL, unit(-n - up * 0.5), (1, -0.2, -0.6))}
    seated(sc, "lg", 102, V(-1.7, -0.8, 7.75), yaw=0.2, tilt=(Y, 0.3), hands=steer, lean=0.25, head_turn=0.55,
           head_tilt=-0.1, head="cap", legs={L: ((-1.4, -6.6, 13.4), (-1.8, -7.2, 9.9))})

    # the rifleman leaning out over the left side, aiming far off
    def shoot(f, P):
        rz = _rotm(Z, f.twist)  # squad.aimed's shoulder pocket and bore, turned with his torso
        butt = f.J["shoulderR"] + rz @ np.array([1.25, -1.1, 1.5])
        d = unit(rz @ np.array([0.06, -1, 0.02]) + Z * 0.42)  # level again once he is tipped out over the side
        u = unit(Z - d * d[2])
        P0 = butt + d * 3.35
        hold(f, P0, d, u, fore=2.8, poleR=(-1, 0.3, -0.25), poleL=(0.5, 0, -1), girth=0.2)
        lg.rifle(sc, P0, d, u, T=lg.RIFLE_T)

    # his right leg swung out over the side, the boot planted on the running board
    # both rear men sit tipped over in their seats, so their helmets follow their heads (head=tip) not the frame
    fr, Pr = seated(sc, "lg", 103, V(-2.7, 5.4, 7.85), yaw=-0.55, tilt=(Y, -0.45), arms=shoot, head=0.1, twist=-0.45,
                    lean=0.15, head_tilt=0.3, legs={R: ((-10.0, 6.6, 13.6), (-11.0, 6.0, 7.9))})
    # the spotter turned right round toward him and leaning in: right arm across his back to the far shoulder
    # blade, left hand clasping his near shoulder, head bowed close to his; boots kept in the footwell
    Rw = Pr.Rm
    back = Pr.w(fr.J["shoulderR"] * 0.7 + fr.J["shoulderL"] * 0.3 + np.array([0, 1.5, 0.4]))
    near = Pr.w(fr.J["shoulderL"] + np.array([0.2, 0.5, 1.0]))
    hug = {R: ("hand", back, unit(Rw @ np.array([-1.0, 0.1, -0.3])), unit(Rw @ np.array([0, -1.0, -0.2])), "relaxed",
               (-0.2, 1, 0.6)),
           L: ("hand", near, unit(Rw @ np.array([-0.6, -0.3, -0.6])), -Z, "relaxed", (1, -0.2, -0.8))}
    seated(sc, "lg", 104, V(-0.3, 5.5, 7.85), yaw=-0.95, tilt=(Y, -0.3), hands=hug, lean=0.25, head_turn=-0.2,
           head=0.1, head_tilt=0.35,
           legs={R: ((-2.2, 4.6, 13.6), (-2.6, 3.6, 9.9)), L: ((0.6, 4.2, 13.4), (0.4, 3.2, 9.9))})
    veh.ground_cut(sc)
    return fig


def lg_tank_crewed(sc):
    """The Legion tank with its commander up to the waist in the cupola, its hatch lid thrown open behind him."""
    fig = veh.VEHICLES["lg_tank"](sc)
    d = veh.aim()
    fw = unit((d[0], d[1], 0))
    lt, bk = np.cross(fw, Z), -fw
    cu = np.array([0, 1.5, 10.2]) + lt * -1.6 + bk * 1.6 + Z * 4.2  # the tank's cupola (vehicles._lg_tank)
    in_hatch(sc, "lg", 106, V(cu + Z * 0.6), yaw=yaw_of(d), depth=0.4, rim_r=2.4, head_turn=0.2, head="cap")
    veh.ground_cut(sc)
    return fig


# ================================================================ feudal
def catapult_crewed(sc):
    """The catapult with two men in padded coats and kettle hats heaving on the winch handles."""
    fig = veh.VEHICLES["catapult"](sc)
    cs = 1.5
    for x, seed in ((1, 1), (-1, 2)):
        a, b = np.array([x * 3.6 * 1.05, 11.2, 6.4]), np.array([x * 3.6 * 1.12, 12.4, 7.6])
        h = unit(b - a)
        hands = {R: ("bar", (a + (b - a) * 0.85) * cs, h, (0, 1, 0.3)), L: ("bar", (a + (b - a) * 0.45) * cs, h, (0, 1, 0.3))}
        crew(sc, "feudal", seed, "stand", FEET_REF, np.array([x * 4.9, 15.3, 0.0]) * cs, yaw=x * 0.35,
             s=0.85, hands=hands, lean=0.3, head_tilt=-0.1)
    veh.ground_cut(sc)
    return fig


# ================================================================ riderless bikes
def helmet_shell(sc, c, colour, rim=None, tilt=(0.25, 0.1), size=1.0):
    """An empty helmet set down on a seat: a dome with a rolled rim, tipped a little."""
    up = unit((tilt[0], tilt[1], 1))
    a = unit(np.cross(Y, up))
    sc.ellipsoid(c + up * 0.1 * size, np.array([1.75, 1.95, 1.4]) * size, colour, axes=(a, np.cross(up, a)),
                 shell=0.18 * size, k=0.1, sharp=0.97, clip=(-up, c - up * 0.05), clipk=0.05)
    sc.torus(c, up, 1.85 * size, 0.15 * size, Rv=2.05 * size, colour=rim or shade(colour, 0.8), k=0.04)
    return up


def _bike_bits(sc, B, wheel_r, stand_top, kick_c, turn=0.5, lean=0.13):
    lean_ = park(sc, B["head"], B["front"], wheel_r, turn=turn, lean=lean)
    kickstand(sc, lean_(stand_top), kick_c, side=1)
    return lean_, on_surface(sc, lean_(B["seat"]))


def ma_bike(sc):
    """The Marine scout's dirt bike without him: on its kickstand, front wheel turned, his helmet on the saddle."""
    W = rdr.ma_rider(sc, rider=False)
    M = mr.M
    B = dict(head=W((0, -5.8, 13.2)), front=W((0, -7.4, 6.1)), seat=W((0, 2.2, 12.2)))
    for s_ in (-1, 1):  # the footpeg hangers his boots used to hide
        sc.capsule(W((s_ * 1.2, -3.0, 6.9)), W((s_ * 0.7, -1.7, 7.4)), 0.22, None, M["GUN"], k=0.05)
    lean, seat = _bike_bits(sc, B, 3.5, W((1.0, 0.0, 7.4)), M["GUN"])
    helmet_shell(sc, seat + Z * 0.05, M["OLIVE"], M["BLACK"])
    return _beast_fig({"head": seat + Z * 1.0})


def ct_bike(sc):
    """The cult's road shrine without its rider: on its kickstand, front wheel turned, a bone mask left on the
    saddle, eye up."""
    B = otr.ct_rider(sc, rider=False)
    C = ct.C
    lean, seat = _bike_bits(sc, B, 2.9, B["engine"] + np.array([1.4, 0.8, -0.6]), C["BRASS_DK"])
    c = seat + Z * 0.25
    sc.ellipsoid(c, (1.25, 1.55, 0.45), C["MASK"], axes=(X, unit((0, 1, 0.15))), k=0.1, sharp=0.97)
    for s_ in (-1, 1):
        sc.ellipsoid(c + np.array([s_ * 0.5, -0.4, 0.32]), (0.28, 0.16, 0.1), "#120a0a", k=0.03)
    sc.sphere(c + np.array([0, -0.95, 0.35]), 0.16, C["SIGIL"], k=0.02, mat="glow")
    return _beast_fig({"head": c + Z * 0.6})


def elf_bike(sc):
    """The elven motorbike without its rider: on its kickstand, front wheel turned, her silver helm on the
    saddle."""
    B = wdr.elf_rider(sc, rider=False)
    E = ea.E
    lean, seat = _bike_bits(sc, B, 2.9, B["engine"] + np.array([1.4, 0.8, -0.6]), E["SILVER_DK"])
    up = helmet_shell(sc, seat + Z * 0.05, E["SILVER"], E["GOLD"], size=0.95)
    sc.chain([seat + up * 1.2 + np.array([0, -1.6, 0]), seat + up * 1.85, seat + up * 1.5 + np.array([0, 1.9, 0])],
             [0.12, 0.2, 0.1], E["SILVER_DK"], k=0.06)  # the swept crest
    return _beast_fig({"head": seat + Z * 1.2})


def fmr_bike(sc):
    """The fae root-bike without its rider: on a root kickstand, front cartwheel turned, a bark helm on the moss
    seat."""
    B = wdr.fmr_rider(sc, rider=False)
    lean, seat = _bike_bits(sc, B, 3.4, np.array([0.6, -1.0, 6.9]), fae.BARK)
    up = helmet_shell(sc, seat + Z * 0.05, fae.BARK, fae.BARK_LT, size=1.0)
    for s_ in (-1, 1):
        b = seat + up * 1.3 + np.array([s_ * 0.9, 0.2, 0])
        sc.chain([b, b + np.array([s_ * 0.5, 0.2, 0.9]), b + np.array([s_ * 1.1, 0.5, 1.4])], [0.16, 0.12, 0.06],
                 fae.ANTLER, k=0.05)
    return _beast_fig({"head": seat + Z * 1.2})


def kobold_bike(sc):
    """The kobold ore-cart bike without its rider: on its kickstand, front wheel turned, a candle-cap on the
    seat."""
    B = wdr.kobold_rider(sc, rider=False)
    K = kb.K
    lean, seat = _bike_bits(sc, B, 2.6, B["tub"] + np.array([1.4, 1.4, -1.0]), K["IRON_DK"])
    up = helmet_shell(sc, seat + Z * 0.05, K["LEATHER"], K["LEATHER_DK"], size=0.75)
    cp = seat + up * 1.05
    sc.cylinder(cp + up * 0.35, up, 0.28, 0.45, 0.08, K["WAX"], k=0.05)
    sc.ellipsoid(cp + up * 1.05, (0.18, 0.18, 0.4), K["FLAME"], k=0.03, mat="glow")
    return _beast_fig({"head": seat + Z * 1.2})


def lg_bike(sc):
    """The Legion steam bike and sidecar without its rider: the outfit stands on its three wheels, front wheel
    turned, his leather flying helmet and goggles left on the saddle."""
    rdr.lg_rider(sc, rider=False)
    C = lg.C
    sp = lambda p: rdr.sc_pt(p, rdr.S_LG)  # noqa: E731
    for s_ in (-1, 1):  # the footpeg brackets his boots used to hide
        sc.capsule(sp((s_ * 1.3, -4.6, 5.6)), sp((s_ * 0.2, -3.0, 6.6)), 0.2 * rdr.S_LG, None, C["STEEL"], k=0.04)
    park(sc, sp((0, -6.0, 12.2)), sp((0, -7.6, 5.95)), 3.0 * rdr.S_LG, turn=0.4, lean=0.0)
    seat = on_surface(sc, sp((0, 2.4, 11.4)))
    up = helmet_shell(sc, seat + Z * 0.05, C["LEATHER"], shade(C["LEATHER"], 0.7), size=0.95)
    for s_ in (-1, 1):  # goggles on the brow
        g = seat + up * 0.9 + np.array([s_ * 0.65, -1.55, 0])
        sc.torus(g, (0, -1, 0.3), 0.45, 0.12, colour=C["BRASS"], k=0.03)
        sc.cylinder(g, (0, -1, 0.3), 0.38, 0.05, 0.02, C["GLASS"], k=0.02)
    return _beast_fig({"head": seat + Z * 1.2})


CREWS_A = {
    "ma_jeep_crewed": ma_jeep_crewed,
    "ct_jeep_crewed": ct_jeep_crewed,
    "elf_jeep_crewed": elf_jeep_crewed,
    "fmr_jeep_crewed": fmr_jeep_crewed,
    "kobold_jeep_crewed": kobold_jeep_crewed, "kobold_car_crewed": kobold_car_crewed,
    "lg_jeep_crewed": lg_jeep_crewed, "lg_tank_crewed": lg_tank_crewed,
    "catapult_crewed": catapult_crewed,
    "ma_bike": ma_bike, "ct_bike": ct_bike, "elf_bike": elf_bike, "fmr_bike": fmr_bike, "kobold_bike": kobold_bike,
    "lg_bike": lg_bike,
}
