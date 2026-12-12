"""Monster parts: animal heads, wings, tails, a quadruped rig and a spider rig.

Frames: a head is built in a local frame (r = right, f = forward/facing, u = up) scaled by `size`, where
size 1 is roughly a human head. Bodies face -Y like the humanoid rig; the base top is at z = 3.
"""
import numpy as np

from scene import unit, perp_frame, shade


class Frame:
    def __init__(self, c, fwd, up, size=1.0):
        self.c = np.asarray(c, float)
        self.f = unit(fwd)
        self.u = unit(np.asarray(up, float) - self.f * self.f.dot(up))
        self.r = np.cross(self.f, self.u)
        self.s = size

    def __call__(self, x, y, z):
        """Local point: x right, y forward, z up (in head units)."""
        return self.c + self.s * (x * self.r + y * self.f + z * self.u)

    def d(self, x, y, z):
        return unit(x * self.r + y * self.f + z * self.u)


def eyes(sc, F, x, y, z, colour, socket=0.13, glow=False):
    """Two painted eyes in shallow sockets, mirrored at +-x."""
    for s in (-1, 1):
        sc.sphere(F(s * x, y + 0.08, z), socket * F.s, None, op="s", k=0.06 * F.s)
        q = sc.surface(F(s * x, y + 3, z), -F.f)
        if q is not None:
            with sc.detail(0.05):
                for o in ((0, 0, 0), (0.04, 0, 0), (-0.04, 0, 0), (0, 0, 0.04), (0, 0, -0.04)):
                    sc.point(q + F.s * (o[0] * F.r + o[2] * F.u), colour, 1.0, mat="glow" if glow else "gloss")


