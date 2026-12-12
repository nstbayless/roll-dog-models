"""Support roles filled in for every army, each in its own uniform and palette (role gaps vs the Legion/Squad):
  sq_bearer    Squad standard bearer: a tall pole carrying a big rugged field tablet with the unit chevrons on screen
  rd_bearer    raider totem bearer: scrap-pipe totem with a skull on a hubcap, hanging skulls, ragged flag
  ma_bearer    Marine colour sergeant: regimental flag on a staff with a spear finial and battle streamers
  ct_bearer    Cult icon bearer: processional staff crowned with a brass eye, wax-sealed oxblood cloth, candles
  fmr_bearer   fern-soldier vexillum: a woven-leaf panel hung from a branch crossbar under mounted antlers
  rd_medic     back-alley sawbones: rubber apron, giant syringe, jump-leads from a car battery, magnifier goggles
  ct_medic     cult cauteriser: brass face plate, leather surgeon's apron, glowing cautery iron, a jar of leeches
  fmr_medic    herbalist: leaf-wrapped poultice held out, a gourd of salve, moss bandages, a woven herb satchel
  ma_chaplain  field padre: open book, hand raised in blessing, stole over his webbing, paper prayer slips
  ma_arcanist  military-occult specialist: resonator pack, a glyph ring projected from his palm, a field
               detector in the other hand
Built like specialists.py / bards.py: each army's own body and kit helpers."""
import numpy as np

from body import sgn, R, L
from scene import unit, perp_frame, shade
from squad import (P, soldier as sq_soldier, kit as sq_kit, helmet as sq_helmet, gear as sq_gear, place_hand,
                   cross_patch, STAND, WIDE, ATTN)
from specialists import magic_materials, burst, star_burst, thrust_rays, HOLY, HOLY_LT, GILT
from bards import skull, grip
import legion as lg
import raiders as rd
import marines as mr
import cultists as ct
import fae


def rot(f, v):
    c, s_ = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])


# ---------------------------------------------------------------- banners
BANNER_S = 1.45  # banners scale about the pole top: ~2x the cloth area


def pole_arm(f):
    """Right hand round a vertical pole planted beside the right foot (lg_bearer's grip)."""
    f.arm(R, (-4.3, 1.1, 20.0), (-5.0, -2.4, 20.8), "grip", palm=(1, 0, 0))
    g = f.J["gripR"]
    return g


def pole(sc, g, top, colour, r=0.22, noise=None):
    lo, hi = np.array([g[0], g[1], 3.3]), np.array([g[0], g[1], top])
    sc.capsule(lo, hi, r, r * 0.9, colour, k=0.04, noise=noise)
    return lo, hi


def cloth(sc, top_left, across, w, h, colour, seed=0, amp=0.3, n=12, thick=0.12, ragged=0.0, noise=None):
    """A hanging banner: vertical strips rippling in a sine, overlapping into one sheet. Returns at(u, v) giving
    a point on the front face (u across 0..1, v down 0..1) and the front normal."""
    rng = np.random.default_rng(seed)
    across = unit(across)
    down = np.array([0, 0, -1.0])
    nrm = unit(np.cross(across, down))
    if nrm[1] > 0:
        nrm = -nrm  # front faces the camera (-Y)
    ph = rng.uniform(0, 6)

    def off(u):
        return nrm * amp * np.sin(u * w * 1.25 + ph)
    sw = w / n
    for i in range(n):
        u = (i + 0.5) / n
        hh = h * (1 - ragged * rng.uniform(0, 1) if ragged else 1)
        c = top_left + across * (u * w) + down * (hh / 2) + off(u)
        sc.box(c, (sw / 2 + 0.1, thick, hh / 2), 0.08, colour, axes=(across, nrm), k=0.25, noise=noise)

    def at(u, v, lift=0.0):
        return top_left + across * (u * w) + down * (v * h) + off(u) + nrm * (thick + lift), nrm
    return at


def billow(sc, top_left, across, w, h, colour, seed=0, amp=1.0, nu=22, nv=18, thick=0.12, waves=1.1, k=0.2):
    """A banner billowing as one continuous sheet, pinned along its top to the crossbar and along its hoist edge
    (u=0) to the pole. The sheet is a displacement field over (u across, v down): diagonal folds running from the
    hoist out to the fly, their amplitude rising smoothly from zero at the pinned edges, plus a bulge that kicks the
    free bottom fly corner out. Each grid cell is a small slab laid in the local tangent plane (from finite
    differences), overlapping its neighbours, so the sheet has no gaps however deep the folds. Returns at(u, v, lift)
    -> (point on the front face, front normal) like cloth()."""
    rng = np.random.default_rng(seed)
    across = unit(across)
    down = np.array([0, 0, -1.0])
    nrm = unit(np.cross(across, down))
    if nrm[1] > 0:
        nrm = -nrm  # front faces the camera (-Y)
    ph = rng.uniform(0, 2 * np.pi)

    def ss(a, b, x):
        t = np.clip((x - a) / (b - a), 0.0, 1.0)
        return t * t * (3 - 2 * t)

    def disp(u, v):
        env = ss(0.0, 0.3, u) * ss(0.0, 0.22, v)
        fold = np.sin(2 * np.pi * (waves * u + 0.3 * v) + ph)
        return amp * env * (fold + 0.55 * u * v)

    def pos(u, v):
        # the fly edge is drawn in a little as the folds take up cloth
        squeeze = 1.0 - 0.06 * ss(0.3, 1.0, u) * ss(0.0, 0.5, v)
        return top_left + across * (u * w * squeeze) + down * (v * h) + nrm * disp(u, v)

    def frame(u, v):
        e = 1e-3
        pu = (pos(u + e, v) - pos(u - e, v)) / (2 * e)
        pv = (pos(u, v + e) - pos(u, v - e)) / (2 * e)
        n = unit(np.cross(pu, pv))
        if np.dot(n, nrm) < 0:
            n = -n
        return pu, pv, n

    du, dv = 1.0 / nu, 1.0 / nv
    for i in range(nu):
        for j in range(nv):
            u, v = (i + 0.5) * du, (j + 0.5) * dv
            pu, pv, n = frame(u, v)
            a = unit(pu)
            hu = np.linalg.norm(pu) * du / 2 + 0.1
            hv = np.linalg.norm(pv) * dv / 2 + 0.1
            sc.box(pos(u, v), (hu, thick * 0.9, hv), 0.02, colour, axes=(a, n), k=k)  # low k: no quilted seams

    def at(u, v, lift=0.0):
        _, _, n = frame(u, v)
        return pos(u, v) + n * (thick + lift), n
    return at


def flat(sc, at, u, v, half, colour, rot_a=0.0, th=0.06, mat=None, shape="box"):
    """A flat emblem piece lying on the banner face at (u, v)."""
    p, n = at(u, v)
    a = np.array([np.cos(rot_a), 0, np.sin(rot_a)])
    a = unit(a - n * np.dot(a, n))
    b = np.cross(n, a)
    if shape == "box":
        sc.box(p, (half[0], half[1], th), 0.04, colour, axes=(a, b), k=0.03, sharp=1.0, mat=mat)
    else:
        sc.ellipsoid(p, (half[0], half[1], th), colour, axes=(a, b), k=0.03, sharp=1.0, mat=mat)


