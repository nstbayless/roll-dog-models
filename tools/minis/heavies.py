"""Heavy gunners: one per army, each hip-firing an ENORMOUS twin-linked machine gun (two barrels side by side on one
receiver, chunky shrouds, a carry handle, a belt or hopper feed, a muzzle flash on both barrels), slung and braced at
the hip, the gunner leaning into the recoil. The gun is about as long as the figure's torso and legs.
  ct_heavy_gunner      brass-jacketed barrels on a black receiver, altar candles and a red-eyed sigil plate, a wax
                       seal hung from the handle, the belt fed from a brass reliquary drum on the back
  elf_heavy_gunner     a swept silver housing and tapering shrouds wrapped in gold leaf filigree, a crescent on the
                       flank and a crescent butt, fed from a silver drum on the back
  fmr_heavy_gunner     two living-wood barrels studded with thorns and bound with moss, a sawn-log ammo drum on
                       the gun's flank feeding a belt of acorn rounds
  kobold_heavy_gunner  a scavenged gun far too big for him, barrels lashed together with rope, patch plates and a
                       candle stub, fed from a keg on his back; the kobold straining under it
  lg_heavy_gunner      an old-war gun with two fat water-cooled jackets, brass filler caps and a condenser hose, a
                       wooden stock, fed from an ammunition box on the back
  ma_heavy_gunner      modern twin MG: perforated shrouds, polymer furniture, a rail optic with the red eye, an
                       armoured feed chute from an ammo pack
  skel_heavy_gunner    a rusted antique twin MG with a femur for a stock, ghost-light in the vents, fed from an old
                       ammunition box
  sq_heavy_gunner      sleek navy-livery twin gun with pale stripes and glowing lens strips, an armoured feed chute
                       from a power-and-ammo cell
The gun is drawn in its own frame (P0 = the bore line above the pistol grip, d forward, u up, v = d x u = the gun's
outer side at the right hip) and scaled about the pistol grip. Each army keeps its own body, kit and palette."""
import numpy as np

from body import sgn, R, L
from scene import unit, shade
from squad import hold
from specialists import frame, star_burst, thrust_rays
from greenskins import pistol_hand, onto
import marines as mr
import legion as lg
import cultists as ct
import squad as sq
import fae
import kobolds as kb
import skelarmy as sk
import elfarmy as ea
from skeletons import RUST, RUST_DK, RUST_LT, OLD_BONE

rot = mr.rot
GS = 1.7    # gun scale about the pistol grip: the twin gun is ~19 mm long, the length of torso plus legs
FORE = 2.5  # the vertical fore grip sits this far ahead of the pistol grip, under the barrel roots


def _grip(P0, d, u):
    d, u, v = frame(d, u)
    return P0 - unit(u - d * 0.25) * 0.85


