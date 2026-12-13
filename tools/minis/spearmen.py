"""Pikemen: one soldier per army carrying a very long spear (2-2.5 times the figure's height), its butt planted on
the base so the pole is held at the hands and the ground, with a second weapon stowed (scabbard, holster, belt
hook or slung on the back).
  elf_pike     moonleaf pike: a pale carved shaft and a long leaf blade over crescent wings, held upright at the
               port and sloped back over the shoulder; moon-blade sheathed at the hip
  fmr_pike     briar pike: a living blackthorn pole, thorns spiralling up it, a great hooked thorn for a point;
               sloped over her left shoulder; a cedar sword in a bark scabbard
  kobold_pike  drake-hook pike, far too long for its owner: two poles spliced with rope, a dragon-headed socket
               spitting a spike, a bill-hook and a back fluke; the kobold hugs it upright, a cleaver on its belt
  orc_pike     cleaver-pike: a sawback cleaver blade on a spike, braced against a charge, war rifle slung
  lg_pike      trench lance: an ash pole with a long socket-bayonet head and a pennon, kneeling braced in the front
               rank; revolver holstered
Shared pieces: on_pike (a point on the pike at a height), take_pike (both hands on the pole), check (reach and
head clearance printout), streamer (a rippling pennon)."""
import numpy as np

from body import R, L, sgn
from scene import unit, perp_frame
from sdf import eval_list
from marines import grip_on, rot

import elfarmy as ea
import fae
import kobolds as kb
import greenskins as gs
import legion as lg
from squad import KNEEL, KNEEL_DROP


# ---------------------------------------------------------------- shared
def on_pike(B, d, z):
    """Point of the pike (butt B, direction d) at height z."""
    return B + d * ((z - B[2]) / d[2])


def take_pike(f, B, d, zR, zL, poleR=(-1, 0.3, -0.6), poleL=(1, 0.2, -0.8), tag=""):
    """Both hands closed round the pole at heights zR, zL; palms face from the shoulder toward the pole."""
    for sd, z, pole in ((R, zR, poleR), (L, zL, poleL)):
        g = on_pike(B, d, z)
        grip_on(f, sd, g, d, g - f.J["shoulder" + sd], pole=pole)
        reach = np.linalg.norm(g - f.J["shoulder" + sd])
        if reach > 7.9:
            print(f"  {tag} pike: {sd} hand reach {reach:.1f} (stretched)")


def check(tag, f, B, d, Lp, head=None, hr=0.0):
    """Print the tip's overhang and the pike's clearance from the head centre."""
    tip = B + d * Lp
    hc = f.J["head"] if head is None else head
    t = np.clip(np.dot(hc - B, d), 0, Lp)
    clr = np.linalg.norm(B + d * t - hc)
    print(f"  {tag} pike: butt r={np.hypot(*B[:2]):.1f} tip {np.round(tip, 1)} (r={np.hypot(*tip[:2]):.1f}), "
          f"head clearance {clr - hr:.1f}")
    return tip


def streamer(sc, top, d, side, length, width, colour, seed=0, amp=0.35, n=10, thick=0.1, tails=True):
    """A pennon flying from a pole: starts at `top` along the pole (d) and streams out along `side`, rippling and
    sagging a little; optionally swallow-tailed."""
    d, side = unit(d), unit(side)
    side = unit(side - d * np.dot(side, d))
    nrm = np.cross(d, side)
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6)
    prev = None
    for i in range(n):
        u = (i + 0.5) / n
        h = width * (1 - 0.35 * u)
        c = top + side * (u * length) - d * (h / 2 + 0.25 * u * u * length * 0.3) + nrm * amp * np.sin(u * 7 + ph)
        if tails and u > 0.75:
            for e in (-1, 1):
                sc.box(c + d * e * h * 0.3, (length / n * 0.65, h * 0.2, thick), 0.04, colour,
                       axes=(side, d), k=0.08)
        else:
            sc.box(c, (length / n * 0.65, h / 2, thick), 0.04, colour, axes=(side, d), k=0.08)
        prev = c
    return prev