def sq_bearer(sc):
    """Squad standard bearer: a tall pole with a big rugged field tablet clamped to its top in place of a flag, the
    unit's chevrons glowing on its screen. It is heavy: he leans into it with both hands on the pole, glancing up at
    it, a bead or two of sweat on the helmet."""
    G, GL, AD, A = P["GUN"], P["GUN_LT"], P["ARMOR_DK"], P["ARMOR"]
    # bent a little under the weight of the screen overhead, glancing up at it, left hand steadying the pole
    f = sq_soldier(sc, 24, legs=STAND, lean=0.3, twist=-0.18, head_turn=0.15, head_tilt=-0.45)
    g = pole_arm(f)
    place_hand(f, L, np.array([g[0] + 0.05, g[1], g[2] - 1.8]), (0, -1, 0), (-1, 0, 0), "grip",
               pole=(1, 0.4, -1.4))
    sq_kit(sc, f)
    sc.material("gloss", "#d8f2ff")
    for x, z, sz in ((1.0, 0.55, 1.0), (1.0, -0.05, 0.75), (-1.0, 0.35, 0.85)):  # nervous sweat beads
        o = f.hp(x * 2.2, -0.35, z)
        q = sc.surface(o, unit(f.J["head"] + (o - f.J["head"]) * 0.0 - o), reach=2.0)
        if q is not None:
            out = unit(o - f.J["head"])
            up = unit(f.hp(0, 0, 1) - f.J["head"])
            sc.capsule(q + out * 0.1 + up * 0.3 * sz, q + out * 0.18 - up * 0.12 * sz, 0.06, 0.24 * sz,
                       "#d8f2ff", k=0.05)
    lo, hi = pole(sc, g, 44.5, GL, r=0.28)
    for z in (g[2] + 1.0, g[2] - 1.0, 12.0):
        sc.cylinder(np.array([g[0], g[1], z]), (0, 0, 1), 0.34, 0.25, 0.08, G, k=0.04)
    with sc.scaled(BANNER_S * 1.15, pivot=hi.copy()):  # heroic standard, read across the table
        sc.material("glow", P["LAMP"], P["LENS"], "#9fe6ff")
        sc.material("gloss", "#0b1a33")
        SCR = "#0b1a33"
        ex, ey, ez = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
        # a big rugged field tablet clamped to the pole top: thick armoured case with corner bumpers, a dark glass
        # screen showing the unit's chevrons, a status header, a signal-strength graph and icons
        pc = hi + ex * 3.75 + ez * -4.3
        W_, H_, D_ = 3.4, 4.2, 0.42
        # a flexible screen: clamped flat at the pole edge, the free edge bowed back by the wind. Everything on the
        # tablet goes through bend(): points shift back (+y) with the square of their distance from the pole edge,
        # long boxes are cut into strips that each follow the curve, long capsules into bent segments.
        BOW = 2.2

        def u_(p):
            return float(np.clip((np.asarray(p) - pc).dot(ex) + W_, 0.0, 2.6 * W_)) / (2 * W_)

        def bend(p):
            p = np.asarray(p, float)
            return p + ey * BOW * u_(p) ** 2

        def axes_at(p):
            sl = 2 * BOW * u_(p) / (2 * W_)  # d(shift)/dx
            return (unit(ex + ey * sl), unit(ey - ex * sl))

        def bbox(c, half, r, col, **kw):
            c = np.asarray(c, float)
            n = max(1, int(np.ceil(2 * half[0] / 0.8)))
            if n == 1:
                sc.box(bend(c), half, r, col, axes=axes_at(c), **kw)
                return
            w = 2 * half[0] / n
            # strip corners rounded well under the strip's thinnest half-size, or each strip turns into a pill and
            # the row reads as beads
            rr = min(r, 0.3 * min(half[1], half[2]), 0.06)
            kw = dict(kw, k=max(kw.get("k", 0.03), 0.03))  # blend the seams shut
            for i in range(n):
                cc = c + ex * (-half[0] + w * (i + 0.5))
                sc.box(bend(cc), (w / 2 + 0.1, half[1], half[2]), rr, col, axes=axes_at(cc), **kw)

        def bcap(a, b, r, col, **kw):
            a, b = np.asarray(a, float), np.asarray(b, float)
            n = max(1, int(np.ceil(abs((b - a).dot(ex)) / 0.6)))
            pts = [bend(a + (b - a) * t) for t in np.linspace(0, 1, n + 1)]
            sc.chain(pts, [r] * len(pts), col, **kw)

        bbox(pc, (W_, D_, H_), 0.45, AD, k=0.08, sharp=0.97)  # case
        for sx in (-1, 1):
            for sz in (-1, 1):  # corner bumpers
                sc.sphere(bend(pc + ex * sx * (W_ - 0.25) + ez * sz * (H_ - 0.25)), 0.62, GL, k=0.12, sharp=0.97)
        for sx in (-1, 1):  # side rails
            bbox(pc + ex * sx * W_, (0.22, D_ + 0.1, H_ - 0.9), 0.1, G, k=0.05)
        sf = pc - ey * (D_ + 0.02)  # screen face
        bbox(sf, (W_ - 0.5, 0.06, H_ - 0.55), 0.08, SCR, k=0.02, sharp=1.0)
        front = -ey * 0.09
        bbox(sf + front + ez * (H_ - 1.15), (W_ - 0.8, 0.05, 0.28), 0.05, P["LENS"], k=0.02, mat="glow")  # header
        for i, x in enumerate((-2.2, -1.6, -1.0)):  # header icons
            sc.sphere(bend(sf + front * 1.6 + ez * (H_ - 1.15) + ex * x), 0.14, "#eef8ff", k=0.02, mat="glow")
        for i, z in enumerate((1.4, 0.15, -1.1)):  # three chevrons, the top one lit
            for s_ in (-1, 1):
                a_ = sf + front * 1.4 + ez * (z + 0.55)
                b_ = sf + front * 1.4 + ex * s_ * 1.7 + ez * (z - 0.45)
                bcap(a_, b_, 0.26, "#9fe6ff" if i == 0 else P["STRIPE"], k=0.03, mat="glow" if i == 0 else None)
        for i, hgt in enumerate((0.3, 0.55, 0.85, 1.15)):  # signal bars, bottom left
            bbox(sf + front + ex * (-2.3 + 0.4 * i) + ez * (-H_ + 1.0 + hgt / 2), (0.13, 0.05, hgt / 2), 0.03,
                 P["LAMP"], k=0.02, mat="glow")
        for z in np.linspace(-H_ + 1.0, -H_ + 1.9, 3):  # text lines, bottom right
            bbox(sf + front + ex * 1.2 + ez * z, (1.2, 0.04, 0.07), 0.02, "#9fe6ff", k=0.01, mat="glow")
        ew, eh = W_ - 0.55, H_ - 0.6
        for (x0, z0), (x1, z1) in (((-ew, -eh), (ew, -eh)), ((ew, -eh), (ew, eh)), ((ew, eh), (-ew, eh)),
                                   ((-ew, eh), (-ew, -eh))):  # glowing rim round the screen
            bcap(sf + front * 0.5 + ex * x0 + ez * z0, sf + front * 0.5 + ex * x1 + ez * z1, 0.09, P["LENS"],
                 k=0.02, mat="glow")
        sc.sphere(bend(pc - ey * (D_ + 0.05) + ez * (H_ - 0.22)), 0.12, P["LENS"], k=0.02, mat="glow")  # camera
        for z in (1.2, 0.4, -0.4):  # buttons on the right rail
            bbox(pc + ex * (W_ + 0.22) + ez * z, (0.12, 0.2, 0.28), 0.05, GL, k=0.03)
        for z in np.linspace(-H_ + 1.0, H_ - 1.0, 6):  # ribs on the back of the case
            bbox(pc + ey * (D_ + 0.08) + ez * z, (W_ - 0.9, 0.08, 0.14), 0.05, A, k=0.03)
        # clamp: two collars round the pole and arms out to the case's left rail (the pole edge stays flat)
        for z in (-1.4, -6.6):
            c_ = np.array([hi[0], hi[1], hi[2] + z])
            sc.cylinder(c_, ez, 0.45, 0.35, 0.1, G, k=0.04)
            sc.box(c_ + ex * 0.45, (0.55, 0.25, 0.3), 0.08, G, k=0.04)
        sc.capsule(pc + ex * -W_ - ez * (H_ - 0.6), np.array([hi[0], hi[1], hi[2] - 9.0]), 0.12, None, G, k=0.05)
        sc.capsule(hi + ez * -0.6, hi + ez * 1.4, 0.12, 0.08, G, k=0.03)  # antenna stub
        sc.sphere(hi + ez * 1.5, 0.3, P["LAMP"], k=0.05, mat="glow")
    sq_helmet(sc, f)
    sq_gear(sc, f, "holster", "grenades")
    return f


def rd_bearer(sc):
    """Raider totem bearer: a scrap-pipe pole with a skull bolted to a hubcap at its head, horns of rebar, skulls
    swinging on chains from the crossbar and a ragged rust-red flag daubed with skull and crossed wrenches."""
    K = rd.K
    f = rd.raider(sc, 14, "#c08a62", legs=WIDE, build="heavy", head_turn=0.2, head_tilt=-0.15)
    f.trousers(K["LEATHER_DK"], thick=0.26)
    f.boots(K["LEATHER"], height=0.5, cuff=K["SCRAP"])
    f.torso()
    rd.scrap_plate(sc, f)
    f.belt(17.3, K["LEATHER_DK"], K["CHROME"], thick=0.5)
    g = pole_arm(f)
    place_hand(f, L, f.J["shoulderL"] + np.array([1.4, -1.6, 6.0]), (0.1, -0.2, 1), (0, -1, 0), "fist",
               pole=(1, 0.3, -0.4))
    for sd in (R, L):
        rd.tyre_pauldron(sc, f, sd)
        rd.wraps(sc, f, sd, K["LEATHER"])
    lo, hi = pole(sc, g, 43.5, K["SCRAP_DK"], r=0.3, noise=(0.03, 5, 0))
    for z in (8.0, g[2] + 1.2, 30.0):
        sc.torus(np.array([g[0], g[1], z]), (0, 0, 1), 0.32, 0.12, colour=K["RUBBER"], k=0.03)  # tape
    with sc.scaled(BANNER_S, pivot=hi.copy()):  # heroic standard, read across the table
        top = hi
        bar = top + np.array([0, 0, -2.6])
        sc.capsule(bar + (-1.4, 0, 0), bar + (6.2, 0, 0), 0.22, None, K["RUST"], k=0.05)  # rebar crossbar
        # hubcap and skull at the head, rebar horns
        hc = top + np.array([0, -0.25, 0.2])
        sc.cylinder(hc, (0, 1, 0), 1.7, 0.15, 0.1, K["CHROME"], k=0.08)
        for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
            p = hc + np.array([np.cos(a), 0, np.sin(a)]) * 1.7
            sc.capsule(p, p + np.array([np.cos(a), -0.1, np.sin(a)]) * 0.9, 0.16, 0.03, K["CHROME"], k=0.03)
        skull(sc, hc + np.array([0, -0.75, 0]), (0, -1, 0), (0, 0, 1), 0.95)
        for s_ in (-1, 1):
            sc.chain([hc + (s_ * 0.8, 0.2, 1.2), hc + (s_ * 1.8, 0.2, 2.8), hc + (s_ * 1.5, 0.2, 4.0)], [0.2, 0.16, 0.08],
                     K["RUST"], k=0.05)
        # ragged flag
        at = cloth(sc, bar + np.array([-0.2, 0, -0.1]), (1, 0, 0), 5.6, 6.0, "#7a3a24", seed=4, amp=0.35, ragged=0.35,
                   noise=(0.04, 4, 0))
        with sc.detail(0.1):
            flat(sc, at, 0.5, 0.3, (0.9, 0.85), "#d8cdb0", shape="ell")   # painted skull
            for x in (-0.33, 0.33):
                flat(sc, at, 0.5 + x * 0.25, 0.28, (0.22, 0.25), K["PAINT"], th=0.1, shape="ell")
            flat(sc, at, 0.5, 0.42, (0.4, 0.12), K["PAINT"], th=0.1)
            for a in (0.7, -0.7):  # crossed wrenches
                flat(sc, at, 0.5, 0.65, (1.7, 0.2), K["PAINT"], rot_a=a)
        for x in (5.6, 2.6):  # skulls on chains from the crossbar
            a = bar + np.array([x, 0, 0])
            rd.chain(sc, a, a + np.array([0, -0.6, -1.8]), 0.2, K["SCRAP"])
            skull(sc, a + np.array([0, -0.65, -2.6]), (0, -1, 0), (0, 0, 1), 0.55)
    f.head()
    f.brows("#2a1a12", 1.3)
    rd.war_paint(sc, f)
    sc.ellipsoid(f.hp(0, -1.55, -1.0), (0.42, 0.3, 0.4), "#3a1210", k=0.05)  # roaring
    rd.mohawk(sc, f, "#b0281e", 1.2)
    return f


def ma_bearer(sc):
    """Marine colour sergeant striding on: the regimental flag on a wooden staff with a brass spear finial and
    battle streamers, a tan arrowhead and stars on a dark olive field with a tan border and gold fringe."""
    M = mr.M
    f = mr.marine(sc, 16, mr.STRIDE, drop=0.6, lean=0.06, head_turn=0.2, head_tilt=-0.1)
    g = pole_arm(f)
    place_hand(f, L, f.J["shoulderL"] + np.array([0.6, -4.8, -3.2]), (0, -1, -0.2), (-1, 0, 0), "fist",
               pole=(1, 0.3, -0.7))
    mr.finish(sc, f, 16, web_kw=dict(pouches=2, grenades=1))
    lo, hi = pole(sc, g, 47.0, M["BROWN"], r=0.3, noise=(0.02, 7, 1))
    with sc.scaled(BANNER_S * 1.45, pivot=hi.copy()):  # a huge heroic standard, read across the table
        sc.cylinder(hi + np.array([0, 0, 0.2]), (0, 0, 1), 0.34, 0.25, 0.08, M["BRASS"], k=0.04)
        sc.ellipsoid(hi + np.array([0, 0, 1.4]), (0.5, 0.18, 1.2), M["BRASS"], k=0.05, sharp=1.0)  # spear finial
        sc.material("matte", "#3e4a2a", "#d8c06a")
        bar = hi + np.array([0, 0, -0.6])
        sc.capsule(bar, bar + np.array([5.8, 0, 0]), 0.16, None, M["BROWN"], k=0.04)
        sc.sphere(bar + np.array([5.9, 0, 0]), 0.3, M["BRASS"], k=0.04)
        # one continuous billowing sheet, pinned along the crossbar and down the pole
        at = billow(sc, bar + np.array([0.05, 0, -0.08]), (1, 0, 0), 5.6, 6.2, "#3e4a2a", seed=6, amp=0.9)
        with sc.detail(0.1):
            for i in range(14):  # tan border, laid in short pieces so it follows the ripple
                u = (i + 0.5) / 14
                for v in (0.05, 0.95):
                    flat(sc, at, u, v, (5.6 / 28 + 0.05, 0.22), M["TAN"])
            for j in range(12):
                v = 0.05 + 0.9 * (j + 0.5) / 12
                for u in (0.04, 0.96):
                    flat(sc, at, u, v, (0.2, 6.2 * 0.9 / 24 + 0.05), M["TAN"])
            def stroke(a, b, r0, r1, n_=9):  # a chunky stroke laid along the folds, (u, v) to (u, v)
                ts = np.linspace(0, 1, n_)
                pts = [at(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -0.05)[0] for t in ts]
                sc.chain(pts, list(np.linspace(r0, r1, n_)), M["TAN"], k=0.05)
            cu, cv = 0.5, 0.42  # chunky arrowhead
            for s_ in (-1, 1):
                stroke((cu, cv - 1.6 / 6.2), (cu + s_ * 1.4 / 5.6, cv + 0.4 / 6.2), 0.36, 0.3)
            stroke((cu, cv - 1.2 / 6.2), (cu, cv + 1.7 / 6.2), 0.3, 0.3)
            for u in (0.3, 0.5, 0.7):  # stars
                q, n2 = at(u, 0.8)
                sc.octa(q, 0.38, 0.45, "#d8c06a", k=0.03)
        for i in range(14):  # gold fringe
            q, n = at((i + 0.5) / 14, 1.0)
            sc.capsule(q - n * 0.1, q - n * 0.1 + np.array([0, 0, -0.7]), 0.12, 0.1, "#d8c06a", k=0.03)
        for j, col in enumerate((M["TAN"], "#8a2a22")):  # battle streamers from the finial
            a = hi + np.array([0.2, -0.2 * j, 0.1])
            pts = [a, a + (-0.5 - 0.3 * j, -0.3, -2.5), a + (-0.2 - 0.4 * j, -0.5, -5.0), a + (-0.6 - 0.2 * j, -0.3, -7.6)]
            for p0, p1 in zip(pts[:-1], pts[1:]):
                sc.box((p0 + p1) / 2, (0.3, 0.05, np.linalg.norm(p1 - p0) / 2 + 0.1), 0.03, col,
                       axes=(np.array([1.0, 0, 0]), unit(np.cross(unit(p1 - p0), (1, 0, 0)))), k=0.1)
    return f


