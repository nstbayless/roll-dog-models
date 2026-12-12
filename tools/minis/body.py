"""Humanoid builder for ~28mm heroic minis. Figure faces -Y, its right side is -X, base top at z=3."""
import numpy as np

from scene import unit, perp_frame, shade

R, L = "R", "L"


def dense(d):
    """Method decorator: everything the method adds gets mesh density factor d.
    Only for small, important areas (face, hands); see the warning on Scene.dense."""
    def wrap(fn):
        def inner(self, *a, **kw):
            with self.sc.dense(d):
                return fn(self, *a, **kw)
        inner.__name__ = fn.__name__
        return inner
    return wrap


def sgn(side):
    return -1.0 if side == R else 1.0


class Figure:
    def __init__(self, sc, skin, build="avg", female=False, elf=False, lean=0.0, age="adult",
                 head_turn=0.0, head_tilt=0.0, nose=1.0, lips="#000000", drop=0.0, eye="#2a1c14", twist=0.0):
        self.eye = eye
        self.twist = twist  # torso yaw (radians, same sense as head_turn), ramping in from hips to shoulders
        self.drop = drop  # lowers the whole torso (for bent-knee poses)
        self.sc, self.skin = sc, skin
        sc.material("skin", skin)
        self.w = {"slim": 0.88, "avg": 1.0, "muscular": 1.14, "heavy": 1.22}[build]
        self.m = {"slim": 0.88, "avg": 1.0, "muscular": 1.25, "heavy": 1.32}[build]
        self.female, self.elf, self.lean, self.age = female, elf, lean, age
        self.turn, self.tilt, self.nose = head_turn, head_tilt, nose
        self.lips = lips if lips != "#000000" else shade(skin, 0.78)
        if female:
            self.w *= 0.92
        self.J = {}
        self.J["pelvis"] = self.t(0, 0.1, 16.9)
        self.J["chest"] = self.t(0, 0.2, 22.2)
        self.J["neck"] = self.t(0, 0.3, 24.4)
        self.J["head"] = self.t(0, -0.05, 27.6)
        for s in (R, L):
            self.J["shoulder" + s] = self.t(sgn(s) * 2.95 * self.w, 0.25, 23.9)
            self.J["hip" + s] = self.t(sgn(s) * 1.2 * (1.06 if female else 1.0) * self.w, 0.1, 16.3)

    def t(self, x, y, z):
        """Apply torso twist (about Z, growing from the hips up to the shoulders) and forward lean (positive =
        lean forward, toward -Y) to torso points."""
        if self.twist:
            a = self.twist * float(np.clip((z - 16.3) / 7.6, 0.0, 1.0))
            c, s_ = np.cos(a), np.sin(a)
            x, y = x * c - y * s_, x * s_ + y * c
        return np.array([x, y - self.lean * (z - 16.5), z - self.drop])

    def hp(self, x, y, z):
        """Point in head space (relative to head centre), with turn (about Z) and tilt (nod)."""
        c, s = np.cos(self.turn + self.twist), np.sin(self.turn + self.twist)
        ct, st = np.cos(self.tilt), np.sin(self.tilt)
        y, z = y * ct - z * st, y * st + z * ct
        x, y = x * c - y * s, x * s + y * c
        return self.J["head"] + np.array([x, y, z])

    # ---------------- torso ----------------
    def torso(self, colour=None, chest=True):
        sc, sk, w, m = self.sc, colour or self.skin, self.w, self.m
        J = self.J
        sc.ellipsoid(J["pelvis"] + [0, 0, 0.2], (2.0 * w * (1.08 if self.female else 1), 1.45, 1.5), sk, sharp=0.8, k=0.6)
        sc.ellipsoid(self.t(0, 0.05, 19.4), (1.75 * w, 1.3, 2.0), sk, sharp=0.8, k=0.8)
        sc.ellipsoid(J["chest"], (2.4 * w, 1.55 * min(m, 1.12), 2.1), sk, sharp=0.8, k=0.8)
        if chest and m > 1.1:  # pecs + abs
            for s in (-1, 1):  # pecs: flat plates wrapping the ribcage, outer edge swept back toward the armpit
                a_ = s * 0.42
                sc.ellipsoid(self.t(s * 0.95 * w, -0.95, 22.75), (1.02 * w, 0.5, 0.78), sk,
                             axes=((np.cos(a_), np.sin(a_), 0), (-np.sin(a_), np.cos(a_), 0)), sharp=0.8, k=0.45)
            for row, z in enumerate((20.9, 19.9, 18.9)):
                for s in (-1, 1):
                    sc.ellipsoid(self.t(s * 0.48, -1.2 + 0.05 * row, z), (0.42, 0.25, 0.4), sk, sharp=0.8, k=0.25)
        elif chest and self.female:
            # one soft, low-relief form blended into the ribcage (never two separate globes): reads as anatomy
            # under clothing rather than as stuck-on spheres. Keep it modest.
            sc.ellipsoid(self.t(0, -0.5, 21.75), (1.7 * w, 1.2, 0.95), sk, sharp=0.8, k=0.9)
        for s in (R, L):  # trapezius
            sc.capsule(self.t(sgn(s) * 0.7, 0.45, 24.6), J["shoulder" + s] + [0, 0.1, 0.3], 0.72 * min(m, 1.2), 0.62,
                       sk, sharp=0.8, k=0.5)
        for s in (-1, 1):  # shoulder blades
            sc.ellipsoid(self.t(s * 1.15 * w, 1.35, 22.6), (0.95 * w, 0.45, 1.25), sk, sharp=0.8, k=0.5)
            if m > 1.1:  # lats: the V from armpit to waist
                sc.ellipsoid(self.t(s * 1.5 * w, 0.75, 21.0), (0.7, 2.0, 0.8), sk, axes=((1, 0, 0), (0, 0, 1)),
                             sharp=0.8, k=0.7)
        sc.capsule(self.t(0, 1.95 + 0.1 * m, 23.4), self.t(0, 1.45, 18.0), 0.22, None, None, op="s", k=0.35)  # spine
        nm = 0.72 * (1.25 if m > 1.1 else 1.0) * (0.9 if self.female else 1)
        sc.capsule(J["neck"], self.hp(0, 0.25, -1.35), nm, nm * 0.92, sk, sharp=0.8, k=0.45)

    # ---------------- head ----------------
    @dense(2.0)
    def head(self, ears=True):
        sc, sk, hp = self.sc, self.skin, self.hp
        f, e = self.female, self.elf
        jaw_w = 1.0 if not (f or e) else 0.9
        sc.ellipsoid(hp(0, 0.15, 0.25), (1.42, 1.68, 1.75), sk, sharp=0.8, k=0.3)          # cranium
        sc.ellipsoid(hp(0, -0.55, -0.95), (1.08 * jaw_w, 1.08, 0.95), sk, sharp=0.8, k=0.5)  # jaw
        sc.sphere(hp(0, -1.18, -1.55), 0.46 * jaw_w, sk, sharp=0.8, k=0.35)                  # chin
        sc.capsule(hp(-0.72, -1.35, 0.35), hp(0.72, -1.35, 0.35), 0.27 if not f else 0.22, None, sk, sharp=0.8, k=0.25)
        for s in (-1, 1):
            sc.sphere(hp(s * 0.82, -0.98, -0.2), 0.34, sk, sharp=0.8, k=0.3)                 # cheekbones
        nw = self.nose
        sc.capsule(hp(0, -1.48, 0.15), hp(0, -1.9, -0.55), 0.15, 0.22 * nw, sk, sharp=0.8, k=0.12)
        sc.ellipsoid(hp(0, -1.74, -0.62), (0.27 * nw, 0.2, 0.15), sk, sharp=0.8, k=0.12)     # nostrils
        # lips sit on the jaw's front (y ~ -1.63), not inside it
        lw = 0.3 if f else 0.33
        lt = 0.105 if f else 0.09
        sc.capsule(hp(-lw, -1.6, -0.93), hp(lw, -1.6, -0.93), lt, lt * 0.6, self.lips, sharp=0.9, k=0.14)   # upper lip
        sc.capsule(hp(-lw * 0.75, -1.57, -1.1), hp(lw * 0.75, -1.57, -1.1), lt * 1.1, lt * 0.8, self.lips,
                   sharp=0.9, k=0.14)                                                                       # lower lip
        sc.capsule(hp(-lw * 0.95, -1.74, -1.015), hp(lw * 0.95, -1.74, -1.015), 0.05, None, None, op="s", k=0.04)  # mouth line
        for s in (-1, 1):
            for x in (0.0, 0.25, 0.5, 0.8):
                q = sc.surface(hp(s * lw * x, -3.0, -1.015), (self.hp(0, 1, 0) - self.J["head"]))
                if q is not None:
                    sc.point(q, shade(self.lips, 0.55), 1.0)
            sc.sphere(hp(s * 1.0 * jaw_w, -0.05, -0.85), 0.3 * jaw_w, sk, sharp=0.8, k=0.5)                # jaw angle
            sc.capsule(hp(s * 0.9, -0.9, -0.15), hp(s * 1.3, -0.25, -0.05), 0.13, 0.1, sk, sharp=0.8, k=0.35)  # cheek arch
        if ears:
            for s in (-1, 1):
                if e:
                    sc.ellipsoid(hp(s * 1.45, -0.1, -0.15), (0.24, 0.4, 0.55), sk, sharp=0.8, k=0.2)
                    sc.capsule(hp(s * 1.5, -0.05, -0.05), hp(s * 2.75, 0.45, 0.6), 0.34, 0.05, sk, sharp=0.8, k=0.2)
                else:
                    sc.ellipsoid(hp(s * 1.42, 0.05, -0.15), (0.22, 0.38, 0.58), sk, sharp=0.8, k=0.2)
        for s in (-1, 1):  # shallow sockets; eyes are painted: sclera either side of a dark iris
            sc.sphere(hp(s * 0.52, -1.62, 0.0), 0.24, None, op="s", k=0.12)
        fwd = self.hp(0, -1, 0) - self.J["head"]
        for s in (-1, 1):  # painted almond eye, points projected onto the socket surface
            def at(dx, dz, colour):
                q = sc.surface(hp(s * 0.52 + dx, -3.5, dz), fwd * -1)
                if q is not None:
                    sc.point(q, colour, 1.0)
            for dx, dz in ((0, 0), (0.06, 0), (-0.06, 0), (0, 0.05), (0, -0.05)):
                at(dx, dz, self.eye)  # iris
            for dx in (-0.21, -0.15, 0.15, 0.21):
                at(dx, 0.0, "#e6ddcd")  # sclera either side
            for dx in (-0.12, 0.0, 0.12):
                for dz in (-0.14, 0.14):
                    at(dx, dz, sk)  # lids keep the almond shape tight

    @dense(2.0)
    def brows(self, colour, bushy=1.0):
        for s in (-1, 1):
            self.sc.capsule(self.hp(s * 0.2, -1.55, 0.5), self.hp(s * 0.95, -1.35, 0.55 + 0.1 * bushy), 0.13 * bushy,
                            0.1 * bushy, colour, sharp=0.97, k=0.08)

    def hair(self, style, colour, length=1.0):
        self.sc.material("satin", colour)
        with self.sc.detail(0.15):  # fine samples keep the hairline crisp
            self._hair(style, colour, length)

    def _hair(self, style, colour, length=1.0):
        sc, hp = self.sc, self.hp
        strands = (0.06, 9.0, 1)
        if style in ("short", "long", "ponytail", "braid", "bun"):
            n = unit(self.hp(0, -0.75, -0.66) - self.J["head"])
            sc.ellipsoid(hp(0, 0.28, 0.4), (1.58, 1.82, 1.82), colour, sharp=0.97, k=0.15, noise=strands,
                         clip=(n, hp(0, -0.6, 0.55)), clip2=((0, 0, -1), hp(0, 0, -0.9 if style == "short" else -1.2)),
                         clipk=0.15)
        if style == "long":
            sc.chain([hp(0, 1.2, -0.2), hp(0, 1.75, -2.6), hp(0, 1.95, -5.2 * length)], [1.5, 1.35, 0.9], colour,
                     k=0.4, noise=strands, sharp=0.97)
            for s in (-1, 1):
                sc.chain([hp(s * 1.2, 0.75, 0.1), hp(s * 1.5, 0.95, -1.8), hp(s * 1.65, 1.2, -3.6 * length)],
                         [0.55, 0.55, 0.35], colour, k=0.3, noise=strands, sharp=0.97)
        if style == "ponytail":  # high ponytail with a tie
            sc.chain([hp(0, 1.1, 1.6), hp(0, 2.3, 1.4), hp(0, 3.0, -0.6), hp(0, 3.2, -3.6 * length)],
                     [0.5, 0.55, 0.5, 0.15], colour, k=0.3, noise=strands, sharp=0.97)
            sc.torus(hp(0, 1.75, 1.55), unit(self.hp(0, 1, -0.15) - self.J["head"]), 0.48, 0.13, colour="#8e939b",
                     sharp=1.0, k=0.05)
        if style == "bun":
            sc.sphere(hp(0, 1.5, 1.4), 0.85, colour, k=0.3, noise=strands, sharp=0.97)
        if style == "braid":  # single braid over the left shoulder
            pts = [hp(1.1, 0.9, -0.6), hp(1.9, 0.2, -2.2), hp(2.2, -0.6, -4.0), hp(2.1, -0.9, -6.0 * length)]
            for i in range(len(pts) - 1):
                for t in np.linspace(0, 1, 4, endpoint=False):
                    p = pts[i] + (pts[i + 1] - pts[i]) * t
                    sc.sphere(p, 0.42 - 0.04 * i, colour, k=0.12, sharp=0.97)
        if style == "topknot":
            sc.ellipsoid(hp(0, 0.6, 1.95), (0.55, 0.55, 0.6), colour, k=0.2, noise=strands, sharp=0.97)

    @dense(1.4)
    def beard(self, style, colour, length=1.0):
        sc, hp = self.sc, self.hp
        strands = (0.07, 9.0, 1)
        if style == "long":
            sc.chain([hp(0, -1.3, -1.6), hp(0, -1.8, -2.6), hp(0, -2.05, -4.3 * length), hp(0, -2.0, -6.4 * length)],
                     [0.95, 1.15, 0.95, 0.25], colour, k=0.45, noise=strands, sharp=0.97)
        if style in ("long", "full", "short"):
            for s in (-1, 1):  # jawline, kept below the cheekbones
                sc.capsule(hp(s * 1.3, 0.1, -0.75), hp(s * 0.7, -1.15, -1.6), 0.36, 0.5, colour, k=0.3,
                           noise=strands, sharp=0.97)
            sc.ellipsoid(hp(0, -1.05, -1.6), (0.95, 0.7, 0.62 if style == "short" else 0.75), colour, k=0.3,
                         noise=strands, sharp=0.97)
        if style == "full":
            sc.ellipsoid(hp(0, -1.25, -2.15), (0.85, 0.7, 1.0), colour, k=0.35, noise=strands, sharp=0.97)
        if style == "braided":
            sc.ellipsoid(hp(0, -1.0, -1.45), (0.95, 0.75, 0.9), colour, k=0.3, noise=strands, sharp=0.97)
            for s in (-1, 1):
                sc.capsule(hp(s * 1.25, -0.2, -0.35), hp(s * 0.65, -1.2, -1.55), 0.45, 0.55, colour, k=0.3, sharp=0.97)
            for i, z in enumerate(np.linspace(-2.2, -4.6 * length, 5)):
                sc.sphere(hp(0, -1.35 - 0.1 * i, z), 0.42 - 0.04 * i, colour, k=0.12, sharp=0.97)
            sc.torus(hp(0, -1.7, -4.2 * length), (0, 0, 1), 0.38, 0.1, colour="#b8962e", sharp=1.0, k=0.05)
        if style in ("long", "full", "short", "moustache", "braided"):
            for s in (-1, 1):
                sc.capsule(hp(0, -1.78, -0.78), hp(s * 0.65, -1.62, -1.15), 0.2, 0.15, colour, k=0.12, sharp=0.975)

    # ---------------- limbs ----------------
    def arm(self, side, elbow, wrist, hand="fist", palm=None, fwd=None, skin=True):
        sc, sk, m = self.sc, self.skin if skin else None, self.m
        sh, el, wr = self.J["shoulder" + side], np.asarray(elbow, float), np.asarray(wrist, float)
        self.J["elbow" + side], self.J["wrist" + side] = el, wr
        a = unit(el - sh)
        sc.capsule(sh, el, 0.8 * m, 0.6 * m ** 0.8, sk, sharp=0.97, k=0.35)
        # deltoid: a teardrop capping the shoulder and tapering a third of the way down the arm
        sc.ellipsoid(sh + a * 0.45 * m + [sgn(side) * 0.12, 0, 0], (0.88 * m, 0.92 * m, 1.45 * m), sk,
                     axes=perp_frame(a), sharp=0.97, k=0.45)
        if m > 1.1:
            sc.ellipsoid(sh + (el - sh) * 0.5 + unit(np.cross(a, [0, 0, 1]) * sgn(side) + [0, -1, 0]) * 0.35,
                         (0.62 * m, 0.62 * m, 1.35), sk, axes=perp_frame(a), sharp=0.97, k=0.3)
        sc.capsule(el, wr, 0.62 * m ** 0.8, 0.43 * m ** 0.7, sk, sharp=0.97, k=0.3)
        b = unit(wr - el)
        sc.ellipsoid(el + (wr - el) * 0.3, (0.6 * m ** 0.8, 0.6 * m ** 0.8, 1.2), sk, axes=perp_frame(b), sharp=0.97, k=0.3)
        self.hand(side, wr, fwd if fwd is not None else b, palm, hand)

    # finger table: (offset across the knuckles toward the thumb, segment lengths), index -> pinky
    FINGERS = ((0.3, (0.42, 0.27, 0.21)), (0.1, (0.47, 0.3, 0.22)), (-0.1, (0.44, 0.28, 0.21)), (-0.29, (0.34, 0.22, 0.18)))
    POSES = {  # per-joint curl in radians (knuckle, middle, tip), splay, thumb style
        "open": ((0.12, 0.15, 0.1), 0.12, "out"),
        "relaxed": ((0.45, 0.6, 0.35), 0.05, "side"),
        "fist": ((1.55, 1.65, 0.95), 0.0, "across"),
        "grip": ((1.25, 1.45, 0.9), 0.0, "wrap"),
    }

    @dense(2.0)
    def hand(self, side, wrist, fwd, palm, style):
        """Anatomical hand: palm + thenar pad, 3-phalanx fingers, 3-part thumb, posed by joint curls.
        f = finger direction, n = palm normal (fingers curl toward it), s = toward the thumb."""
        sc, sk = self.sc, self.skin
        hs = 1.1 if self.m > 1.1 else (0.92 if self.female or self.elf else 1.0)
        hs *= getattr(self, "hand_mult", 1.0)  # per-figure override (big brawler's hands)
        f = unit(fwd)
        palm = np.asarray(palm if palm is not None else [0, 0, -1] if abs(f[2]) < 0.7 else [0, -1, 0], float)
        n = unit(palm - f * palm.dot(f))
        s = np.cross(f, n) * (1 if side == R else -1)
        w = np.asarray(wrist, float)
        curls, splay, thumb = self.POSES[style]
        # palm: slightly tapered slab, thicker at the heel; thenar (thumb) and hypothenar pads
        sc.box(w + f * 0.5 * hs, (0.44 * hs, 0.5 * hs, 0.17 * hs), 0.12 * hs, sk, axes=(s, f), sharp=0.97, k=0.15)
        sc.ellipsoid(w + f * 0.32 * hs + s * 0.26 * hs + n * 0.1 * hs, (0.26 * hs, 0.36 * hs, 0.16 * hs), sk,
                     axes=(s, f), sharp=0.97, k=0.15)
        sc.ellipsoid(w + f * 0.38 * hs - s * 0.3 * hs + n * 0.06 * hs, (0.16 * hs, 0.34 * hs, 0.13 * hs), sk,
                     axes=(s, f), sharp=0.97, k=0.15)
        r0 = 0.125 * hs
        for i, (off, segs) in enumerate(self.FINGERS):
            p = w + f * 0.98 * hs + s * off * hs - n * 0.02
            sc.sphere(p, r0 * 1.1, sk, sharp=0.97, k=0.08)  # knuckle
            spread = splay * (1.5 - i)
            d0 = unit(f + s * spread)
            ang, rad = 0.0, r0
            for j, ln in enumerate(segs):
                ang += curls[j] * (1.0 + 0.06 * i)  # outer fingers curl a touch more
                d = unit(d0 * np.cos(ang) + n * np.sin(ang))
                q = p + d * ln * hs
                sc.capsule(p, q, rad, rad * 0.88, sk, sharp=0.97, k=0.05)
                p, rad = q, rad * 0.88
        # thumb: metacarpal from the heel of the palm, then two phalanges
        tb = w + f * 0.22 * hs + s * 0.36 * hs + n * 0.05 * hs
        if thumb == "out":
            dirs = [unit(f * 0.55 + s * 0.75 + n * 0.25), unit(f * 0.75 + s * 0.6 + n * 0.1), unit(f * 0.85 + s * 0.45)]
        elif thumb == "side":
            dirs = [unit(f * 0.7 + s * 0.4 + n * 0.45), unit(f * 0.75 + s * 0.1 + n * 0.6), unit(f * 0.6 + n * 0.75)]
        elif thumb == "across":  # folded over the curled index and middle fingers
            dirs = [unit(f * 0.7 + s * 0.2 + n * 0.65), unit(f * 0.35 - s * 0.55 + n * 0.75), unit(f * 0.1 - s * 0.95 + n * 0.3)]
        else:  # wrap around a shaft
            dirs = [unit(f * 0.6 + s * 0.25 + n * 0.75), unit(f * 0.55 - s * 0.2 + n * 0.8), unit(f * 0.35 - s * 0.55 + n * 0.75)]
        p, rad = tb, 0.17 * hs
        for d, ln in zip(dirs, (0.48, 0.34, 0.26)):
            q = p + d * ln * hs
            sc.capsule(p, q, rad, rad * 0.85, sk, sharp=0.97, k=0.06 if ln < 0.4 else 0.12)
            p, rad = q, rad * 0.85
        # where a held shaft passes, and its axis (runs across the hand, thumb side = +axis)
        self.J["grip" + side] = w + f * 0.95 * hs + n * 0.42 * hs
        self.J["gripaxis" + side] = s

    def leg(self, side, knee, ankle, foot=(0, -1, 0), skin=True, grounded=True):
        """grounded=False: no foot is planted on the base (fliers, kicks); add your own foot at J["ankle"]."""
        sc, sk, m = self.sc, self.skin if skin else None, self.m
        hip, kn, an = self.J["hip" + side], np.asarray(knee, float), np.asarray(ankle, float)
        self.J["knee" + side], self.J["ankle" + side] = kn, an
        self.J["foot" + side] = unit(foot)
        lm = min(m, 1.18)
        sc.capsule(hip, kn, 1.25 * lm, 0.82 * lm, sk, sharp=0.8, k=0.5)
        sc.sphere(kn, 0.78 * lm, sk, sharp=0.8, k=0.3)
        sc.capsule(kn, an, 0.76 * lm, 0.48 * lm, sk, sharp=0.8, k=0.3)
        b = unit(an - kn)
        sc.ellipsoid(kn + (an - kn) * 0.3 + [0, 0.25, 0], (0.68 * lm, 0.7 * lm, 1.5), sk, axes=perp_frame(b), sharp=0.8, k=0.3)
        if grounded:
            self.foot(side, sk)

    def foot(self, side, colour, scale=1.0):
        scale *= 1.12  # real feet are ~1.1 head lengths
        an, f = self.J["ankle" + side], self.J["foot" + side]
        fh = unit(f - [0, 0, f[2]])
        g = an[2] - 3.0  # height of ankle above the base
        c = an + fh * 0.75 * scale - [0, 0, g - 0.5 * scale]
        self.sc.ellipsoid(c, (0.62 * scale, 1.35 * scale, 0.52 * scale), colour, axes=(np.cross(fh, [0, 0, 1]), fh),
                          sharp=0.85, k=0.3)
        self.sc.sphere(an - fh * 0.25 - [0, 0, g - 0.55 * scale], 0.55 * scale, colour, sharp=0.85, k=0.3)

    # ---------------- clothing ----------------
    def sleeve(self, side, colour, thick=0.22, flare=0.0, to=1.0, cuff=None, sharp=0.75, noise=None, folds=True):
        sh, el, wr = self.J["shoulder" + side], self.J["elbow" + side], self.J["wrist" + side]
        m = self.m
        a = unit(el - sh)
        self.sc.ellipsoid(sh + a * 0.45 * m + [sgn(side) * 0.12, 0, 0], (0.88 * m + thick, 0.92 * m + thick, 1.45 * m + thick),
                          colour, axes=perp_frame(a), sharp=sharp, k=0.45, noise=noise)
        self.sc.capsule(sh, el, 0.8 * m + thick, 0.62 * m + thick, colour, sharp=sharp, k=0.35, noise=noise)
        end = el + (wr - el) * to
        self.sc.capsule(el, end, 0.62 * m + thick, 0.5 * m + thick + flare, colour, sharp=sharp, k=0.3, noise=noise)
        if cuff:
            self.sc.torus(end, end - el, 0.5 * m + thick + flare, 0.13, colour=cuff, sharp=1.0, k=0.08)
        if folds:
            self._folds(sh, el, end, 0.8 * m + thick, 0.62 * m + thick, 0.5 * m + thick + flare, colour, sharp,
                        bunch=not cuff)

    def _folds(self, top, joint, end, r_top, r_joint, r_end, colour, sharp, bunch=True):
        """Cloth folds for a sleeve/trouser leg: creases on the inside of the bend, bunching at the open end."""
        sc = self.sc
        a, b = unit(joint - top), unit(end - joint)
        inner = b - a * a.dot(b)  # toward the concave side of the bend
        bent = np.linalg.norm(inner) > 0.25
        inner = unit(inner) if bent else perp_frame(a)[0]
        tube = 0.075 * max(r_joint, 0.6) / 0.7
        if bent:  # creases fanning out from the inside of the joint
            for t, dirn, tilt in ((-0.45, a, 0.35), (0.25, b, -0.3), (0.6, b, 0.3)):
                c = joint + dirn * t
                rr = r_joint * 0.97
                sc.torus(c, unit(dirn + inner * tilt), rr, tube, colour=colour, sharp=sharp, k=0.1,
                         clip=(-inner, c - inner * rr * 0.1), clipk=0.1)
        if bunch:  # loose rings where the cloth gathers at the opening
            L = np.linalg.norm(end - joint)
            for i, t in enumerate((0.12, 0.3)):
                c = end - b * L * t
                r = r_end + (r_joint - r_end) * t
                sc.torus(c, unit(b + inner * (0.25 if i % 2 else -0.25)), r * 0.98, tube * 1.1, colour=colour,
                         sharp=sharp, k=0.12)

    def wraps(self, side, colour, upto=0.75):
        el, wr = self.J["elbow" + side], self.J["wrist" + side]
        a = wr + (el - wr) * upto
        self.sc.capsule(a, wr, 0.55 * self.m ** 0.8 + 0.12, 0.43 * self.m ** 0.7 + 0.12, colour, sharp=0.9, k=0.15,
                        noise=(0.05, 7.0, 2))

    def shirt(self, colour, thick=0.2, to_hips=True, sharp=0.75, noise=None):
        sc, w, m = self.sc, self.w, self.m
        sc.ellipsoid(self.J["chest"], (2.4 * w + thick, 1.55 * min(m, 1.12) + thick, 2.1 + thick), colour, sharp=sharp, k=0.7,
                     noise=noise)
        sc.ellipsoid(self.t(0, 0.05, 19.4), (1.75 * w + thick, 1.3 + thick, 2.0 + thick), colour, sharp=sharp, k=0.7,
                     noise=noise)
        if to_hips:
            sc.ellipsoid(self.J["pelvis"] + [0, 0, 0.2], (2.0 * w + thick, 1.45 + thick, 1.5 + thick), colour,
                         sharp=sharp, k=0.6, noise=noise)
        # cover the muscles torso() adds outside those two ellipsoids (else skin shows through on the back/shoulders)
        for s in (R, L):  # trapezius
            sc.capsule(self.t(sgn(s) * 0.7, 0.45, 24.6), self.J["shoulder" + s] + [0, 0.1, 0.3],
                       0.72 * min(m, 1.2) + thick, 0.62 + thick, colour, sharp=sharp, k=0.5, noise=noise)
        for s in (-1, 1):  # shoulder blades (and lats on muscular builds)
            sc.ellipsoid(self.t(s * 1.15 * w, 1.35, 22.6), (0.95 * w + thick, 0.45 + thick, 1.25 + thick), colour,
                         sharp=sharp, k=0.5, noise=noise)
            if m > 1.1:
                sc.ellipsoid(self.t(s * 1.5 * w, 0.75, 21.0), (0.7 + thick, 2.0 + thick, 0.8 + thick), colour,
                             axes=((1, 0, 0), (0, 0, 1)), sharp=sharp, k=0.7, noise=noise)

    def trousers(self, colour, thick=0.25, to=1.0, sharp=0.75, folds=True):
        for s in (R, L):
            hip, kn, an = self.J["hip" + s], self.J["knee" + s], self.J["ankle" + s]
            lm = min(self.m, 1.18)
            if folds:
                self._folds(hip, kn, kn + (an - kn) * to, 1.25 * lm + thick, 0.8 * lm + thick, 0.55 * lm + thick,
                            colour, sharp)
            self.sc.capsule(hip, kn, 1.25 * lm + thick, 0.82 * lm + thick, colour, sharp=sharp, k=0.5, noise=(0.05, 3.0, 0))
            self.sc.capsule(kn, kn + (an - kn) * to, 0.8 * lm + thick, 0.55 * lm + thick, colour, sharp=sharp, k=0.35,
                            noise=(0.05, 3.0, 0))
            b = unit(an - kn)  # cover the calf muscle too (leg() puts it 0.3 down the shin, toward +Y)
            self.sc.ellipsoid(kn + (an - kn) * 0.3 + [0, 0.25, 0], (0.68 * lm + thick, 0.7 * lm + thick, 1.5 + thick),
                              colour, axes=perp_frame(b), sharp=sharp, k=0.3)
        self.sc.ellipsoid(self.J["pelvis"] + [0, 0, 0.1], (2.0 * self.w + thick, 1.45 + thick, 1.45 + thick), colour,
                          sharp=sharp, k=0.6)

    def boots(self, colour, height=0.45, cuff=None):
        for s in (R, L):
            kn, an = self.J["knee" + s], self.J["ankle" + s]
            top = an + (kn - an) * height
            self.sc.capsule(an - [0, 0, 0.3], top, 0.62, 0.72, colour, sharp=0.9, k=0.3)
            if cuff:
                self.sc.torus(top, kn - an, 0.74, 0.2, colour=cuff, sharp=1.0, k=0.1)
            self.foot(s, colour, scale=1.12)

    def belt(self, z, colour, buckle=None, thick=0.32, rw=None, ry=None):
        c = self.t(0, 0.08, z)
        rw = rw or 1.95 * self.w + 0.28
        ry = ry or 1.5
        self.sc.torus(c, (0, 0, 1), rw, thick, Rv=ry, colour=colour, sharp=1.0, k=0.12)
        if buckle:
            self.sc.box(c + [0, -ry - 0.2, 0], (0.42, 0.15, 0.36), 0.08, buckle, sharp=1.0, k=0.05)
        return c