def beast_head(sc, kind, F, skin, dark="#1a1512", eye="#d9a520", horn="#d8ccb0", teeth="#ece4cf",
               snarl=False, glow_eyes=False):
    """Animal head in frame F. kind: wolf, bear, bull, lizard, dragon, rat, skull."""
    s = F.s
    if kind in ("wolf", "rat"):
        long_ = 1.0 if kind == "wolf" else 0.85
        sc.ellipsoid(F(0, 0, 0), (0.85 * s, 1.0 * s, 0.8 * s), skin, axes=(F.r, F.f), k=0.3 * s)
        sc.capsule(F(0, 0.55, -0.12), F(0, 1.95 * long_, -0.35), 0.55 * s, 0.26 * s, skin, k=0.3 * s)
        sc.capsule(F(-0.3, 0.55, 0.35), F(0.3, 0.55, 0.35), 0.2 * s, None, skin, k=0.25 * s)    # brow
        sc.ellipsoid(F(0, 2.0 * long_, -0.28), (0.2 * s, 0.16 * s, 0.15 * s), dark, axes=(F.r, F.f), k=0.06 * s,
                     sharp=1.0, mat="gloss")                                                         # nose
        jaw_drop = 0.35 if snarl else 0.0
        sc.capsule(F(0, 0.45, -0.55), F(0, 1.75 * long_, -0.62 - jaw_drop), 0.36 * s, 0.2 * s, skin, k=0.2 * s)
        if kind == "wolf":
            for x in (-1, 1):
                sc.ellipsoid(F(x * 0.62, 0.05, -0.35), (0.42 * s, 0.6 * s, 0.55 * s), skin, axes=(F.r, F.f), k=0.3 * s)
                sc.capsule(F(x * 0.42, -0.15, 0.6), F(x * 0.62, -0.35, 1.45), 0.3 * s, 0.04 * s, skin, k=0.15 * s)
        else:
            for x in (-1, 1):
                sc.ellipsoid(F(x * 0.62, -0.2, 0.65), (0.5 * s, 0.12 * s, 0.5 * s), shade(skin, 1.15),
                             axes=(F.r, F.f), k=0.12 * s)                                            # round ears
        if snarl:
            for x in (-0.24, 0.24):
                sc.capsule(F(x, 1.62 * long_, -0.42), F(x, 1.64 * long_, -0.68), 0.06 * s, 0.015 * s, teeth,
                           k=0.03 * s, sharp=1.0)
                sc.capsule(F(x * 0.9, 1.45 * long_, -0.88), F(x * 0.9, 1.47 * long_, -0.62), 0.05 * s, 0.015 * s,
                           teeth, k=0.03 * s, sharp=1.0)
        eyes(sc, F, 0.4, 0.78, 0.2, eye, glow=glow_eyes)
    elif kind == "bear":
        sc.ellipsoid(F(0, 0, 0), (1.0 * s, 1.0 * s, 0.92 * s), skin, axes=(F.r, F.f), k=0.3 * s)
        sc.capsule(F(0, 0.6, -0.2), F(0, 1.45, -0.32), 0.6 * s, 0.42 * s, skin, k=0.3 * s)
        sc.ellipsoid(F(0, 1.75, -0.22), (0.24 * s, 0.17 * s, 0.17 * s), dark, axes=(F.r, F.f), k=0.06 * s,
                     sharp=1.0, mat="gloss")
        sc.capsule(F(0, 0.5, -0.6), F(0, 1.3, -0.62), 0.38 * s, 0.3 * s, skin, k=0.2 * s)
        for x in (-1, 1):
            sc.sphere(F(x * 0.72, -0.2, 0.78), 0.3 * s, skin, k=0.15 * s)
        for x in (-1, 1):  # heavy brow ridge over a glossy eye that stands proud of the fur, with a catchlight
            ec = F(x * 0.44, 0.8, 0.16)
            sc.capsule(F(x * 0.66, 0.66, 0.4), F(x * 0.2, 0.86, 0.42), 0.17 * s, 0.12 * s, skin, k=0.12 * s)
            out = F.d(x * 0.55, 1.0, 0.05)
            with sc.detail(0.04):  # fine samples, or the small eye paints as ragged flecks
                sc.sphere(ec, 0.15 * s, eye, k=0.03 * s, sharp=1.0,
                          mat="glow" if glow_eyes else "gloss")
                sc.sphere(ec + out * 0.11 * s, 0.06 * s, dark, k=0.01 * s, sharp=1.0, mat="gloss")  # pupil
            q = sc.surface(ec + F.u * 0.07 * s + out * 3, -out)
            if q is not None:
                with sc.detail(0.04):
                    sc.point(q, "#fff4ec", 1.0, mat="gloss")  # catchlight
    elif kind == "bull":
        sc.ellipsoid(F(0, 0, 0.05), (0.95 * s, 1.0 * s, 0.95 * s), skin, axes=(F.r, F.f), k=0.3 * s)
        sc.ellipsoid(F(0, 1.05, -0.55), (0.62 * s, 0.75 * s, 0.6 * s), skin, axes=(F.r, F.f), k=0.35 * s)
        sc.ellipsoid(F(0, 1.55, -0.6), (0.55 * s, 0.32 * s, 0.45 * s), shade(skin, 0.7), axes=(F.r, F.f), k=0.2 * s)
        for x in (-1, 1):
            sc.sphere(F(x * 0.2, 1.85, -0.55), 0.1 * s, None, op="s", k=0.04 * s)                  # nostrils
            sc.chain([F(x * 0.7, -0.05, 0.55), F(x * 1.45, 0.05, 0.75), F(x * 1.95, 0.3, 1.35), F(x * 1.85, 0.6, 1.95)],
                     [0.32 * s, 0.24 * s, 0.14 * s, 0.04 * s], horn, k=0.08 * s, sharp=0.97, mat="satin")
            sc.ellipsoid(F(x * 1.0, -0.15, 0.2), (0.45 * s, 0.15 * s, 0.22 * s), skin, axes=(F.r, F.f), k=0.15 * s)
        sc.torus(F(0, 1.75, -0.95), F.r, 0.22 * s, 0.05 * s, colour="#c9a227", k=0.02 * s, sharp=1.0, mat="metal")
        sc.capsule(F(-0.45, 0.55, 0.4), F(0.45, 0.55, 0.4), 0.22 * s, None, skin, k=0.25 * s)
        eyes(sc, F, 0.5, 0.72, 0.15, eye, glow=glow_eyes)
    elif kind in ("lizard", "dragon"):
        sc.ellipsoid(F(0, 0, 0), (0.75 * s, 1.0 * s, 0.65 * s), skin, axes=(F.r, F.f), k=0.3 * s)
        sc.ellipsoid(F(0, 1.35, -0.18), (0.48 * s, 1.15 * s, 0.32 * s), skin, axes=(F.r, F.f), k=0.35 * s)  # snout
        jaw = -0.6 if snarl else -0.42
        sc.ellipsoid(F(0, 1.2, jaw), (0.42 * s, 1.05 * s, 0.2 * s), skin, axes=(F.r, F.f), k=0.25 * s)
        for x in (-1, 1):
            sc.capsule(F(x * 0.42, 0.35, 0.35), F(x * 0.33, 1.0, 0.18), 0.17 * s, 0.08 * s, skin, k=0.15 * s)  # brow
            sc.sphere(F(x * 0.18, 2.4, -0.1), 0.06 * s, None, op="s", k=0.03 * s)
            if kind == "dragon":
                sc.chain([F(x * 0.42, -0.35, 0.4), F(x * 0.62, -1.3, 0.75), F(x * 0.7, -2.0, 1.35)],
                         [0.22 * s, 0.13 * s, 0.03 * s], horn, k=0.08 * s, sharp=0.97, mat="satin")
                sc.capsule(F(x * 0.7, -0.3, -0.2), F(x * 1.2, -0.9, -0.1), 0.12 * s, 0.02 * s, horn, k=0.06 * s)
        if snarl:
            for y in np.linspace(0.7, 2.0, 6):
                for x in (-1, 1):
                    sc.capsule(F(x * 0.3 * (1.2 - y / 2.6), y, -0.32), F(x * 0.3 * (1.2 - y / 2.6), y, -0.5),
                               0.045 * s, 0.01 * s, teeth, k=0.02 * s, sharp=1.0)
        if kind == "dragon":
            for i, y in enumerate((-0.1, -0.55, -1.0)):
                sc.capsule(F(0, y, 0.55 - 0.05 * i), F(0, y - 0.25, 0.95 - 0.1 * i), 0.1 * s, 0.02 * s, horn,
                           k=0.05 * s)
        eyes(sc, F, 0.42, 0.85, 0.18, eye, socket=0.12, glow=glow_eyes)
    elif kind == "skull":
        sc.ellipsoid(F(0, -0.05, 0.2), (0.82 * s, 1.0 * s, 0.9 * s), skin, axes=(F.r, F.f), k=0.2 * s)
        sc.ellipsoid(F(0, 0.55, -0.45), (0.6 * s, 0.5 * s, 0.5 * s), skin, axes=(F.r, F.f), k=0.25 * s)
        for x in (-1, 1):
            sc.sphere(F(x * 0.35, 0.95, 0.05), 0.27 * s, None, op="s", k=0.06 * s)                # eye sockets
            sc.sphere(F(x * 0.6, 0.45, -0.25), 0.2 * s, skin, k=0.12 * s)                         # cheekbones
            sc.point(F(x * 0.35, 0.75, 0.05), dark, 1.0)
        sc.ellipsoid(F(0, 1.0, -0.35), (0.1 * s, 0.1 * s, 0.17 * s), None, op="s", k=0.04 * s)   # nasal
        sc.capsule(F(-0.42, 0.3, -0.95), F(0.42, 0.3, -0.95), 0.18 * s, None, skin, k=0.2 * s)  # jaw
        sc.capsule(F(-0.4, 0.62, -0.78), F(0.4, 0.62, -0.78), 0.11 * s, None, teeth, k=0.05 * s)  # teeth
        sc.capsule(F(-0.4, 0.82, -0.78), F(0.4, 0.82, -0.78), 0.03 * s, None, None, op="s", k=0.01 * s)