IRIS = "#5a1812"  # the cult's painted eye: dark oxblood, not a glow


def ct_bearer(sc):
    """Cult icon bearer pacing in procession: a tall staff crowned by a rayed brass eye with a glowing iris, below
    it an oxblood cloth hung with wax seals and a painted eye, candles burning at the crossbar's ends."""
    C = ct.C
    f = ct.cultist(sc, 16, STAND, drop=0.4, lean=-0.04, head_tilt=-0.15, head_turn=0.15)
    g = pole_arm(f)
    place_hand(f, L, f.J["shoulderL"] + np.array([1.2, -3.2, -3.6]), (0, -0.5, 0.6), (0, 0, 1), "grip",
               pole=(1, 0.3, -0.7))
    gl = f.J["gripL"]  # a candle carried in the free hand
    sc.cylinder(gl + (0, 0, 0.9), (0, 0, 1), 0.3, 0.9, 0.08, C["WAX"], k=0.08)
    sc.ellipsoid(gl + (0, 0, 0.15), (0.7, 0.7, 0.15), C["BRASS"], k=0.05)
    ct.candle_flame(sc, gl + (0, 0, 1.85))
    ct.finish(sc, f)
    lo, hi = pole(sc, g, 41.0, lg.C["WOOD"], r=0.26, noise=(0.02, 7, 1))
    for z in (9.0, g[2] + 1.2, 30.0):
        sc.torus(np.array([g[0], g[1], z]), (0, 0, 1), 0.3, 0.1, colour=C["BRASS"], k=0.03)
    with sc.scaled(BANNER_S, pivot=hi.copy()):  # heroic standard, read across the table
        # the brass eye
        ec = hi + np.array([0, 0, 2.2])
        sc.cylinder(ec, (0, 1, 0), 1.9, 0.18, 0.1, C["BRASS"], k=0.08)
        sc.torus(ec + np.array([0, -0.15, 0]), (0, 1, 0), 1.9, 0.18, colour=C["BRASS_DK"], k=0.04)
        for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
            dr = np.array([np.cos(a), 0, np.sin(a)])
            sc.capsule(ec + dr * 1.9, ec + dr * (3.0 if int(round(a / (np.pi / 6))) % 2 == 0 else 2.5), 0.18, 0.05,
                       C["BRASS"], k=0.04)
        sc.ellipsoid(ec + np.array([0, -0.25, 0]), (1.4, 0.2, 0.75), C["MASK"], k=0.05)
        sc.sphere(ec + np.array([0, -0.38, 0]), 0.5, IRIS, k=0.03)  # a painted iris, no glow
        sc.sphere(ec + np.array([0, -0.75, 0]), 0.18, "#1a0a0a", k=0.02)
        sc.capsule(hi, ec - np.array([0, 0, 1.9]), 0.26, None, C["BRASS"], k=0.05)
        # crossbar, the cloth, candles
        bar = hi + np.array([0, 0, -1.2])
        sc.capsule(bar + (-0.6, 0, 0), bar + (5.6, 0, 0), 0.18, None, C["BRASS_DK"], k=0.04)
        at = cloth(sc, bar + np.array([0.1, 0, -0.05]), (1, 0, 0), 5.2, 5.6, C["ROBE"], seed=8, amp=0.22,
                   noise=(0.03, 5, 0))
        with sc.detail(0.1):
            flat(sc, at, 0.5, 0.4, (1.4, 0.7), C["MASK"], shape="ell")
            flat(sc, at, 0.5, 0.4, (0.5, 0.5), IRIS, th=0.1, shape="ell")  # painted iris, no glow
            flat(sc, at, 0.5, 0.4, (0.2, 0.2), "#1a0a0a", th=0.16, shape="ell")
            for u in (0.22, 0.78):
                q, n = at(u, 0.78, 0.0)
                ct.purity_seal(sc, f, q + n * 2.0, -n, seed=int(u * 10))
        for i in range(8):  # tassels along the hem
            q, n = at((i + 0.5) / 8, 1.0)
            sc.capsule(q - n * 0.1, q - n * 0.1 + np.array([0, 0, -0.8]), 0.13, 0.18, C["BRASS"], k=0.03)
        rng = np.random.default_rng(362)
        for x in (-0.6, 5.6):
            c = bar + np.array([x, 0, 0.1])
            sc.cylinder(c + (0, 0, 0.6), (0, 0, 1), 0.28, 0.6, 0.06, C["WAX"], k=0.06)
            ct.candle_flame(sc, c + (0, 0, 1.25))
            sc.torus(c + (0, 0, 1.14), (0, 0, 1), 0.26, 0.07, colour=C["WAX"], k=0.05)  # melted lip round the wick
            for a_ in rng.uniform(0, 2 * np.pi, 3) + np.array([0.0, 2.1, 4.2]):  # runs down the candle's side
                o = np.array([np.cos(a_), np.sin(a_), 0.0])
                sc.capsule(c + (0, 0, 1.15) + o * 0.3, c + o * 0.36 + (0, 0, rng.uniform(0.0, 0.5)), 0.085, 0.12,
                           C["WAX"], k=0.04)
            sc.ellipsoid(c + (0, 0, 0.02), (0.5, 0.42, 0.14), C["WAX"], k=0.1)  # pooled on the crossbar
            for dx, ln in ((0.3, 0.75), (-0.25, 0.45)):  # and hanging off its underside in drips
                q = bar + np.array([x + dx, rng.uniform(-0.05, 0.05), -0.12])
                sc.capsule(q + (0, 0, 0.2), q - (0, 0, ln), 0.09, 0.12, C["WAX"], k=0.05)
    return f


def fmr_bearer(sc):
    """Fern-soldier bearer: nature's idea of a banner. A great crooked living branch, kinked and leaning, a bent
    crossbar hung askew with a big sagging panel woven of dark leaves and a pale tree-sigil, a second little panel
    hung sideways off a twig lower down for no reason, a pair of antlers jammed on top, fronds and a pinecone dangling."""
    f = fae.fern_soldier(sc, 15, STAND, drop=0.4, head_turn=0.25, head_tilt=-0.1)
    g = pole_arm(f)
    place_hand(f, L, f.J["shoulderL"] + np.array([1.6, -2.4, 5.2]), (0.2, -0.3, 1), (0, -1, 0), "open",
               pole=(1, 0.3, -0.4))
    fae.finish(sc, f, 15)
    # the crooked pole: straight through the fist, kinking and leaning above and below it
    kinks = [(3.3, 0.0, 0.0), (9.0, 0.6, -0.3), (14.5, -0.5, 0.25), (g[2], 0.0, 0.0), (26.0, -1.2, 0.5),
             (30.5, 0.6, 1.0), (35.0, -0.4, 0.2), (39.5, 1.8, -0.6), (43.5, 1.0, -0.2), (46.0, 2.6, 0.3)]
    P_ = [np.array([g[0] + dx, g[1] + dy, z]) for z, dx, dy in kinks]
    sc.chain(P_, [0.36, 0.33, 0.31, 0.3, 0.29, 0.28, 0.26, 0.25, 0.23, 0.21], fae.BARK, k=0.12, noise=(0.05, 6, 1))
    for i in (2, 4, 5, 7):  # knots and stub twigs where it kinks
        sc.sphere(P_[i], 0.42, fae.BARK, k=0.1, noise=(0.04, 7, 1))
        sc.capsule(P_[i], P_[i] + np.array([0.6 * (-1) ** i, -0.3, 0.7]), 0.16, 0.07, fae.BARK_LT, k=0.05)
    hi = P_[-1]
    # a second, smaller panel hung sideways off a twig lower down
    tw = P_[5]
    te = tw + np.array([-2.9, -0.5, 0.9])
    sc.chain([tw, tw + np.array([-1.4, -0.1, 0.6]), te], [0.2, 0.16, 0.13], fae.BARK_LT, k=0.08)
    at2 = cloth(sc, te + np.array([0, 0, -0.1]), unit(tw - te + np.array([0, 0, -0.6])), 2.6, 3.4, fae.LEAF, seed=4,
                amp=0.25, thick=0.12)
    for u_ in (0.25, 0.75):
        q, n = at2(u_, 0.45)
        sc.ellipsoid(q, (0.4, 0.55, 0.06), fae.LICHEN, axes=(unit(np.cross(n, (0, 0, 1))), (0, 0, 1)), k=0.03)
    S_ = BANNER_S * 1.35
    with sc.scaled(S_, pivot=hi.copy()):  # heroic standard, bigger again, read across the table
        bar = hi + np.array([0, 0, -0.6])
        acr = unit(np.array([1.0, 0.35, -0.55]))  # the crossbar droops and twists; the panel hangs from it askew
        sc.chain([bar - acr * 0.6, bar + acr * 2.4 + np.array([0, 0, 0.35]), bar + acr * 5.8 + np.array([0, 0, 0.1])],
                 [0.26, 0.23, 0.19], fae.BARK_LT, k=0.08, noise=(0.03, 6, 1))
        fae.antlers(sc, hi + np.array([0, 0, 0.3]), unit(np.array([0.35, -1, 0])), (0, 0, 1), size=0.85, tines=4)
        fae.pinecone(sc, bar + acr * 5.9 + np.array([0, 0, 0.2]), acr, 0.6)
        at = cloth(sc, bar + acr * 0.1 + np.array([0, 0, -0.1]), acr, 5.4, 6.6, fae.PINE_DK, seed=9, amp=0.35,
                   thick=0.14, ragged=0.15)
        rng = np.random.default_rng(15)
        for row in range(7):  # woven leaves, overlapping like scales
            for col in range(6):
                u = (col + 0.5 + 0.5 * (row % 2)) / 6.5
                v = (row + 0.6) / 7.4
                q, n = at(u, v)
                dn = unit(np.array([rng.uniform(-0.2, 0.2), 0, -1]) - n * 0)
                sc.ellipsoid(q + dn * 0.2, (0.55, 0.62, 0.07), (fae.LEAF, fae.PINE, fae.LEAF_LT)[(row + col) % 3],
                             axes=(np.cross(n, dn), dn), k=0.05)
        with sc.detail(0.1):  # the pale tree sigil
            q, n = at(0.5, 0.5, 0.12)
            up_ = np.array([0, 0, 1.0]); x_ = unit(np.cross(up_, n))
            sc.capsule(q - up_ * 2.2, q + up_ * 1.4, 0.24, 0.16, fae.LICHEN, k=0.04)
            for s_ in (-1, 1):
                for z, ln in ((0.9, 1.3), (-0.1, 1.6)):
                    sc.capsule(q + up_ * z, q + up_ * (z + 0.9) + x_ * s_ * ln, 0.16, 0.1, fae.LICHEN, k=0.04)
                sc.capsule(q - up_ * 2.0, q - up_ * 2.6 + x_ * s_ * 0.9, 0.14, 0.08, fae.LICHEN, k=0.04)  # roots
            sc.sphere(q + up_ * 1.9, 0.32, fae.AMBER, k=0.03, mat="glow")
        for i, u in enumerate((0.08, 0.92)):  # fronds hanging from the hem corners, clear of the face
            q, n = at(u, 1.0)
            fae.frond(sc, q - n * 0.1, (0, -0.15, -1), n, 1.5, fae.FERN if i % 2 else fae.FERN_LT, n=6)
    return f