# ---------------------------------------------------------------- elf
def moonleaf_pike(sc, B, d, Lp, face):
    """Pale carved shaft with gilt bands, a silver butt spike, crescent wings below a long leaf blade with a raised
    midrib and a gilt vein, a moonstone in the socket, an ivory streamer."""
    E = ea.E
    d = unit(d)
    w = unit(face - d * np.dot(face, d))      # the blade's flat faces the viewer; w runs across it
    w = unit(np.cross(d, w))
    top = B + d * (Lp - 9.0)
    sc.capsule(B + d * 0.6, top, 0.37, 0.34, E["WOOD"], k=0.04, noise=(0.015, 9, 1))
    sc.capsule(B, B + d * 1.2, 0.28, 0.38, E["SILVER"], k=0.04)                       # butt spike
    sc.sphere(B + d * 0.15, 0.24, E["SILVER"], k=0.03)
    for t in np.arange(6.0, Lp - 10.0, 9.0):
        sc.torus(B + d * t, d, 0.37, 0.09, colour=E["GOLD"], k=0.02)
    s0 = top
    sc.capsule(s0 - d * 1.6, s0 + d * 0.9, 0.44, 0.36, E["SILVER"], k=0.05)            # socket
    sc.torus(s0 - d * 1.6, d, 0.44, 0.1, colour=E["GOLD"], k=0.02)
    v = np.cross(d, w)
    sc.octa(s0 - d * 0.4 + v * 0.32, 0.22, 1.4, E["MOON"], k=0.02, mat="glow")       # moonstone
    sc.octa(s0 - d * 0.4 - v * 0.32, 0.22, 1.4, E["MOON"], k=0.02, mat="glow")
    for s_ in (-1, 1):  # crescent wings: horns sweeping up beside the blade
        sc.chain([s0 + d * 0.3, s0 + w * s_ * 1.0 + d * 0.2, s0 + w * s_ * 1.6 + d * 0.9, s0 + w * s_ * 1.5 + d * 1.7],
                 [0.24, 0.2, 0.14, 0.06], E["SILVER"], k=0.05)
    bc = s0 + d * 5.0
    sc.ellipsoid(bc, (1.3, 4.7, 0.17), E["STEEL"], axes=(w, d), k=0.06, sharp=0.97, mat="metal")  # leaf blade
    sc.capsule(s0 + d * 0.8, bc + d * 4.2, 0.2, 0.05, E["SILVER"], k=0.04)             # midrib
    for s_ in (-1, 1):
        sc.capsule(bc - d * 1.6 + w * s_ * 0.2, bc + d * 0.6 + w * s_ * 0.55, 0.05, 0.03, E["GOLD"], k=0.02)
    with sc.tag("streamer"):
        sc.torus(s0 - d * 2.0, d, 0.33, 0.1, colour=E["IVORY"], k=0.03)
        streamer(sc, s0 - d * 2.0, d, -w + v * 0.3, 7.0, 1.3, E["IVORY"], seed=3, amp=0.4)


def cloth_over(sc, a, d, L, colour, r_rod=0.33):
    """A rod (a sheathed sword) running from a along d for L out through the cloak, the cloth on its top side
    only: call it after the cloak and before the rod. The cloth parts in a short slit below where the rod comes
    out, so its underside is bare over the dark opening, while above it the cloth is lifted and rides over its top
    like a lean-to, with a soft bulge and two gentle folds running up off it. Returns the point where the rod
    leaves the cloth (None if it misses)."""
    d = unit(d)
    P = sc.surface(a + d * L, -d, reach=L)  # the cloak's outer face, met coming back from the rod's far end
    if P is None:
        return None
    T = sc.table
    g = np.array([eval_list(T, np.array([P + o], np.float32))[0] - eval_list(T, np.array([P - o], np.float32))[0]
                  for o in np.eye(3) * 0.05])
    n = unit(g)  # the cloth's outward normal there
    up = unit(np.array([0, 0, 1.0]) - n * n[2])  # up the cloth, and across it
    side = unit(np.cross(n, up))
    # the slit: probe the bare cloth first, then cut a shallow parting that widens a little as it falls
    t1 = d - n * np.dot(d, n)  # under the rod: the slit runs the way it leaves the cloth
    t1 = unit(t1) if np.linalg.norm(t1) > 0.2 else -up
    cuts = []
    for v in np.arange(0.0, 1.61, 0.2):
        p0 = P + t1 * v
        Q = sc.surface(p0 + n * 1.5, -n, reach=3.0)
        if Q is None or abs(np.dot(Q - p0, n)) > 0.6:
            break
        cuts.append(Q - n * 0.05)
    for i in range(len(cuts) - 1):
        f0, f1 = i / max(1, len(cuts) - 1), (i + 1) / max(1, len(cuts) - 1)
        sc.capsule(cuts[i], cuts[i + 1], 0.3 + 0.1 * f0, 0.3 + 0.1 * f1, None, op="s", k=0.06)
    # the lean-to: cloth from above the rod out along its top, resting on it
    rup = unit(up - d * np.dot(up, d))  # the rod's top side
    tip = P + d * 0.9 + rup * (r_rod + 0.15)
    sc.ellipsoid(P + up * 0.95 - n * 0.05, (1.25, 1.35, 0.45), colour, axes=(side, up), k=0.5)  # the bulge
    sc.capsule(P + up * 1.1 - n * 0.15, tip, 0.5, 0.28, colour, k=0.4)
    for s_ in (-1, 1):  # two gentle folds running up off it
        u = unit(up + side * 0.75 * s_)
        pts = []
        for t in np.linspace(0.7, 2.6, 6):
            q = sc.surface(P + u * t + n * 1.5, -n, reach=3.0)
            if q is None or abs(np.dot(q - (pts[-1] if pts else P), n)) > (0.6 if pts else 1.2):
                break  # off the cloth's edge, or onto something else
            pts.append(q)
        if len(pts) > 2:
            sc.chain(pts, list(np.linspace(0.22, 0.06, len(pts))), colour, k=0.3)
    return P