def base_part(fn):
    """Decorator: everything a custom base function adds belongs to the "base" output part."""
    import functools

    @functools.wraps(fn)
    def wrapped(sc, *a, **kw):
        with sc.part("base"):
            return fn(sc, *a, **kw)
    return wrapped


def base(sc, ground="#6b5a45", rim="#2a2724", rocks=(), tufts=(), grass="#5d7a33", rock="#6c675f", radius=10.5,
         thick=1.6):
    """Round base, top at z=3. Rock/tuft positions are given for the old 12.5 radius and scaled in."""
    sc.floor, sc.base_top = 3.0 - thick, 3.0
    sc.clip_z = sc.floor  # nothing may poke out below the base
    with sc.part("base"):
        sc.cylinder((0, 0, 3.0 - thick / 2), (0, 0, 1), radius, thick / 2, 0.35, rim, sharp=1.0, k=0.1)
        q = radius / 12.5
        sc.ellipsoid((0, 0, 2.6), (radius - 0.3, radius - 0.3, 0.62), ground, sharp=0.3, k=0.25, noise=(0.05, 2.2, 0))
        def on_base(x, y, margin):  # keep decoration on the base whatever coordinates it was given in
            r = np.hypot(x, y)
            lim = radius - margin
            return (x * lim / r, y * lim / r) if r > lim else (x, y)

        for (x, y, rx, ry, rz) in rocks:
            x, y = on_base(x * q, y * q, 0.4 * max(rx, ry) + 0.6)
            sc.ellipsoid((x, y, 3.0), (rx, ry, rz), rock, sharp=0.7, k=0.35, noise=(0.08, 3.0, 0))
        for (x, y, n, hgt) in tufts:  # grass tufts: thin tapered blades
            x, y = on_base(x * q, y * q, 0.8 * hgt + 0.6)
            rng = np.random.default_rng(int(abs(x * 100 + y * 7)))
            for _ in range(n):
                a, tilt = rng.uniform(0, 2 * np.pi), rng.uniform(0.2, 0.6)
                top = (x + np.cos(a) * tilt * hgt, y + np.sin(a) * tilt * hgt, 3.0 + hgt * rng.uniform(0.7, 1.1))
                sc.capsule((x + np.cos(a) * 0.2, y + np.sin(a) * 0.2, 2.9), top, 0.16, 0.04, grass, sharp=0.4, k=0.1)


STAND_CLEAR = "#d6ecf5"


def flight_stand(sc, top, foot=None, r=0.42):
    """Clear acrylic flight stand from the base top up to `top` (inside the flier's body): the default way
    to hold up anything that floats or flies. Rendered semi-transparent ("clear" material)."""
    top = np.asarray(top, float)
    foot = top[:2] if foot is None else np.asarray(foot, float)
    sc.material("clear", STAND_CLEAR)
    sc.capsule((foot[0], foot[1], 2.9), top, r, r, STAND_CLEAR, k=0.05, sharp=1.0)
    sc.sphere(top, r * 1.45, STAND_CLEAR, k=0.2, sharp=1.0)


def scale_joints(fig, s, pivot=(0.0, 0.0, 3.0)):
    """Match Figure.J to a figure built inside Scene.scaled(s)."""
    pv_ = np.asarray(pivot, float)
    for k, v in fig.J.items():
        if "axis" not in k and not k.startswith("foot"):
            fig.J[k] = pv_ + s * (np.asarray(v) - pv_)
    return fig