# ---------------------------------------------------------------- medics
def booze_bottle(sc, base_, ax, side, glass="#8a5a1e", label="#d8ccaa", r=0.36, length=1.5):
    """A bottle of rotgut kept for disinfecting: square-shouldered glass, a long neck with a rag-stuffed top, a
    hand-lettered paper label with XXX on it."""
    ax, side = unit(ax), unit(side)
    face = unit(np.cross(ax, side))
    sc.capsule(base_ + ax * r, base_ + ax * (length - r * 0.6), r, r, glass, k=0.06, mat="gloss")
    sc.capsule(base_ + ax * (length - 0.1), base_ + ax * (length + 0.75), r * 0.42, r * 0.34, glass, k=0.12,
               mat="gloss")
    sc.capsule(base_ + ax * (length + 0.7), base_ + ax * (length + 1.0), r * 0.4, None, "#d8d0b8", k=0.03,
               noise=(0.03, 8, 1))  # rag stopper
    with sc.detail(0.08):
        q = base_ + ax * length * 0.5 + face * r * 0.98
        sc.box(q, (r * 0.75, 0.04, length * 0.28), 0.02, label, axes=(side, face), k=0.01)
        for t in (-0.3, 0.0, 0.3):  # XXX
            for sg in (-1, 1):
                sc.box(q + face * 0.04 + side * t * r * 1.6, (0.025, 0.02, 0.15), 0.005, "#2a1a14",
                       axes=(unit(side + ax * sg * 0.8), face), k=0.005)


def operating_table(sc, f):
    """A folding steel operating table carried upright on the back like a pack frame: tubular rails round a
    stained steel top, legs folded flat with castors at the top, leather restraint straps with buckles, the
    club's colours painted on, and two shoulder straps over the cut."""
    K = rd.K
    bk = unit(rd.rot(f, (0, 1, 0.12)))
    ex = rd.rot(f, (1, 0, 0))
    up = unit(np.cross(bk, ex))
    c = f.t(0, 2.55, 20.6)
    TOP, RAIL = "#8a8c88", K["CHROME"]
    TS = 1.3  # a big table: the whole frame grown about its back face
    with sc.scaled(TS, pivot=c - bk * 0.12):
        sc.box(c, (2.0, 0.12, 5.4), 0.08, TOP, axes=(ex, bk), k=0.06, noise=(0.03, 5, 0))  # the steel top
        for sx in (-1, 1):  # tubular side rails, legs folded flat on the outside with a castor at the top
            sc.capsule(c + ex * sx * 2.15 - up * 5.5, c + ex * sx * 2.15 + up * 5.5, 0.17, None, RAIL, k=0.04)
            sc.capsule(c + ex * sx * 1.5 + bk * 0.35 - up * 4.6, c + ex * sx * 1.5 + bk * 0.35 + up * 5.0, 0.15, None,
                       K["SCRAP"], k=0.04)
            sc.cylinder(c + ex * sx * 1.5 + bk * 0.55 + up * 5.4, ex, 0.42, 0.16, 0.05, K["RUBBER"], k=0.03)  # castor
            sc.capsule(c + ex * sx * 1.5 + bk * 0.35 + up * 5.0, c + ex * sx * 1.5 + bk * 0.55 + up * 5.4, 0.1, None,
                       K["SCRAP_DK"], k=0.03)
        for t in (-5.5, 5.5):
            sc.capsule(c + up * t - ex * 2.15, c + up * t + ex * 2.15, 0.17, None, RAIL, k=0.04)
        for t in (-4.2, 0.4):  # cross-braces between the folded legs
            sc.capsule(c + bk * 0.35 + up * t - ex * 1.5, c + bk * 0.35 + up * t + ex * 1.5, 0.11, None, K["SCRAP"], k=0.03)
        for t in (3.3, -1.6, -3.4):  # leather restraints across the top, each with a buckle
            sc.box(c + up * t + bk * 0.42, (2.25, 0.08, 0.32), 0.04, K["LEATHER"], axes=(ex, bk), k=0.03)
            sc.box(c + up * t + bk * 0.52 + ex * 0.8, (0.3, 0.06, 0.38), 0.03, K["CHROME"], axes=(ex, bk), k=0.02)
        with sc.detail(0.08):
            for x, z, r in ((-0.9, 1.6, 0.6), (0.7, -2.4, 0.45), (1.2, 2.2, 0.3)):  # old stains
                sc.ellipsoid(c + ex * x + up * z + bk * 0.42, (r, 0.03, r * 1.3), "#4a1410", axes=(ex, bk), k=0.02)
            for k_ in (-1, 1):  # a painted red cross, half scraped off
                sc.box(c + up * 0.2 + bk * 0.43 + (ex if k_ > 0 else up) * 0.0, (0.25, 0.03, 0.9) if k_ > 0 else (0.9, 0.03, 0.25),
                       0.02, "#a8281e", axes=(ex, bk), k=0.01)
    for sx in (-1, 1):  # shoulder straps over the cut, buckled to the table
        pts = []
        for p0 in (f.t(sx * 1.35, -5, 18.6), f.t(sx * 1.4, -5, 21.4)):
            q = sc.surface(p0, rd.rot(f, (0, 1, 0)))
            if q is not None:
                pts.append(q - rd.rot(f, (0, 1, 0)) * 0.08)
        pts += [f.t(sx * 1.45, 0.35, 24.55), f.t(sx * 1.4, 2.0, 23.6), c - bk * 0.12 + (ex * sx * 1.4 + up * 2.4) * TS]
        sc.chain(pts, [0.17] * len(pts), K["LEATHER_DK"], k=0.05, sharp=1.0)
        lo = [f.t(sx * 2.2, 0.6, 17.6), c - bk * 0.12 + (ex * sx * 1.6 - up * 3.2) * TS]
        sc.chain(lo, [0.16] * 2, K["LEATHER_DK"], k=0.05)