def elf_pike(sc):
    """Pikeman of the elven host at the port: striding, the moonleaf pike grounded ahead of the leading foot and
    sloped back over the right shoulder, left hand crossing high on the pole; moon-blade sheathed on the left hip,
    plumed helm, cloak swept back."""
    seed = 24
    f = ea.elf(sc, seed, ea.POISED, drop=0.6, lean=0.03, twist=-0.15, head_turn=0.25, head_tilt=-0.05, build="avg")
    d = unit((-0.17, 0.2, 1.0))
    B = on_pike(f.t(-2.9, -3.4, 18.0), d, 3.15)
    take_pike(f, B, d, 18.5, 22.6, poleR=(-1, 0.5, -0.5), poleL=(0.6, -0.6, -1), tag="elf")
    Lp = 60.0
    check("elf", f, B, d, Lp, hr=2.0)
    ea.finish(sc, f, seed, plume=ea.E["IVORY"])
    moonleaf_pike(sc, B, d, Lp, np.array([0, -1.0, 0]))
    # the moon-blade sheathed on the left hip, hilt forward
    sd_ = unit(rot(f, (0.35, 0.9, -0.55)))
    top = f.J["hipL"] + rot(f, (1.15, -1.1, 0.6))
    print("elf pike: sword leaves the cloak at", cloth_over(sc, top, sd_, 7.4, ea.E["NIGHT"]))
    ea.scabbard(sc, top, sd_, L=7.4)
    with sc.tag("hilt"):
        sc.capsule(top - sd_ * 0.2, top - sd_ * 1.0, 0.36, 0.3, ea.E["SILVER"], k=0.05)  # throat and guard
        for s_ in (-1, 1):
            q = top - sd_ * 0.35
            sc.chain([q, q + rot(f, (s_ * 0.8, 0, 0.1)), q + rot(f, (s_ * 1.0, 0, 0)) + sd_ * 0.5], [0.16, 0.12, 0.05],
                     ea.E["SILVER"], k=0.04)
    sc.torus(f.t(0, 0.1, 17.0), unit(rot(f, (0.25, 0, 1))), 2.55 * f.w + 0.2, 0.12, Rv=1.9, colour=ea.E["LEATHER"],
             k=0.06)  # sword belt
    return f