def wing(sc, root, out, up, back, span, colour, bone, folded=0.0, scallop=True):
    """Bat/dragon wing from `root`. out = lateral direction, back = toward the tail. `folded` 0..1 closes it."""
    out, up, back = unit(out), unit(up), unit(back)
    arm = root + span * (0.35 * out + 0.25 * up - 0.05 * back)
    wrist = arm + span * ((0.3 - 0.15 * folded) * out + (0.18 + 0.2 * folded) * up + 0.05 * back)
    sc.chain([root, arm, wrist], [0.28 * span / 6, 0.2 * span / 6, 0.15 * span / 6], bone, k=0.1, sharp=0.95)
    tips = []
    for i, (a, l) in enumerate(((0.15, 0.95), (0.6, 0.85), (1.1, 0.7), (1.6, 0.55))):
        d = unit(np.cos(a) * (out * (1 - 0.6 * folded) + up * 0.35) + np.sin(a) * back)
        tip = wrist + d * span * l * (1 - 0.35 * folded)
        sc.capsule(wrist, tip, 0.1 * span / 6, 0.02 * span / 6, bone, k=0.05, sharp=0.95)
        tips.append(tip)
    tips.append(root + back * span * 0.35 - up * span * 0.05)  # trailing edge meets the body
    prev = arm
    for i, (t1, t2) in enumerate(zip(tips[:-1], tips[1:])):
        u = unit(t1 - wrist)
        v = t2 - wrist
        n = unit(np.cross(u, v))
        v = np.cross(n, u)
        c = wrist  # a sector of a disc centred on the wrist, reaching just to the fingertips
        R = max(np.linalg.norm(t1 - wrist), np.linalg.norm(t2 - wrist)) / 0.9
        side1 = unit(np.cross(n, unit(t1 - wrist)))   # in-plane, toward t2
        side2 = unit(np.cross(unit(t2 - wrist), n))   # in-plane, toward t1
        sc.ellipsoid(c, (R, R * 0.9, 0.05 * span / 6 + 0.05), colour, axes=(u, v), k=0.05, sharp=0.9,
                     clip=(-side1, wrist), clip2=(-side2, wrist), clipk=0.05)
        if scallop and i < len(tips) - 2:  # not the panel that meets the body: its cutter would bite the body
            mid = (t1 + t2) / 2
            ch = np.linalg.norm(t2 - t1)  # bite the trailing edge between the tips; the cutter clears both tips
            th = 0.05 * span / 6 + 0.05  # a flat disc cutter in the wing plane: it can't bite the body or tail
            sc.ellipsoid(mid + unit(mid - wrist) * ch * 0.7, (ch * 0.8, ch * 0.8, max(0.35, 2.5 * th)), None,
                         axes=(u, v), op="s", k=0.05)
        prev = t2
    return tips


