"""Chainsaw lunatics: one per army (<army>_chainsaw), each mid-rampage in a pose of its own, with a saw built to
suit its army. The shared saw() draws every variant from one layout, so the two-hand hold (wield) is the same for
all: right fist on the rear handle, left fist over the top of the wrap-around front handle.

Saw frame: P0 is the point above the rear grip (as in specialists.chainsaw), d runs along the bar, u is the top of
the saw, v = d x u is the side with the pull-starter. Everything grows by `s` about the rear grip."""
import numpy as np

from body import R, L
from scene import unit
from squad import place_hand, hold
from specialists import frame


# ---------------------------------------------------------------- the saw
def rear_grip(P0, d, u):
    d, u, _ = frame(d, u)
    return P0 - unit(u - d * 0.25) * 0.85


def top_grip(P0, d, u, s=1.0):
    """Where the left fist closes over the front handle, for a saw drawn at scale s."""
    d, u, _ = frame(d, u)
    G = rear_grip(P0, d, u)
    return G + (P0 + d * 1.7 + u * 1.47 - G) * s


def wield(f, P0, d, u, s=1.0, poleR=None, poleL=None, left=True, right=True):
    """Two-hand hold: right fist on the rear handle, left over the top handle (shaft along d, palm down)."""
    from legion import _hold_shaft
    d, u, _ = frame(d, u)
    if right:
        hold(f, P0, d, u, left=False, poleR=poleR if poleR is not None else (-1, 0.3, -0.6))
    if left:
        _hold_shaft(f, L, top_grip(P0, d, u, s), d, -u, pole=poleL if poleL is not None else (1, 0.2, -0.8))


STYLES = {
    # body, dark (handles/rubber), bar, teeth, trim, extras
    "petrol": dict(body="#4f5a46", dark="#2a1c14", bar="#5c6066", teeth="#3a3c40", trim="#c49a3a", wood="#6e4524"),
    "military": dict(body="#22315a", dark="#1a1d24", bar="#474c54", teeth="#2a2d32", trim="#a9bedf"),
    "heavy": dict(body="#3a3e44", dark="#1e2024", bar="#5a5e66", teeth="#2a2c30", trim="#a8a8a0"),
    "scrap": dict(body="#7a3a1e", dark="#2a2422", bar="#8a8a84", teeth="#4a4440", trim="#9a5a2a"),
    "ritual": dict(body="#5a2a22", dark="#1e1614", bar="#6a5a4a", teeth="#3a2a22", trim="#d8cbb0"),
    "crude": dict(body="#6a5a3a", dark="#2a2420", bar="#5a544c", teeth="#3a3632", trim="#8a3a1e"),
    "elegant": dict(body="#d8d4c8", dark="#3a4a4a", bar="#a8b0b4", teeth="#6a7478", trim="#3a8a7a"),
    "thorn": dict(body="#5a3e26", dark="#3a2818", bar="#7a5a36", teeth="#d8c8a0", trim="#4a6a2a"),
}


def saw(sc, P0, d, u, style="petrol", s=1.0, cols=None, blood=0.3, seed=1, bar=1.0):
    """A chainsaw in the army's style, drawn scaled by s about the rear grip. bar: bar length factor."""
    d, u, v = frame(d, u)
    G = rear_grip(P0, d, u)
    C = dict(STYLES[style])
    C.update(cols or {})
    with sc.scaled(s, pivot=G), sc.tag("chainsaw"):
        _saw(sc, P0, d, u, v, style, C, blood, seed, bar)