def rd_medic(sc):
    """Back-alley sawbones of the gang: a folding steel operating table strapped to his back (restraints, stains and
    the club's colours painted on its underside), studded cut and rubber apron, a syringe of green stuff held up
    like a knife, jump-leads clamped in the other hand off a car battery on his belt, a magnifier over his goggles."""
    K = rd.K
    APRON, SHIRT, GREEN = "#2e2c2a", "#8a8270", "#8cff4a"
    f = rd.raider(sc, 15, "#a8764e", legs=STAND, build="avg", head_turn=-0.2, head_tilt=0.05, lean=0.04)
    sc.material("glow", GREEN)
    sc.material("gloss", APRON)
    f.trousers(K["CLOTH"], thick=0.22)
    f.boots(K["LEATHER_DK"], height=0.45)
    f.torso(colour=SHIRT)
    f.shirt(SHIRT, thick=0.18, noise=(0.05, 4, 0))
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.3, lapel=rd.CLUB, patch=False)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.34)
    sd_ = unit((0, -0.15, 1))
    grip(f, R, f.J["shoulderR"] + np.array([-0.4, -2.6, 3.2]), sd_, (1, 0, 0), pole=(-1, 0.4, -0.5))
    place_hand(f, L, f.J["shoulderL"] + np.array([0.9, -4.4, -2.4]), (0, -1, 0.2), (-1, 0, 0), "grip",
               pole=(1, 0.3, -0.7))
    for sd in (R, L):
        f.sleeve(sd, SHIRT, thick=0.18, to=0.45, noise=(0.05, 4, 0))
    rd.spiked_band(sc, f, L, at=0.3, n=5)
    rd.tyre_pauldron(sc, f, L, spikes=True)  # on the lowered arm, clear of the raised syringe arm
    operating_table(sc, f)
    # apron, tied at the neck and waist
    sc.ellipsoid(f.t(0, -1.75, 18.6), (2.1, 0.42, 4.4), APRON, k=0.25, sharp=0.9, clip=((0, 0, 1), f.t(0, 0, 22.8)),
                 clipk=0.1)
    sc.ellipsoid(f.t(0, -1.55, 22.0), (1.55, 0.35, 1.3), APRON, k=0.3, sharp=0.9)
    sc.torus(f.J["neck"] + (0, 0.1, -0.3), (0, 0.2, 1), 1.25, 0.12, colour=APRON, k=0.05)
    for i in range(6):  # stains
        q = sc.surface(f.t(-1.1 + 0.45 * i, -5, 16.0 + 1.1 * np.sin(i * 2.3)), (0, 1, 0))
        if q is not None:
            sc.ellipsoid(q, (0.42, 0.1, 0.5), "#4a1410", k=0.05)
    q = sc.surface(f.t(0, -5, 20.8), (0, 1, 0))  # taped cross, a warm crimson red
    if q is not None:
        with sc.tag("med_cross"), sc.detail(0.08):
            sc.box(q + (0, -0.06, 0), (0.22, 0.06, 0.8), 0.03, "#b3182e", k=0.02, sharp=1.0)
            sc.box(q + (0, -0.07, 0), (0.8, 0.06, 0.22), 0.03, "#b3182e", k=0.02, sharp=1.0)
    # the syringe: glass barrel above the fist, plunger below (built big, shrunk about the fist)
    g = f.J["gripR"]
    sc_ = sc.scaled(0.6, pivot=g)
    sc_.__enter__()
    sc.capsule(g + sd_ * 0.3, g + sd_ * 4.4, 0.62, 0.62, "#c8d4cc", k=0.05, mat="gloss")
    sc.capsule(g + sd_ * 0.6, g + sd_ * 3.6, 0.48, None, GREEN, k=0.05, mat="glow")
    for t in (1.2, 2.0, 2.8):
        sc.torus(g + sd_ * t, sd_, 0.64, 0.06, colour=K["PAINT"], k=0.02)
    sc.cylinder(g + sd_ * 4.5, sd_, 0.4, 0.15, 0.05, K["CHROME"], k=0.03)
    sc.capsule(g + sd_ * 4.6, g + sd_ * 6.6, 0.12, 0.06, K["CHROME"], k=0.02)  # needle
    sc.capsule(g + sd_ * 0.2, g - sd_ * 1.8, 0.16, None, K["CHROME"], k=0.03)  # plunger rod
    sc.torus(g - sd_ * 1.9, (1, 0, 0), 0.4, 0.13, colour=K["CHROME"], k=0.03)  # thumb ring
    sc.cylinder(g + sd_ * 0.1, sd_, 0.95, 0.1, 0.05, K["CHROME"], k=0.03)  # finger flange
    sc_.__exit__(None, None, None)
    # car battery on the left hip, jump leads to the clamp in his hand
    bt = f.t(2.6, -0.3, 15.6)
    sc.box(bt, (0.8, 1.2, 0.9), 0.12, K["RUBBER"], k=0.06)
    sc.box(bt + (0, 0, 0.95), (0.82, 1.22, 0.12), 0.05, "#7a2a1e", k=0.03)
    for y, col in ((-0.6, "#b02a1e"), (0.6, K["PAINT"])):
        sc.cylinder(bt + (0, y, 1.15), (0, 0, 1), 0.2, 0.15, 0.04, K["BRASS"], k=0.02)
    gl = f.J["gripL"]
    jaw = unit((0.1, -1, 0.3))
    for s_ in (-1, 1):  # clamp jaws biting forward
        sc.box(gl + jaw * 1.0 + np.array([0, 0, s_ * 0.25]), (0.22, 0.75, 0.12), 0.06, "#b02a1e",
               axes=((1, 0, 0), jaw), k=0.04)
    sc.capsule(gl - jaw * 0.6, gl + jaw * 0.4, 0.26, None, "#b02a1e", k=0.04)
    sc.chain([gl - jaw * 0.6, gl + np.array([0.3, 0.6, -2.2]), f.t(3.0, -1.2, 15.0), bt + (0, -0.6, 1.25)],
             [0.14] * 4, "#b02a1e", k=0.06)
    sc.chain([bt + (0, 0.6, 1.25), bt + (0.6, 1.0, -0.6), bt + (0.9, 0.6, -1.4)], [0.14] * 3, K["PAINT"], k=0.06)
    sc.box(bt + (0.9, 0.5, -1.7), (0.2, 0.5, 0.15), 0.05, K["PAINT"], k=0.03)  # second clamp hanging
    # tackle box of tools on the right hip
    tb = f.t(-2.6, 0.2, 15.8)
    sc.box(tb, (0.6, 1.1, 0.75), 0.12, "#5a6a4a", k=0.06)
    sc.capsule(tb + (0, -0.6, 0.9), tb + (0, 0.6, 0.9), 0.1, None, K["SCRAP_DK"], k=0.03)
    # booze for disinfecting: one hung off the belt by its neck, one strapped to the table on his back
    ex_ = rd.rot(f, (1, 0, 0))
    bb = f.t(-1.7, -2.15, 14.2)
    booze_bottle(sc, bb, unit(rd.rot(f, (0.12, -0.15, 1))), ex_, r=0.34, length=1.4)
    sc.chain([bb + (0, 0, 2.3), f.t(-1.65, -2.05, 17.1)], [0.08, 0.08], K["LEATHER"], k=0.03)
    bkb = unit(rd.rot(f, (0, 1, 0.12)))
    upb = unit(np.cross(bkb, ex_))
    tcen = f.t(0, 2.55, 20.6)
    b2 = tcen - bkb * 0.12 + (bkb * 0.97 - ex_ * 1.0 - upb * 4.3) * 1.3  # on the (1.3x) table
    booze_bottle(sc, b2, upb, ex_, glass="#4a6a3a", r=0.4, length=1.6)
    sc.box(b2 + upb * 0.9 + bkb * 0.12, (0.6, 0.48, 0.14), 0.04, K["LEATHER"], axes=(ex_, bkb), k=0.03)  # strap
    rd.spiked_collar(sc, f, spikes=7)
    f.head()
    f.brows("#2a1a12", 1.0)
    rd.goggles(sc, f, on_eyes=True)
    hp = f.hp
    fw = unit(hp(0, -1, 0) - f.J["head"])
    sc.capsule(hp(1.55, -0.6, 0.3), hp(0.75, -2.1, 0.15), 0.08, None, K["SCRAP_DK"], k=0.02)  # magnifier arm
    sc.cylinder(hp(0.55, -2.25, 0.0), fw, 0.48, 0.12, 0.05, K["BRASS"], k=0.03)
    sc.cylinder(hp(0.55, -2.4, 0.0), fw, 0.38, 0.03, 0.02, "#9ab8c0", k=0.02, mat="gloss")
    sc.cylinder(hp(0, -1.4, 1.15), fw, 0.32, 0.18, 0.05, K["CHROME"], k=0.03)  # head lamp
    sc.sphere(hp(0, -1.62, 1.15), 0.2, "#fff4c0", k=0.02, mat="glow")
    sc.material("glow", "#fff4c0")
    with sc.detail(0.15):  # greasy swept-back hair
        sc.ellipsoid(f.hp(0, 0.3, 0.55), (1.55, 1.8, 1.3), "#2a1a12", k=0.2, clip=((0, 0, -1), f.hp(0, 0, 0.0)),
                     noise=(0.03, 8, 1))
    return f


MEDIC_WHITE = "#e2dccd"


def medic_armband(sc, f, side, white=MEDIC_WHITE):
    """White band round the upper arm with a dark-magenta cross on its outer face."""
    sh, el = f.J["shoulder" + side], f.J["elbow" + side]
    a = unit(el - sh)
    p = sh + (el - sh) * 0.5
    out = rot(f, (sgn(side), -0.35, 0))
    out = unit(out - a * np.dot(out, a))
    q = sc.surface(p + out * 3.0, -out, reach=3.5)
    rad = np.linalg.norm(q - p) if q is not None else 0.95
    sc.cylinder(p, a, rad + 0.1, 0.42, 0.08, white, k=0.06)
    cross_patch(sc, p, out, up=-a, size=0.42, white=white)


def thigh_pistol(sc, f, side, leather):
    """A pistol in a leather holster strapped to the outside of the thigh, butt up and forward."""
    hp_, kn = f.J["hip" + side], f.J["knee" + side]
    a = unit(kn - hp_)
    p = hp_ + (kn - hp_) * 0.42
    out = rot(f, (sgn(side), -0.2, 0))
    out = unit(out - a * np.dot(out, a))
    q = sc.surface(p + out * 4.0, -out, reach=4.5)
    q = q if q is not None else p + out * 1.3
    fw = unit(np.cross(a, out) * (-1 if side == R else 1))
    if fw[1] > 0:
        fw = -fw
    c = q + out * 0.3
    sc.box(c, (0.32, 1.25, 0.42), 0.15, leather, axes=(out, a), k=0.08)  # holster
    for t in (-0.6, 0.6):  # leg straps
        sc.torus(p + a * t, a, np.linalg.norm(q - p) + 0.05, 0.11, colour=leather, k=0.04)
    top = c - a * 1.25
    sc.capsule(top, top - a * 0.6 + fw * 0.2, 0.2, None, ct.C["BRASS_DK"], k=0.03)
    sc.capsule(top - a * 0.5 + fw * 0.15, top - a * 1.3 + fw * 0.85, 0.27, 0.3, lg.C["WOOD"], k=0.05)  # the butt
    sc.sphere(top - a * 1.35 + fw * 0.95, 0.3, ct.C["BRASS"], k=0.04)


def ct_medic(sc):
    """The cult's cauteriser, upright and deliberate: a brass face plate instead of the bone mask, a long
    leather surgeon's apron with a bandolier of red vials, a glowing cautery iron raised, a jar of leeches
    cradled in the other arm, a roll of blades at the belt."""
    C = ct.C
    LEATH, GLASS, LEECH = "#4a2e22", "#8aa49a", "#1e1414"
    f = ct.cultist(sc, 17, STAND, drop=0.4, lean=0.05, head_turn=0.25, head_tilt=0.1, build="slim")
    sc.material("gloss", GLASS)
    sc.material("leather", LEATH)
    s_ = unit((0.2, -0.45, 1))
    grip(f, R, f.J["shoulderR"] + np.array([-0.6, -3.0, 2.4]), s_, (1, 0, 0), pole=(-1, 0.4, -0.5))
    jar = f.t(1.3, -3.0, 20.6)
    place_hand(f, L, jar + np.array([0.9, 0.0, -1.2]), (-0.6, -0.4, 0.3), (-1, 0, 0.6), "open", pole=(1, 0.3, -0.8))
    ct.sleeves(sc, f, flare=0.25)
    ct.hood(sc, f, MEDIC_WHITE)  # the cauteriser goes hooded in white
    ct.mask(sc, f, kind="brass")
    medic_armband(sc, f, L)
    thigh_pistol(sc, f, R, LEATH)
    # the apron and bandolier of vials
    sc.box(f.t(0, -1.55, 14.2), (2.0, 0.2, 3.6), 0.2, LEATH, k=0.3, sharp=0.9, noise=(0.03, 5, 0))  # skirt
    sc.ellipsoid(f.t(0, -1.4, 20.6), (1.7, 0.45, 2.5), LEATH, k=0.4, sharp=0.9)  # bib
    n = unit((-0.6, 0.02, 0.8))
    sc.torus(f.t(0, 0.2, 21.0), n, 2.95, 0.18, Rv=1.95, colour=C["ROPE"], k=0.06)
    u_, v_ = perp_frame(n)
    c0 = f.t(0, 0.2, 21.0)
    for t in np.linspace(0.3, 2.6, 7):
        q = c0 + (u_ * np.cos(t + 3.4) * 3.05 + v_ * np.sin(t + 3.4) * 2.05)
        if q[1] < c0[1]:
            sc.capsule(q + n * -0.3, q + n * 0.3, 0.17, None, "#7a1414", k=0.02, mat="gloss")
            sc.sphere(q + n * 0.42, 0.1, C["BRASS"], k=0.02)
    # cautery iron: wooden handle in the fist, long brass shank, glowing tip
    g = f.J["gripR"]
    sc.capsule(g - s_ * 0.9, g + s_ * 0.8, 0.24, 0.22, lg.C["WOOD"], k=0.04)
    sc.cylinder(g + s_ * 0.9, s_, 0.32, 0.12, 0.04, C["BRASS"], k=0.03)
    sc.capsule(g + s_ * 0.9, g + s_ * 5.0, 0.16, 0.13, C["BRASS"], k=0.03)
    sc.capsule(g + s_ * 5.0, g + s_ * 6.2, 0.26, 0.16, C["FLAME"], k=0.05, mat="glow")
    sc.ellipsoid(g + s_ * 5.6, (0.38, 0.38, 0.55), C["SIGIL"], axes=perp_frame(s_), k=0.05, mat="glow")
    # the leech jar
    sc.cylinder(jar, (0, 0, 1), 1.05, 1.25, 0.25, GLASS, k=0.1)
    sc.cylinder(jar + (0, 0, 1.35), (0, 0, 1), 1.1, 0.18, 0.06, C["BRASS"], k=0.04)
    sc.sphere(jar + (0, 0, 1.6), 0.25, C["BRASS"], k=0.04)
    rng = np.random.default_rng(3)
    for i in range(6):  # leeches pressed to the glass
        a = rng.uniform(-2.6, -0.4); z = rng.uniform(-0.8, 0.8)
        q = jar + np.array([np.cos(a) * 1.0, np.sin(a) * 1.0, z])
        sc.ellipsoid(q, (0.16, 0.16, 0.4), LEECH, axes=((np.cos(a), np.sin(a), 0), (0, 0, 1)), k=0.04)
    # roll of blades at the belt
    br = f.t(-1.9, -1.3, 16.4)
    sc.box(br, (0.8, 0.25, 0.65), 0.15, LEATH, k=0.08)
    for i in range(4):
        sc.capsule(br + (-0.55 + 0.37 * i, -0.2, 0.55), br + (-0.55 + 0.37 * i, -0.2, 1.4), 0.08, 0.06,
                   C["BLADE"], k=0.02)
    ct.belt_candles(sc, f, 1, 17)
    return f