def tail(sc, start, direction, length, r0, colour, droop=0.3, curl=0.4, side=0.0, n=7, tip=None):
    """Tapered tail drooping down (droop) and sweeping round sideways in a real curve (curl ~ radians of turn;
    negative curls the other way). side adds a straight sideways lean."""
    d = unit(direction)
    n = max(n, 10)
    dh = np.array([d[0], d[1], 0.0])
    hl = np.linalg.norm(dh)
    dh = dh / hl if hl > 1e-6 else np.array([0.0, 1.0, 0.0])
    pts, radii = [], []
    q = np.zeros(3)
    ds = length / (n - 1)
    for i in range(n):
        t = i / (n - 1)
        if i:
            a = curl * 1.5 * (t - 0.5 / (n - 1)) ** 1.3  # heading turns more towards the tip
            h = np.array([dh[0] * np.cos(a) - dh[1] * np.sin(a), dh[0] * np.sin(a) + dh[1] * np.cos(a), 0.0])
            q = q + h * hl * ds
        p = np.asarray(start, float) + q + np.array([side * length * t * t, 0, d[2] * length * t - droop * length * t * t])
        pts.append(np.array([p[0], p[1], max(p[2], 3.3)]))
        radii.append(max(r0 * (1 - 0.88 * t), 0.14))  # thinner than ~0.1 mm vanishes in meshing
    sc.chain(pts, radii, colour, k=0.15)
    if tip == "spade":
        a, b = pts[-2], pts[-1]
        dd = unit(b - a)
        sc.octa(b + dd * r0 * 0.9, r0 * 1.6, 1.0, colour, k=0.05)
    return pts