# ---------------------------------------------------------------- fae
def briar_pike(sc, B, d, Lp, seed=0):
    """Living blackthorn: a knotted dark pole, thorns spiralling up it, a sprouting twig with leaves and berries,
    moss lashings below a great hooked thorn of pale antler-bone, flint barbs."""
    d = unit(d)
    u, v = perp_frame(d)
    rng = np.random.default_rng(seed)
    top = B + d * (Lp - 7.0)
    n = 14
    pts = [B + (top - B) * t + (u * np.sin(t * 23) + v * np.cos(t * 17)) * 0.12 for t in np.linspace(0, 1, n)]
    sc.chain(pts, [0.48] + [0.4 - 0.02 * (i % 3) for i in range(n - 2)] + [0.36], fae.BARK, k=0.08,
             noise=(0.03, 6, 1))
    sc.ellipsoid(B + d * 0.5, (0.6, 0.6, 0.75), fae.BARK, axes=(u, v), k=0.15, noise=(0.05, 5, 0))  # root knob
    for i in range(1, 22):  # thorns spiralling up the pole
        t = 2.0 + i * (Lp - 12.0) / 22
        a = i * 2.3
        o = u * np.cos(a) + v * np.sin(a)
        p = B + d * t + o * 0.28
        sc.capsule(p, p + o * 0.75 + d * 0.3, 0.15, 0.03, fae.BARK_LT, k=0.04)
    for t in (Lp * 0.33, Lp * 0.56):  # knots
        sc.sphere(B + d * t + u * 0.18, 0.4, fae.BARK, k=0.12)
    tw = B + d * (Lp * 0.56)  # a sprouting twig with two leaves and berries
    tw2 = tw + u * 1.4 + d * 1.1
    sc.capsule(tw, tw2, 0.12, 0.06, fae.BARK_LT, k=0.04)
    for s_, off in ((1, 0.0), (-1, 0.5)):
        lc = tw + u * (0.7 + off) + d * (0.6 + off * 0.6) + v * s_ * 0.5
        sc.ellipsoid(lc, (0.35, 0.75, 0.09), fae.FERN_LT, axes=(v * s_ + u * 0.3, d + u * 0.4), k=0.04)
    for j in range(3):
        sc.sphere(tw2 + rng.normal(0, 0.18, 3), 0.2, fae.BERRY, k=0.04, mat="gloss")
    for t in np.linspace(-0.6, 0.6, 5):  # moss lashing under the point
        sc.torus(top + d * t, d, 0.38, 0.1, colour=fae.MOSS, k=0.03, noise=(0.03, 8, 0))
    # the great thorn: a long curved point, swelling from the socket and hooking slightly
    tp = [top + d * 0.3, top + d * 2.5 + u * 0.15, top + d * 4.6 + u * 0.45, top + d * 6.4 + u * 0.95,
          top + d * 7.6 + u * 1.6]
    sc.chain(tp, [0.62, 0.55, 0.42, 0.24, 0.06], fae.ANTLER, k=0.15, sharp=0.97)
    for s_ in (-1, 1):  # two knapped flint barbs lashed either side
        b0 = top + d * 1.0 + v * s_ * 0.4
        sc.ellipsoid(b0 + v * s_ * 0.6 - d * 0.3, (0.16, 0.85, 0.32), fae.FLINT, axes=(u, unit(v * s_ - d * 0.5)),
                     k=0.05, sharp=0.97, noise=(0.04, 6, 0))


def bark_scabbard(sc, top, d, L=6.4):
    """A cedar sword sheathed in a bark scabbard; the branch crossguard and acorn pommel show."""
    d = unit(d)
    u, v = perp_frame(d)
    sc.capsule(top, top + d * L, 0.42, 0.3, fae.BARK, k=0.06, noise=(0.03, 7, 1))
    for t in (0.3, L - 0.5):
        sc.torus(top + d * t, d, 0.42, 0.09, colour=fae.MOSS, k=0.03)
    sc.capsule(top - d * 0.1 + u * 0.9, top - d * 0.1 - u * 0.9, 0.16, None, fae.CEDAR_DK, k=0.04)   # crossguard
    sc.capsule(top - d * 0.2, top - d * 1.9, 0.22, 0.2, fae.MOSS, k=0.04, noise=(0.02, 10, 2))       # vine hilt
    sc.ellipsoid(top - d * 2.15, (0.3, 0.3, 0.32), fae.CONE, axes=(u, v), k=0.06, noise=(0.04, 9, 0))  # acorn