# ---------------------------------------------------------------- the gun
def twin_mg(sc, P0, d, u, st):
    """The twin-linked machine gun, unscaled: two barrels stacked over and under on one tall receiver (the lower
    bore on P0's line), so both read from the side and the front. Returns its key points (gun frame, unscaled)."""
    d, u, v = frame(d, u)
    ax = (v, d)
    g = unit(u - d * 0.25)
    B, BL, DK, BA, GR = st["BODY"], st["BODY_LT"], st["DARK"], st["BARREL"], st["GRIP"]
    gap, rs, tip = st.get("gap", 0.52), st.get("rad", 0.5), st.get("tip", 9.4)
    kind = st["shroud"]
    C = u * gap          # the middle of the barrel stack
    T = 2 * gap + rs + 0.12  # receiver top
    # receiver
    if kind == "curved":
        sc.ellipsoid(P0 + d * 0.8 + C, (0.95, 2.5, gap + rs + 0.1), B, axes=ax, k=0.08)
        sc.ellipsoid(P0 + d * 0.4 + u * (T - 0.35), (0.7, 1.8, 0.45), BL, axes=ax, k=0.1)
    else:
        sc.box(P0 + d * 0.7 + C, (0.88, 1.85, gap + rs + 0.04), st.get("round", 0.16), B, axes=ax, k=0.06,
               sharp=1.0, noise=st.get("noise"))
        sc.box(P0 + d * 0.55 + u * (T - 0.04), (0.74, 1.45, 0.1), 0.05, BL, axes=ax, k=0.03, sharp=1.0)  # cover
    sc.box(P0 - d * 1.15 + C, (0.82, 0.16, gap + rs - 0.05), 0.08, DK, axes=ax, k=0.04)  # back plate
    # pistol grip, trigger guard
    bot = gap - (gap + rs + 0.04)  # receiver underside
    sc.capsule(P0 + u * bot, P0 - g * 1.2, 0.29, 0.26, GR, k=0.05)
    sc.capsule(P0 + d * 0.2 + u * (bot - 0.1), P0 + d * 0.95 - u * 1.05, 0.07, None, DK, k=0.02)
    sc.capsule(P0 + d * 0.95 - u * 1.05, P0 + d * 1.1 + u * bot, 0.07, None, DK, k=0.02)
    # stock: braced against the hip
    stk = st.get("stock", "box")
    S_ = st.get("STOCK", DK)
    if stk == "box":
        sc.box(P0 - d * 2.15 + u * 0.35, (0.46, 1.0, 0.75), 0.25, S_, axes=(v, unit(d + u * 0.1)), k=0.12)
        sling_r = P0 - d * 2.4 + u * 1.12
    elif stk == "wood":
        sc.box(P0 - d * 2.2 + u * 0.3, (0.4, 1.15, 0.65), 0.28, S_, axes=(v, unit(d + u * 0.15)), k=0.15,
               noise=(0.02, 6, 1))
        sc.box(P0 - d * 3.35 + u * 0.15, (0.45, 0.12, 0.8), 0.08, DK, axes=(v, unit(d + u * 0.15)), k=0.04)
        sling_r = P0 - d * 2.5 + u * 0.95
    elif stk == "bone":  # a femur: shaft from the back plate, condyles at the butt
        a, b = P0 - d * 1.1 + u * 0.35, P0 - d * 3.2 + u * 0.05
        sc.capsule(a, b, 0.33, 0.36, S_, k=0.08, noise=(0.02, 8, 1))
        for s_ in (-1, 1):
            sc.sphere(b - d * 0.2 + v * s_ * 0.26 - u * 0.05, 0.4, S_, k=0.12)
        sc.sphere(a + d * 0.05 + u * 0.2, 0.42, S_, k=0.12)
        sling_r = P0 - d * 2.3 + u * 0.3 + v * 0.35
    else:
        sling_r = P0 - d * 1.2 + u * T
    # barrels and shrouds
    muzzles, bores = [], []
    a0, a1 = 2.3, tip - 2.2
    for s_ in (-1, 1):
        o = C + u * s_ * gap
        out = u * s_  # away from the other barrel
        bores.append((o, out))
        sc.capsule(P0 + d * 1.8 + o, P0 + d * tip + o, 0.21, None, BA, k=0.03, sharp=1.0)
        A, Bp = P0 + d * a0 + o, P0 + d * a1 + o
        mid, hl = (A + Bp) / 2, (a1 - a0) / 2
        if kind == "jacket":  # fat water jacket, ribbed, a filler cap on the outer face
            sc.cylinder(mid, d, rs, hl, 0.12, BL, k=0.05, sharp=1.0)
            for t in np.linspace(a0 + 0.4, a1 - 0.4, 6):
                sc.torus(P0 + d * t + o, d, rs, 0.07, colour=B, k=0.02)
            if s_ > 0:
                sc.cylinder(A + d * 0.7 + u * rs, u, 0.18, 0.13, 0.04, st.get("TRIM", B), k=0.03)
        elif kind == "perf":  # perforated heat shroud
            sc.capsule(A, Bp, rs, None, BL, k=0.04, sharp=1.0)
            for t in np.linspace(a0 + 0.5, a1 - 0.5, 6):
                for ang in (-1.3, -0.45, 0.45, 1.3):
                    sc.sphere(P0 + d * t + o + (out * np.cos(ang) + v * np.sin(ang)) * rs, 0.12, None, op="s",
                              k=0.02)
        elif kind == "smooth":  # sleek tapering housing
            sc.capsule(A, Bp + d * 0.4, rs, rs * 0.78, BL, k=0.06, sharp=1.0)
        elif kind == "curved":  # leaf-shaped tapering shroud
            sc.ellipsoid(mid + d * 0.2, (rs, hl + 0.9, rs), BL, axes=(v, d), k=0.06)
        elif kind == "wood":  # living wood, knotted
            pts = [A - d * 0.3, mid + out * 0.06 + v * 0.05, Bp + d * 0.4]
            sc.chain(pts, [rs, rs * 0.9, rs * 0.75], BL, k=0.12, noise=(0.04, 7, 1))
        elif kind == "rust":  # pitted jacket, corroded holes
            sc.cylinder(mid, d, rs, hl, 0.1, BL, k=0.05, noise=(0.035, 7, 0))
            for t, ang in ((a0 + 0.9, 0.9), (a0 + 2.1, -0.6), (a1 - 0.9, 1.2)):
                sc.sphere(P0 + d * t + o + (out * np.cos(ang) + v * np.sin(ang)) * rs, 0.16, None, op="s", k=0.03)
            for t in (a0 + 0.3, a1 - 0.3):
                sc.torus(P0 + d * t + o, d, rs + 0.02, 0.08, colour=B, k=0.02)
        # muzzle
        mz = st.get("MUZZLE", DK)
        sc.cylinder(P0 + d * (tip - 0.15) + o, d, 0.33, 0.3, 0.08, mz, k=0.04, sharp=1.0)
        sc.cylinder(P0 + d * (tip + 0.17) + o, d, 0.14, 0.3, 0.02, None, op="s", k=0.02)
        muzzles.append(P0 + d * (tip + 0.15) + o)
    # trunnion block joining the shrouds to the receiver, barrel clamps
    sc.box(P0 + d * 2.1 + C, (rs + 0.12, 0.35, gap + rs + 0.05), 0.1, B, axes=ax, k=0.05, sharp=1.0)
    for t in (a1 + 0.5, tip - 0.75):
        sc.box(P0 + d * t + C, (0.26, 0.13, gap + 0.24), 0.05, DK, axes=ax, k=0.03, sharp=1.0)
    # carry handle
    h0, h1, hz = 0.7, 2.3, T + 0.75
    for t in (h0, h1):
        sc.capsule(P0 + d * t + u * (T - 0.1), P0 + d * t + u * hz, 0.13, None, DK, k=0.03)
    sc.capsule(P0 + d * h0 + u * hz, P0 + d * h1 + u * hz, 0.16, None, GR, k=0.03)
    # vertical fore grip for the left hand
    sc.capsule(P0 + d * FORE - u * (rs - 0.15), P0 + d * FORE - u * 1.7, 0.27, 0.25, GR, k=0.05)
    # feed chute on the outer side
    sc.box(P0 + d * 0.45 + v * 1.0 + u * 0.4, (0.28, 0.6, 0.5), 0.08, DK, axes=ax, k=0.04)
    pts = dict(muzzles=muzzles, feed=P0 + d * 0.45 + v * 1.28 + u * 0.4, eject=P0 + d * 0.9 + u * (bot + 0.1) - v * 0.3,
               sling_f=P0 + d * (a1 - 0.6) - v * rs + C, sling_r=sling_r, top=P0 + d * 0.55 + u * (T + 0.06),
               side=P0 + d * 0.9 + v * 0.88 + C, handle=P0 + d * (h0 + h1) / 2 + u * hz)
    if st.get("extras"):
        st["extras"](sc, P0, d, u, v, pts, dict(bores=bores, gap=gap, rs=rs, T=T, tip=tip))
    return pts


def rig(sc, f, P0, d, u, st, s=GS, poleR=(-1, 0.6, -0.6), poleL=(0.6, 0.2, -1)):
    """Both hands on the gun (pistol grip at the hip, left fist round the fore grip), then the gun.
    Returns its key points mapped to the scaled gun, and the gun frame."""
    d, u, v = frame(d, u)
    G = _grip(P0, d, u)
    S = lambda p: G + (np.asarray(p, float) - G) * s  # noqa: E731
    hold(f, P0, d, u, left=False, poleR=poleR)
    pistol_hand(f, L, S(P0 + d * FORE - u * 1.0), d, u, pole=poleL)
    with sc.scaled(s, pivot=G):
        pts = twin_mg(sc, P0, d, u, st)
    out = {k: ([S(p) for p in q] if isinstance(q, list) else S(q)) for k, q in pts.items()}
    return out, d, u, v