def quadruped(sc, L, H, girth, skin, belly=None, head=None, head_size=1.2, leg_r=0.55, paw="#2a2420",
              tail_len=None, tail_r=None, stride=0.0, neck_up=0.35, head_kw=None, claws="#d8ccb0", spine=None):
    """Four-legged rig facing -Y. L = shoulder-to-hip length, H = shoulder height above the base top.
    stride swings the legs (walking pose). Returns joints."""
    J = {}
    gz = 3.0
    S = np.array([0.0, -L / 2, gz + H])
    Hp = np.array([0.0, L / 2, gz + H * 0.95])
    J["shoulder"], J["hip"] = S, Hp
    belly = belly or skin
    sc.ellipsoid(S + (0, 0.25 * girth, -0.1 * girth), (girth * 0.85, girth * 1.05, girth * 1.05), skin, k=0.6)
    sc.ellipsoid((S + Hp) / 2 + (0, 0, -0.15 * girth), (girth * 0.78, L * 0.5, girth * 0.82), belly, k=0.8)
    sc.ellipsoid(Hp + (0, -0.1 * girth, 0), (girth * 0.78, girth * 0.95, girth * 0.88), skin, k=0.6)
    for x in (-1, 1):  # shoulder blades, haunches
        sc.ellipsoid(S + (x * girth * 0.55, 0.15 * girth, 0.25 * girth), (girth * 0.35, girth * 0.6, girth * 0.7), skin, k=0.5)
        sc.ellipsoid(Hp + (x * girth * 0.5, 0.1 * girth, -0.1 * girth), (girth * 0.42, girth * 0.75, girth * 0.8), skin, k=0.5)
    # neck and head
    nt = S + np.array([0, -girth * 0.9, girth * (0.4 + neck_up)])
    sc.capsule(S + (0, 0, 0.2 * girth), nt, girth * 0.62, girth * 0.45, skin, k=0.5)
    J["neck"] = nt
    hf = unit((0, -1, -0.35 + neck_up * 0.3))
    hc = nt + hf * head_size * 0.6 + np.array([0, 0, girth * 0.15])
    J["head"] = hc
    if head:
        beast_head(sc, head, Frame(hc, hf, (0, 0, 1), head_size), skin, **(head_kw or {}))
    # legs
    for x in (-1, 1):
        for front in (True, False):
            sw = stride * (1 if (x > 0) == front else -1)
            top = (S if front else Hp) + np.array([x * girth * 0.55, 0, -girth * 0.35])
            foot = np.array([x * girth * 0.62, top[1] + sw - (0.2 if front else -0.1) * girth, gz])
            if front:
                elbow = np.array([x * girth * 0.6, top[1] + 0.25 * girth + sw * 0.3, gz + H * 0.48])
                wrist = np.array([x * girth * 0.62, foot[1] + 0.05, gz + H * 0.13])
                sc.capsule(top, elbow, leg_r * 1.25, leg_r, skin, k=0.4)
                sc.capsule(elbow, wrist, leg_r, leg_r * 0.72, skin, k=0.3)
                end = wrist
            else:
                knee = np.array([x * girth * 0.62, top[1] - 0.45 * girth + sw * 0.4, gz + H * 0.55])
                hock = np.array([x * girth * 0.62, foot[1] + 0.55 * girth, gz + H * 0.28])
                sc.capsule(top, knee, leg_r * 1.5, leg_r * 0.95, skin, k=0.45)
                sc.capsule(knee, hock, leg_r * 0.9, leg_r * 0.62, skin, k=0.3)
                sc.capsule(hock, foot + (0, 0.1, 0.35), leg_r * 0.62, leg_r * 0.62, skin, k=0.25)
                end = hock
            pc = foot + np.array([0, -0.25 * leg_r, leg_r * 0.55])
            sc.ellipsoid(pc, (leg_r * 0.95, leg_r * 1.25, leg_r * 0.6), skin, k=0.25)
            for i, tx in enumerate((-0.55, -0.18, 0.18, 0.55)):  # toes with claws
                tp = pc + np.array([tx * leg_r * 1.1, -leg_r * (1.0 - 0.25 * abs(tx)), -0.1 * leg_r])
                sc.sphere(tp, leg_r * 0.32, skin, k=0.15)
                sc.capsule(tp + (0, -leg_r * 0.2, 0), tp + (0, -leg_r * 0.6, -leg_r * 0.25), leg_r * 0.12,
                           leg_r * 0.02, claws, k=0.04, sharp=1.0, mat="satin")
            J[("f" if front else "r") + ("L" if x > 0 else "R")] = end
    if tail_len:
        tail(sc, Hp + (0, girth * 0.7, 0.1 * girth), (0, 1, 0.35), tail_len, tail_r or girth * 0.3, skin,
             droop=0.25, curl=0.6)
    if spine:  # dorsal spikes
        for t in np.linspace(0.05, 0.95, 8):
            p = S + (Hp - S) * t + np.array([0, 0, girth * 0.95])
            sc.capsule(p, p + np.array([0, 0.25 * girth, girth * 0.55 * (1 - abs(t - 0.4))]), girth * 0.13, 0.02,
                       spine, k=0.08, sharp=0.97)
    return J