def fmr_medic(sc):
    """Fern-soldier herbalist: a leaf-wrapped poultice held out in one hand, a gourd bowl of glowing salve in the
    other, moss bandages wound round her forearm and slung over a shoulder, a woven satchel bristling with herbs."""
    SALVE = "#b8e07a"
    f = fae.fern_soldier(sc, 16, mr.STRIDE, drop=0.7, lean=0.1, twist=-0.25, head_turn=0.15, head_tilt=0.15)
    sc.material("glow", SALVE)
    pr = f.J["shoulderR"] + rot(f, (-0.2, -5.6, -0.6))
    place_hand(f, R, pr, rot(f, (0, -1, 0.2)), (0, 0, 1), "open", pole=(-1, 0.3, -0.7))
    bw = f.J["shoulderL"] + rot(f, (-0.2, -3.6, -3.4))
    place_hand(f, L, bw, rot(f, (-0.3, -1, 0)), (0, 0, 1), "open", pole=(1, 0.3, -0.7))
    fae.finish(sc, f, 16, fronds=False)
    # poultice: a ball of leaves tied with vine, in the right palm
    gp = f.J["gripR"] + np.array([0, 0, 0.55])
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 6, endpoint=False)):
        dr = unit(np.array([np.cos(a), np.sin(a), 0.45]))
        sc.ellipsoid(gp + dr * 0.35, (0.75, 0.5, 0.12), (fae.FERN, fae.LEAF_LT)[i % 2], axes=(unit(np.cross(dr, (0, 0, 1))),
                     unit(np.cross(np.cross(dr, (0, 0, 1)), dr))), k=0.08)
    sc.sphere(gp, 0.75, fae.FERN, k=0.2, noise=(0.04, 7, 0))
    sc.torus(gp, (0, 0, 1), 0.78, 0.09, colour=fae.MOSS, k=0.03)
    sc.chain([gp + (0, 0, 0.6), gp + (0.2, 0, 1.1), gp + (0.5, -0.1, 1.3)], [0.12, 0.09, 0.06], fae.MOSS, k=0.03)
    # gourd bowl of salve in the left hand
    gb = f.J["gripL"] + np.array([0, 0, 0.6])
    sc.ellipsoid(gb, (1.05, 1.05, 0.6), "#b8a050", k=0.08, clip=((0, 0, 1), gb + (0, 0, 0.3)))
    sc.ellipsoid(gb + (0, 0, 0.25), (0.88, 0.88, 0.1), SALVE, k=0.02, mat="glow")
    sc.capsule(gb + (0.3, -0.2, 0.3), gb + (0.9, 0.4, 1.6), 0.15, 0.12, fae.BARK_LT, k=0.04)  # spatula
    # moss bandages: wound round the right forearm, a roll slung over the left shoulder to the hip
    el, wr = f.J["elbowR"], f.J["wristR"]
    for t in np.linspace(0.15, 0.85, 5):
        sc.torus(wr + (el - wr) * t, unit(wr - el + rot(f, (0.3, 0, 0))), 0.72, 0.17, colour=fae.MOSS, k=0.06,
                 noise=(0.05, 9, 0))
    sc.torus(f.t(0, 0.2, 21.0), unit(rot(f, (-0.6, 0.02, 0.8))), 2.95, 0.3, Rv=1.95, colour=fae.MOSS, k=0.08,
             noise=(0.06, 8, 0))
    # woven satchel on the right hip, herbs bristling out
    sb = f.J["hipR"] + rot(f, (-1.5, -0.2, -0.6))
    sc.box(sb, (0.55, 1.2, 1.0), 0.3, fae.CEDAR_LT, axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.12,
           noise=(0.04, 9, 2))
    for i, (dy, col) in enumerate(((-0.6, fae.FERN_LT), (0.0, fae.FERN), (0.5, fae.MOSS))):
        fae.frond(sc, sb + rot(f, (0, dy, 0.9)), (0.0, 0.1 * i, 1), rot(f, (1, 0, 0)), 1.6, col, n=5)
    q = sc.surface(sb + rot(f, (-3, 0, 0)), rot(f, (1, 0, 0)))
    if q is not None:  # pale leaf badge: the healer's mark
        sc.ellipsoid(q, (0.1, 0.32, 0.55), fae.LICHEN, axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.03)
    # white linen: a veil over the helm falling to the shoulders, a long tabard front and back, and a long cross
    # daubed down it in dried blood (nature remembers the healer's cross as blood)
    LINEN, BLOOD = "#e2ded4", "#5a1e18"
    sc.material("satin", LINEN)
    sc.material("matte", BLOOD)
    rng = np.random.default_rng(116)
    hp, hc = f.hp, f.J["head"]
    hf = unit(hp(0, -1, 0) - hc)
    hs = unit(hp(1, 0, 0) - hc)
    hu = unit(hp(0, 0, 1) - hc)
    # the linen wound round the helm like a turban: thick wraps crossing at the brow, each layer tilted against
    # the one under it, a domed crown and a tucked knot over the brow (the face plate left clear below)
    sc.ellipsoid(hp(0, 0.3, 0.95), (1.95, 2.05, 1.5), LINEN, k=0.2, noise=(0.03, 5, 0),
                 clip=(-hu, hp(0, 0, 0.5)), clipk=0.15)  # the cloth bulk over the crown
    for i, (z, tilt, rr) in enumerate(((0.62, -0.14, 2.05), (0.97, 0.18, 1.97), (1.32, -0.15, 1.76), (1.64, 0.12, 1.4),
                                       (1.92, -0.08, 0.92))):  # the lowest wrap rides up over the eye slit
        n = unit(hu + hf * tilt + hs * 0.06 * (-1) ** i)
        sc.torus(hp(0, 0.3, z), n, rr, 0.3 - 0.03 * i, Rv=rr * 1.06, colour=LINEN, k=0.12, noise=(0.03, 6, 0))
    kn = hp(0.25, -1.9, 1.2)  # the tucked end over the brow
    sc.ellipsoid(kn, (0.55, 0.3, 0.45), LINEN, axes=(hs, hf), k=0.15, noise=(0.03, 6, 0))
    sc.ellipsoid(kn + hu * 0.35 - hs * 0.2, (0.35, 0.25, 0.3), LINEN, axes=(hs, hf), k=0.15)
    for x in (-1.5, -0.6, 0.5, 1.4):  # the veil falling down the back of the neck to the shoulders
        gauze = fae.gauze
        gauze(sc, hp(x, 1.0, -0.3), unit(rot(f, (x * 0.15, 0.35, -1))), hs, rng.uniform(3.2, 4.4), 0.75, LINEN, rng,
              floor=3.4, n=3)
    fwv, sdv = unit(rot(f, (0, -1, 0))), unit(rot(f, (1, 0, 0)))
    tab = []
    for face, yy in ((fwv, -6), (-fwv, 6)):  # tabard panels: probed down the torso, then hanging free
        col = []
        for z in np.linspace(23.2, 17.6, 6):
            o = f.t(0, yy, z)
            q = sc.surface(o, unit(f.t(0, 0, z) - o))
            col.append((q if q is not None else f.t(0, yy * 0.3, z)) + face * 0.12)
        for k_ in range(1, 4):
            col.append(col[-1] + np.array([0, 0, -1.6]) + face * 0.25 * (k_ == 1))
        for a, b_ in zip(col[:-1], col[1:]):
            tg = unit(b_ - a)
            sc.ellipsoid((a + b_) / 2, (1.7, np.linalg.norm(b_ - a) * 0.65 + 0.15, 0.13), LINEN,
                         axes=(sdv, tg), k=0.2, noise=(0.02, 6, 0))
        tab.append(col)
    for j in (-1, 1):  # tattered hem
        sc.capsule(tab[0][-1] + sdv * j * 1.0, tab[0][-1] + sdv * j * 1.2 + np.array([0, 0, -0.9]), 0.16, 0.08, LINEN,
                   k=0.08)
    # the cross: a long vertical daub down the front tabard, a shorter bar across the chest, with drips
    col = tab[0]
    pts = []
    for a, b_ in zip(col[:-1], col[1:]):
        for t in np.linspace(0, 1, 7, endpoint=False):
            pts.append(a + (b_ - a) * t)
    for p in pts:
        for w in (-0.35, -0.12, 0.12, 0.35):
            q = sc.surface(p + fwv * 3 + sdv * w, -fwv)
            if q is not None:
                sc.point(q, BLOOD)
    zc = f.t(0, 0, 21.6)[2]
    for x in np.linspace(-1.45, 1.45, 24):
        for z in (-0.3, -0.1, 0.1, 0.3):
            q = sc.surface(f.t(x, -6, zc + z), unit(f.t(x, 0, zc + z) - f.t(x, -6, zc + z)))
            if q is not None and abs(np.dot(q - f.t(0, 0, 21.6), sdv)) < 1.6:
                sc.point(q, BLOOD)
    for x, ln in ((-1.1, 0.9), (0.5, 1.4), (1.3, 0.6)):  # drips running down from the bar
        for z in np.linspace(0, ln, 8):
            q = sc.surface(f.t(x, -6, zc - 0.3 - z), unit(f.t(x, 0, zc - 0.3 - z) - f.t(x, -6, zc - 0.3 - z)))
            if q is not None:
                sc.point(q, BLOOD)
    return f


# ---------------------------------------------------------------- marines: padre and occultist
PAPER, INK = "#ece6d2", "#3a3a3a"


def paper_slip(sc, at, n, down=(0, 0, -1), ln=1.0, w=0.32, rng=None):
    """A paper prayer slip pinned flat to a surface (probed): a strip of paper with lines of script and a tack."""
    n = unit(n)
    q = sc.surface(np.asarray(at, float) + n * 3.0, -n, reach=4)
    if q is None:
        return
    down = unit(np.asarray(down, float) - n * np.dot(down, n))
    side = np.cross(n, down)
    with sc.detail(0.08):
        sc.box(q + n * 0.04 + down * ln * 0.5, (w, ln * 0.55, 0.04), 0.02, PAPER, axes=(side, down), k=0.03)
        for z in np.arange(0.2, ln, 0.2):
            sc.point(q + n * 0.09 + down * z, INK)
    sc.sphere(q + n * 0.06, 0.1, mr.M["GUN_LT"], k=0.02)