# ---------------------------------------------------------------- kit around the gun
def ammo_belt(sc, pts, colour, link=None, r=0.22, n=14, k=0.1):
    """A belt of rounds along a path: a chain with cartridge ridges across it."""
    sc.chain(pts, [r] * len(pts), colour, k=k, mat="metal")
    link = link or shade(colour, 0.75)
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    for i in range(1, n):
        t = i / n * len(segs)
        j = min(int(t), len(segs) - 1)
        a, b = segs[j]
        p = a + (b - a) * (t - j)
        x = unit(np.cross(unit(b - a), (0, 0, 1)) + np.array([0, 0, 0.3]))
        sc.capsule(p - x * r * 1.5, p + x * r * 1.5, r * 0.55, None, link, k=0.02)


def chute(sc, pts, colour, ring, r=0.28, n=10):
    """An armoured flexible feed chute: a tube with segment rings."""
    sc.chain(pts, [r] * len(pts), colour, k=0.12)
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    for i in range(1, n):
        t = i / n * len(segs)
        j = min(int(t), len(segs) - 1)
        a, b = segs[j]
        sc.torus(a + (b - a) * (t - j), unit(b - a), r + 0.02, 0.07, colour=ring, k=0.02)


def back_pack(sc, f, body, band, kind="drum", r=1.45, half=1.7, strap=None, z=20.0, straps=(R, L)):
    """Ammunition drum (axis across the back) or box on the back, with shoulder straps (on the sides in straps).
    Returns where the feed leaves it (low on the right)."""
    ex, ey = unit(rot(f, (1, 0, 0))), unit(rot(f, (0, 1, 0)))
    q = onto(sc, f.t(0, 8, z), ey)
    c = q + ey * (r * (0.85 if kind == "drum" else 0.65))
    if kind == "drum":
        sc.cylinder(c, ex, r, half, 0.3, body, k=0.25)
        for t in (-0.72, 0.72):
            sc.torus(c + ex * half * t, ex, r + 0.02, 0.12, colour=band, k=0.04)
        sc.cylinder(c - ex * (half + 0.05), ex, r * 0.45, 0.12, 0.05, band, k=0.03)
    elif kind == "box":
        sc.box(c, (half, r * 0.65, r), 0.25, body, axes=(ex, ey), k=0.2)
        for t in (-0.6, 0.6):
            sc.box(c + (0, 0, r * t), (half + 0.05, r * 0.67, 0.1), 0.04, band, axes=(ex, ey), k=0.03)
    elif kind == "cell":
        sc.capsule(c - ex * half, c + ex * half, r, None, body, k=0.25, sharp=1.0)
        sc.torus(c, ex, r + 0.02, 0.12, colour=band, k=0.04)
    strap = strap or band
    for sd in straps:
        sh = f.J["shoulder" + sd]
        sc.chain([sh + rot(f, (0, -0.9, 0.55)), sh + rot(f, (0, 0.6, 0.75)), c + ex * sgn(sd) * half * 0.55 +
                  (0, 0, r * 0.7) - ey * r * 0.4], [0.17] * 3, strap, k=0.05)
    return c - ex * (half * 0.75) - (0, 0, r * 0.55)


def feed_path(sc, f, a, feed, v, z=17.4):
    """Belt route from the pack (a), down the right flank (probed, so it lies on the coat or robe), into the feed on
    the gun's outer side."""
    ex = unit(rot(f, (1, 0, 0)))
    side = onto(sc, f.t(-7.0, 1.2, z), -ex, off=0.3)
    sag = (side + feed) / 2 + v * 0.5 - np.array([0, 0, 1.8])  # the belt hangs in a loop under its own weight
    return [a, side, sag, feed + v * 0.6 - np.array([0, 0, 0.6]), feed + v * 0.15]


def sling(sc, f, pts, colour, r=0.15, x=None):
    """The gun's sling: fore swivel up across the chest, over the left shoulder and down the back (x: cross the
    shoulder line that far out from the spine instead, on the trapezius, clear of a raised left arm)."""
    fw = unit(rot(f, (0, -1, 0)))
    chest = onto(sc, f.t(1.4 if x is None else x - 0.3, -6.0, 21.0), fw, off=0.12)
    top = f.J["shoulderL"] if x is None else f.t(x, 0.2, 22.9)
    shl = onto(sc, top + (0, 0, 3.0), np.array([0, 0, 1.0]), off=0.1)
    back = onto(sc, f.t(0.6, 7.0, 21.0), -fw, off=0.05)
    sc.chain([pts["sling_f"], chest, shl, back], [r] * 4, colour, k=0.08)


def holster(sc, f, leather, grip, side=L, z=-1.2):
    """A sidearm stowed on the thigh: holster and the butt of the pistol."""
    out = unit(rot(f, (sgn(side), 0, 0)))
    p = f.J["hip" + side] + rot(f, (0, -0.2, z))
    q = onto(sc, p + out * 3.0, out, off=0.1)
    ey = unit(rot(f, (0, 1, 0)))
    sc.box(q + out * 0.22, (0.24, 0.5, 0.85), 0.15, leather, axes=(out, ey), k=0.08)
    sc.capsule(q + out * 0.26 + (0, 0, 0.6) - ey * 0.15, q + out * 0.26 + (0, 0, 1.25) + ey * 0.15, 0.21, 0.19, grip,
               k=0.04)
    sc.capsule(f.J["hip" + side] + out * 0.2 + (0, 0, 0.6), q + out * 0.2 + (0, 0, 0.8), 0.1, None, leather, k=0.04)


def cases(sc, f, p, colour, n=5):
    """Spent cases tumbling from the ejector, linked so none floats."""
    pts = [p + rot(f, (0.25 * i, 0.15 * i, -0.75 * i)) for i in range(n)]
    sc.chain(pts, [0.11] * n, colour, k=0.02, mat="metal")
    for q in pts[1:]:
        sc.capsule(q, q + (0.3, 0.1, -0.2), 0.13, None, colour, k=0.02, mat="metal")


def hip_point(f, pitch=0.03, yaw=0.0, off=(0.3, 0.2, -0.2)):
    d = mr.aim_dir(f.twist + yaw, pitch)
    u = np.array([0, 0, 1.0])
    P0 = f.J["shoulderR"] + rot(f, (1.2 + off[0], -3.2 + off[1], -3.4 + off[2]))
    return P0, d, u