def _saw(sc, P0, d, u, v, style, C, blood, seed, bar):
    F = lambda a, b, c=0.0: P0 + d * a + u * b + v * c  # noqa: E731
    ax = (v, d)
    rng = np.random.default_rng(seed)
    g = unit(u - d * 0.25)
    G = P0 - g * 0.85
    BODY, DK, BAR, TE, TR = C["body"], C["dark"], C["bar"], C["teeth"], C["trim"]
    wood = style in ("thorn",)
    grain = dict(noise=(0.03, 7, 1)) if wood else {}
    # rear handle and its loop down under the body
    hcol = C.get("wood", DK) if style in ("petrol", "thorn") else DK
    sc.capsule(G - g * 0.6, G + g * 0.6, 0.27, None, hcol, k=0.05, **grain)
    sc.capsule(G - g * 0.6, F(0.9, -0.8), 0.21, None, hcol, k=0.05, **grain)
    sc.capsule(G + g * 0.55, F(0.7, 0.15), 0.22, None, hcol, k=0.06, **grain)
    sc.capsule(G - g * 0.1 + d * 0.3, G - g * 0.3 + d * 0.45, 0.09, None, TR, k=0.03)  # trigger
    # engine housing
    if style == "heavy":
        sc.box(F(1.65, -0.05), (0.85, 1.4, 1.0), 0.25, BODY, axes=ax, k=0.08, sharp=0.97)
        for c_ in (-1, 1):  # armour cheek plates, bolted
            sc.box(F(1.7, 0.0, c_ * 0.9), (0.08, 1.3, 0.85), 0.06, DK, axes=ax, k=0.04, sharp=1.0)
            for a_, b_ in ((0.6, 0.6), (2.8, 0.6), (0.6, -0.6), (2.8, -0.6)):
                sc.sphere(F(a_, b_, c_ * 1.0), 0.1, TR, k=0.02, sharp=1.0)
        for i in range(4):  # cooling fins on top
            sc.box(F(1.0 + 0.45 * i, 1.0), (0.6, 0.06, 0.18), 0.04, DK, axes=ax, k=0.03)
    elif style == "elegant":
        sc.ellipsoid(F(1.7, 0.0), (0.6, 1.55, 0.85), BODY, axes=ax, k=0.1, sharp=0.97)
        for c_ in (-1, 1):  # engraved swirl on each cheek, in the trim colour
            with sc.detail(0.06):
                pts = [F(1.7 + 0.7 * np.cos(t) * (1 - t / 9), 0.45 * np.sin(t) * (1 - t / 9), c_ * 0.55)
                       for t in np.linspace(0, 6.5, 12)]
                for p in pts:
                    q = sc.surface(p + v * c_ * 1.5, -v * c_, reach=3)
                    if q is not None:
                        sc.sphere(q, 0.07, TR, k=0.01, sharp=1.0)
        sc.capsule(F(0.6, 0.5), F(2.9, 0.15), 0.12, 0.06, TR, k=0.05)  # flowing spine
    elif style == "thorn":
        sc.ellipsoid(F(1.6, -0.05), (0.7, 1.45, 0.9), BODY, axes=ax, k=0.15, noise=(0.05, 6, 1))
        for t in np.linspace(0, 1, 9):  # a vine wound round the housing
            a_ = t * 4 * np.pi
            sc.sphere(F(0.6 + 2.0 * t, 0.85 * np.cos(a_), 0.72 * np.sin(a_)), 0.15, C["trim"], k=0.12)
        for j in range(3):  # leaves sprouting from it
            p = F(0.9 + 0.7 * j, 0.9, (-1) ** j * 0.3)
            sc.ellipsoid(p + u * 0.25 + d * 0.15, (0.12, 0.42, 0.22), C["trim"], axes=(v, unit(u + d * 0.6)), k=0.06)
    else:
        sc.box(F(1.6, -0.1), (0.62, 1.25, 0.8), 0.3, BODY, axes=ax, k=0.1, sharp=0.95)
    # top / front handle wrapping over the housing
    hc = F(1.7, 0.75)
    sc.torus(hc, v, 0.72, 0.15, colour=hcol if wood else DK, k=0.04, **grain)
    # starter cover on the v side
    sc.cylinder(F(1.4, 0.0, {"heavy": 1.05, "elegant": 0.6}.get(style, 0.68)), v, 0.5, 0.09, 0.04,
                DK if style != "elegant" else TR, k=0.03)
    # style extras on the housing
    if style == "petrol":
        sc.cylinder(F(0.9, 0.55), v, 0.6, 0.55, 0.15, BODY, k=0.08)  # round fuel tank behind the handle
        sc.cylinder(F(0.9, 1.1), u, 0.2, 0.12, 0.05, TR, k=0.03)      # brass filler cap
        sc.capsule(F(2.4, -0.2, -0.7), F(2.9, 0.4, -0.95), 0.2, None, "#3a3c40", k=0.05)  # exhaust stub
        sc.cylinder(F(2.95, 0.5, -0.98), unit(u + d * 0.5 - v * 0.3), 0.26, 0.25, 0.08, "#3a3c40", k=0.04)
        sc.capsule(F(0.9, 0.85, -0.55), F(1.3, 0.95, -0.9), 0.1, None, "#8a1a14", k=0.03)  # spark lead
    elif style == "military":
        sc.box(F(2.05, 1.05), (0.55, 0.1, 0.55), 0.06, BAR, axes=(v, unit(u - d * 0.4)), k=0.04, sharp=1.0)  # hand guard
        sc.box(F(1.6, -0.1, -0.66), (0.06, 1.0, 0.12), 0.03, TR, axes=ax, k=0.02, sharp=1.0)  # stencil stripe
        sc.box(F(1.6, 0.4, -0.66), (0.06, 1.0, 0.12), 0.03, TR, axes=ax, k=0.02, sharp=1.0)
        for i in range(3):  # vents
            sc.box(F(2.5, -0.3 + 0.3 * i, -0.62), (0.06, 0.25, 0.06), 0.02, None, axes=ax, op="s", k=0.02)
    elif style == "heavy":
        sc.box(F(2.3, 1.25), (0.7, 0.12, 0.7), 0.08, BAR, axes=(v, unit(u - d * 0.4)), k=0.04, sharp=1.0)
        sc.capsule(F(0.3, -0.9), F(-0.6, -1.8), 0.22, 0.2, DK, k=0.06)  # power cable stub to the backpack
        sc.cylinder(F(0.1, 0.3), d, 0.36, 0.3, 0.08, TR, k=0.04)
    elif style == "scrap":
        for a_, b_ in ((0.6, 0.55), (2.6, 0.55), (0.6, -0.75), (2.6, -0.75), (1.6, -0.75)):
            for c_ in (-0.66, 0.66):
                sc.sphere(F(a_, b_, c_), 0.1, "#8a8a84", k=0.02)
        sc.box(F(1.4, 0.2, -0.66), (0.08, 0.7, 0.5), 0.05, "#8a8a84", axes=ax, k=0.04, noise=(0.03, 6, 0))  # patch
        sc.chain([F(2.5, 0.1, -0.7), F(2.9, 0.8, -0.95), F(2.5, 1.8, -1.0), F(2.0, 2.3, -0.9)], [0.2, 0.18, 0.17, 0.2],
                 "#3a3430", k=0.05)  # bent exhaust pipe
        for j in range(3):  # spikes welded on top
            sc.capsule(F(0.8 + 0.7 * j, 0.6, 0.0), F(0.9 + 0.7 * j, 1.25, 0.0), 0.12, 0.02, "#8a8a84", k=0.03)
    elif style == "ritual":
        sc.sphere(F(2.4, 0.2, -0.75), 0.42, TR, k=0.05)  # a bone skull bolted to the cheek
        for s_ in (-1, 1):  # eye sockets
            sc.sphere(F(2.4 + 0.15 * s_, 0.3, -1.12), 0.1, "#1e1614", k=0.02)
        sc.box(F(2.55, -0.05, -1.08), (0.06, 0.15, 0.08), 0.03, "#1e1614", axes=ax, k=0.02)
        for j in range(5):  # rust blotches
            p = F(rng.uniform(0.6, 2.6), rng.uniform(-0.6, 0.5), rng.choice([-0.7, 0.7]))
            sc.sphere(p, rng.uniform(0.15, 0.25), "#7a3a1a", k=0.05, noise=(0.03, 6, 0))
        sc.chain([F(0.4, 0.5, 0.5), F(0.2, -0.6, 0.9), F(0.5, -1.4, 0.8)], [0.09] * 3, "#6a5a4a", k=0.04)  # chain charm
        sc.sphere(F(0.5, -1.5, 0.8), 0.18, TR, k=0.04)
    elif style == "elegant":  # elven: a leaf hand guard, a curled scroll finial, gilt crescents, carved leaves
        GD = C.get("gold", TR)
        lg_ = [F(2.05 + 0.5 * t, 0.8 + 1.0 * t - 0.25 * t * t) for t in np.linspace(0, 1, 6)]
        for i, p in enumerate(lg_):  # leaf-shaped hand guard rising before the top handle, midrib in gold
            w_ = 0.55 * np.sin(np.pi * (0.08 + 0.84 * i / 5)) ** 0.8
            sc.ellipsoid(p, (w_ + 0.06, 0.2, 0.06), BAR, axes=(v, unit(u + d * 0.3)), k=0.05)
        sc.chain(lg_, [0.05] * len(lg_), GD, k=0.02)
        curl = [F(0.25 - 0.45 * np.sin(a) * (1 - a / 8), 0.6 + 0.45 * (1 - np.cos(a)) * (1 - a / 8)) for a in
                np.linspace(0, 1.75 * np.pi, 11)]  # scroll finial curling up off the back of the housing
        sc.chain(curl, list(np.linspace(0.14, 0.07, len(curl))), TR, k=0.04)
        for c_ in (-1, 1):  # a spray of carved leaves fanning back over each cheek, laid on the housing
            for ang in (-0.6, 0.0, 0.6, 1.2):
                o = unit(-d * np.cos(ang) + u * np.sin(ang))
                p = F(1.45, -0.35) + o * 0.6
                q = sc.surface(p + v * c_ * 1.5, -v * c_, reach=3)
                if q is not None:
                    sc.ellipsoid(q + v * c_ * 0.02, (0.36, 0.13, 0.06), TR, axes=(o, unit(np.cross(v, o))), k=0.03)
    elif style == "crude":
        for a_, b_ in ((0.5, 0.6), (2.7, 0.6), (0.5, -0.8), (2.7, -0.8)):
            for c_ in (-0.68, 0.68):
                sc.sphere(F(a_, b_, c_), 0.14, "#5a544c", k=0.02)
        sc.capsule(F(0.6, 0.6, -0.3), F(0.5, 2.0, -0.4), 0.3, 0.34, "#3a3632", k=0.08)  # smoke stack
        sc.torus(F(0.5, 2.0, -0.4), u, 0.34, 0.08, colour="#5a544c", k=0.03)
        sc.box(F(1.6, 0.0, -0.66), (0.08, 0.9, 0.6), 0.05, C["trim"], axes=ax, k=0.04, noise=(0.03, 6, 0))  # red plate
    # bar
    L0, L1 = 2.6, 2.6 + 4.8 * bar
    mid, half = (L0 + L1) / 2, (L1 - L0) / 2
    thick = {"heavy": 0.2, "crude": 0.18}.get(style, 0.13)
    depth = {"heavy": 0.62, "crude": 0.6, "elegant": 0.44}.get(style, 0.48)
    if style == "thorn":
        sc.box(F(mid, -0.15), (thick + 0.04, half, depth), 0.15, BAR, axes=ax, k=0.05, noise=(0.03, 7, 1))
    elif style == "elegant":  # a slim bar that sweeps up a little at the tip
        pts = [F(L0 + (L1 - L0) * t, -0.15 + 0.35 * t ** 2) for t in np.linspace(0, 1, 6)]
        for a_, b_ in zip(pts[:-1], pts[1:]):
            sc.box((a_ + b_) / 2, (thick, np.linalg.norm(b_ - a_) / 2 + 0.05, depth), 0.08, BAR,
                   axes=(v, unit(b_ - a_)), k=0.04, sharp=1.0)
    else:
        sc.box(F(mid, -0.15), (thick, half, depth), 0.1, BAR, axes=ax, k=0.04, sharp=1.0)
    nose = F(L1, -0.15) if style != "elegant" else F(L1, 0.2)
    sc.cylinder(nose, v, depth, thick, 0.05, BAR, k=0.04)
    sc.cylinder(F(L0 + 0.1, -0.15), v, 0.35, thick + 0.07, 0.04, TE, k=0.03)  # sprocket cover
    if style == "elegant":  # a gilt vine scrolling down each face of the bar, budding leaves, a leaf at the nose
        GD = C.get("gold", TR)
        for c_ in (-1, 1):
            ts = np.linspace(0.04, 0.9, 17)
            vine = [F(L0 + (L1 - L0) * t, -0.15 + 0.35 * t ** 2 + 0.2 * np.sin(t * 5 * np.pi), c_ * (thick + 0.02))
                    for t in ts]
            with sc.detail(0.06):
                sc.chain(vine, [0.055] * len(vine), GD, k=0.02)
                for i in range(2, len(vine) - 1, 3):
                    o = unit(vine[i + 1] - vine[i - 1]) + u * (0.9 if (i // 3) % 2 else -0.9)
                    o = unit(o - v * np.dot(o, v))
                    sc.ellipsoid(vine[i] + o * 0.2, (0.2, 0.08, 0.05), GD, axes=(o, unit(np.cross(v, o))), k=0.02)
        sc.cylinder(F(L1, 0.2), v, 0.3, thick + 0.06, 0.04, GD, k=0.03)  # gilt boss on the nose sprocket
    # chain teeth along both edges and round the nose
    n = int(13 * bar)
    for t in np.linspace(L0 + 0.15, L1 - 0.1, n):
        lift = 0.35 * ((t - L0) / (L1 - L0)) ** 2 if style == "elegant" else 0.0
        for s_ in (-1, 1):
            p = F(t, -0.15 + lift + s_ * (depth + 0.08))
            out = u * s_
            if style == "thorn":  # curved thorns raking back toward the motor on top, forward below
                tip = p + out * 0.45 - d * s_ * 0.25
                sc.capsule(p - out * 0.1, tip, 0.13, 0.02, TE, k=0.03)
            elif style == "crude":  # big ragged irregular teeth
                h = rng.uniform(0.25, 0.5)
                sc.capsule(p - out * 0.1, p + out * h + d * rng.uniform(-0.15, 0.15), 0.16, 0.04, TE, k=0.03)
            elif style == "elegant":  # leaf-shaped teeth
                sc.ellipsoid(p + out * 0.08, (0.07, 0.2, 0.14), TE, axes=(v, d), k=0.02, sharp=1.0)
            elif style == "ritual":  # hooked teeth
                sc.capsule(p - out * 0.05, p + out * 0.22 + d * 0.12, 0.11, 0.03, TE, k=0.02)
            else:
                hz = 0.13 if style != "heavy" else 0.18
                sc.box(p, (0.16 if style != "heavy" else 0.22, 0.13, hz), 0.03, TE, axes=ax, k=0.02)
            if blood and rng.uniform() < blood:
                sc.sphere(p + out * 0.08 + v * rng.choice([-1, 1]) * 0.12, 0.14, "#7a1010", k=0.03)
    for a_ in np.linspace(-np.pi / 2 + 0.4, np.pi / 2 - 0.4, 4):  # round the nose
        o = d * np.cos(a_) + u * np.sin(a_)
        p = nose + o * (depth + 0.08)
        if style == "thorn":
            sc.capsule(p - o * 0.1, p + o * 0.4, 0.13, 0.02, TE, k=0.03)
        elif style == "crude":
            sc.capsule(p - o * 0.1, p + o * 0.4, 0.16, 0.04, TE, k=0.03)
        elif style == "elegant":
            sc.ellipsoid(p + o * 0.08, (0.07, 0.14, 0.2), TE, axes=(v, o), k=0.02, sharp=1.0)
        else:
            sc.box(p, (0.16, 0.13, 0.13), 0.03, TE, axes=(v, unit(np.cross(v, o))), k=0.02)


def p0_from_top(T, d, u, s=1.0):
    """P0 for a saw at scale s whose top handle grip lands on T."""
    d, u, _ = frame(d, u)
    g = unit(u - d * 0.25)
    return np.asarray(T, float) + g * 0.85 - (d * 1.7 + u * 1.47 + g * 0.85) * s


def p0_from_rear(Gp, d, u):
    d, u, _ = frame(d, u)
    return np.asarray(Gp, float) + unit(u - d * 0.25) * 0.85


def saw_point(P0, d, u, s, a, b=0.0, c=0.0):
    """A point of the drawn (scaled) saw, in saw-frame coordinates."""
    d, u, v = frame(d, u)
    G = rear_grip(P0, d, u)
    return G + (P0 + d * a + u * b + v * c - G) * s


class pushed_back:
    """Headgear drawn inside is tipped back on the head by dtilt (f.head() is not redrawn)."""
    def __init__(self, f, dtilt):
        self.f, self.dt = f, dtilt

    def __enter__(self):
        self.f.tilt += self.dt
        self.f.head = lambda *a, **k: None
        return self.f

    def __exit__(self, *exc):
        self.f.tilt -= self.dt
        del self.f.head


def rd_eyes(sc, f, iris, size=1.05):
    import raiders as rd
    rd.manic_eyes(sc, f, iris, size=size)


def yawed(sc, yaw, build):
    """Build a figure (base and all) turned by yaw about the base centre, so a charge reads side-on."""
    from squad import _rotm
    with sc.rotated((0, 0, 1), yaw, pivot=(0, 0, 3)):
        f = build(sc)
    Rz = _rotm((0, 0, 1), yaw)
    f.J = {k: (Rz @ v if ("axis" in k or k.startswith("foot")) else np.array([0, 0, 3.0]) + Rz @ (v - (0, 0, 3)))
           for k, v in f.J.items()}
    return f


def mad_face(sc, f, brow, open_=1.0, look=(0.0, 0.0), iris="#3a2a1e", width=0.46, up=(0.3, -0.15)):
    """Unhinged face: knotted brows (one shot up), bulging eyes with pinprick pupils, teeth bared or screaming."""
    from squad import mad_brows, wide_eyes, bared_teeth
    mad_brows(sc, f, brow, left_up=up[0], right_up=up[1])
    wide_eyes(sc, f, look=look, iris=iris, direct=True)
    bared_teeth(sc, f, open_, width=width)


# ---------------------------------------------------------------- legion: an old petrol saw raised to the sky
def lg_chainsaw(sc):
    """The regiment's most correct man, a butler in a legion uniform: standing straight with heels together, the
    spotless petrol saw sloped over his right shoulder like a rifle at the slope, consulting a brass pocket watch
    held in his left palm. Uniform immaculate, helmet square on his head, a trim pencil moustache; brows level and
    composed, only the corners of the mouth turned up in a small, suppressed smile: not long now."""
    import legion as lg
    from squad import ATTN
    C = lg.C
    f = lg.soldier(sc, 21, legs=ATTN, drop=0.0, skin=2, lean=-0.03, twist=0.1, head_turn=0.25, head_tilt=0.18)
    lg.dress_body(sc, f, cross_strap=True)
    # the saw carried at the trail like a valise: rear handle in the right fist at his side, engine out beside the
    # thigh, the bar pointing down and a little forward, its nose just off the flagstones
    d, u, s = unit((-0.1, -0.35, -1.0)), unit((-1.0, 0.0, 0.0)), 1.6
    G = f.t(-3.7, -0.6, 15.4)
    P0 = p0_from_rear(G, d, u)
    wield(f, P0, d, u, s, left=False, poleR=(-1, 0.4, 0.2))
    # the left hand held out palm-up at the chest, a pocket watch open in it
    place_hand(f, L, f.t(1.0, -3.4, 20.2), lg._rot(f, (-0.7, -0.6, 0.05)), (0, 0, 1), "open", pole=(1, 0.2, -1))
    lg.dress_arms(sc, f)
    saw(sc, P0, d, u, "petrol", s=s, seed=3, blood=0.0,
        cols=dict(body="#4f5a46", dark=C["BOOT"], bar=C["STEEL"], teeth="#3a3c40", trim=C["BRASS"], wood=C["WOOD"]))
    wc = f.J["gripL"] + np.array([0, 0, 0.45])
    fx = unit(lg._rot(f, (1, 0, 0)))
    fy = np.cross((0, 0, 1), fx)  # toward his body
    sc.cylinder(wc, (0, 0, 1), 1.0, 0.2, 0.08, C["BRASS"], k=0.04)                        # watch case
    sc.cylinder(wc + (0, 0, 0.17), (0, 0, 1), 0.82, 0.05, 0.02, C["WHITE"], k=0.02)       # dial
    sc.capsule(wc + (0, 0, 0.24), wc + (0, 0, 0.24) + fy * 0.6, 0.07, None, "#2a1c14", k=0.01)   # hands
    sc.capsule(wc + (0, 0, 0.24), wc + (0, 0, 0.24) + fx * 0.42, 0.07, None, "#2a1c14", k=0.01)
    lid = wc + fy * 1.0 + np.array([0, 0, 0.95])                                           # hunter lid sprung open
    sc.cylinder(lid, unit(-fy + np.array([0, 0, 0.25])), 1.0, 0.16, 0.06, C["BRASS"], k=0.04)
    sc.sphere(wc + fy * 0.98 + np.array([0, 0, 0.1]), 0.2, C["BRASS"], k=0.04)            # hinge
    bow = wc + fx * 1.12
    sc.sphere(bow, 0.18, C["BRASS"], k=0.03)                                                  # crown
    btn = sc.surface(f.t(0.0, -5, 19.4))                                                      # chain to a button
    if btn is not None:
        pts = [bow + (bow - wc) * 0.1, (bow + btn) / 2 + np.array([0, -0.4, -1.3]), btn + np.array([0, -0.12, 0])]
        sc.chain(pts, [0.11, 0.11, 0.11], C["BRASS"], k=0.03, mat="metal")
    for i in range(2):  # stick grenades through the belt
        c = f.t(1.4 + 0.6 * i, -1.9, 16.4)
        sc.capsule(c + (0, 0, -1.1), c + (0, 0.2, 0.2), 0.12, None, C["WOOD"], k=0.03)
        sc.cylinder(c + (0, 0.1, 0.75), (0, 0.15, 1), 0.38, 0.5, 0.1, "#4f5a46", k=0.04)
    lg.helmet(sc, f, tip=0.1)
    hp = f.hp
    with sc.detail(0.06):
        for sx in (-1, 1):  # trim pencil moustache, then the mouth corners turned up in a held-back smile
            sc.capsule(hp(sx * 0.06, -1.83, -0.72), hp(sx * 0.5, -1.7, -0.8), 0.09, 0.07, C["HAIR"], k=0.03,
                       sharp=0.97)
            sc.capsule(hp(sx * 0.25, -1.8, -1.03), hp(sx * 0.44, -1.66, -0.88), 0.06, None, None, op="s", k=0.02)
            sc.sphere(hp(sx * 0.55, -1.45, -0.85), 0.22, f.skin, k=0.12)  # the cheeks lift a touch
        back = unit(f.J["head"] - hp(0, -1, 0))
        for t in np.linspace(-1, 1, 11):  # the smile line, inked: corners curling up
            q = sc.surface(hp(0.46 * t, -3.5, -1.02 + 0.16 * t ** 4), back)
            if q is not None:
                sc.point(q, "#3a1e14", 1.0)
    return f


# ---------------------------------------------------------------- squad: a full horizontal sweep
def sq_chainsaw(sc):
    """Trooper at the end of a full two-handed horizontal sweep: wide low stance, torso wrenched round to his
    left, a military saw carried flat across at chest height with the bar out past his left side, head snapped
    back round to the front, screaming with laughter; helmet off and clipped to his belt, ragged crest."""
    import squad as sq
    P = sq.P
    LEGS = (((-2.6, 1.6, 9.4), (-3.9, 3.6, 4.6), (-0.6, -0.8, 0.5)), ((3.2, -2.0, 8.6), (4.3, -2.2, 4.1), (0.75, -0.6, 0)))
    f = sq.soldier(sc, 23, legs=LEGS, drop=2.3, lean=0.25, twist=0.7, head_turn=-0.8, head_tilt=-0.15)
    d, u, s = unit((1.0, -0.2, 0.4)), unit((-0.3, 0.35, 1.0)), 1.55
    G = f.J["shoulderR"] + np.array([2.6, -3.0, -2.2])
    P0 = p0_from_rear(G, d, u)
    wield(f, P0, d, u, s, poleR=(-0.6, 0.3, -1), poleL=(0.4, 0.6, -1))
    sq.kit(sc, f)
    sq.gear(sc, f, "grenades", "knife")
    saw(sc, P0, d, u, "military", s=s, seed=5,
        cols=dict(body=P["ARMOR"], dark=P["UNDER"], bar=P["GUN_LT"], teeth=P["GUN"], trim=P["STRIPE"]))
    sc.torus(f.J["neck"] + (0, 0.1, 0.2), (0, 0.15, 1), 1.0, 0.3, colour=P["ARMOR_DK"], k=0.2, sharp=0.95)
    sq.skin_head(sc, f, "#a06a48", "#1a1210", None)
    hp = f.hp
    with sc.detail(0.12):  # clipped sides, a ragged crest
        sc.ellipsoid(hp(0, 0.28, 0.4), (1.5, 1.76, 1.76), "#3a2a20", k=0.15, sharp=0.97, noise=(0.04, 9, 1),
                     clip=(unit(hp(0, -0.75, -0.66) - f.J["head"]), hp(0, -0.6, 0.55)),
                     clip2=((0, 0, -1), hp(0, 0, -0.9)))
        sc.chain([hp(0, -1.1, 1.3), hp(0, -0.3, 2.2), hp(0, 0.7, 2.35), hp(0, 1.6, 1.7), hp(0, 1.95, 0.4)],
                 [0.3, 0.4, 0.42, 0.38, 0.3], "#1a1210", k=0.2, sharp=0.97, noise=(0.05, 9, 1))
    mad_face(sc, f, "#1a1210", open_=1.0, look=(0.0, 0.05), iris="#3a5a2a", up=(-0.1, 0.35), width=0.48)
    # the helmet, hung off the belt at his right hip by its strap
    c = f.t(-2.7, -0.2, 14.4)
    sc.capsule(f.t(-2.0, -0.6, 17.3), c + (0, 0, 1.2), 0.1, None, P["ARMOR_DK"], k=0.04)
    sc.ellipsoid(c, (0.9, 1.25, 1.2), P["ARMOR"], k=0.1, sharp=0.95)
    sc.ellipsoid(c + (-0.25, -0.3, 0.0), (0.75, 1.15, 0.5), P["VISOR"], k=0.04, sharp=1.0, mat="gloss")
    return f


# ---------------------------------------------------------------- marines: a running charge, saw at the hip
def ma_chainsaw(sc):
    """Jungle marine in a flat-out running charge, back boot kicked up off the ground, a squared-off military saw
    braced at the hip and pointed up ahead like a lance; helmet jammed on, monocle gone, chin up, grinning wide
    and wild-eyed through his war paint. The charge runs toward the front-right so the saw reads side-on."""
    return yawed(sc, -0.5, _mr_chainsaw)


def _mr_chainsaw(sc):
    import marines as mr
    M = mr.M
    seed = 26
    RUN = (((-2.2, 2.4, 9.8), (-2.3, 7.4, 7.6), (-0.15, -0.35, -1)), ((2.0, -3.8, 10.0), (2.3, -4.4, 4.1), (0.2, -1, 0)))
    f = mr.marine(sc, seed, RUN, drop=1.1, lean=0.3, twist=-0.15, head_turn=0.45, head_tilt=-0.42, build="muscular",
                  lifted=R)
    d, u, s = unit((0.1, -1.0, 0.35)), np.array([0, 0, 1.0]), 1.55
    G = f.J["shoulderR"] + np.array([0.6, -2.0, -5.6])
    P0 = p0_from_rear(G, d, u)
    wield(f, P0, d, u, s, poleR=(-1, 0.4, -0.6), poleL=(1, 0.0, -1))
    mr.sleeves(sc, f, rolled=True)
    mr.camo(sc, f, seed)
    mr.armour(sc, f)
    mr.webbing(sc, f, pouches=2, canteen=True, grenades=2)
    saw(sc, P0, d, u, "military", s=s, seed=7, blood=0.0, bar=1.35,
        cols=dict(body=M["OLIVE"], dark=M["BLACK"], bar=M["GUN_LT"], teeth=M["GUN"], trim=M["TAN"]))
    f.head()
    hcol = mr.HAIRS[seed % 6]
    f.hair("short", hcol)
    mad_face(sc, f, hcol, open_=0.6, look=(0.0, 0.1), iris="#4a3a22", up=(0.4, -0.2), width=0.52)
    mr.face_paint(sc, f)
    with pushed_back(f, -0.45):  # the steel pot shoved right back off his brow
        mr.helmet(sc, f, seed, monocle=False, band_item=True)
    return f


# ---------------------------------------------------------------- raiders: stomping, saw thrust up one-handed
def rd_chainsaw(sc):
    """Biker lunatic stomping one boot down on a crushed helmet, a scrap-built saw thrust up high to his right
    in both fists like a prize; head thrown back howling,
    tongue out, eyes popping, bleached mohawk, studded club cut over a bare chest."""
    import raiders as rd
    K = rd.K
    SKIN = "#9a6a48"
    LEGS = (((-2.4, 0.4, 9.9), (-2.9, 1.2, 4.2), (-0.45, -1, 0.1)), ((2.2, -3.4, 12.0), (2.6, -3.6, 6.6), (0.2, -1, 0)))
    f = rd.raider(sc, 24, SKIN, legs=LEGS, build="muscular", lean=-0.12, twist=-0.25, drop=0.6, head_turn=0.25,
                  head_tilt=-0.45, roll=0.12, lifted=L)
    # the crushed helmet under his raised boot
    hc = np.array([2.7, -4.3, 3.0])
    sc.ellipsoid(hc, (1.9, 2.1, 2.2), K["SCRAP"], k=0.15, sharp=0.97, clip=((0, 0, 1), hc + (0, 0, 2.15)),
                 noise=(0.06, 4, 0))
    sc.torus(hc + (0, 0, 0.5), (0.1, 0.0, 1.0), 2.0, 0.2, Rv=2.2, colour=K["SCRAP_DK"], k=0.08)
    f.trousers(K["LEATHER_DK"], thick=0.24)
    rd.boots(f, K["LEATHER"], height=0.5, cuff=K["SCRAP"], free={L: (0.15, -1, -0.25)})
    f.torso(chest=False)
    rd.bare_chest(sc, f)
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.6, hem=18.0, lapel=rd.CLUB)
    f.belt(17.3, K["LEATHER_DK"], K["CHROME"], thick=0.34)
    rd.chain(sc, f.t(-2.2, -1.0, 16.9), f.t(1.6, -1.6, 16.1), 0.22)
    # saw thrust up high to his right, both fists on it: right on the rear handle, left over the top handle
    d, u, s = unit((-0.45, -0.35, 0.85)), unit((0.95, -0.15, 0.12)), 1.5
    G = f.J["shoulderR"] + np.array([-2.4, -2.3, -0.5])  # out to his right, so the left arm passes under his chin
    P0 = p0_from_rear(G, d, u)
    wield(f, P0, d, u, s, poleR=(-1, 0.3, -0.4), poleL=(1, -0.3, -0.6))
    f.wraps(R, K["LEATHER_DK"], 0.55)
    rd.spiked_band(sc, f, L, K["LEATHER_DK"], at=0.3, n=5)
    rd.tyre_pauldron(sc, f, R, spikes=True)
    saw(sc, P0, d, u, "scrap", s=s, seed=11, blood=0.4,
        cols=dict(body=K["RUST"], dark=K["RUBBER"], bar=K["SCRAP"], teeth=K["SCRAP_DK"], trim=K["CHROME"]))
    rd.spiked_collar(sc, f, spikes=7)
    f.head()
    hp = f.hp
    rd.knit_brows(sc, f, "#2a1a12", 1.0)
    rd.war_paint(sc, f, rd.CLUB)
    rd.manic_eyes(sc, f, "#3a2a1a", size=1.1)
    m = rd.bared_teeth(sc, f, gape=0.7, width=0.5)
    x, fw, up = rd._head_axes(f)
    if m is not None:  # tongue lolling out of the throat, over the lower teeth and down past the lip
        h = 0.16 + 0.7 * 0.34
        sc.chain([m - fw * 0.55 - up * (h * 0.4), m + fw * 0.05 - up * (h - 0.02), m + fw * 0.4 - up * (h + 0.35),
                  m + fw * 0.45 - up * (h + 0.75)], [0.2, 0.21, 0.19, 0.15], "#b0504a", k=0.06)
    rd.mohawk(sc, f, "#e0d8b8", 1.35)
    return f


# ---------------------------------------------------------------- power armour: saw upright before the visor
def pa_chainsaw(sc):
    """Armoured lunatic braced wide in a low sumo crouch, an armoured saw held bolt upright right in front of his
    visor in both gauntlets and revved to a scream, power cable looped back to the reactor pack; helm ducked
    down behind it, blood smeared across the visor band and breastplate, kill tallies on the pauldron."""
    import powerarmour as pa
    A = pa.A
    SUMO = (((-4.0, -1.4, 8.2), (-4.9, -0.6, 4.2), (-0.7, -0.7, 0)), ((4.0, -1.4, 8.2), (4.9, -0.8, 4.1), (0.7, -0.7, 0)))
    with pa.suit(sc, 27, SUMO, drop=3.2, lean=0.22, twist=-0.2, head_turn=0.3, head_tilt=0.3) as f:
        d, u, s = unit(pa.rot(f, (0.3, -0.08, 1.0))), unit(pa.rot(f, (1.0, 0.3, -0.2))), 1.45
        G = f.J["shoulderR"] + pa.rot(f, (1.2, -3.6, -5.2))
        P0 = p0_from_rear(G, d, u)
        wield(f, P0, d, u, s, poleR=(-1, -0.2, -0.6), poleL=(1, -0.2, -0.6))
        pa.finish(sc, f, marks=3)
        saw(sc, P0, d, u, "heavy", s=s, seed=13, blood=0.35, bar=1.67,
            cols=dict(body=A["PLATE_LT"], dark=A["PLATE_DK"], bar=A["WORN"], teeth=A["GUN"], trim=A["ACC"]))
        # the power cable from the saw's tail looped down and back to the reactor pack
        tail = saw_point(P0, d, u, s, -0.6, -1.8)
        pack = f.t(-1.2, 3.2, 19.0)
        sc.chain([tail, tail + pa.rot(f, (-1.6, 0.6, -2.6)), f.t(-3.4, 0.6, 15.0), f.t(-2.8, 2.6, 16.4), pack],
                 [0.26, 0.26, 0.26, 0.26, 0.26], A["GUN"], k=0.08)
        hc = f.J["head"]
        fw = unit(f.hp(0, -1, 0) - hc)
        from oddities import splat
        with sc.detail(0.08):  # blood smeared across the visor and breastplate
            splat(sc, f.hp(-0.6, -4, 0.1), fw, 0.6, "#6a1010", seed=27, density=0.1)
            splat(sc, f.t(-0.8, -6, 21.0), pa.rot(f, (0, -1, 0)), 0.8, "#6a1010", seed=28, density=0.1)
    return f


def nose_down(G, d, u, s, z=3.25, bar=1.0):
    """Pitch the bar direction d (keeping its heading) until the drawn saw's nose touches height z, for a saw
    whose rear grip is at G. Returns (P0, d, u)."""
    d = unit(d)
    h = unit((d[0], d[1], 0.0))
    lo, hi = -1.5, 1.5
    for _ in range(40):
        a = (lo + hi) / 2
        dd = unit(h * np.cos(a) + np.array([0, 0, 1.0]) * np.sin(a))
        P0 = p0_from_rear(G, dd, u)
        tip = saw_point(P0, dd, u, s, 2.6 + 4.8 * bar + 0.5, -0.15)
        if tip[2] > z:
            hi = a
        else:
            lo = a
    return P0, dd, frame(dd, u)[1]


# ---------------------------------------------------------------- cultists: creeping in low
def ct_chainsaw(sc):
    """Masked cultist creeping in on his haunches like a hunting animal, the free hand clawing out low ahead
    of him, a rusted ritual saw held low and forward, its hooked teeth an inch off the chalk circle;
    head cocked over, the blank mask turned up at you. A bone skull is bolted to the housing."""
    import cultists as ct
    C = ct.C
    CREEP = (((-2.6, -3.2, 8.4), (-2.9, 0.2, 4.2), (-0.3, -1, 0.1)), ((2.5, -1.2, 7.0), (2.8, 2.6, 4.1), (0.35, -1, 0.3)))
    f = ct.cultist(sc, 28, CREEP, drop=4.6, lean=0.62, twist=-0.25, head_turn=0.45, head_tilt=-0.45, build="avg")
    s = 1.5
    G = f.J["shoulderR"] + ct.rot(f, (-0.5, -3.4, -5.4))
    d, u = unit(ct.rot(f, (-0.5, -1.0, -0.5))), unit((0.2, 0.2, 1.0))
    P0 = p0_from_rear(G, d, u)
    if saw_point(P0, d, u, s, 7.9, -0.15)[2] < 3.3:
        P0, d, u = nose_down(G, d, u, s)
    wield(f, P0, d, u, s, poleR=(-1, 0.4, -0.2), left=False)
    place_hand(f, L, f.J["shoulderL"] + ct.rot(f, (1.2, -4.6, -4.2)), ct.rot(f, (0.2, -1, -0.3)), (0, 0, -1),
               "open", pole=(1, 0.3, -0.4))
    saw(sc, P0, d, u, "ritual", s=s, seed=17, blood=0.25,
        cols=dict(body=C["ROBE_DK"], dark=C["UNDER"], bar=C["IRON"], teeth=C["BLADE"], trim=C["MASK"]))
    ct.finish(sc, f, flare=0.5)
    return f


# ---------------------------------------------------------------- orcs: ripping it down into the ground
def orc_chainsaw(sc):
    """Orc hunched over a huge, crude saw he is ripping point-first down into the ground in front of him, both
    fists on the handles, shoulders bunched, roaring; chunks of earth heaved up round the bar. Riveted scrap
    housing, a smokestack exhaust and ragged hand-filed teeth."""
    import greenskins as gs
    Gc = gs.G
    seed = 29
    LEGS = (((-3.1, -0.6, 9.2), (-3.8, 0.8, 4.2), (-0.55, -1, 0.1)), ((2.9, -0.2, 9.2), (3.6, 1.2, 4.1), (0.5, -1, 0.1)))
    f = gs.orc_body(sc, seed, LEGS, drop=2.4, lean=0.45, twist=0.25, head_turn=-0.35, head_tilt=-0.35, build="heavy")
    gs.orc_kit(sc, f, plate=True)
    s = 1.85
    d, u = unit(gs.rot(f, (0.05, -0.25, -1.0))), unit(gs.rot(f, (1.0, 0.0, 0.0)))
    G = f.J["shoulderR"] + gs.rot(f, (1.6, -3.0, -3.4))
    P0 = p0_from_rear(G, d, u)
    tip = saw_point(P0, d, u, s, 2.6 + 4.8 + 0.5, -0.15)
    G = G + np.array([0, 0, 2.6 - tip[2]])
    r_ = np.hypot(tip[0], tip[1])
    if r_ > 7.5:
        G[:2] -= tip[:2] * (1 - 7.5 / r_)
    P0 = p0_from_rear(G, d, u)
    tip = saw_point(P0, d, u, s, 2.6 + 4.8 + 0.5, -0.15)
    wield(f, P0, d, u, s, poleR=(-1, 0.3, 0.2), poleL=(1, 0.3, 0.2))
    gs.orc_arms(sc, f)
    saw(sc, P0, d, u, "crude", s=s, seed=19, blood=0.2,
        cols=dict(body=Gc["RUST"], dark=Gc["LEATHER_DK"], bar=Gc["IRON_LT"], teeth=Gc["STEEL"], trim=Gc["OCHRE"]))
    with sc.part("base"):  # earth and broken stone heaved up round the bar
        rng = np.random.default_rng(seed)
        for i in range(7):
            a = rng.uniform(0, 2 * np.pi)
            c = np.array([tip[0] + 1.6 * np.cos(a), tip[1] + 1.3 * np.sin(a), 3.0])
            sc.ellipsoid(c, (rng.uniform(0.5, 0.9), rng.uniform(0.4, 0.7), rng.uniform(0.3, 0.6)), "#5a4a36",
                         axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)), k=0.2, noise=(0.06, 4, 0))
    gs.orc_face(sc, f, hair="mohawk", paint="claw", mouth="roar")
    rd_eyes(sc, f, gs.ORC_EYE)
    return f