def ma_chaplain(sc):
    """Field padre walking forward through it: an open book in his left hand, his right raised in blessing with a
    soft light at the palm, a stole over his webbing, paper prayer slips pinned to pads and helmet."""
    M = mr.M
    STOLE = "#d8d2be"
    f = mr.marine(sc, 17, mr.STRIDE, drop=0.6, lean=0.05, twist=0.15, head_turn=-0.1, head_tilt=-0.08, build="avg")
    magic_materials(sc)
    hand = f.J["shoulderR"] + rot(f, (-0.4, -2.6, 5.8))
    place_hand(f, R, hand, (0, -0.2, 1), (0, -1, 0), "open", pole=(-1, 0.3, -0.5))
    bk = f.t(1.0, -3.4, 20.2)
    place_hand(f, L, bk + rot(f, (1.0, 0.1, -0.35)), rot(f, (-1, -0.1, 0)), (0, 0, 1), "open", pole=(1, 0.3, -0.8))
    mr.finish(sc, f, 17, web_kw=dict(pouches=2))
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    bk = f.J["gripL"] + np.array([0, 0, -0.05]) - Y * 0.45  # the book rests on the palm, its far half out front
    # open book (a big field missal): two leaves in a V, dark cover underneath
    for s_ in (-1, 1):
        a = unit(X * s_ + np.array([0, 0, 0.35]))
        sc.box(bk + a * 1.4, (1.42, 1.8, 0.14), 0.06, "#3a2a1e", axes=(a, Y + np.array([0, 0, 0.1])), k=0.04)
        sc.box(bk + a * 1.4 + np.array([0, 0, 0.17]), (1.32, 1.68, 0.1), 0.03, PAPER, axes=(a, Y), k=0.03)
    sc.box(bk + np.array([0, 0, 0.36]), (0.08, 1.6, 0.1), 0.02, "#7a2a22", k=0.02)  # ribbon marker
    sc.capsule(bk + np.array([0.25, 0, 0.25]) - Y * 1.5, bk + np.array([0.4, 0, -1.6]) - Y * 1.9, 0.08, None,
               "#7a2a22", k=0.02)
    # rings of small holy-gold lights round the helmet crown, like a row of LEDs
    hc = f.J["head"]
    with sc.tag("holy"), sc.detail(0.06):
        for z_, n_ in ((0.95, 20), (1.55, 14)):
            for ang in np.linspace(0, 2 * np.pi, n_, endpoint=False):
                d_ = unit(f.hp(np.cos(ang), np.sin(ang), z_ * 0.55) - hc)
                q = sc.surface(hc + d_ * 4.5, -d_, reach=4.5)
                if q is not None and np.linalg.norm(q - hc) < 3.2:
                    sc.sphere(q + d_ * 0.04, 0.13, HOLY_LT, k=0.02, sharp=1.0, mat="glow")
    # stole over the webbing
    fw = rot(f, (0, -1, 0))
    for x in (-0.95, 0.95):
        q = sc.surface(f.t(x, -5, 23.2), -fw)
        if q is not None:
            sc.box(q + fw * 0.08 + np.array([0, 0, -2.9]), (0.42, 0.1, 3.1), 0.06, STOLE, axes=(X, Y), k=0.08)
            sc.box(q + fw * 0.12 + np.array([0, 0, -2.6]), (0.18, 0.06, 0.32), 0.02, "#5a4a3a", axes=(X, Y), k=0.02)
            sc.box(q + fw * 0.1 + np.array([0, 0, -6.0]), (0.46, 0.12, 0.16), 0.04, GILT, axes=(X, Y), k=0.03)
    sc.torus(f.J["neck"] + (0, 0.1, -0.35), (0, 0.15, 1), 1.3, 0.22, colour=STOLE, k=0.08)
    # blessing light at the raised palm
    w = f.J["wristR"]
    c = f.J["gripR"] + np.array([0, -0.9, 0.6])
    sc.sphere(c, 0.5, HOLY_LT, k=0.1, sharp=0.6, mat="glow")
    sc.capsule(f.J["gripR"], c, 0.16, None, HOLY, k=0.03, mat="glow")
    star_burst(sc, c, HOLY, count=14, r_in=0.5, r_out=2.2, rad=0.13, seed=21, min_z=-0.6)
    # paper prayer slips: on both pads, the chest and the helmet band
    rng = np.random.default_rng(4)
    for sd in (R, L):
        o = rot(f, (sgn(sd), -0.3, 0.35))
        paper_slip(sc, f.J["shoulder" + sd] + o * 1.2, o, ln=1.1, rng=rng)
    paper_slip(sc, f.t(-1.1, -2.5, 21.0), fw, ln=1.2, rng=rng)
    hc = f.J["head"]
    for x in (-0.9, 0.7):
        nh = unit(f.hp(x, -1, 0.55) - hc)
        paper_slip(sc, hc + nh * 1.8, nh, down=(0, 0, -1), ln=0.8, w=0.26, rng=rng)
    tg = f.t(0, -2.05, 22.6)  # dog tags with a small medal
    sc.box(tg, (0.24, 0.06, 0.34), 0.05, M["GUN_LT"], k=0.03)
    sc.cylinder(tg + (0.4, -0.05, -0.1), (0, 1, 0), 0.26, 0.05, 0.03, GILT, k=0.02)
    return f


ARC, ARC_LT = "#3ec8e8", "#d4f8ff"


def ma_arcanist(sc):
    """Military-occult specialist braced and twisting into it: a resonator pack humming on his back, a glyph ring
    thrown out from his open palm with jagged light, a field detector with a tuning fork and crystal in the other
    hand; cable runs from pack to gauntlet."""
    M = mr.M
    f = mr.marine(sc, 18, mr.BRACED, drop=0.8, lean=0.08, twist=-0.4, head_turn=0.2, head_tilt=0.05)
    sc.material("glow", ARC, ARC_LT)
    fw = mr.aim_dir(f.twist, 0.05)
    hand = f.J["shoulderR"] + fw * 6.2 + np.array([0, 0, 0.7])
    place_hand(f, R, hand, unit(fw * 0.2 + np.array([0, 0, 1])), fw, "open", pole=(-1, 0.3, -0.7))
    gl = f.J["shoulderL"] + rot(f, (0.6, -3.2, -3.0))
    sd_ = unit(rot(f, (0.15, -0.6, 1)))
    grip(f, L, gl, sd_, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.8))
    mr.finish(sc, f, 18, web_kw=dict(pouches=2))
    # resonator pack: a dark case, coils, an antenna mast with a lit tip
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    b = f.t(0, 3.1, 21.0)
    sc.box(b, (1.9, 1.05, 2.3), 0.35, M["ARMOR"], axes=(X, Y), k=0.2)
    for z in (-1.0, 0.0, 1.0):
        sc.torus(b + Y * 1.15 + np.array([0, 0, z]), Y, 1.2, 0.16, colour=M["BRASS"], k=0.04)
    sc.cylinder(b + Y * 1.25, Y, 0.55, 0.12, 0.05, ARC, k=0.03, mat="glow")
    m0 = b + X * -1.3 + np.array([0, 0, 2.3])
    mast = [m0 + np.array([0, 0.3 * t * t, 6.5 * t]) for t in np.linspace(0, 1, 5)]
    sc.chain(mast, [0.14, 0.12, 0.1, 0.09, 0.08], M["GUN"], k=0.03)
    for p, r_ in ((mast[2], 0.5), (mast[3], 0.38)):
        sc.torus(p, (0, 0, 1), r_, 0.08, colour=ARC, k=0.02, mat="glow")
        sc.capsule(p, p + np.array([r_, 0, 0]), 0.08, None, M["GUN"], k=0.02)
    sc.sphere(mast[-1], 0.25, ARC_LT, k=0.03, mat="glow")
    # glyph ring before the palm, irregular rays thrusting forward
    w = f.J["wristR"]
    c = f.J["gripR"] + fw * 1.4 + np.array([0, 0, 0.4])
    u_, v_ = perp_frame(fw)
    sc.torus(c, fw, 1.7, 0.13, colour=ARC, k=0.03, mat="glow")
    sc.torus(c, fw, 1.0, 0.1, colour=ARC_LT, k=0.03, mat="glow")
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 7, endpoint=False)):  # runic ticks and spokes
        dr = u_ * np.cos(a) + v_ * np.sin(a)
        sc.capsule(c + dr * 0.2, c + dr * 1.7, 0.1, None, ARC, k=0.02, mat="glow")
        sc.box(c + dr * 2.0, (0.12, 0.3, 0.06), 0.03, ARC_LT, axes=(np.cross(fw, dr), dr), k=0.02, mat="glow")
        sc.capsule(c + dr * 1.7, c + dr * 1.95, 0.09, None, ARC, k=0.02, mat="glow")
    sc.sphere(c, 0.35, ARC_LT, k=0.08, mat="glow")
    palm = (f.J["wristR"] + f.J["gripR"]) / 2
    sc.capsule(palm, c, 0.2, 0.15, ARC, k=0.03, mat="glow")
    thrust_rays(sc, c, fw, ARC, count=10, length=4.0, spread=0.6, bias=(0.25, 0, 0.1), rad=0.15, seed=12, r_in=0.4)
    # cable from the pack along the arm
    el = f.J["elbowR"]
    sc.chain([b + X * -1.6 + np.array([0, 0, -1.0]), f.J["shoulderR"] + Y * 0.9 + np.array([0, 0, -0.6]),
              el + Y * 0.6, w + (el - w) * 0.2], [0.12] * 4, M["BLACK"], k=0.05)
    sc.torus(w + (el - w) * 0.2, unit(w - el), 0.72, 0.18, colour=M["GUN_LT"], k=0.04)
    sc.sphere(w + (el - w) * 0.2 + fw * 0.2 + np.array([0, 0, 0.6]), 0.18, ARC, k=0.02, mat="glow")
    # field detector in the left hand: handle, a dial box, a tuning fork with a crystal between the tines
    g = f.J["gripL"]
    sc.capsule(g - sd_ * 0.8, g + sd_ * 0.7, 0.24, 0.24, M["POLY"], k=0.04)
    db = g + sd_ * 1.5
    sc.box(db, (0.55, 0.45, 0.6), 0.12, M["ARMOR_LT"], axes=(X, Y), k=0.06)
    q = sc.surface(db - Y * 3, Y)
    if q is not None:
        sc.cylinder(q - Y * 0.03, -Y, 0.32, 0.04, 0.02, ARC_LT, k=0.02, mat="glow")
    fs = db + sd_ * 0.7
    for s_ in (-1, 1):
        sc.capsule(fs + X * s_ * 0.35, fs + X * s_ * 0.35 + sd_ * 2.2, 0.12, 0.1, M["BRASS"], k=0.03)
    sc.capsule(fs - X * 0.35, fs + X * 0.35, 0.13, None, M["BRASS"], k=0.03)
    sc.octa(fs + sd_ * 1.4, 0.28, 1.8, ARC_LT, k=0.03, mat="glow")
    return f


# ---------------------------------------------------------------- leaders
def stripe_lines(sc, f, colour, angles, z0, z1, r_probe=6.0, half_w=0.42, th=0.05, step=0.55, cy=0.1):
    """Bold vertical stripes laid on whatever robe is built so far: for each angle, walk down from z1 to z0,
    probe the surface from outside toward the body axis and lay flat strips segment to segment."""
    for a in angles:
        pts = []
        for z in np.arange(z1, z0 - 1e-6, -step):
            ctr = f.t(0, cy, z)
            o = rot(f, (np.cos(a), np.sin(a), 0))
            q = sc.surface(ctr + o * r_probe, -o, reach=r_probe)
            if q is not None:
                pts.append((q, o))
        for (p0, o0), (p1, o1) in zip(pts[:-1], pts[1:]):
            d = p1 - p0
            ln = np.linalg.norm(d)
            if ln < 1e-3 or ln > step * 3:
                continue
            d = d / ln
            n = unit(o0 + o1)
            n = unit(n - d * np.dot(n, d))
            sc.box((p0 + p1) / 2 + n * 0.02, (half_w, ln / 2 + 0.06, th), 0.03, colour, axes=(np.cross(d, n), d),
                   k=0.05, sharp=0.95)