def fmr_pike(sc):
    """Fern soldier striding with a briar pike grounded ahead of her right foot and sloped back over her left
    shoulder, right hand crossing high, a few badly trimmed branches still left on the shaft; a cedar sword in a
    bark scabbard on her right hip."""
    seed = 11
    f = fae.fern_soldier(sc, seed, fae.STRIDE, drop=0.7, lean=0.05, twist=0.25, head_turn=-0.35, head_tilt=-0.05)
    d = unit((0.2, 0.18, 1.0))
    B = on_pike(f.t(2.9, -3.3, 18.0), d, 3.15)
    take_pike(f, B, d, 22.4, 18.2, poleR=(-0.6, -0.6, -1), poleL=(1, 0.5, -0.5), tag="fae")
    Lp = 56.0
    check("fae", f, B, d, Lp, hr=2.2)
    bark_scabbard(sc, f.J["hipR"] + rot(f, (-1.3, -1.0, 0.5)), unit(rot(f, (-0.35, 0.85, -0.6))), L=6.6)
    fae.finish(sc, f, seed, fruit=False)
    briar_pike(sc, B, d, Lp, seed)
    # nobody trimmed it properly: side branches left on the shaft, sawn short, broken off or still in leaf, all on
    # the side away from her and clear of her grips
    hc = f.J["head"]
    for t, ang, ln, kind in ((8.5, 0.3, 2.4, "leaf"), (29.0, -0.5, 2.0, "stub"), (37.5, 0.6, 3.0, "fork"),
                             (44.0, -0.2, 1.6, "stub")):
        p = B + d * t
        away = p - hc
        away = unit(away - d * np.dot(away, d))
        side = np.cross(d, away)
        o = unit(away * np.cos(ang) + side * np.sin(ang))
        dr = unit(o + d * 0.9)                               # growing up and out, as branches do
        tip = p + dr * ln
        sc.capsule(p + o * 0.15, tip, 0.26, 0.15, fae.BARK, k=0.1, noise=(0.03, 7, 1))
        sc.sphere(p + o * 0.3, 0.34, fae.BARK, k=0.12)        # the swelling where it leaves the shaft
        if kind == "stub":                                   # a hacked-off end, pale wood showing
            sc.cylinder(tip, dr, 0.17, 0.05, 0.02, fae.BARK_LT, k=0.02)
        elif kind == "fork":
            for s_ in (-1, 1):
                t2 = tip + unit(dr + side * s_ * 0.8) * 1.3
                sc.capsule(tip, t2, 0.15, 0.1, fae.BARK, k=0.05)
                sc.ellipsoid(t2 + unit(dr + side * s_ * 0.8) * 0.4, (0.3, 0.6, 0.08), fae.FERN_LT,
                             axes=(side, unit(dr + side * s_ * 0.8)), k=0.04)
        else:
            for s_ in (-1, 1):                               # two leaves still on it
                lc = tip - dr * 0.4 + side * s_ * 0.45
                sc.ellipsoid(lc, (0.3, 0.65, 0.08), fae.FERN_LT, axes=(side * s_ + dr * 0.3, unit(dr + side * s_)),
                             k=0.04)
        sc.capsule(p + o * 0.3 + dr * ln * 0.5, p + o * 0.3 + dr * ln * 0.5 + unit(o - d * 0.3) * 0.5, 0.1, 0.03,
                   fae.BARK_LT, k=0.03)                      # a thorn on the branch
    return f