def flashes(sc, pts, d, fn, seed):
    for i, m in enumerate(pts["muzzles"]):
        fn(sc, m, d, seed + i)


# ---------------------------------------------------------------- Marines
def _mr_extras(sc, P0, d, u, v, pts, geo):
    M = mr.M
    top = pts["top"]
    sc.box(top - d * 0.9 + u * 0.06, (0.2, 0.55, 0.08), 0.03, M["GUN"], axes=(v, d), k=0.02)  # rail behind the handle
    for t in np.linspace(-1.35, -0.45, 4):
        sc.box(top + d * t + u * 0.14, (0.22, 0.05, 0.06), 0.02, M["GUN_LT"], axes=(v, d), k=0.01)
    sc.box(top - d * 0.95 + u * 0.4 + v * 0.1, (0.26, 0.5, 0.26), 0.07, M["ARMOR"], axes=(v, d), k=0.03)  # optic
    sc.sphere(top - d * 0.42 + u * 0.4 + v * 0.1, 0.17, M["LENS"], k=0.02, mat="glow")
    sc.sphere(pts["side"] + v * 0.03 + d * 0.6 + u * 0.4, 0.09, M["LENS"], k=0.01, mat="glow")  # ready light
    sc.box(pts["side"] + v * 0.03 - d * 0.4, (0.04, 0.5, 0.35), 0.02, M["ARMOR"], axes=(v, d), k=0.01)  # data panel


MR_ST = dict(BODY=mr.M["GUN"], BODY_LT=mr.M["GUN_LT"], DARK=mr.M["GUN"], BARREL=mr.M["GUN"], GRIP=mr.M["POLY"],
             STOCK=mr.M["POLY"], MUZZLE=mr.M["GUN_LT"], shroud="perf", stock="box", extras=_mr_extras)


def ma_heavy_gunner(sc):
    """A Marine hip-firing a twin heavy MG, braced wide and leaning into the recoil, an armoured feed chute running
    from the ammo pack on his back, spent links spilling."""
    M = mr.M
    f = mr.marine(sc, 41, mr.BRACED, drop=1.0, lean=0.1, twist=-0.35, head_tilt=0.05, build="heavy")
    P0, d, u = hip_point(f)
    pts, d, u, v = rig(sc, f, P0, d, u, MR_ST)
    flashes(sc, pts, d, mr.muzzle_flash, 41)
    mr.finish(sc, f, 41, armour_kw=dict(elbows=True), web_kw=dict(pouches=2, canteen=False))
    a = back_pack(sc, f, M["OLIVE"], M["WEB"], kind="box", r=1.9, half=2.0, z=20.5)
    chute(sc, feed_path(sc, f, a,pts["feed"], v), M["GUN_LT"], M["GUN"])
    sling(sc, f, pts, M["WEB"])
    holster(sc, f, M["WEB"], M["POLY"])
    cases(sc, f, pts["eject"], M["BRASS"])
    return f


# ---------------------------------------------------------------- Squad
def _sq_extras(sc, P0, d, u, v, pts, geo):
    P = sq.P
    rs = geo["rs"]
    for o, out in geo["bores"]:  # pale livery stripes on the outer faces, glowing lens strips on the flanks
        sc.capsule(P0 + d * 2.6 + o + out * rs * 0.97, P0 + d * 6.8 + o + out * rs * 0.8, 0.08, None, P["STRIPE"],
                   k=0.02)
        for s_ in (-1, 1):
            sc.capsule(P0 + d * 3.2 + o + v * s_ * rs * 0.96, P0 + d * 5.6 + o + v * s_ * rs * 0.88, 0.07, None,
                       P["LENS"], k=0.02, mat="glow")
    sc.box(pts["side"] + v * 0.03, (0.04, 1.2, 0.14), 0.02, P["STRIPE"], axes=(v, d), k=0.01)
    top = pts["top"]
    sc.box(top - d * 0.95 + u * 0.22, (0.24, 0.5, 0.22), 0.1, P["ARMOR_DK"], axes=(v, d), k=0.04)  # sight
    sc.sphere(top - d * 0.45 + u * 0.22, 0.15, P["LENS"], k=0.02, mat="glow")


SQ_ST = dict(BODY=sq.P["ARMOR"], BODY_LT=sq.P["ARMOR"], DARK=sq.P["ARMOR_DK"], BARREL=sq.P["GUN"],
             GRIP=sq.P["GUN"], STOCK=sq.P["ARMOR_DK"], MUZZLE=sq.P["GUN_LT"], shroud="smooth", stock="box",
             round=0.3, extras=_sq_extras)


def sq_heavy_gunner(sc):
    """A Squad trooper braced wide, hip-firing a sleek twin heavy gun in navy livery, the feed chute running from a
    power-and-ammo cell on his back."""
    P = sq.P
    f = sq.soldier(sc, 41, legs=mr.BRACED, build="heavy", drop=0.9, lean=0.1, twist=-0.35, head_tilt=0.05)
    P0, d, u = hip_point(f)
    pts, d, u, v = rig(sc, f, P0, d, u, SQ_ST)
    flashes(sc, pts, d, mr.muzzle_flash, 41)
    sq.kit(sc, f)
    sq.helmet(sc, f)
    sq.gear(sc, f, "knife")
    a = back_pack(sc, f, P["ARMOR_DK"], P["GUN_LT"], kind="cell", r=1.3, half=1.7, strap=P["ARMOR_DK"], z=20.6)
    sc.capsule(a + (0, 0, 0.4) + rot(f, (0.6, 0.9, 0)), a + (0, 0, 0.4) + rot(f, (2.2, 0.9, 0)), 0.12, None,
               P["LAMP"], k=0.02, mat="glow")
    chute(sc, feed_path(sc, f, a,pts["feed"], v), P["GUN_LT"], P["ARMOR_DK"])
    sling(sc, f, pts, P["ARMOR_DK"])
    holster(sc, f, P["ARMOR_DK"], P["GUN"])
    cases(sc, f, pts["eject"], "#8a7a4a")
    return f