# ---------------------------------------------------------------- elves: scorpion guard
def elf_chainsaw(sc):
    """Elven duellist gone wrong, sunk into a long fencer's lunge: an engraved ivory-and-silver saw cocked high
    over her right shoulder like a scorpion's sting, its slim upswept bar arching forward past her head, the left
    hand held out ahead in an elegant guard; helm on, a fixed, too-wide smile and staring eyes."""
    import elfarmy as ea
    E = ea.E
    seed = 30
    LEGS = (((-2.5, 3.4, 8.2), (-2.8, 6.6, 4.3), (-0.3, -1, 0.35)), ((2.4, -4.0, 8.6), (2.7, -4.9, 4.1), (0.25, -1, 0)))
    f = ea.elf(sc, seed, LEGS, drop=2.3, lean=0.2, twist=-0.35, head_turn=0.35, head_tilt=-0.05, female=True)
    s = 1.45
    d, u = unit(ea.rot(f, (0.1, -1.0, 0.1))), unit(ea.rot(f, (0.6, 0.0, 1.0)))
    G = f.J["shoulderR"] + ea.rot(f, (-0.9, 1.4, 4.6))
    P0 = p0_from_rear(G, d, u)
    wield(f, P0, d, u, s, poleR=(-1, 0.3, 0.1), left=False)
    place_hand(f, L, f.J["shoulderL"] + ea.rot(f, (3.0, -4.6, 0.6)), ea.rot(f, (0.4, -1, 0.5)),
               ea.rot(f, (-0.3, 0, -1)), "open", pole=(1, 0.2, -1))
    ea.finish(sc, f, seed, head=None, cloak_="short", arm_kw=dict(scale=False))
    saw(sc, P0, d, u, "elegant", s=s, seed=23, blood=0.0,
        cols=dict(body=E["IVORY"], dark=E["NIGHT_DK"], bar=E["SILVER"], teeth=E["STEEL"], trim=E["NIGHT_LT"],
                  gold=E["GOLD"]))
    ea.helm(sc, f, seed)
    mad_face(sc, f, ea.HAIRS[seed % len(ea.HAIRS)], open_=0.0, look=(0.04, 0.06), iris=ea.EYES[seed % 6],
             up=(0.35, 0.35), width=0.55)
    return f