# ---------------------------------------------------------------- kobold
def drake_pike(sc, B, d, Lp, side):
    """Two poles spliced with rope, iron bands, a dragon-headed socket spitting a long square spike, a bill-hook
    curling down off one side and a back fluke, a rag pennant. Rig units (drawn inside the KS block)."""
    K = kb.K
    d = unit(d)
    w = unit(side - d * np.dot(side, d))
    v = np.cross(d, w)
    sp = Lp * 0.45                                   # the splice
    sc.capsule(B + d * 0.8, B + d * (sp + 3.0), 0.55, 0.5, K["WOOD_DK"], k=0.05, noise=(0.03, 7, 1))
    top = B + d * (Lp - 11.0)
    sc.capsule(B + d * (sp - 3.0) + v * 0.35, top, 0.5, 0.46, K["WOOD"], k=0.05, noise=(0.03, 7, 1))
    for t in np.linspace(sp - 2.4, sp + 2.4, 7):  # rope splice
        sc.torus(B + d * t + v * 0.18, d, 0.75, 0.17, colour=K["ROPE"], k=0.04, noise=(0.02, 8, 0))
    sc.capsule(B, B + d * 1.4, 0.4, 0.6, K["IRON"], k=0.05)   # iron butt cap
    for t in (Lp * 0.2, Lp * 0.7):
        sc.torus(B + d * t, d, 0.55, 0.15, colour=K["IRON"], k=0.03)
    for t in (Lp * 0.25, Lp * 0.62):
        kb.claw_marks(sc, B + d * t - v * 0.5, -v, d, s=0.6)
    # the drake-head socket, swallowing the pole and spitting the spike
    kb.dragon_snout(sc, top + d * 1.6, d, -w, r=1.1)
    sc.capsule(top - d * 1.0, top + d * 1.2, 0.85, 0.95, K["IRON"], k=0.08, mat="metal")
    sp0 = top + d * 3.0
    sc.capsule(sp0 - d * 0.6, sp0 + d * 9.0, 0.62, 0.06, K["IRON_LT"], k=0.04, sharp=1.0, mat="metal")       # spike
    for s_ in (-1, 1):
        sc.box(sp0 + d * 3.0 + v * s_ * 0.0, (0.1, 2.6, 0.55), 0.04, K["IRON_LT"], axes=(v, d), k=0.05,
               clip=(unit(d * 0.6 - v * s_), sp0 + d * 5.6), mat="metal")                       # fuller ridge
    hk = top + d * 0.2  # bill-hook: out along w, curling down
    sc.chain([hk, hk + w * 1.6 + d * 0.6, hk + w * 3.0 + d * 0.5, hk + w * 3.6 - d * 0.6, hk + w * 3.2 - d * 1.6],
             [0.42, 0.4, 0.33, 0.22, 0.08], K["IRON"], k=0.06, sharp=1.0, mat="metal")
    sc.ellipsoid(hk + w * 1.7 + d * 0.2, (1.4, 0.75, 0.16), K["IRON"], axes=(w, d), k=0.08, mat="metal")
    sc.chain([hk - w * 0.4, hk - w * 1.5 + d * 0.5, hk - w * 2.3 + d * 1.6], [0.4, 0.28, 0.07], K["IRON_DK"],
             k=0.05, mat="metal")                                                                  # back fluke
    with sc.tag("pennant"):
        sc.torus(top - d * 2.2, d, 0.62, 0.18, colour=K["RAG"], k=0.04)
        streamer(sc, top - d * 2.2, d, -w + v * 0.4, 7.5, 2.4, K["RAG"], seed=5, amp=0.5, thick=0.14)


def kobold_pike(sc):
    """A kobold with a pike three times its own height, hugging the pole upright and leaning back against the
    sway of it, tongue out with effort, cleaver hooked on its belt and a candle on its cap."""
    seed = 31
    kb.kb_base(sc, seed)
    BR = (((-2.3, 0.3, 10.2), (-2.7, 1.6, 4.2), (-0.45, -1, 0)), ((2.2, -1.9, 10.0), (2.6, -2.6, 4.1), (0.35, -1, 0)))
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, BR, drop=0.7, lean=-0.12, twist=-0.25, turn=0.35, tilt=-0.2, build="avg",
                      kit=dict(pouches=3, coil=False))
        d = unit((-0.1, 0.12, 1.0))
        B = on_pike(f.t(-2.9, -3.6, 19.5), d, 3.2)
        take_pike(f, B, d, 19.0, 23.4, poleR=(-1, 0.3, -0.6), poleL=(1, -0.4, -0.8), tag="kobold")
        Lp = 92.0
        hc = f.J["neck"] + kb.KH * (f.J["head"] - f.J["neck"])
        check("kobold(rig)", f, B, d, Lp, head=hc, hr=2.9)
        drake_pike(sc, B, d, Lp, np.array([1.0, 0.3, 0]))
        c = f.J["hipL"] + rot(f, (1.5, -0.4, 0.4))  # cleaver hooked on the left of the belt, blade down
        kb.cleaver(sc, c, unit(rot(f, (0.15, 0.25, -1))), rot(f, (0, -1, 0)), length=4.2)
        kb.uniform(sc, f)
        kb.cap(sc, f, "candle", seed=seed, face="round")
    return kb.finish(sc, f)