# ---------------------------------------------------------------- Legion
def _lg_extras(sc, P0, d, u, v, pts, geo):
    C = lg.C
    rs = geo["rs"]
    # condenser hose from the lower jacket's front, looping under to the receiver
    a = P0 + d * 6.6 - u * rs * 0.8
    b = P0 + d * 1.4 - v * 0.6 - u * 0.4
    sc.chain([a, a - u * 0.7 - d * 1.2 - v * 0.3, b - u * 0.6 + d * 1.2, b], [0.14] * 4, C["LEATHER"], k=0.08)
    sc.box(pts["top"] - d * 1.1 + u * 0.3, (0.2, 0.08, 0.36), 0.03, C["STEEL"], axes=(v, d), k=0.02)  # ladder sight
    sc.box(P0 + d * 8.6 + u * (2 * geo["gap"] + rs + 0.2), (0.06, 0.08, 0.25), 0.03, C["STEEL"], axes=(v, d), k=0.02)
    sc.box(pts["side"] + v * 0.03 + d * 0.3, (0.05, 0.6, 0.3), 0.02, C["BRASS"], axes=(v, d), k=0.01)  # maker plate


LG_ST = dict(BODY="#3c3f44", BODY_LT=lg.C["STEEL"], DARK="#3c3f44", BARREL="#3c3f44", GRIP=lg.C["WOOD"],
             STOCK=lg.C["WOOD"], MUZZLE="#3c3f44", TRIM=lg.C["BRASS"], shroud="jacket", stock="wood", rad=0.46,
             gap=0.5, extras=_lg_extras)


def lg_heavy_gunner(sc):
    """A Legion gunner leaning into a twin water-cooled heavy gun fired from the hip on its sling, the belt running
    from an ammunition box on his back."""
    C = lg.C
    f = lg.soldier(sc, 41, legs=mr.BRACED, drop=0.9, lean=0.1, twist=-0.35, head_tilt=0.05, skin=2)
    lg.dress_body(sc, f, cross_strap=False)
    P0, d, u = hip_point(f)
    pts, d, u, v = rig(sc, f, P0, d, u, LG_ST, s=GS * 0.8)  # a fifth smaller than the other armies' guns
    lg.dress_arms(sc, f)
    lg.helmet(sc, f)
    flashes(sc, pts, d, mr.muzzle_flash, 41)
    a = back_pack(sc, f, "#5d6650", C["LEATHER"], kind="box", r=1.8, half=1.9, z=20.4)
    ammo_belt(sc, feed_path(sc, f, a,pts["feed"], v), C["BRASS"], link=C["KHAKI"])
    sling(sc, f, pts, C["LEATHER"])
    holster(sc, f, C["LEATHER"], C["WOOD"])
    cases(sc, f, pts["eject"], C["BRASS"])
    return f


# ---------------------------------------------------------------- Cult
def _ct_extras(sc, P0, d, u, v, pts, geo):
    C = ct.C
    for s_, h in ((-1, 0.95), (1, 0.7)):  # altar candles on the receiver's back corners
        b = pts["top"] - d * 1.15 + v * s_ * 0.5 - u * 0.05
        sc.capsule(b, b + u * h, 0.17, 0.15, C["WAX"], k=0.04)
        sc.capsule(b + u * h * 0.7 + v * 0.17, b + u * 0.2 + v * 0.2, 0.06, 0.05, C["WAX"], k=0.02)  # drip
        ct.candle_flame(sc, b + u * (h + 0.05), 0.8)
    q = pts["side"] + v * 0.02  # the red-eyed sigil plate on the flank
    sc.ellipsoid(q, (0.1, 0.7, 0.42), C["MASK"], axes=(v, d), k=0.03)
    sc.sphere(q + v * 0.08, 0.2, C["SIGIL"], k=0.02, mat="glow")
    for t in (-1, 1):
        sc.capsule(q + d * t * 0.8, q + d * t * 1.05 + u * 0.35 * t, 0.05, None, C["BRASS"], k=0.01)
    h = pts["handle"] + d * 0.2  # a wax seal and parchment strip hung from the carry handle
    sc.capsule(h, h - u * 0.5 + v * 0.3, 0.05, None, C["ROPE"], k=0.01)
    sc.sphere(h - u * 0.6 + v * 0.35, 0.22, C["SEAL"], k=0.02)
    sc.box(h - u * 1.1 + v * 0.38, (0.03, 0.18, 0.4), 0.02, C["PARCH"], axes=(v, d), k=0.01)
    for t in np.linspace(2.9, 6.6, 4):  # black bands on the brass jackets
        for o, out in geo["bores"]:
            sc.torus(P0 + d * t + o, d, geo["rs"] + 0.02, 0.07, colour=C["BOOT"], k=0.02)


CT_ST = dict(BODY=ct.C["BOOT"], BODY_LT=ct.C["BRASS"], DARK=ct.C["BOOT"], BARREL=ct.C["IRON"],
             GRIP=lg.C["WOOD"], STOCK=ct.C["BOOT"], MUZZLE=ct.C["BRASS_DK"], TRIM=ct.C["BRASS_DK"],
             shroud="jacket", stock="box", extras=_ct_extras)


def ct_heavy_gunner(sc):
    """A cultist bracing a brass-and-black twin gun at the hip, leaning into its roar: candles burning on the receiver,
    a red-eyed sigil plate on the flank, the belt fed from a brass reliquary drum on her back."""
    C = ct.C
    f = ct.cultist(sc, 41, mr.BRACED, drop=0.8, lean=0.1, twist=-0.4, build="heavy", female=True)
    P0, d, u = hip_point(f, off=(0.1, 0.1, 0.5))
    pts, d, u, v = rig(sc, f, P0, d, u, CT_ST)
    flashes(sc, pts, d, mr.muzzle_flash, 41)
    ct.finish(sc, f, flare=0.2)
    a = back_pack(sc, f, C["BRASS"], C["BRASS_DK"], kind="drum", r=1.65, half=1.6, strap=C["ROPE"])
    ey = unit(rot(f, (0, 1, 0)))
    c = onto(sc, f.t(0, 9, 20.4), ey, off=0.0)  # the eye on the drum's back
    sc.sphere(c, 0.5, C["MASK"], k=0.04)
    sc.sphere(c + ey * 0.35, 0.22, C["SIGIL"], k=0.02, mat="glow")
    ammo_belt(sc, feed_path(sc, f, a,pts["feed"], v), C["BRASS"], link=C["BRASS_DK"])
    sling(sc, f, pts, C["ROPE"])
    cases(sc, f, pts["eject"], C["BRASS"])
    return f