# ---------------------------------------------------------------- kobolds: towed along by a saw twice his size
def kobold_chainsaw(sc):
    """A kobold hanging on for dear life to a scrap saw far too big for him: the roaring saw lunges ahead and up
    at the hip, dragging him along, his heels skidding and digging furrows, leaning right back with his tail
    whipping out behind, mouth wide open, shrieking (with delight); candle still lit on his cap. The tow runs
    off to the front-left so the saw reads side-on."""
    return yawed(sc, 0.9, _kobold_chainsaw)


def _kobold_chainsaw(sc):
    import kobolds as kb
    K = kb.K
    seed = 31
    SKID = (((-2.3, -3.6, 8.4), (-2.7, -5.8, 4.3), (-0.3, -1, 0.5)), ((2.4, -2.2, 8.8), (2.8, -4.2, 4.2), (0.35, -1, 0.45)))
    kb.kb_base(sc, seed)
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, SKID, drop=2.0, lean=-0.5, twist=0.3, turn=-0.45, tilt=-0.2, build="avg",
                      kit=dict(pouches=2, coil=False), tail_dir=(0.3, 1, 0.1))
        s = 2.3
        d, u = unit(kb.rot(f, (0.25, -1.0, 0.3))), unit(kb.rot(f, (-0.1, 0.1, 1.0)))
        G = f.J["shoulderR"] + kb.rot(f, (1.0, -3.0, -4.4))
        P0 = p0_from_rear(G, d, u)
        wield(f, P0, d, u, s, poleR=(-1, 0.2, -0.6), poleL=(1, 0.2, -0.8))
        kb.uniform(sc, f)
        saw(sc, P0, d, u, "scrap", s=s, seed=29, blood=0.0,
            cols=dict(body=K["BRASS"], dark=K["LEATHER_DK"], bar=K["IRON_LT"], teeth=K["IRON_DK"], trim=K["IRON"]))
        kb.cap(sc, f, "candle", seed=seed, mouth="open")
    with sc.part("base"):  # furrows ploughed by his heels
        for x in (-1.6, 1.6):
            sc.capsule((x * 0.6 - 0.3, -2.0, 3.0), (x * 0.6 + 0.4, 2.5, 3.0), 0.3, 0.2, None, op="s", k=0.05)
            sc.ellipsoid((x * 0.6 - 0.35, -3.3, 3.0), (0.6, 0.5, 0.35), kb.GROUND, k=0.15, noise=(0.05, 4, 0))
    return kb.finish(sc, f)