# ---------------------------------------------------------------- orc
def cleaver_pike(sc, B, d, Lp, edge, seed=0):
    """Dark iron-banded haft with a sawtooth collar, a broad sawback cleaver blade riveted beside a long spike,
    a trophy skull and leather strips hung under the head."""
    G = gs.G
    d = unit(d)
    b = unit(edge - d * np.dot(edge, d))
    s = np.cross(d, b)
    top = B + d * (Lp - 9.5)
    sc.capsule(B + d * 0.8, top + d * 0.5, 0.4, 0.37, G["WOOD_DK"], k=0.05, noise=(0.03, 7, 1))
    sc.capsule(B, B + d * 1.6, 0.36, 0.5, G["IRON"], k=0.05)                        # butt spike collar
    sc.capsule(B + d * 0.2, B - d * 0.1, 0.18, None, G["IRON"], k=0.03)
    for t in np.arange(5.0, Lp - 12.0, 8.5):
        sc.torus(B + d * t, d, 0.42, 0.13, colour=G["IRON"], k=0.03)
        gs.rivet_row(sc, B + d * t - s * 0.5, B + d * t - s * 0.5, 1, r=0.1)
    gr = B + d * 17.0  # leather grip wraps where the hands go
    sc.capsule(gr, gr + d * 12.0, 0.44, None, G["LEATHER"], k=0.04, noise=(0.03, 10, 2))
    sc.capsule(top - d * 1.0, top + d * 1.8, 0.55, 0.48, G["IRON"], k=0.06)         # socket
    gs.saw_teeth(sc, top - d * 1.0 + b * 0.5, top - d * 1.0 - b * 0.5, -d, s, 4, G["IRON"], ln=0.45, r=0.14)
    sc.capsule(top + d * 1.5, top + d * 9.5, 0.4, 0.05, G["STEEL"], k=0.04, sharp=1.0, mat="metal")  # spike
    # the cleaver blade: a slab out along b from the socket, sawtooth spine down the back
    L_, W_ = 6.0, 2.6
    c = top + d * (1.4 + L_ / 2) + b * (W_ * 0.55)
    clip = (unit(d + b * 0.8), top + d * (1.4 + L_) + b * W_ * 0.3)
    sc.box(c, (W_ * 0.55, L_ / 2, 0.14), 0.06, G["IRON"], axes=(b, d), k=0.05, sharp=1.0, clip=clip,
           noise=(0.02, 5, 0))
    sc.box(c + b * (W_ * 0.5), (0.13, L_ / 2 - 0.1, 0.11), 0.04, G["STEEL"], axes=(b, d), k=0.04, sharp=1.0,
           clip=clip, mat="metal")                                                   # ground edge
    gs.saw_teeth(sc, top + d * 1.6 - b * 0.35, top + d * 6.0 - b * 0.35, -b, d, 6, G["IRON"], ln=0.5, r=0.14)
    gs.rivet_row(sc, top + d * 2.0 + b * 0.8 + s * 0.16, top + d * 5.6 + b * 0.8 + s * 0.16, 3)
    sc.cylinder(c + b * 0.3 + d * 1.2, s, 0.3, 0.3, 0.03, None, op="s", k=0.02)     # hanging hole
    # a trophy skull and leather strips hung under the head
    hang = top - d * 2.2
    sc.torus(hang, d, 0.5, 0.12, colour=G["LEATHER_DK"], k=0.03)
    sc.capsule(hang - b * 0.5, hang - b * 0.9 - d * 1.2, 0.08, None, G["LEATHER_DK"], k=0.02)
    sk = hang - b * 1.0 - d * 2.0
    sc.ellipsoid(sk, (0.75, 0.85, 0.8), G["BONE"], axes=(b, s), k=0.15)
    for e in (-1, 1):
        sc.sphere(sk - s * 0.65 + b * e * 0.3 + d * 0.15, 0.2, G["BLACK"], k=0.04)
    sc.ellipsoid(sk - s * 0.4 - d * 0.6, (0.5, 0.35, 0.3), G["BONE"], axes=(b, s), k=0.1)
    for e, ln in ((1, 3.0), (-1, 2.4)):
        sc.capsule(hang + b * e * 0.45 + s * 0.2, hang + b * e * 0.7 - d * ln + s * 0.3, 0.12, 0.08, G["RAG"],
                   k=0.03, noise=(0.03, 6, 0))