# ---------------------------------------------------------------- Elves
def _elf_extras(sc, P0, d, u, v, pts, geo):
    E = ea.E
    rs, a0 = geo["rs"], 2.3
    hl = (geo["tip"] - 2.2 - a0) / 2
    mid = a0 + hl + 0.2
    # triple-linked: a third barrel alongside the stack on the outer flank, the three in a triangle from the front
    gap, tip = geo["gap"], geo["tip"]
    C = u * gap
    o3 = C + v * gap * 1.85
    sc.capsule(P0 + d * 1.8 + o3, P0 + d * tip + o3, 0.21, None, E["STEEL"], k=0.03, sharp=1.0)
    sc.ellipsoid(P0 + d * (mid) + o3, (rs, hl + 0.9, rs), E["SILVER"], axes=(v, d), k=0.06)
    sc.cylinder(P0 + d * (tip - 0.15) + o3, d, 0.33, 0.3, 0.08, E["SILVER_DK"], k=0.04, sharp=1.0)
    sc.cylinder(P0 + d * (tip + 0.17) + o3, d, 0.14, 0.3, 0.02, None, op="s", k=0.02)
    sc.box(P0 + d * 2.1 + (C + o3) / 2, (rs + 0.12 + gap * 0.95, 0.35, gap + rs + 0.05), 0.1, E["SILVER"],
           axes=(v, d), k=0.05, sharp=1.0)                                       # the trunnion block widened
    for t in (tip - 2.2 + 0.5, tip - 0.75):                                      # clamps round all three
        sc.box(P0 + d * t + (C + o3) / 2, (0.26 + gap * 0.95, 0.13, gap + 0.24), 0.05, E["SILVER_DK"],
               axes=(v, d), k=0.03, sharp=1.0)
    geo["bores"].append((o3, v))
    pts["muzzles"].append(P0 + d * (tip + 0.15) + o3)
    with sc.detail(0.08):
        for o, out in geo["bores"]:  # gold leaf filigree: a vine winding along each shroud's flanks, leaves off it
            for s_ in (-1, 1):
                vine = []
                for t in np.linspace(a0 + 0.2, a0 + 2 * hl + 0.6, 10):
                    w = (1.57 + 0.5 * np.sin(t * 2.2)) * s_
                    r_ = rs * np.sqrt(max(0.05, 1 - ((t - mid) / (hl + 0.9)) ** 2)) + 0.03
                    vine.append(P0 + d * t + o + (out * np.cos(w) + v * np.sin(w)) * r_)
                sc.chain(vine, [0.065] * 10, E["GOLD"], k=0.02)
                for i, p in enumerate(vine[1:-1]):
                    n = unit(p - (P0 + d * np.dot(p - P0, d) + o))
                    sd_ = 1 if i % 2 else -1
                    lv = unit(d * 0.8 + out * sd_ * 0.6)
                    lv = unit(lv - n * np.dot(lv, n))
                    sc.ellipsoid(p + lv * 0.22 + n * 0.02, (0.25, 0.07, 0.13), E["GOLD"],
                                 axes=(lv, n), k=0.02)
    ea.crescent(sc, pts["side"] + v * 0.06, v, up=u, size=0.55, probe=False)
    ea.crescent_butt(sc, P0 - d * 3.45 + u * 0.15, d, u, v, E["GOLD"])
    for o, out in geo["bores"]:
        sc.torus(P0 + d * (geo["tip"] - 0.15) + o, d, 0.33, 0.08, colour=E["GOLD"], k=0.02)


ELF_ST = dict(BODY=ea.E["SILVER"], BODY_LT=ea.E["SILVER"], DARK=ea.E["SILVER_DK"], BARREL=ea.E["STEEL"],
              GRIP=ea.E["WOOD"], STOCK=ea.E["WOOD"], MUZZLE=ea.E["SILVER_DK"], shroud="curved", stock="wood",
              extras=_elf_extras)


def elf_heavy_gunner(sc):
    """An elf braced wide, hip-firing a great triple-linked repeater: a swept silver housing and three tapering
    shrouds wrapped in gold leaf filigree, fed from a silver drum on her back, moonlight flashing from both muzzles."""
    E = ea.E
    f = ea.elf(sc, 41, ea.BRACED, drop=1.0, lean=0.1, twist=-0.35, head_tilt=0.05, build="muscular", hem=8.0)
    P0, d, u = hip_point(f)
    pts, d, u, v = rig(sc, f, P0, d, u, ELF_ST)
    flashes(sc, pts, d, ea.flash, 41)
    ea.finish(sc, f, 41, cloak_=False)
    a = back_pack(sc, f, E["SILVER"], E["GOLD"], kind="drum", r=1.55, half=1.6, strap=E["LEATHER"])
    ea.crescent(sc, f.t(0, 9, 20.0), unit(rot(f, (0, 1, 0))), size=0.6)
    ammo_belt(sc, feed_path(sc, f, a,pts["feed"], v), E["GOLD"], link=E["SILVER_DK"])
    sling(sc, f, pts, E["LEATHER"])
    holster(sc, f, E["LEATHER"], E["WOOD"])
    cases(sc, f, pts["eject"], E["GOLD"])
    return f