# ---------------------------------------------------------------- fae: a whirling pirouette
def fmr_chainsaw(sc):
    """A fern-soldier spinning on the toes of one boot like a dancer, the other knee drawn up, a wooden saw of
    carved cedar with a bramble-thorn chain swung out at arm's length in one hand as she whirls, the free arm
    flung up and wide, head thrown back inside her pinecone helm; braid flying. Nature misremembers the
    chainsaw: a living cedar housing wound with vine, a bar of heartwood, and pale thorns for teeth."""
    import fae as fa
    seed = 32
    SPIN = (((-1.3, -0.6, 10.6), (-1.4, -0.4, 5.2), (-0.1, -1, -0.55)), ((2.4, -3.6, 12.4), (0.6, -1.6, 9.0), (-0.3, -0.5, -0.8)))
    f = fa.fern_soldier(sc, seed, SPIN, drop=0.0, lean=-0.1, twist=0.55, head_turn=-0.5, head_tilt=-0.45, lifted=L)
    with sc.part("figure"):
        sc.capsule(f.J["ankleR"] + (0, -0.6, -0.4), (-1.4, -1.6, 3.2), 0.45, 0.4, fa.BARK, k=0.2)  # boot toe-point
    s = 1.45
    d, u = unit(fa.rot(f, (-1.0, -0.55, 0.1))), unit(fa.rot(f, (0.0, 0.3, 1.0)))
    G = f.J["shoulderR"] + fa.rot(f, (-5.4, -1.8, 0.2))
    P0 = p0_from_rear(G, d, u)
    wield(f, P0, d, u, s, poleR=(-0.2, 0.4, -1), left=False)
    place_hand(f, L, f.J["shoulderL"] + fa.rot(f, (3.6, 1.6, 4.6)), fa.rot(f, (0.4, 0.2, 1)), fa.rot(f, (0, -1, 0)),
               "open", pole=(1, 0.3, -0.5))
    saw(sc, P0, d, u, "thorn", s=s, seed=31, blood=0.0,
        cols=dict(body=fa.CEDAR, dark=fa.BARK, bar=fa.CEDAR_DK, teeth=fa.ANTLER, trim=fa.MOSS))
    fa.finish(sc, f, seed, hair=False, fruit=False)
    hp = f.hp
    sc.chain([hp(0, 1.0, -0.3), hp(-0.6, 2.0, -0.6), hp(-1.6, 3.1, -0.5), hp(-2.8, 3.6, -0.2)], [0.5, 0.42, 0.34, 0.2],
             fa.MOSS, k=0.2, noise=(0.05, 7, 0))  # braid whipped out sideways by the spin
    return f


CHAINSAWS = {"lg_chainsaw": lg_chainsaw, "sq_chainsaw": sq_chainsaw, "ma_chainsaw": ma_chainsaw,
             "rd_chainsaw": rd_chainsaw, "pa_chainsaw": pa_chainsaw,
             "ct_chainsaw": ct_chainsaw,
             "orc_chainsaw": orc_chainsaw,
             "elf_chainsaw": elf_chainsaw,
             "kobold_chainsaw": kobold_chainsaw,
             "fmr_chainsaw": fmr_chainsaw}