def orc_pike(sc):
    """Orc set to receive a charge: side-on in a deep crouch, the cleaver-pike's butt planted behind his back heel,
    left fist high on the pole, right low; war rifle slung across his back; roaring past his shoulder."""
    seed = 9
    SET = (((-2.6, 1.6, 9.0), (-3.0, 4.0, 4.2), (-0.7, -0.7, 0)), ((2.4, -3.6, 9.4), (2.6, -4.4, 4.1), (0.4, -1, 0)))
    f = gs.orc_body(sc, seed, SET, drop=1.4, lean=0.12, twist=-0.9, head_turn=0.9, head_tilt=-0.05)
    gs.orc_kit(sc, f)
    gs.slung_rifle(sc, f, side=1)
    d = unit((0.0, -0.37, 1.0))
    B = np.array([-4.4, 8.2, 3.15])
    take_pike(f, B, d, 15.5, 23.0, poleR=(-0.2, 1, -0.6), poleL=(1, -0.3, -1), tag="orc")
    Lp = 60.0
    check("orc", f, B, d, Lp, hr=2.4)
    gs.orc_arms(sc, f)
    cleaver_pike(sc, B, d, Lp, np.array([-1.0, -0.2, 0]), seed)
    gs.orc_face(sc, f, hair="topknot", helm="pot", paint="claw", mouth="roar")
    return f


# ---------------------------------------------------------------- legion
def trench_lance(sc, B, d, Lp, side):
    """Ash pole, brass ferrule, a long socket-bayonet head (cruciform blade on langets), a small red pennon."""
    C = lg.C
    d = unit(d)
    w = unit(side - d * np.dot(side, d))
    v = np.cross(d, w)
    top = B + d * (Lp - 9.0)
    sc.capsule(B + d * 0.6, top, 0.35, 0.32, C["WOOD"], k=0.04, noise=(0.015, 9, 1))
    sc.capsule(B, B + d * 1.4, 0.26, 0.35, C["BRASS"], k=0.04)                        # brass ferrule
    for t in (Lp * 0.3, Lp * 0.33):
        sc.torus(B + d * t, d, 0.37, 0.08, colour=C["LEATHER"], k=0.02)             # grip bindings
    sc.capsule(top - d * 2.2, top + d * 0.6, 0.38, 0.33, C["STEEL"], k=0.04)         # socket
    for s_ in (-1, 1):  # langets riveted down the pole
        sc.box(top - d * 3.2 + w * s_ * 0.3, (0.08, 1.3, 0.18), 0.04, C["STEEL"], axes=(w, d), k=0.03)
        sc.sphere(top - d * 3.6 + w * s_ * 0.37, 0.09, C["BRASS"], k=0.02)
    sc.torus(top - d * 2.2, d, 0.38, 0.09, colour=C["BRASS"], k=0.02)
    sc.cylinder(top + d * 0.75, d, 0.48, 0.15, 0.06, C["STEEL"], k=0.03)            # muzzle-ring collar
    b0 = top + d * 0.9
    for a_ in (w, v):  # cruciform bayonet blade: two crossed tapering fins and a needle point
        sc.ellipsoid(b0 + d * 4.0, (0.55, 4.2, 0.09), C["STEEL"], axes=(a_, d), k=0.05, sharp=1.0, mat="metal")
    sc.capsule(b0, b0 + d * 8.3, 0.2, 0.04, C["STEEL"], k=0.04, mat="metal")
    with sc.tag("pennon"):
        streamer(sc, top - d * 3.8, d, -w + v * 0.2, 5.6, 2.2, C["RED"], seed=7, amp=0.35, thick=0.1)


def lg_pike(sc):
    """Front-rank legionary kneeling to receive cavalry, side-on behind a long trench lance whose butt is planted
    by his right heel, both fists on the pole; revolver holstered, helmet, gas-mask satchel."""
    f = lg.soldier(sc, 23, legs=KNEEL, drop=KNEEL_DROP, skin=2, lean=0.08, twist=-1.0, head_turn=0.9, head_tilt=0.12)
    lg.dress_body(sc, f)
    d = unit((0.0, -0.42, 1.0))
    B = np.array([-4.5, 7.6, 3.15])
    # left fist high on the pole out in front of the chest, elbow down and forward clear of the body
    take_pike(f, B, d, 12.2, 19.7, poleR=(-0.2, 1, -0.6), poleL=(-0.5, -1, -1.8), tag="lg")
    Lp = 56.0
    check("lg", f, B, d, Lp, hr=2.3)
    lg.dress_arms(sc, f)
    trench_lance(sc, B, d, Lp, np.array([-1.0, -0.1, 0]))
    lg.helmet(sc, f)
    lg.holster(sc, f)
    lg.satchel(sc, f)
    return f


SPEARMEN = {"elf_pike": elf_pike, "fmr_pike": fmr_pike, "kobold_pike": kobold_pike, "orc_pike": orc_pike,
            "lg_pike": lg_pike}