# ---------------------------------------------------------------- Fae
def _fae_extras(sc, P0, d, u, v, pts, geo):
    rng = np.random.default_rng(7)
    rs = geo["rs"]
    for o, out in geo["bores"]:  # thorns along the living barrels, moss bindings, a few leaves
        for i, t in enumerate(np.linspace(2.8, 6.8, 7)):
            a = rng.uniform(-1.5, 1.5)
            n = out * np.cos(a) + v * np.sin(a)
            p = P0 + d * t + o + n * (rs - 0.08)
            sc.capsule(p - n * 0.05, p + n * 0.45 - d * 0.2, 0.13, 0.03, fae.THORN, k=0.03)
        for t in (3.4, 6.0):
            sc.torus(P0 + d * t + o, d, rs - 0.02, 0.1, colour=fae.MOSS, k=0.04)
        lp = P0 + d * 6.6 + o + out * 0.3  # a leaf sprouting from the wood near the muzzle
        sc.ellipsoid(lp + out * 0.12 + v * 0.12, (0.1, 0.5, 0.25), fae.LEAF_LT,
                     axes=(unit(v + out * 0.5), unit(d + out * 0.4)), k=0.03)
    # the ammo drum on the outer flank: a sawn round of log, bark rim and pale growth-ring face, a moss band and
    # a crank on its face, with a short belt of acorn rounds climbing out of it into the feed
    c = P0 + d * 0.35 + v * 1.75 - u * 0.4
    R_, H_ = 1.45, 0.5
    sc.cylinder(c, v, R_, H_, 0.18, fae.BARK, k=0.08, noise=(0.03, 7, 1))                     # bark-skinned drum
    rng2 = np.random.default_rng(11)
    for s_ in (-1, 1):  # the sawn faces: heartwood, growth rings, a check
        fc = c + v * s_ * (H_ - 0.02)
        sc.cylinder(fc, v, R_ * 0.86, 0.06, 0.03, fae.CEDAR_LT, k=0.03)
        for fr in (0.3, 0.55, 0.78):
            sc.torus(fc + v * s_ * 0.05, v, R_ * 0.86 * fr, 0.05, colour=fae.CEDAR_DK, k=0.01)
        a = rng2.uniform(0, 2 * np.pi)
        o = u * np.cos(a) + d * np.sin(a)
        sc.capsule(fc + v * s_ * 0.06 + o * 0.25, fc + v * s_ * 0.06 + o * 1.0, 0.06, 0.03, fae.CEDAR_DK, k=0.01)
    sc.torus(c, v, R_ + 0.02, 0.13, colour=fae.MOSS, k=0.03, noise=(0.04, 9, 0))              # moss band round it
    hub = c + v * (H_ + 0.05)  # a crank on the outer face: a knot boss, a twig arm, a burl knob
    sc.cylinder(hub + v * 0.12, v, 0.32, 0.14, 0.05, fae.BARK_LT, k=0.04)
    arm = hub + v * 0.3 + unit(d - u * 0.3) * 0.95
    sc.capsule(hub + v * 0.3, arm, 0.14, 0.12, fae.BARK_LT, k=0.04)
    sc.capsule(arm, arm + v * 0.5, 0.17, 0.2, fae.CEDAR_DK, k=0.05)
    mouth = c + u * (R_ - 0.1) - d * 0.2  # the belt leaves the top of the drum and climbs into the feed
    fd = pts["side"] - d * 0.4
    belt = [mouth, mouth + u * 0.6 + (fd - mouth) * 0.35, fd + v * 0.15]
    sc.chain(belt, [0.24, 0.22, 0.22], fae.BARK, k=0.06)
    for t in np.linspace(0.12, 0.85, 4):  # acorn rounds in their cups along the belt
        j = 0 if t < 0.5 else 1
        tt = t * 2 if j == 0 else t * 2 - 1
        p = belt[j] + (belt[j + 1] - belt[j]) * tt
        sc.ellipsoid(p + d * 0.12, (0.26, 0.3, 0.26), fae.CEDAR, axes=(v, d), k=0.04)
        sc.ellipsoid(p - d * 0.08, (0.3, 0.16, 0.3), fae.BARK_LT, axes=(v, d), k=0.04, noise=(0.04, 12, 1))


FAE_ST = dict(BODY=fae.CEDAR_DK, BODY_LT=fae.BARK, DARK=fae.BARK, BARREL=fae.BARK, GRIP=fae.BARK_LT,
              STOCK=fae.CEDAR, MUZZLE=fae.CEDAR_DK, shroud="wood", stock="wood", noise=(0.03, 7, 1),
              extras=_fae_extras)


def fmr_heavy_gunner(sc):
    """A fern soldier leaning hard into a living twin thorn-gun: two thorned wooden barrels bound in moss and a
    sawn-log ammo drum on its flank feeding a belt of acorn rounds, amber thorns streaking from both muzzles."""
    f = fae.fern_soldier(sc, 41, mr.BRACED, drop=1.0, lean=0.1, twist=-0.4, head_tilt=0.0, build="avg")
    P0, d, u = hip_point(f)
    pts, d, u, v = rig(sc, f, P0, d, u, FAE_ST)

    def thorn_flash(sc, e, d, seed):
        e = e - d * 0.3  # start inside the muzzle so the shot stays joined to the gun
        sc.capsule(e, e + d * 2.0, 0.24, 0.16, fae.AMBER, k=0.04, mat="glow")
        sc.capsule(e + d * 1.6, e + d * 2.9, 0.3, 0.05, fae.THORN, k=0.06)
        with sc.dense(1.2):
            thrust_rays(sc, e + d * 0.2, d, fae.AMBER, count=6, length=1.6, spread=0.8, rad=0.13, seed=seed,
                        r_in=0.2)
    flashes(sc, pts, d, thorn_flash, 41)
    fae.finish(sc, f, 41, fruit=False)
    sling(sc, f, pts, fae.MOSS)
    return f


# ---------------------------------------------------------------- Kobolds
KB_GS = 2.25  # inside the kobold's 0.6 scale: far too big for him


def _kb_extras(sc, P0, d, u, v, pts, geo):
    K = kb.K
    gap, rs = geo["gap"], geo["rs"]
    for t in (3.0, 5.6, 7.6):  # rope lashings binding the two barrels
        sc.torus(P0 + d * t + u * gap, d, gap + rs + 0.03, 0.1, Rv=rs + 0.05, u=u, colour=K["ROPE"], k=0.03)
    sc.box(pts["side"] + v * 0.05 - d * 0.3 + u * 0.1, (0.06, 0.6, 0.45), 0.04, K["IRON_LT"],
           axes=(unit(v + d * 0.1), d), k=0.02)  # patch plate, riveted
    for a in (-1, 1):
        for b in (-1, 1):
            sc.sphere(pts["side"] + v * 0.12 - d * (0.3 + 0.48 * a) + u * (0.1 + 0.35 * b), 0.07, K["BRASS"], k=0.01)
    b = pts["top"] - d * 1.1 - u * 0.05  # a candle stub stuck on the receiver
    sc.capsule(b, b + u * 0.5, 0.2, 0.18, K["WAX"], k=0.05)
    sc.capsule(b + u * 0.55, b + u * 1.0, 0.13, 0.02, K["FLAME"], k=0.04, mat="glow")
    sc.box(P0 + d * 4.6 + u * 2 * gap + v * rs * 0.95, (0.05, 0.5, 0.35), 0.03, K["BRASS"], axes=(v, d),
           k=0.02)  # brass patch on the upper shroud