def ct_officer(sc):
    """The cult's field commander, striding and directing the line: oxblood robes in bold black stripes, a short
    black mantle with a brass collar, a bone sash, a crest of bone spines rising off his mask above a tall hood;
    sabre raised high in one hand, the other flung forward pointing the way, pistol at the belt."""
    C = ct.C
    BLACK, BONE_, STRIPE = "#1e1416", "#d8ccb4", "#b8a888"
    f = ct.cultist(sc, 18, mr.STRIDE, drop=0.7, lean=0.1, twist=0.3, head_turn=-0.2, head_tilt=-0.05, build="muscular")
    sc.material("matte", BLACK)
    sc.material("satin", STRIPE)
    angles = np.linspace(0, 2 * np.pi, 11, endpoint=False) + 0.11
    stripe_lines(sc, f, STRIPE, angles, 8.0, 16.6, r_probe=6.0, half_w=0.38)   # skirt
    stripe_lines(sc, f, STRIPE, angles, 16.9, 23.0, r_probe=5.0, half_w=0.3)   # body
    pt = unit(rot(f, (0.55, -1, 0.25)))
    place_hand(f, L, f.J["shoulderL"] + pt * 6.8, pt, (0, 0, -1), "open", pole=(1, 0.3, -0.6))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.8, -0.6, 4.6)), rot(f, (0, -0.5, 1)), rot(f, (1, 0, 0)), "grip",
               pole=(-1, 0.4, -0.5))
    for sd in (R, L):
        f.sleeve(sd, C["ROBE"], thick=0.24, flare=0.3, to=0.9, noise=(0.04, 5, 0))
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        for t in (0.35, 0.75):  # black bands on the sleeves
            sc.torus(wr + (el - wr) * (1 - t), unit(wr - el), 0.95, 0.16, colour=BLACK, k=0.05)
    # short black mantle with a brass collar and fringe
    ch = f.t(0, 0.3, 22.6)
    sc.ellipsoid(ch, (3.7, 2.55, 2.4), BLACK, shell=0.2, k=0.4, sharp=0.85, noise=(0.03, 5, 0),
                 clip=((0, 0, -1), ch + (0, 0, -1.3)), clipk=0.25)
    sc.torus(f.J["neck"] + (0, 0.15, -0.2), (0, 0.15, 1), 1.35, 0.32, colour=C["BRASS"], k=0.15)
    for a in np.linspace(0, 2 * np.pi, 22, endpoint=False):
        p = ch + rot(f, (np.cos(a) * 3.55, np.sin(a) * 2.4, -1.3))
        sc.capsule(p, p + (0, 0, -0.6), 0.1, 0.08, C["BRASS"], k=0.03)
    # bone sash over the left shoulder to the right hip, a knot and tails
    n = unit(rot(f, (-0.6, 0.02, 0.8)))
    sc.torus(f.t(0, 0.2, 20.6), n, 3.05, 0.26, Rv=2.05, colour=BONE_, k=0.08)
    kn = f.t(-2.0, -1.4, 17.2)
    sc.sphere(kn, 0.45, BONE_, k=0.1)
    for dx in (-0.3, 0.3):
        sc.box(kn + rot(f, (dx, -0.1, -1.4)), (0.3, 0.08, 1.3), 0.05, BONE_, axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))),
               k=0.1)
    # sabre raised high
    from characters2 import sword
    sword(sc, f.J["gripR"], f.J["gripaxisR"], 9.0, width=0.45, curved=0.1, blade=C["BLADE"], hilt=C["BRASS"],
          grip=BLACK, guard=1.5, thick=0.08)
    # pistol holstered at the left hip
    hl = f.J["hipL"] + rot(f, (1.5, -0.4, -0.2))
    sc.box(hl, (0.3, 0.6, 0.9), 0.15, BLACK, axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.06)
    sc.capsule(hl + (0, 0, 0.8), hl + rot(f, (0, 0.5, 1.6)), 0.26, 0.24, lg.C["WOOD"], k=0.04)
    sc.sphere(hl + rot(f, (0, 0.55, 1.7)), 0.3, C["BRASS"], k=0.04)
    # tall hood and crested mask
    ct.hood(sc, f)
    hp = f.hp
    hc = f.J["head"]
    hn = unit(hp(0, 0, 1) - hc)
    fw = unit(hp(0, -1, 0) - hc)
    sc.ellipsoid(hp(0, 0.6, 1.6), (1.4, 1.6, 1.9), C["ROBE"], axes=(unit(hp(1, 0, 0) - hc), unit(hp(0, 1, 0.5) - hc)),
                 k=0.4, noise=(0.03, 5, 0))  # the hood drawn up into a tall peak
    ct.mask(sc, f)
    for i, x in enumerate((-0.9, -0.45, 0.0, 0.45, 0.9)):  # crest of bone spines fanning up off the mask's brow
        b = hp(x * 0.55, -1.75, 1.0)
        tip = b + unit(hn * 1.0 + fw * 0.15 + unit(hp(1, 0, 0) - hc) * x * 0.5) * (2.8 - abs(x) * 1.0)
        sc.capsule(b, tip, 0.24, 0.06, C["MASK"], k=0.08, mat="gloss")
    sc.capsule(hp(-0.6, -1.7, 1.0), hp(0.6, -1.7, 1.0), 0.2, None, C["MASK"], k=0.08, mat="gloss")
    for sd in (R, L):  # rank: three brass studs on each shoulder
        for j in range(3):
            q = sc.surface(f.J["shoulder" + sd] + rot(f, (sgn(sd) * 0.4, -0.5 + 0.5 * j, 4)), (0, 0, -1))
            if q is not None:
                sc.sphere(q, 0.2, C["BRASS"], k=0.03)
    return f


def fmr_officer(sc):
    """The misremembered commander striding forward, cedar sword thrust out to point the advance: a taller bark
    helm crested with a fan of fern fronds and a great second rack of antlers, an exceptionally long billowing train of nightgown gauze, carved cedar
    breastplate, a sash of nightgown gauze, a horn of bark at the hip."""
    f = fae.fern_soldier(sc, 17, mr.STRIDE, drop=0.7, lean=0.1, twist=-0.35, head_turn=0.2, head_tilt=0.0,
                         build="avg")
    d = unit(rot(f, (0.15, -1, 0.25)))
    up_ = unit(np.array([0, 0, 1.0]) - d * d[2])
    side = np.cross(d, up_)
    g = f.J["shoulderR"] + d * 5.6 + np.array([0, 0, -0.6])
    grip(f, R, g, d, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.7))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.4, 1.2, -5.6)), (0, 0.3, -1), (-1, 0, 0), "relaxed",
               pole=(1, 0.4, -0.6))
    fae.finish(sc, f, 17, tines=4)
    # in place of a cape: an exceptionally long, billowing length of nightgown gauze, gathered across the shoulders
    # and streaming back and away on the wind in long tattered folds
    rng = np.random.default_rng(117)
    fwv = unit(rot(f, (0, -1, 0)))
    sc.ellipsoid(f.t(0, 0.9, 23.3), (2.9, 2.1, 1.15), fae.GAUZE, k=0.3, noise=(0.03, 5, 0),
                 clip=(fwv, f.t(0, -0.6, 23.3)), clipk=0.2)  # gathered over the shoulders
    wind = rot(f, (0.55, 1.0, 0.45))
    G = (fae.GAUZE, fae.GAUZE_MD, fae.GAUZE, fae.GAUZE_DK)
    for i, x in enumerate(np.linspace(-2.4, 2.4, 7)):
        o = f.t(x, 6, 23.0 - 0.25 * abs(x))
        q = sc.surface(o, unit(f.t(x, 0, 23.0) - o))
        top = (q if q is not None else f.t(x, 1.8, 23.0)) + rot(f, (0, -0.1, 0))
        fae.gauze(sc, top, (0, 0, -1), rot(f, (1, 0, 0)), rng.uniform(10.5, 13.0), 1.05 + 0.15 * (i % 2), G[i % 4],
                  rng, wind=wind * (0.75 + 0.08 * i), floor=3.6, n=7)
    with sc.scaled(1.4, pivot=f.J["gripR"]):
        fae.cedar_sword(sc, f.J["gripR"], d, up_, L=6.0)
    # carved cedar breastplate
    ch = f.J["chest"]
    fw = rot(f, (0, -1, 0))
    sc.ellipsoid(ch + fw * 0.2, (2.55, 1.9, 2.3), fae.CEDAR, shell=0.18, k=0.12, sharp=0.95,
                 clip=(-fw, ch + fw * 0.6), clipk=0.05, noise=(0.03, 7, 1))
    q = sc.surface(ch + fw * 5, -fw)
    if q is not None:  # carved spiral and leaf
        for r_ in (0.45, 0.85):
            sc.torus(q - fw * 0.02, fw, r_, 0.07, colour=fae.CEDAR_DK, k=0.02)
        sc.ellipsoid(q + fw * 0.05, (0.18, 0.06, 0.32), fae.AMBER, axes=(rot(f, (1, 0, 0)), fw), k=0.02, mat="glow")
    # nightgown sash, left shoulder to right hip, a knot with trailing tails
    n = unit(rot(f, (-0.6, 0.02, 0.8)))
    sc.torus(f.t(0, 0.2, 20.6), n, 3.1, 0.28, Rv=2.1, colour=fae.GAUZE, k=0.1, noise=(0.03, 6, 0))
    kn = f.t(-2.1, -1.3, 17.1)
    sc.sphere(kn, 0.5, fae.GAUZE, k=0.12)
    for i, dx in enumerate((-0.35, 0.3)):
        sc.chain([kn, kn + rot(f, (dx, -0.2, -1.3)), kn + rot(f, (dx * 1.6, 0.1, -2.6 - 0.5 * i))],
                 [0.3, 0.26, 0.14], fae.GAUZE, k=0.1)
    # the taller helm: a second, bigger rack of antlers and a fan of fern fronds as a crest
    hp, hc = f.hp, f.J["head"]
    hn = unit(hp(0, 0, 1) - hc)
    hf = unit(hp(0, -1, 0) - hc)
    fae.antlers(sc, hp(0, 0.35, 1.7), hf, hn, size=0.95, tines=4, spread=1.15)
    for i, a in enumerate(np.linspace(-0.6, 0.6, 5)):
        root = hp(0, -0.6 + 0.6 * i, 2.2)
        dd = unit(hn * 1.0 - hf * 0.25 + unit(hp(1, 0, 0) - hc) * a * 0.15)
        fae.frond(sc, root, dd, -hf, 2.8 + 0.6 * (1 - abs(a)), fae.FERN_LT if i % 2 else fae.FERN, n=7)
    sc.sphere(hp(0, -2.0, 1.2), 0.32, fae.AMBER, k=0.03, mat="glow")  # amber gem on the brow
    # bark horn at the left hip
    h = f.J["hipL"] + rot(f, (1.7, 0.4, -0.3))
    sc.chain([h, h + rot(f, (0.4, -0.8, -0.7)), h + rot(f, (0.3, -1.8, -0.4))], [0.22, 0.34, 0.55], fae.BARK_LT,
             k=0.1, noise=(0.03, 7, 1))
    sc.torus(h + rot(f, (0.3, -1.8, -0.4)), rot(f, (0, -1, 0.2)), 0.55, 0.1, colour=fae.CEDAR_DK, k=0.03)
    return f


SUPPORT = {"sq_bearer": sq_bearer, "rd_bearer": rd_bearer, "ma_bearer": ma_bearer, "ct_bearer": ct_bearer,
           "fmr_bearer": fmr_bearer, "rd_medic": rd_medic, "ct_medic": ct_medic, "fmr_medic": fmr_medic,
           "ma_chaplain": ma_chaplain, "ma_arcanist": ma_arcanist,
           "ct_officer": ct_officer, "fmr_officer": fmr_officer}