def spider(sc, size, body, accent, eye="#c0202a", leg=None, raise_front=0.0):
    """Giant spider facing -Y, legs splayed over the base."""
    leg = leg or body
    gz = 3.0
    ceph = np.array([0, -size * 0.55, gz + size * 0.55 + raise_front * 0.5])
    abd = np.array([0, size * 0.75, gz + size * 0.75])
    sc.ellipsoid(ceph, (size * 0.5, size * 0.6, size * 0.38), body, k=0.3)
    sc.ellipsoid(abd, (size * 0.75, size * 0.95, size * 0.68), body, k=0.4)
    sc.ellipsoid(abd + (0, 0.1 * size, 0.6 * size), (size * 0.35, size * 0.55, size * 0.12), accent, k=0.2)  # marking
    for i in range(4):
        ang = np.radians(-55 + i * 33)
        for x in (-1, 1):
            root = ceph + np.array([x * size * 0.38, (i - 1.5) * size * 0.16, 0])
            dirn = np.array([x * np.cos(ang), np.sin(ang) * 0.9, 0])
            lift = raise_front if i == 0 else 0.0
            knee = root + dirn * size * 0.75 + np.array([0, 0, size * (0.75 + lift)])
            tip = root + dirn * size * 1.85 + np.array([0, -lift * size * 0.6, 0])
            tip[2] = gz + 0.1 + lift * size * 0.9
            mid = knee + (tip - knee) * 0.45 + np.array([0, 0, size * 0.1])
            sc.chain([root, knee, mid, tip], [size * 0.1, size * 0.085, size * 0.06, size * 0.025], leg, k=0.08)
    for x in (-1, 1):  # fangs
        b = ceph + np.array([x * size * 0.14, -size * 0.55, -size * 0.05])
        sc.chain([b, b + np.array([0, -size * 0.12, -size * 0.2]), b + np.array([x * -0.03, -size * 0.05, -size * 0.36])],
                 [size * 0.09, size * 0.05, size * 0.01], accent, k=0.05)
    for (x, y, z, r) in ((0.12, -0.55, 0.2, 0.07), (0.25, -0.5, 0.17, 0.05), (0.07, -0.58, 0.08, 0.04), (0.2, -0.53, 0.06, 0.035)):
        for s in (-1, 1):
            q = ceph + np.array([s * x * size, y * size, z * size])
            sc.sphere(q, r * size, eye, k=0.02, sharp=1.0, mat="glow")
    return {"head": ceph}