KB_ST = dict(BODY=kb.K["IRON"], BODY_LT=kb.K["IRON_DK"], DARK=kb.K["IRON_DK"], BARREL=kb.K["IRON_DK"],
             GRIP=kb.K["WOOD"], STOCK=kb.K["WOOD"], MUZZLE=kb.K["BRASS"], shroud="perf", stock="wood",
             noise=(0.03, 5, 0), extras=_kb_extras)


def kobold_heavy_gunner(sc):
    """A kobold straining under a scavenged twin machine gun far too big for him, barrels lashed together with
    rope, legs splayed and tail braced, the belt fed from a keg on his back."""
    K = kb.K
    seed = 41
    kb.kb_base(sc, seed)
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, kb.BRACED, drop=2.0, lean=0.32, twist=-0.35, turn=0.15, tilt=-0.1,
                      build="muscular", kit=dict(rope=False))
        P0, d, u = hip_point(f, pitch=-0.03, off=(0.1, 0.3, -0.3))
        pts, d, u, v = rig(sc, f, P0, d, u, KB_ST, s=KB_GS)

        def kb_flash(sc, tip, d, seed):
            star_burst(sc, tip + d * 0.5, K["FLAME"], count=10, r_in=0.2, r_out=1.9, rad=0.15, seed=seed,
                       min_z=-0.8)
            sc.sphere(tip + d * 0.5, 0.5, K["FLAME"], k=0.05, mat="glow")
        flashes(sc, pts, d, kb_flash, seed)
        kb.uniform(sc, f)
        a = back_pack(sc, f, K["WOOD"], K["IRON_DK"], kind="drum", r=1.5, half=1.4, strap=K["LEATHER_DK"], z=19.5)
        ammo_belt(sc, feed_path(sc, f, a,pts["feed"], v), K["BRASS"], link=K["LEATHER_DK"], r=0.26)
        sling(sc, f, pts, K["LEATHER_DK"], r=0.18)
        cases(sc, f, pts["eject"], K["BRASS"])
        kb.cap(sc, f, "candle", seed=seed, mouth="snarl")
    return kb.finish(sc, f)


# ---------------------------------------------------------------- Skeletons
def _sk_extras(sc, P0, d, u, v, pts, geo):
    K = sk.K
    for t in (0.0, 0.8, 1.6):  # the receiver's cooling vents, black with soot
        sc.capsule(pts["side"] + d * (t - 0.4) + v * 0.05 - u * 0.3, pts["side"] + d * (t - 0.4) + v * 0.05 + u * 0.4,
                   0.09, None, "#17130f", k=0.02)
    sc.box(pts["top"] - d * 1.1 + u * 0.3, (0.18, 0.08, 0.35), 0.03, RUST_DK, axes=(unit(v + u * 0.3), d),
           k=0.02)  # bent ladder sight
    for t in np.linspace(1.5, 2.7, 4):  # rag wrapped round the femur
        sc.torus(P0 - d * t + u * (0.35 - 0.14 * (t - 1.1)), unit(d + u * 0.14), 0.36, 0.08, colour=sk.SCARF,
                 k=0.02)


SK_ST = dict(BODY=RUST_DK, BODY_LT=RUST, DARK=RUST_DK, BARREL=RUST_DK, GRIP=OLD_BONE, STOCK=OLD_BONE,
             MUZZLE=RUST_DK, shroud="rust", stock="bone", extras=_sk_extras)


def skel_heavy_gunner(sc):
    """A skeleton gunner leaning into a rusted antique twin machine gun with a femur for a stock, sooty cooling vents,
    the belt fed from an old ammunition box on his back."""
    K = sk.K
    f, H = sk.trooper(sc, 41, mr.BRACED, rocks=[(6.4, -5.0, 1.3, 1.0, 0.5)], drop=0.9, lean=0.1, twist=-0.3,
                      head_tilt=-0.05, coat="short", strap=False, candle=(-6.4, 4.8))
    sc.material("matte", RUST, RUST_LT, RUST_DK)
    sc.material("satin", OLD_BONE)
    P0, d, u = hip_point(f)
    pts, d, u, v = rig(sc, f, P0, d, u, SK_ST, s=GS * 0.82)  # a touch smaller than the others' guns
    flashes(sc, pts, d, lambda sc, m, d, s: sk.ghost_flash(sc, m, d, seed=s, s=1.2), 41)
    sk.finish(sc, f, H, helm="kettle")
    a = back_pack(sc, f, K["HELM_DK"], RUST_DK, kind="box", r=1.7, half=1.8, strap=K["BELT"], z=20.4, straps=(R,))
    # the left pack strap and the sling keep off the raised left arm: the strap loops over the back of the shoulder
    # and under the armpit, the sling crosses the trapezius beside the neck
    ex, ey = unit(rot(f, (1, 0, 0))), unit(rot(f, (0, 1, 0)))
    c = a + ex * (1.8 * 0.75) + np.array([0, 0, 1.7 * 0.55])  # the box centre (back_pack's feed point inverted)
    tr = onto(sc, f.t(2.0, 0.5, 25.9), np.array([0, 0, 1.0]), off=0.12)
    path = [onto(sc, f.t(7.0, y_, z_), ex, off=0.2) for y_, z_ in ((0.7, 22.6), (0.4, 20.6), (1.0, 18.8))]
    sc.chain([c + ex * 1.8 * 0.55 + np.array([0, 0, 1.7 * 0.7]) - ey * 0.7, tr] + path
             + [c + ex * 1.8 * 0.6 - np.array([0, 0, 1.0]) - ey * 0.8], [0.17] * 6, K["BELT"], k=0.05)
    ammo_belt(sc, feed_path(sc, f, a,pts["feed"], v), K["BRASS"], link=K["BELT"])
    sling(sc, f, pts, K["BELT"], x=0.8)
    cases(sc, f, pts["eject"], K["BRASS"])
    return f


HEAVIES = {"ct_heavy_gunner": ct_heavy_gunner, "elf_heavy_gunner": elf_heavy_gunner,
           "fmr_heavy_gunner": fmr_heavy_gunner, "kobold_heavy_gunner": kobold_heavy_gunner,
           "lg_heavy_gunner": lg_heavy_gunner, "ma_heavy_gunner": ma_heavy_gunner,
           "skel_heavy_gunner": skel_heavy_gunner, "sq_heavy_gunner": sq_heavy_gunner}
