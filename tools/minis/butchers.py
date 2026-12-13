"""Butchers: every army's own wild, crazed butcher, in the spirit of specialists.rd_butcher (a hulking raider in a
blood-crusted apron, over-equipped with cutting tools), but each built from its own army's figure, kit and look,
with tools that fit the army and a pose of its own (no two alike, none copying rd_butcher's hacksaw fan):

  lg_butcher      field-kitchen cook: horse stance, arched back, a huge kitchen cleaver raised two-handed overhead
  sq_butcher      knife-fighter's squat: bayonet-cleaver reversed by his face, a combat knife jabbing low
  ma_butcher      hip-cocked slouch, licking the flat of a machete-cleaver; a meat hook dragged on a chain
  pa_butcher      stomping up onto a slab, powered cleaver trailing low, the other gauntlet grasping forward
  ct_butcher      ecstatic one-legged stork dance, arms flung up wide with flaying knives, hooks swinging
  orc_butcher     leaning back laughing, a slab of a cleaver over the shoulder, beckoning
  elf_butcher     an arabesque on the toes, two curved carving blades swept apart in a flourish
  fmr_butcher     feral squat, one hand on the ground, a thorn blade drawn back, bramble hooks
  kobold_butcher  hauling on a comically oversized cleaver stuck in the floor, bare-headed
  skel_butcher    a dead butcher bent over his chopping block, rusty cleaver up, the other hand pinning a joint

Shared kit: cleaver, bone_saw, knife, meat_hook, hook_chain, steel, apron, gore (blood on aprons and blades).
"""
import numpy as np

from body import sgn, R, L, base_part
from scene import unit, perp_frame
from squad import place_hand

BLOOD, BLOOD_DK, BLOOD_LT = "#5e1a12", "#3e100c", "#7a1e14"


# ---------------------------------------------------------------- shared kit
def _frame(h, b):
    h = unit(h)
    b = unit(np.asarray(b, float) - h * np.dot(b, h))
    return h, b, np.cross(h, b)


def cleaver(sc, g, h, b, L=3.4, W=2.0, steel="#8e9296", edge="#c4c8cc", handle="#5a3a24", rivet="#b8bcc0",
            th=0.1, hole=True, bloody=0, seed=0, back=0.35, grip_len=0.95, hr=0.26):
    """Butcher's cleaver gripped at g: handle along h (reaching grip_len behind the fist), a broad rectangular
    blade running on along h for L, its edge toward b and W wide; a ground bright edge, a hanging hole near the
    spine at the far end."""
    h, b, s = _frame(h, b)
    sc.capsule(g - h * grip_len, g + h * 0.75, hr, hr * 0.92, handle, k=0.04, noise=(0.02, 9, 1))
    for t in (-0.45, 0.25):
        sc.sphere(g + h * t + s * 0.2, 0.08, rivet, k=0.01)
        sc.sphere(g + h * t - s * 0.2, 0.08, rivet, k=0.01)
    sc.box(g + h * 0.85 + b * 0.05, (0.36, 0.2, 0.22), 0.06, steel, axes=(b, h), k=0.04, sharp=1.0)  # bolster
    c = g + h * (0.95 + L / 2) + b * (W / 2 - back)
    sc.box(c, (W / 2, L / 2, th), 0.05, steel, axes=(b, h), k=0.04, sharp=1.0)
    sc.box(c + b * (W / 2 - 0.1), (0.12, L / 2 - 0.02, th * 0.75), 0.03, edge, axes=(b, h), k=0.03, sharp=1.0,
           mat="metal")
    if hole:
        sc.cylinder(g + h * (0.95 + L - 0.55) + b * (0.25 - back + 0.3), s, 0.24, th + 0.2, 0.02, None, op="s",
                    k=0.02)
    if bloody:
        gore_blade(sc, g + h * 0.95, h, b, s, L, W - back, bloody, seed)
    return c


def gore_blade(sc, a, h, b, s, L, W, n=8, seed=0, colour=None):
    """Blood smeared on both faces of a flat blade starting at a, running along h, W wide toward b."""
    rng = np.random.default_rng(seed)
    with sc.detail(0.06):
        for _ in range(n):
            t, w = rng.uniform(0.15, 1.0) * L, rng.uniform(0.35, 1.0) * W
            r = rng.uniform(0.2, 0.45)
            for e in (-1, 1):
                for dx in np.linspace(-r, r, 4):
                    for dy in np.linspace(-r, r, 4):
                        if dx * dx + dy * dy > r * r:
                            continue
                        q = sc.surface(a + h * (t + dy) + b * (w + dx) + s * e * 2.0, -s * e, reach=3)
                        if q is not None:
                            sc.point(q, colour or (BLOOD if rng.random() < 0.6 else BLOOD_LT), mat="gloss")


def knife(sc, g, h, b, L=3.2, W=0.8, steel="#a8acb0", handle="#3a2a20", guard=None, th=0.08, bloody=0, seed=0,
          belly=0.9):
    """A long butcher's / fighting knife: handle through the fist at g along -h... blade along +h, edge toward b,
    the edge curving up to the point; optional crossguard colour."""
    h, b, s = _frame(h, b)
    sc.capsule(g - h * 0.85, g + h * 0.6, 0.23, 0.21, handle, k=0.04, noise=(0.02, 9, 1))
    sc.sphere(g - h * 0.95, 0.24, guard or steel, k=0.03)
    if guard:
        sc.box(g + h * 0.72, (0.55, 0.1, 0.14), 0.04, guard, axes=(b, h), k=0.03, sharp=1.0)
    c = g + h * (0.75 + L / 2) + b * (W / 2 - 0.25)
    tip = g + h * (0.75 + L) - b * 0.25
    sc.box(c, (W / 2, L / 2, th), 0.03, steel, axes=(b, h), k=0.03, sharp=1.0, mat="metal",
           clip=(unit(h + b * belly), tip - h * 0.05))
    if bloody:
        gore_blade(sc, g + h * 0.75, h, b, s, L * 0.85, W * 0.7, bloody, seed)
    return tip


def butcher_knife(sc, g, h, b, L=4.4, W=1.35, steel="#a8acb0", edge="#d0d4d8", handle="#3a2a20",
                  rivet="#b8bcc0", th=0.1, bloody=0, seed=0):
    """The classic big butcher's knife, gripped at g: a riveted slab handle along -h, a bolster, then a long flat
    blade along +h with a straight spine and a deep heel, its edge (toward b) running straight and then sweeping
    up in a smooth belly to the point on the spine line. Flat in one plane: no twist."""
    h, b, s = _frame(h, b)
    sc.capsule(g - h * 0.95, g + h * 0.6, 0.25, 0.23, handle, k=0.04, noise=(0.02, 9, 1))
    sc.sphere(g - h * 1.0, 0.26, handle, k=0.04)
    for t in (-0.6, -0.05, 0.45):
        for e in (-1, 1):
            sc.sphere(g + h * t + s * e * 0.2, 0.08, rivet, k=0.01)
    sc.box(g + h * 0.72 + b * 0.12, (0.38, 0.12, 0.2), 0.05, steel, axes=(b, h), k=0.04, sharp=1.0)  # bolster
    a = g + h * 0.8 - b * 0.28  # spine line starts at the heel, just above the handle's top
    n = 18
    edge_pts = []
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        um = (u0 + u1) / 2
        k_ = max(0.0, (um - 0.5) / 0.5)          # 0 along the straight run, 1 at the point
        w = W * np.sqrt(max(0.0, 1 - k_ * k_)) + 0.12
        c = a + h * (L * um) + b * (w / 2)
        sc.box(c, (w / 2, L / n / 2 + 0.03, th), 0.03, steel, axes=(b, h), k=0.03, sharp=1.0, mat="metal")
        edge_pts.append(a + h * (L * um) + b * (w - 0.08))
    sc.chain(edge_pts, [0.075] * len(edge_pts), edge, k=0.02, mat="metal")  # the ground bright edge
    if bloody:
        gore_blade(sc, a, h, b, s, L * 0.75, W * 0.75, bloody, seed)
    return a + h * L


def bone_saw(sc, g, d, up, L=3.6, H=1.3, frame="#6a6e72", blade="#c0c4c8", handle="#5a3a24", teeth=10):
    """A bow-framed bone saw: handle at g, a curved iron bow springing from the top of the handle and arching out
    along d to the far end of a straight toothed blade that runs from the handle along d, teeth down (-up)."""
    d, up, v = _frame(d, up)
    sc.capsule(g - up * 0.6, g + up * 0.55, 0.24, 0.22, handle, k=0.04, noise=(0.02, 9, 1))
    p0, p1 = g + up * 0.05 + d * 0.15, g + up * 0.05 + d * (L + 0.15)
    sc.box((p0 + p1) / 2, (0.07, L / 2, 0.2), 0.03, blade, axes=(v, d), k=0.02, sharp=1.0, mat="metal")
    arc = [g + up * 0.45 + (p1 - g - up * 0.45) * t + up * H * np.sin(np.pi * t) for t in np.linspace(0, 1, 9)]
    sc.chain(arc, [0.13] * len(arc), frame, k=0.04)
    for t in np.linspace(0.06, 0.96, teeth):
        p = p0 + (p1 - p0) * t - up * 0.18
        sc.capsule(p, p - up * 0.18 + d * 0.08, 0.08, 0.02, blade, k=0.01)


def meat_hook(sc, top, down, out, s=1.0, colour="#7a7068", tip_up=True):
    """An S-shaped meat hook hanging from top: an eye, the shank down, a curve out and up to a point."""
    down, out, _ = _frame(down, out)
    top = np.asarray(top, float)
    sc.torus(top, np.cross(down, out), 0.25 * s, 0.08 * s, colour=colour, k=0.02)
    pts = [top + down * 0.2 * s, top + down * 1.2 * s, top + down * 1.75 * s + out * 0.35 * s,
           top + down * 1.6 * s + out * 0.95 * s, top + down * (1.0 if tip_up else 1.3) * s + out * 1.05 * s]
    sc.chain(pts, [0.13 * s, 0.13 * s, 0.12 * s, 0.1 * s, 0.04 * s], colour, k=0.03)
    return pts[-1]


def links(sc, a, b, colour="#7a7068", r=0.2):
    """A run of alternating chain links from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(2, int(np.linalg.norm(b - a) / (r * 1.55)) + 1)
    d = unit(b - a)
    u, v = perp_frame(d)
    for i in range(n):
        sc.torus(a + (b - a) * i / (n - 1), u if i % 2 else v, r, r * 0.32, u=d, colour=colour, k=0.03)


def hook_chain(sc, a, b, colour="#7a7068", s=1.0, out=(0, -1, 0), r=0.2):
    """A meat hook hanging on a short chain from a (on the body) down to b."""
    links(sc, a, b, colour, r)
    return meat_hook(sc, b, (0, 0, -1), out, s, colour)


def steel(sc, top, d, L=3.6, rod="#b8bcc0", handle="#5a3a24"):
    """Butcher's sharpening steel hanging from top along d: handle with a ring, then the long rod."""
    d = unit(d)
    sc.torus(top - d * 0.2, perp_frame(d)[0], 0.25, 0.07, colour=rod, k=0.02)
    sc.capsule(top, top + d * 1.1, 0.22, 0.22, handle, k=0.03)
    sc.cylinder(top + d * 1.15, d, 0.38, 0.06, 0.03, rod, k=0.02)
    sc.capsule(top + d * 1.2, top + d * (1.2 + L), 0.13, 0.08, rod, k=0.02, mat="metal")


def apron(sc, f, colour, strap=None, hem=9.5, waist=18.4, r0=3.3, r1=None, squash=1.2, cut=-0.2, folds=5,
          famp=0.16, bib=True, bib_w=1.9, bib_out=2.4, bib_z=20.4, noise=(0.04, 4, 0), turn=0.5, neck=True,
          ties=True, sides=1.0, belt=True, trim=None, tilt=False, panel=True, hug=0.0):
    """A heavy apron: a skirt-like front panel hung from the waistband down to `hem` (the front part of a cone
    shell, flaring a little, following the torso's lean), a stiff bib over the chest, straps round the neck and a
    waistband. The panel is cut off behind `cut` (torso y), turned by `turn` x the figure's twist.
    tilt: the bib lies flat on a leaning chest (pitched with the torso) instead of hanging plumb.
    panel=False leaves out the skirt panel (and trim), for a caller that hangs its own.
    hug: instead of the flat bib, a leather shell moulded that far out over the chest and belly (bib_w, bib_out and
    tilt are then unused), so arms held in front of the body pass clear of it."""
    strap = strap or colour
    r1 = r1 or 1.75 * f.w + 0.45
    a = f.twist * turn
    ey = np.array([-np.sin(a), np.cos(a), 0.0])
    w = f.J["pelvis"]
    tc = f.t(0, 0.0, waist)
    bx, by = w[0], w[1] - 0.1
    if panel:
        sc.cone(bx, by, hem - f.drop, tc[2], r0, r1, colour, folds=folds, famp=famp, shell=0.2, expo=1.0,
                squash=squash, k=0.3, sharp=0.9, noise=noise, lean=(tc[0] - bx, tc[1] - by),
                clip=(ey, f.t(0, cut * sides, waist)), clipk=0.1)
    if trim and panel:  # a rolled hem in another colour
        sc.torus((bx, by, hem - f.drop + 0.12), (0, 0, 1), r0 + 0.25, 0.12, Rv=(r0 + 0.25) / squash, colour=trim,
                 k=0.05, clip=(ey, (bx, by, 0) + ey * (cut * sides + 0.3)), clipk=0.05)
    if ties:  # waistband: a strap all round, sitting on the top edge of the panel in front
        if panel:
            sc.torus(tc + (0, -0.05, 0), (0, 0, 1), r1 + 0.08, 0.2, Rv=(r1 + 0.08) / squash, colour=strap, k=0.1,
                     clip=(ey, tc + ey * 0.2), clipk=0.05)
        if belt:
            f.belt(waist, strap, None, thick=0.22)
    if bib and hug:  # the bib as a leather shell moulded over the chest and belly (follows the body's line)
        fw = unit(f.t(0, -1, bib_z) - f.t(0, 0, bib_z))
        ch, bl = f.J["chest"], f.t(0, 0.05, 19.4)
        ry = 1.55 * min(f.m, 1.12) + hug
        top = (np.array([0, 0, 1.0]), ch + np.array([0, 0, 1.75]))
        sc.ellipsoid(ch, (2.4 * f.w * 0.78, ry, 2.1 + hug), colour, shell=0.1, k=0.25, sharp=0.9, noise=noise,
                     clip=(-fw, ch - fw * 0.2), clip2=top, clipk=0.15)
        sc.ellipsoid(bl, (1.75 * f.w * 0.85, 1.3 + hug, 2.0 + hug), colour, shell=0.1, k=0.25, sharp=0.9, noise=noise,
                     clip=(-fw, bl - fw * 0.2), clip2=top, clipk=0.15)
        if neck:
            for s_ in (-1, 1):
                rx = unit(f.t(1, 0, bib_z) - f.t(0, 0, bib_z))
                sc.capsule(ch + np.array([0, 0, 1.6]) + rx * s_ * 1.1 + fw * (ry * 0.55),
                           f.J["neck"] + (s_ * 0.8, 0.3, 0.2), 0.16, None, strap, k=0.1)
    elif bib:
        fw = unit(f.t(0, -1, bib_z) - f.t(0, 0, bib_z))
        rx = unit(f.t(1, 0, bib_z) - f.t(0, 0, bib_z))
        if tilt:
            fw = unit(np.cross(rx, unit(f.t(0, 0, bib_z + 1) - f.t(0, 0, bib_z))))
        sc.box(f.t(0, -bib_out, bib_z), (bib_w, 0.14, 2.4), 0.12, colour, axes=(rx, fw), k=0.35, noise=noise)
        if neck:
            for s_ in (-1, 1):
                sc.capsule(f.t(s_ * (bib_w - 0.3), -bib_out + 0.4, bib_z + 2.0), f.J["neck"] + (s_ * 0.8, 0.3, 0.2),
                           0.16, None, strap, k=0.1)


def gore(sc, f, xs=(-1.4, -0.8, -0.2, 0.4, 1.0, 1.6), zs=(12.0, 13.7, 15.4, 17.1, 18.8, 20.5), seed=0, n=6,
         cols=(BLOOD_DK, BLOOD), size=(0.55, 0.8)):
    """Old blood caked down the front of an apron: blotches probed onto whatever is in front of the body."""
    rng = np.random.default_rng(seed)
    bk = unit(f.t(0, 1, 18) - f.t(0, 0, 18))
    for i in range(n):
        x, z = xs[i % len(xs)] + rng.uniform(-0.3, 0.3), zs[(i * 3) % len(zs)] + rng.uniform(-0.5, 0.5)
        q = sc.surface(f.t(x, -7, z), bk, reach=8)
        if q is not None:
            sc.ellipsoid(q, (size[0] * rng.uniform(0.7, 1.1), 0.12, size[1] * rng.uniform(0.7, 1.2)),
                         cols[i % len(cols)], axes=(unit(np.cross(bk, (0, 0, 1))), -bk), k=0.05, noise=(0.05, 7, 1))


def drips(sc, p, n=2, colour=BLOOD, seed=0, r=0.14):
    """Blood drips hanging off an edge at p."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        q = np.asarray(p, float) + np.array([rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0])
        ln = rng.uniform(0.4, 0.8)
        sc.chain([q + (0, 0, 0.1), q - (0, 0, ln * 0.6), q - (0, 0, ln)], [r, r * 0.85, r * 1.1], colour, k=0.05,
                 mat="gloss")


@base_part
def pool(sc, c, n=7, spread=2.0, seed=0, colour=BLOOD, rmax=9.6):
    """Blood pooled on the ground round c (base part)."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y = c[0] + rng.uniform(-spread, spread), c[1] + rng.uniform(-spread, spread)
        if np.hypot(x, y) > rmax:
            continue
        r = rng.uniform(0.3, 0.8)
        sc.ellipsoid((x, y, 3.12), (r, r * rng.uniform(0.5, 1.0), 0.1), colour, k=0.05, mat="gloss")


def mad_face(sc, f, brow, iris="#3a2a1a", open_=1.0, look=(0.0, 0.03), width=0.44, lift=(0.3, -0.15)):
    """The squad-pattern crazed face on any human head: knotted brows, bulging eyes, teeth bared or screaming."""
    import squad as sq
    sq.mad_brows(sc, f, brow, left_up=lift[0], right_up=lift[1])
    sq.wide_eyes(sc, f, look=look, iris=iris, direct=True)
    sq.bared_teeth(sc, f, open_, width=width)


# ---------------------------------------------------------------- legion: the field-kitchen cook
def lg_butcher(sc):
    """The field kitchen's cook, gone wrong: planted in a wide horse stance, back arched, a huge kitchen cleaver
    raised two-handed high over his head for the chop, sleeves rolled to the shoulder. A stained canvas cook's
    apron over the service tunic, a bone saw and a ladle-sized carving fork on the belt, the sharpening steel and a
    roll of knives, a field cap shoved back, eyes bulging, laughing."""
    import legion as lg
    from squad import trot
    C = lg.C
    CANVAS, CANVAS_DK = "#cfc4a6", "#a89c7c"
    HORSE = (((-4.2, -1.4, 9.6), (-4.6, -0.4, 4.1), (-0.55, -1, 0)), ((4.0, -0.8, 9.7), (4.5, 0.3, 4.1), (0.6, -1, 0)))
    f = lg.soldier(sc, 16, legs=HORSE, drop=2.0, skin=2, lean=-0.24, twist=0.2, head_turn=-0.15, head_tilt=-0.1)
    lg.dress_body(sc, f, cross_strap=False, pouches=False, breeches=0.6)
    # both fists high over the head, the cleaver wound back behind for the downward chop
    h = unit(trot(f, (-0.25, 0.55, 0.8)))  # fists wound back behind the crown, the arms passing clear of the cap
    g1 = f.J["head"] + trot(f, (0.2, 4.2, 1.7))  # well back behind the crown, so the wrists clear the cap
    from marines import grip_on
    grip_on(f, R, g1, h, trot(f, (-1, 0, 0)), pole=trot(f, (-1, 0.4, -0.3)))
    grip_on(f, L, g1 + h * 1.15, h, trot(f, (1, 0, 0)), pole=trot(f, (1, 0.4, -0.3)))
    lg.dress_arms(sc, f, bare=(R, L), follow=(R, L))
    bt = unit(trot(f, (-0.55, -0.75, 0.3)))
    with sc.scaled(1.35, pivot=f.J["gripR"].copy()):
        cleaver(sc, f.J["gripR"] - h * 0.2, h, bt, L=3.6, W=2.4, steel="#7e8286", handle=C["WOOD"],
                rivet=C["BRASS"], bloody=10, seed=16)
    # the cook's apron over the tunic, stiff with old blood
    apron(sc, f, CANVAS, strap=CANVAS_DK, hem=11.2, r0=3.1, r1=2.35, squash=1.15, bib_out=1.8, tilt=True)
    gore(sc, f, seed=16, n=8)
    # belt: bone saw, carving fork, a roll of knives; the steel on a cord
    bone_saw(sc, f.t(-2.9, -0.9, 17.0), trot(f, (-0.1, 0.15, -1)), trot(f, (-1, 0.3, 0)), L=3.2, H=1.0,
             handle=C["WOOD"])
    fk = f.t(2.5, -1.3, 17.6)
    fd = unit(trot(f, (0.15, -0.1, -1)))
    sc.capsule(fk, fk + fd * 1.3, 0.2, 0.2, C["WOOD"], k=0.03)
    for o in (-0.18, 0.18):
        sc.capsule(fk + fd * 1.3, fk + fd * 3.4 + trot(f, (o, 0, 0)), 0.09, 0.05, C["STEEL"], k=0.02, mat="metal")
    steel(sc, f.t(1.4, -2.2, 17.3), (0.05, -0.2, -1), L=3.0, handle=C["WOOD"])
    roll = f.t(-1.0, -2.0, 19.7)
    rx_ = trot(f, (1, 0, 0))
    up_ = unit(f.t(0, 0, 20.7) - f.t(0, 0, 19.7))  # the roll lies on the bib, pitched back with the arched torso
    bk_ = unit(np.cross(up_, rx_))
    sc.box(roll, (0.9, 0.2, 1.0), 0.15, C["LEATHER"], axes=(rx_, bk_), k=0.1)
    for i in range(4):  # knife handles poking up out of the roll
        sc.capsule(roll + rx_ * (-0.6 + 0.4 * i) - bk_ * 0.1 + up_ * 0.8,
                   roll + rx_ * (-0.65 + 0.42 * i) - bk_ * 0.15 + up_ * 1.6, 0.15,
                   0.14, (C["WOOD"], "#2a1c14")[i % 2], k=0.03)
    # head: field cap shoved back, grinning wide and bulging-eyed up at the blade
    lg.cap(sc, f, hair_style=None)
    mad_face(sc, f, C["HAIR"], iris="#3a2a1a", open_=1.0, look=(0.0, 0.06), width=0.46)
    with sc.part("base"):
        pool(sc, (2.0, -4.0), n=6, seed=16)
    return f


# ---------------------------------------------------------------- squad: the knife-fighter
def bayonet_cleaver(sc, g, h, b, L=3.6, W=1.25):
    """Military-issue bayonet-cleaver: rubberised grip with a muzzle ring at the guard, a broad heavy blade with a
    cleaver's square spine and a clipped tip, a serrated back."""
    import squad as sq
    P = sq.P
    h, b, s = _frame(h, b)
    sc.capsule(g - h * 0.85, g + h * 0.6, 0.25, 0.23, P["UNDER"], k=0.04, noise=(0.03, 10, 2))
    sc.sphere(g - h * 0.95, 0.28, P["GUN_LT"], k=0.03)
    sc.box(g + h * 0.75, (0.6, 0.14, 0.2), 0.05, P["GUN"], axes=(b, h), k=0.03, sharp=1.0)
    sc.torus(g + h * 0.75 - b * 0.55, h, 0.24, 0.08, colour=P["GUN"], k=0.02)  # muzzle ring
    c = g + h * (0.85 + L / 2) + b * (W / 2 - 0.3)
    sc.box(c, (W / 2, L / 2, 0.1), 0.04, "#6e737a", axes=(b, h), k=0.03, sharp=1.0, mat="metal",
           clip=(unit(h * 0.6 - b), g + h * (0.85 + L - 0.3) - b * 0.3))
    sc.box(c + b * (W / 2 - 0.1), (0.12, L / 2 - 0.1, 0.08), 0.03, "#b8bec6", axes=(b, h), k=0.03, sharp=1.0,
           mat="metal")
    for t in np.linspace(1.1, 0.85 + L * 0.6, 6):  # serrated back
        sc.capsule(g + h * t - b * 0.3, g + h * (t + 0.18) - b * 0.55, 0.08, 0.02, "#6e737a", k=0.01)
    gore_blade(sc, g + h * 0.85, h, b, s, L * 0.9, W - 0.3, 9, seed=5)


def sq_butcher(sc):
    """Down in a deep knife-fighter's squat, knees splayed, hunched right over: a heavy bayonet-cleaver held reversed
    up by his face, a fighting knife jabbing low in the other fist. Bare-headed and bulging-eyed in a grin, a black
    rubber butcher's apron over the armour, knives sheathed all over the chest rig, meat hooks on chains."""
    import squad as sq
    P = sq.P
    SQUAT = (((-3.7, -3.6, 8.5), (-3.9, 0.0, 4.1), (-0.5, -1, 0)), ((4.3, -2.9, 8.7), (4.8, 0.8, 4.2), (0.55, -1, 0)))
    f = sq.soldier(sc, 18, legs=SQUAT, drop=4.0, lean=0.72, twist=-0.3, head_turn=0.3, head_tilt=-0.15)
    # right: bayonet-cleaver in a reversed grip by the face, blade down past the forearm
    hR = unit(sq.trot(f, (0.25, -0.2, 1)))
    sq.shaft_hand(f, R, f.J["shoulderR"] + sq.trot(f, (-0.9, -3.0, 2.0)), hR, sq.trot(f, (0.8, -0.6, 0)),
                  pole=sq.trot(f, (-1, 0.6, -0.6)))
    # left: fighting knife jabbing forward low, blade leading
    hL = unit(sq.trot(f, (-0.2, -1, 0.15)))
    sq.shaft_hand(f, L, f.J["shoulderL"] + sq.trot(f, (0.3, -5.6, -2.6)), hL, (0, 0, -1), pole=(1, 0.3, -0.8))
    sq.kit(sc, f, pack="std", bare=(R,))
    with sc.scaled(1.45, pivot=f.J["gripR"].copy()):
        bayonet_cleaver(sc, f.J["gripR"], -hR, sq.trot(f, (0, -1, 0.2)), L=3.4, W=1.3)
    with sc.scaled(1.45, pivot=f.J["gripL"].copy()):
        knife(sc, f.J["gripL"], hL, (0, 0, -1), L=2.6, W=0.6, steel="#8e949c", handle=P["UNDER"], guard=P["GUN"],
              bloody=6, seed=18)
    # black rubber apron over the armour, smeared
    apron(sc, f, "#22252a", strap=P["ARMOR_DK"], hem=10.6, r0=3.5, r1=3.0, squash=1.15, bib_out=2.65, bib_w=2.0,
          noise=(0.03, 5, 0), panel=False)
    # the skirt hangs on from the bib's lower edge as one flat sheet, plumb in front of the squatting knees, rather
    # than wrapping round (and through) the legs
    bz = 20.4
    fw_ = unit(f.t(0, -1, bz) - f.t(0, 0, bz))
    rx_ = unit(f.t(1, 0, bz) - f.t(0, 0, bz))
    up_ = np.cross(rx_, fw_)
    up_ = up_ if up_[2] > 0 else -up_
    top = f.t(0, -2.65, bz) - up_ * 2.2  # just above the bib's bottom edge, so the two are one sheet
    bot = np.array([top[0], min(top[1] + 0.35, -5.0), 10.6 - f.drop])
    along = unit(top - bot)
    ex = np.array([1.0, 0, 0])
    nrm = unit(np.cross(along, ex))
    if nrm[1] > 0:
        nrm = -nrm
    hw_ = 1.95
    sc.box((top + bot) / 2, (hw_, 0.12, np.linalg.norm(top - bot) / 2), 0.1, "#22252a", axes=(ex, nrm), k=0.15,
           noise=(0.03, 5, 0))
    for x_, ph in ((-0.85, 0.0), (0.2, 0.4), (1.1, 0.8)):  # a few stiff vertical folds in the rubber
        sc.capsule(top + ex * x_ + nrm * 0.08 - along * 0.8, bot + ex * (x_ + 0.1 * ph) + nrm * 0.08 + along * 0.15,
                   0.13, 0.16, "#22252a", k=0.12)
    sc.capsule(bot - ex * hw_ + nrm * 0.02, bot + ex * hw_ + nrm * 0.02, 0.15, None, "#22252a", k=0.08)  # rolled hem
    print(f"  butcher apron top {np.round(top, 2)} bottom {np.round(bot, 2)} pelvis {np.round(f.J['pelvis'], 2)}")
    gore(sc, f, seed=18, n=8, cols=(BLOOD, BLOOD_LT))
    # knives sheathed upside-down across the chest rig, meat hooks on chains off the belt
    for i, x in enumerate((-1.5, -0.55, 0.4, 1.35)):
        q = sc.surface(f.t(x, -6, 21.0 + 0.25 * (i % 2)), unit(f.t(0, 1, 21) - f.t(0, 0, 21)), reach=7)
        if q is not None:
            fw = unit(f.t(0, -1, 21) - f.t(0, 0, 21))
            sc.box(q + fw * 0.15 + (0, 0, -0.4), (0.22, 0.12, 0.8), 0.08, P["ARMOR_DK"], k=0.05)
            sc.capsule(q + fw * 0.18 + (0, 0, 0.45), q + fw * 0.18 + (0, 0, 1.15), 0.15, 0.14, P["GUN"], k=0.03)
    for x in (-2.6, 2.7):
        a = f.t(x, -0.9, 17.2)
        hook_chain(sc, a, a + (0, -0.2, -2.0), "#6e737a", s=0.95, out=sq.trot(f, (np.sign(x) * 0.4, -1, 0)))
    sq.skin_head(sc, f, "#c99a72", "#2a1c14", None)
    hp = f.hp
    with sc.detail(0.12):  # shaved scalp with a stripe of stubble
        sc.ellipsoid(hp(0, 0.2, 0.35), (1.55, 1.78, 1.75), "#3a2a20", k=0.15, sharp=0.97, noise=(0.03, 9, 1),
                     clip=(unit(hp(0, -0.75, -0.66) - f.J["head"]), hp(0, -0.6, 0.55)),
                     clip2=((0, 0, -1), hp(0, 0, -0.6)))
    sc.torus(f.J["neck"] + (0, 0.1, 0.2), (0, 0.15, 1), 1.0, 0.3, colour=P["ARMOR_DK"], k=0.2, sharp=0.95)
    mad_face(sc, f, "#2a1c14", iris="#4a3a20", open_=1.0, look=(0.0, 0.08), width=0.5, lift=(0.35, 0.3))
    with sc.part("base"):
        pool(sc, (0.5, -5.5), n=6, seed=18)
    return f


# ---------------------------------------------------------------- marines: tasting the blade
def ma_butcher(sc):
    """Hip-cocked, slouching, head on one side: he holds a long machete-cleaver up beside his face and runs his
    tongue along the flat. The other fist drags a meat hook on a length of chain over the ground. Olive rubber
    apron over the camo and webbing, sleeves rolled, a bayonet and a skinning knife on the harness."""
    import marines as mr
    M = mr.M
    COCK = (((-1.6, -0.6, 10.2), (-1.5, 0.4, 4.1), (-0.3, -1, 0)), ((3.0, -3.4, 10.2), (4.2, -4.4, 4.2), (0.55, -1, 0.1)))
    seed = 22
    f = mr.marine(sc, seed, COCK, drop=0.5, lean=-0.05, twist=0.35, head_turn=0.25, head_tilt=0.1, build="avg",
                  casings=False)
    hc = f.J["head"]
    # the machete-cleaver: standing up beside the left of the face, flat to the cheek, edge forward
    hx = unit(f.hp(1, 0, 0) - hc)
    hf = unit(f.hp(0, -1, 0) - hc)
    hu = unit(f.hp(0, 0, 1) - hc)
    # fist out in front of the left shoulder at chin height, forearm upright and the elbow hanging down-forward,
    # so the arm reads clearly instead of folding up behind the pauldron
    hb = unit(hu * 0.9 - hf * 0.1 - hx * 0.15)
    gb = f.hp(1.55, -2.7, -3.3)
    mr.grip_on(f, L, gb, hb, -hx, pole=(0.7, -0.6, -1))
    gb = f.J["gripL"]
    # right: fist low at the hip, a chain running down to a meat hook dragging on the ground
    place_hand(f, R, f.J["shoulderR"] + mr.rot(f, (-0.9, -1.0, -7.0)), (0, -0.2, -1), (1, 0, 0), "grip",
               pole=(-1, 0.4, 0.2))
    mr.sleeves(sc, f, rolled=True)
    mr.camo(sc, f, seed)
    mr.armour(sc, f, collar=False)
    mr.webbing(sc, f, pouches=2, canteen=False, grenades=0)
    apron(sc, f, "#3f4a2c", strap=M["WEB"], hem=9.2, r0=3.3, r1=2.75, squash=1.15, bib_out=2.55, turn=0.6)
    gore(sc, f, seed=seed, n=7)
    with sc.scaled(1.3, pivot=gb.copy()):
        c = cleaver(sc, gb, hb, hf, L=4.2, W=1.4, steel="#5a5e58", edge="#b8bcb4", handle=M["BLACK"],
                    rivet=M["GUN_LT"], bloody=9, seed=seed, hole=False, back=0.25)
    hand = f.J["gripR"]
    end = np.array([-4.6, -4.4, 3.4])
    links(sc, hand + (0, 0, -0.3), end + (0, 0, 0.4), M["GUN_LT"], r=0.2)
    sc.torus(end + (0, 0, 0.35), (1, 0, 0), 0.3, 0.1, colour=M["GUN_LT"], k=0.02)
    sc.chain([end + (0, 0, 0.3), end + (0, -0.3, -0.15), end + (0.4, -2.0, -0.2), end + (1.3, -2.7, 0.3),
              end + (1.9, -2.3, 1.0)], [0.2, 0.2, 0.19, 0.16, 0.06], M["GUN_LT"], k=0.03)
    # bayonet on the harness, skinning knife on the thigh
    q = sc.surface(f.t(1.5, -6, 21.6), unit(f.t(0, 1, 21) - f.t(0, 0, 21)), reach=7)
    if q is not None:
        knife(sc, q + (0, -0.25, 0.2), (0.15, -0.05, -1), (1, 0, 0), L=2.4, W=0.45, steel=M["GUN"],
              handle=M["BLACK"], guard=M["GUN_LT"])
    th = f.J["hipL"] + (f.J["kneeL"] - f.J["hipL"]) * 0.45 + mr.rot(f, (1.2, -0.2, 0))
    sc.box(th, (0.22, 0.45, 1.1), 0.12, M["WEB"], k=0.06)
    sc.capsule(th + (0, 0, 1.0), th + (0, 0, 1.8), 0.2, 0.18, M["BROWN"], k=0.03)
    f.head()
    f.hair("short", mr.HAIRS[seed % 6])
    hp = f.hp
    with sc.dense(2.0):
        f.brows(mr.HAIRS[seed % 6], 1.1)
        for s_ in (-1, 1):  # half-lidded, rolled-up eyes
            sc.sphere(hp(s_ * 0.52, -1.42, 0.05), 0.24, "#f0ece2", k=0.02, sharp=1.0)
            sc.sphere(hp(s_ * 0.5 + 0.08, -1.62, 0.16), 0.1, "#2a1a10", k=0.01, sharp=1.0)
            sc.capsule(hp(s_ * 0.25, -1.62, 0.2), hp(s_ * 0.8, -1.5, 0.22), 0.1, None, f.skin, k=0.04)  # heavy lid
        # mouth open in a leer, the tongue out along the blade
        sc.ellipsoid(hp(0.25, -1.65, -1.05), (0.45, 0.4, 0.3), None, axes=(hx, hf), op="s", k=0.05)
        sc.ellipsoid(hp(0.25, -1.25, -1.05), (0.4, 0.25, 0.26), "#3a1210", axes=(hx, hf), k=0.04)
        sc.box(hp(0.25, -1.42, -0.86), (0.36, 0.08, 0.05), 0.03, "#e8e0cc", axes=(hx, hf), k=0.02, sharp=1.0)
        tip = gb + hb * 2.0 * 1.3 + hf * 0.25
        sc.chain([hp(0.3, -1.5, -1.1), hp(0.8, -1.95, -1.05), (hp(1.2, -1.9, -0.8) + tip) / 2, tip - hx * 0.05],
                 [0.2, 0.2, 0.17, 0.12], "#b8505a", k=0.08, mat="gloss")
    mr.face_paint(sc, f)
    with sc.part("base"):
        pool(sc, (-4.0, -5.2), n=5, seed=seed)
    return f


def haunch(sc, top, s=1.0, meat="#8e3a30", fat="#d8c4a4", bone="#e4dac4", seed=0):
    """A haunch of meat hanging from a hook through its bone knuckle at `top`: the bone shank up top, the joint
    swelling below it, a fat cap on one side, a darker cut face, blood beading at the bottom."""
    top = np.asarray(top, float)
    z = np.array([0, 0, 1.0])
    sc.capsule(top - z * 0.2 * s, top - z * 1.3 * s, 0.32 * s, 0.38 * s, bone, k=0.06)
    sc.sphere(top - z * 0.05 * s, 0.45 * s, bone, k=0.08)  # the knuckle the hook goes through
    c = top - z * 3.0 * s
    sc.ellipsoid(c, (1.15 * s, 1.0 * s, 1.85 * s), meat, k=0.5, noise=(0.05, 6, 0))
    sc.ellipsoid(c + np.array([0.5, -0.25, 0.35]) * s, (0.8 * s, 0.75 * s, 1.35 * s), fat, k=0.4, sharp=0.85,
                 noise=(0.04, 7, 0))
    sc.ellipsoid(c - z * 1.65 * s, (0.85 * s, 0.75 * s, 0.25 * s), "#5a1a16", k=0.25, sharp=0.9)  # cut face
    drips(sc, c - z * 1.85 * s, n=2, seed=seed, r=0.13 * s)


def powered_cleaver(sc, g, h, b, L=4.4, W=2.3, seed=0):
    """Power-armour cleaver: a ribbed grip with olive bands, a thick slab blade with an armoured spine housing a
    cyan power cell, the edge a glowing orange cutting field; a cable from the pommel (returned) to the pack."""
    import powerarmour as pa
    A = pa.A
    h, b, s = _frame(h, b)
    sc.capsule(g - h * 1.1, g + h * 0.8, 0.3, 0.28, A["GUN"], k=0.04)
    for t in (-0.7, 0.1):
        sc.torus(g + h * t, h, 0.31, 0.08, colour=A["BRONZE"], k=0.02, sharp=1.0)
    sc.box(g + h * 0.95 + b * 0.1, (0.6, 0.25, 0.32), 0.08, A["PLATE_DK"], axes=(b, h), k=0.04)  # guard block
    c = g + h * (1.1 + L / 2) + b * (W / 2 - 0.45)
    sc.box(c, (W / 2, L / 2, 0.16), 0.06, A["PLATE"], axes=(b, h), k=0.04, sharp=1.0)
    sc.box(c - b * (W / 2 - 0.2), (0.32, L / 2, 0.3), 0.08, A["PLATE_DK"], axes=(b, h), k=0.04, sharp=1.0)  # spine
    sc.cylinder(c - b * (W / 2 - 0.2) + s * 0.25, s, 0.28, 0.1, 0.03, A["CORE"], k=0.02, mat="glow")
    sc.cylinder(c - b * (W / 2 - 0.2) - s * 0.25, s, 0.28, 0.1, 0.03, A["CORE"], k=0.02, mat="glow")
    sc.box(c + b * (W / 2 - 0.08), (0.12, L / 2 - 0.05, 0.12), 0.04, A["CHEV"], axes=(b, h), k=0.03, mat="glow")
    sc.box(g + h * (1.1 + L) + b * (W / 2 - 0.45), (W / 2 - 0.05, 0.12, 0.13), 0.04, A["PLATE_DK"], axes=(b, h),
           k=0.03)  # squared-off nose
    gore_blade(sc, g + h * 1.1, h, b, s, L, W - 0.6, 9, seed=seed)
    return g - h * 1.15


# ---------------------------------------------------------------- power armour: the meat-hanger
def pa_butcher(sc):
    """A power-armoured butcher showing off his kill: braced wide, he hoists a hook with a whole haunch hanging
    from it high out to his left in one gauntlet, the powered cleaver hanging dripping from the other, its cutting
    field lit and a cable running to the pack. A heavy rubber apron strapped over the plate, more hooks clinking on
    the belt, helm on, visor burning."""
    import powerarmour as pa
    A = pa.A
    rot = pa.rot
    seed = 23
    WIDE_ = (((-2.9, 0.5, 9.9), (-3.5, 1.4, 4.1), (-0.55, -1, 0)), ((2.7, -1.6, 10.0), (3.3, -1.4, 4.1), (0.45, -1, 0)))
    with pa.suit(sc, seed, WIDE_, drop=0.8, lean=-0.08, twist=0.3, head_turn=0.35, head_tilt=-0.15) as f:
        # left: hook hoisted high out to the side, the haunch hanging off it
        gL = f.J["shoulderL"] + rot(f, (3.3, -3.9, 4.3))  # held forward, the haunch clear of the elbow
        place_hand(f, L, gL, (0, 0, 1), rot(f, (-1, 0, 0)), "grip", pole=(1, 0.4, -0.6))
        gL = f.J["gripL"]
        # right: the cleaver hanging at arm's length, blade down, edge forward
        hR = unit(rot(f, (-0.15, -0.35, -1)))
        from marines import grip_on
        grip_on(f, R, f.J["shoulderR"] + rot(f, (-1.3, -1.2, -6.2)), hR, rot(f, (1, 0, 0)), pole=(-1, 0.6, 0.3))
        gR = f.J["gripR"]
        pa.finish(sc, f, helm_kind="std", tabard=False)
        apron(sc, f, "#2a2c2a", strap=A["LEATHER"], hem=8.8, r0=3.8, r1=3.35, squash=1.1, bib_out=3.0, bib_w=2.1,
              bib_z=20.6, noise=(0.03, 5, 0), turn=0.6)
        gore(sc, f, seed=seed, n=8, cols=(BLOOD, BLOOD_LT))
        for x in (-2.9, 2.9):
            a = f.t(x, -0.6, 18.2)
            hook_chain(sc, a, a + (0, -0.1, -1.6), A["WORN"], s=1.0, out=rot(f, (np.sign(x) * 0.5, -1, 0)))
    # weapons and the haunch at full suit scale (the suit was drawn 1.12x; joints are scaled now)
    gL, gR = f.J["gripL"], f.J["gripR"]
    with sc.scaled(pa.MS, pivot=gR.copy()):
        butt = powered_cleaver(sc, gR, hR, rot(f, (0, -1, 0.1)), L=4.4, W=2.4, seed=seed)
    butt = gR + (butt - gR) * pa.MS
    B0 = np.array([0, 0, 3.0])
    pk = B0 + pa.PS * (f.t(-1.6, 2.6, 19.4) - B0)
    sc.chain([butt, butt + rot(f, (-0.5, 1.4, 0.6)), pk], [0.2, 0.2, 0.2], A["BAND"], k=0.06)
    top = gL + np.array([0, 0, -0.55])
    meat_hook(sc, top - np.array([0, 0, -0.2]), (0, 0, -1), rot(f, (-0.5, -1, 0)), s=1.5, colour=A["WORN"])
    haunch(sc, top - np.array([0, 0, 2.35]), s=1.15, seed=seed)
    with sc.part("base"):
        tip = gR + hR * 6.5
        pool(sc, (tip[0], tip[1]), n=6, spread=1.6, seed=seed)
        pool(sc, (gL[0] - 0.3, gL[1]), n=5, spread=1.2, seed=seed + 1)
    return f


# ---------------------------------------------------------------- cultists: the flayer's dance
def flayer(sc, g, h, b, L=2.6, steel="#b8bcc0", handle="#7a5e28", seed=0):
    """Ritual flaying knife: a short brass-bound grip, a broad leaf blade sweeping round toward its edge side b and
    ending in a hooked point."""
    h, b, s = _frame(h, b)
    sc.capsule(g - h * 0.8, g + h * 0.55, 0.22, 0.2, handle, k=0.04)
    sc.sphere(g - h * 0.9, 0.26, "#a8843a", k=0.03)
    sc.torus(g + h * 0.62, h, 0.24, 0.08, colour="#a8843a", k=0.02)
    prev = None
    for t in np.linspace(0.0, L, 10):
        u = t / L
        c = g + h * (0.7 + t) + b * (0.35 * u * u)
        tan = unit(h + b * 0.7 * u)
        bt = unit(b - tan * np.dot(b, tan))
        w = 0.62 * np.sin(np.pi * (0.15 + 0.85 * u) ** 0.8) + 0.12
        sc.box(c + bt * (w / 2 - 0.15), (w / 2 + 0.05, 0.2, 0.07), 0.03, steel, axes=(bt, tan), k=0.04, sharp=1.0,
               mat="metal")
        prev = (c, tan, bt)
    c, tan, bt = prev
    sc.chain([c, c + tan * 0.45 + bt * 0.1, c + tan * 0.55 - bt * 0.35], [0.1, 0.08, 0.03], steel, k=0.03)
    gore_blade(sc, g + h * 0.7, h, b, s, L, 0.5, 5, seed=seed)


def bale_hook(sc, g, h, b, colour="#4a4646", handle="#5a3d25", s=1.0):
    """A long-handled butcher's hook: wooden grip in the fist along h, an iron shank, a big curve toward b."""
    h, b, _ = _frame(h, b)
    sc.capsule(g - h * 0.8, g + h * 0.7, 0.24, 0.22, handle, k=0.04)
    pts = [g + h * 0.7, g + h * 2.4 * s, g + h * 3.25 * s + b * 0.45 * s, g + h * 3.0 * s + b * 1.3 * s,
           g + h * 2.2 * s + b * 1.5 * s]
    sc.chain(pts, [0.16, 0.15, 0.14, 0.11, 0.03], colour, k=0.04)
    return pts[-1]


def _settle(sc, P, clear, snap=False):
    """Move points along the scene's normal until they sit `clear` outside its surface (snap: also pull points
    that float further out back down onto it)."""
    from sdf import eval_list
    P = np.array(P, float)
    dist = lambda X: eval_list(sc.table, X.astype(np.float32)).astype(float)  # noqa: E731
    e = np.eye(3) * 0.03
    for _ in range(8 if snap else 6):
        d0 = dist(P)
        n = np.stack([dist(P + e[c]) - dist(P - e[c]) for c in range(3)], axis=1)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
        P = P + n * ((clear - d0) if snap else np.maximum(clear - d0, 0))[:, None]
    return P


def _sheet(sc, G, colour, thick, noise, k=0.22, clear=0.3):
    """A cloth sheet through a grid of points G (n, m, 3): one thin rounded plate per cell, blended together."""
    G = np.array(G, float)
    for _ in range(2):  # relax the grid so neighbouring plates meet without ridges
        G[1:-1] = (G[:-2] + 2 * G[1:-1] + G[2:]) / 4
        G[:, 1:-1] = (G[:, :-2] + 2 * G[:, 1:-1] + G[:, 2:]) / 4
    if clear:  # push the sheet's mid-surface out of the body along its normal, so it rests on top of it
        G = _settle(sc, G.reshape(-1, 3), clear).reshape(G.shape)
    for i in range(G.shape[0] - 1):
        for j in range(G.shape[1] - 1):
            p00, p10, p01, p11 = G[i, j], G[i + 1, j], G[i, j + 1], G[i + 1, j + 1]
            a, b = (p10 - p00 + p11 - p01) / 2, (p01 - p00 + p11 - p10) / 2
            la, lb = np.linalg.norm(a), np.linalg.norm(b)
            if la < 1e-3 or lb < 1e-3:
                continue
            with sc.detail(0.15):  # small plates: sample their faces, not just their (rounded-off) corners
                sc.box((p00 + p10 + p01 + p11) / 4, (la / 2 + 0.06, lb / 2 + 0.06, thick), 0.08, colour,
                       axes=(a, b), k=k, sharp=0.9, noise=noise)


def hung_apron(sc, f, colour, strap, waist=18.4, hem=9.6, W=2.45, flare=0.035, slope=0.55, folds=(0.16, 1.3),
               bib_top=23.1, bib_w=2.0, seed=0, noise=(0.025, 5, 0)):
    """A heavy apron that hangs on the body under gravity, for figures whose legs break the line of a cone skirt.
    Each vertical strip of the skirt drops plumb from the waistband, rests on whatever it meets (belly, a raised
    thigh, a knee) and falls straight again below it; between supports it tents across (`slope`). Every strip has
    the same cloth length, so the hem rides up over a lifted leg. The bib is laid row by row on the chest, the
    neck strap goes round the back of the neck, and the waist ties are knotted in a bow at the back."""
    rng = np.random.default_rng(seed)
    c0 = f.t(0, 0, waist)
    fw = f.t(0, -1, waist) - c0
    fw = unit(np.array([fw[0], fw[1], 0.0]))
    rx = np.array([-fw[1], fw[0], 0.0])  # toward the figure's left (+X when facing -Y)
    zt, zb = c0[2] + 0.15, hem - f.drop
    zs = np.arange(zt, zb - 4.0, -0.25)
    us = np.linspace(-1, 1, int(2 * W / 0.27) + 1)

    def probe(u, z):
        p = np.array([c0[0], c0[1], z]) + rx * u
        q = sc.surface(p + fw * 9, -fw, reach=10)
        return -np.inf if q is None else float(np.dot(q - p, fw))
    U = np.outer(1 + flare * (zt - zs), us * W).T  # strips flare a little toward the hem: (n_u, n_z)
    d = np.array([[probe(U[i, j], z) for j, z in enumerate(zs)] for i in range(len(us))])
    D = np.maximum.accumulate(d, axis=1)  # plumb: never further back than anything above
    D[:, 0] = np.where(np.isfinite(D[:, 0]), D[:, 0], -np.inf)
    T = np.max(D[None, :, :] - slope * np.abs(U[:, None, :] - U[None, :, :]), axis=1)  # tents across the gaps
    T = np.maximum(np.maximum.accumulate(T, axis=1), d)
    T[:, 1:-1] = np.maximum((T[:, :-2] + 2 * T[:, 1:-1] + T[:, 2:]) / 4, d[:, 1:-1])  # soften the corners
    wrap = 0.35 * np.abs(us) ** 3  # the side edges turn back toward the hips
    fz = np.clip((zt - zs) / 3.0, 0, 1)
    length = zt - zb
    grid = []
    for i, u in enumerate(us):
        fold = folds[0] * np.sin(2 * np.pi * U[i] / folds[1] + 0.7) * fz
        dep = T[i] + 0.3 + fold - wrap[i] * fz
        pts = np.array([np.array([c0[0], c0[1], z]) + rx * U[i, j] + fw * dep[j] for j, z in enumerate(zs)])
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        extra = np.interp(zb, zs[::-1], s[::-1]) - length  # cloth spent going round a thigh or knee
        Li = length + 0.55 * extra + 0.2 * np.sin(2.3 * i + 0.5) + rng.uniform(-0.12, 0.12) - 0.25 * abs(u) ** 2
        sk = np.linspace(0, Li, 28)
        grid.append(np.stack([np.interp(sk, s, pts[:, c]) for c in range(3)], axis=1))
    _sheet(sc, np.array(grid), colour, 0.15, noise)
    # the bib, laid on the chest row by row
    bk = lambda z: unit(f.t(0, 1, z) - f.t(0, 0, z))  # noqa: E731

    def front(x, z, out=0.26):
        q = sc.surface(f.t(x, -8, z), bk(z), reach=8)
        return None if q is None else q - bk(z) * out
    rows = []
    for z in np.arange(waist - 0.1, bib_top, 0.3):
        w_ = bib_w * (1.0 + 0.1 * max(waist + 0.8 - z, 0)) - 0.3 * max(z - bib_top + 1.0, 0.0)
        pts = [front(x, z) for x in np.linspace(-w_, w_, 9)]
        if all(p is not None for p in pts):
            rows.append(pts)
    _sheet(sc, np.array(rows).transpose(1, 0, 2), colour, 0.15, noise, k=0.14, clear=0)
    top, nk = rows[-1], f.J["neck"]
    # the neck strap: from each top corner up beside the neck and round the nape, settled onto the hood
    nb = np.array([-fw[0], -fw[1], 0.0])  # toward the back
    nape = np.array([nk[0], nk[1], nk[2] + 0.3]) + nb * 1.0
    path = []
    for p in (top[0], top[-1]):  # the figure's right corner, then the left one
        v = np.array([p[0] - nk[0], p[1] - nk[1], 0.0])
        a0, r0_ = np.arctan2(v[1], v[0]), np.linalg.norm(v)
        a1 = np.arctan2(nb[1], nb[0])
        da = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi  # round the side of the neck the corner is on
        side = []
        for t in np.linspace(0, 1, 10):
            a, r_ = a0 + da * t, r0_ + (1.0 - r0_) * min(t * 1.6, 1.0)
            z = p[2] + (nape[2] - p[2]) * min(t * 1.4, 1.0)
            side.append(np.array([nk[0] + r_ * np.cos(a), nk[1] + r_ * np.sin(a), z]))
        path.append(side)
    pts = _settle(sc, np.array(path[0] + path[1][::-1][1:]), 0.12, snap=True)
    sc.chain(list(pts), [0.17] * len(pts), strap, k=0.08)
    # the waist ties, knotted in a bow at the back
    q = sc.surface(f.t(0, 6, waist), -bk(waist), reach=6)
    if q is not None:
        kn = q + bk(waist) * 0.1
        sc.ellipsoid(kn, (0.3, 0.22, 0.25), strap, k=0.08)
        for s_ in (-1, 1):
            side = rx * s_
            sc.torus(kn + side * 0.45 + bk(waist) * 0.08, unit(bk(waist) + side * 0.3), 0.32, 0.1, colour=strap, k=0.05)
            e = sc.surface(kn + side * 0.5 + bk(waist) * 3 + (0, 0, -2.0), -bk(waist), reach=4)
            e = kn + side * 0.5 + (0, 0, -2.0) if e is None else e + bk(waist) * 0.12
            sc.chain([kn, kn + side * 0.25 + (0, 0, -0.6) + bk(waist) * 0.1, e], [0.13, 0.12, 0.1], strap, k=0.05)


def ct_butcher(sc):
    """The cult's flayer in an ecstatic stork dance: up on one foot, the other knee jerked high, head thrown back,
    both arms flung up wide, a giant butcher's knife in one fist and a long butcher's hook in the other. A stiff
    pale leather apron over the robes daubed with the Ninth Eye in blood, hooks and knives on chains from the rope
    belt, the bone mask blank."""
    import cultists as ct
    from marines import rot
    C = ct.C
    seed = 24
    STORK = (((-1.5, -0.4, 10.1), (-1.6, 0.4, 4.1), (-0.35, -1, 0)), ((2.0, -5.0, 13.7), (2.3, -4.5, 8.1), (0.2, -0.5, -0.8)))
    f = ct.cultist(sc, seed, STORK, drop=0.6, lean=-0.12, twist=-0.25, head_turn=0.3, head_tilt=-0.32,
                   feet={L: (0.15, -0.5, -0.85)}, build="avg")
    hR = unit(rot(f, (-0.55, 0.1, 0.85)))
    ct.grip_on(f, R, f.J["shoulderR"] + rot(f, (-4.0, -0.9, 4.6)), hR, rot(f, (0, -1, 0)), pole=(-1, 0.3, -0.6))
    hL = unit(rot(f, (0.7, -0.2, 0.7)))
    ct.grip_on(f, L, f.J["shoulderL"] + rot(f, (4.2, -0.5, 4.2)), hL, rot(f, (0, 1, 0)), pole=(1, 0.3, -0.6))
    ct.finish(sc, f, flare=0.5)
    LEA = "#c4b08e"
    apron(sc, f, LEA, strap=C["ROPE"], bib=False, panel=False)  # just the rope belt
    hung_apron(sc, f, LEA, C["ROPE"], hem=10.2, seed=seed)
    rng = np.random.default_rng(seed)  # old blood caked down the apron: painted on, as the cloth turns over the thigh
    bk = unit(f.t(0, 1, 18) - f.t(0, 0, 18))
    xs, zs = (-1.4, -0.8, -0.2, 0.4, 1.0, 1.6), (12.0, 13.7, 15.4, 17.1, 18.8, 20.5)
    for i in range(6):
        x, z = xs[i] + rng.uniform(-0.3, 0.3), zs[(i * 3) % 6] + rng.uniform(-0.5, 0.5)
        q = sc.surface(f.t(x, -7, z), bk, reach=9)
        if q is None:
            continue
        sd = unit(np.cross(bk, (0, 0, 1)))  # lie flat on the cloth: its slope found by a second probe just above
        dz_ = sc.surface(q + (0, 0, 0.3) - bk * 1.5, bk, reach=3)
        up = unit((dz_ - q) if dz_ is not None else np.array([0, 0, 1.0]))
        nrm = unit(np.cross(up, sd)) if np.dot(np.cross(up, sd), bk) < 0 else -unit(np.cross(up, sd))
        sc.ellipsoid(q - nrm * 0.07, (0.55 * rng.uniform(0.7, 1.1), 0.12, 0.8 * rng.uniform(0.7, 1.2)), (BLOOD_DK, BLOOD)[i % 2],
                     axes=(sd, nrm), k=0.05, noise=(0.05, 7, 1))
    fw = unit(f.t(0, -1, 21) - f.t(0, 0, 21))
    q = sc.surface(f.t(0, -6, 21.0), -fw, reach=7)
    if q is not None:  # the Ninth Eye daubed in blood on the bib
        rx = unit(f.t(1, 0, 21) - f.t(0, 0, 21))
        eye = [q + rx * 1.1 * np.cos(a) + np.array([0, 0, 0.55]) * np.sin(a) * (1 if a < np.pi else 1) + fw * 1.0
               for a in np.linspace(0, 2 * np.pi, 13)]
        sc.daub(eye, -fw, BLOOD_LT, width=0.18, spacing=0.05)
        sc.daub([q + fw + np.array([0, 0, 0.18]), q + fw - np.array([0, 0, 0.18])], -fw, BLOOD_LT, width=0.4,
                spacing=0.05)
    with sc.scaled(1.45, pivot=f.J["gripR"].copy()):
        butcher_knife(sc, f.J["gripR"], hR, rot(f, (-0.2, -1, 0)), L=4.4, W=1.35, steel=C["BLADE"],
                      handle=C["BRASS_DK"], rivet="#a8843a", bloody=6, seed=seed)
    with sc.scaled(1.4, pivot=f.J["gripL"].copy()):
        bale_hook(sc, f.J["gripL"], hL, rot(f, (0.4, -0.6, -0.6)), colour=C["IRON"], handle=C["BRASS_DK"])
    for x, ln in ((-2.2, 1.8), (-1.0, 2.6), (2.4, 2.2)):  # hooks swinging on chains off the rope belt
        a = f.t(x, -1.3 if abs(x) < 2 else -0.6, 17.2)
        hz = unit(np.array([fw[0], fw[1], 0.0]))  # hung plumb in front of the apron, clear of where it bulges
        qs = [sc.surface(np.array([a[0], a[1], a[2] - dz]) + hz * 6, -hz, reach=8) for dz in np.linspace(0, ln + 0.6, 6)]
        dep = [float(np.dot(q - a, hz)) for q in qs if q is not None]
        top = a if qs[0] is None else qs[0] + hz * 0.05
        d0 = float(np.dot(top - a, hz))
        b = a + hz * min((max(dep) if dep else 0.0) + 0.45, d0 + 0.8) + (0, 0, -ln)
        hook_chain(sc, top, b, C["IRON"], s=0.9, out=rot(f, (np.sign(x) * 0.3, -1, 0)))
    with sc.part("base"):
        pool(sc, (-1.0, -4.5), n=6, seed=seed)
    return f


# ---------------------------------------------------------------- orcs: the laughing slaughterman
def orc_butcher(sc):
    """A huge-bellied orc slaughterman rocked back on his heels, roaring with laughter: a slab of a sawback cleaver
    hefted over his shoulder, the other hand beckoning you closer. Bare-chested under a filthy leather apron, a
    rack of hooks with trophies on his belt, a second cleaver and a saw-bladed knife thrust through it."""
    import greenskins as gs
    from marines import rot, grip_on
    G = gs.G
    seed = 25
    ROCK = (((-2.6, 1.4, 9.4), (-3.1, 2.8, 4.1), (-0.6, -1, 0)), ((2.6, -3.2, 10.3), (3.2, -5.4, 4.6), (0.3, -1, 0.35)))
    f = gs.orc_body(sc, seed, ROCK, drop=0.9, build="heavy", lean=-0.25, twist=-0.3, head_turn=0.4, head_tilt=-0.4)
    gs.orc_kit(sc, f, plate=False, bare=True, flap=False)
    gs.gut(sc, f)
    # right: the cleaver over the shoulder, the spine resting on it, the edge up, the slab of blade behind
    hR = unit(rot(f, (-0.2, 0.9, 0.42)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (0.3, -2.2, 0.5)), hR, rot(f, (1, 0, -0.3)), pole=(-1, -0.2, -1))
    # left: beckoning, palm up, fingers curling
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.4, -5.0, -1.4)), rot(f, (-0.2, -1, 0.5)), (0, 0, 1), "relaxed",
               pole=(1, 0.3, -1))
    gs.orc_arms(sc, f, side=L, spikes=3, emblem=True)
    # the apron follows the body under it: the waistband sits just outside the belly, and the bib is laid row by
    # row over the probed chest and gut (strips across the front, smoothed into one panel), not a flat board
    APRON = "#4a3222"
    bk = lambda z: unit(f.t(0, 1, z) - f.t(0, 0, z))  # noqa: E731

    def front(x, z, out=0.16):
        q = sc.surface(f.t(x, -8, z), bk(z), reach=8)
        return None if q is None else q - bk(z) * out

    def depth(z):
        q = front(0, z, 0.0)
        return 2.9 if q is None else float(np.dot(q - f.t(0, 0, z), -bk(z)))
    belly = max(depth(z) for z in (17.6, 18.4, 19.2))
    apron(sc, f, APRON, strap=G["LEATHER_DK"], hem=9.0, r0=3.7, r1=(belly + 0.3) * 1.1, squash=1.1, bib=False,
          noise=(0.05, 4, 0), turn=0.6)
    rows = []
    for z in np.arange(18.2, 23.0, 0.3):
        w_ = 2.15 - 0.25 * max(z - 21.5, 0.0)
        pts = [front(x, z) for x in np.linspace(-w_, w_, 7)]
        pts = [p for p in pts if p is not None]
        if len(pts) > 1:
            sc.chain(pts, [0.2] * len(pts), APRON, k=0.25, sharp=0.9, noise=(0.05, 4, 0))
            rows.append(pts)
    top = rows[-1]
    for p in (top[0], top[-1]):  # neck straps from the bib's top corners
        s_ = np.sign(np.dot(p - f.J["neck"], rot(f, (1, 0, 0))))
        sc.capsule(p + (0, 0, 0.1), f.J["neck"] + rot(f, (s_ * 0.8, 0.3, 0.2)), 0.16, None, G["LEATHER_DK"], k=0.1)
    gore(sc, f, seed=seed, n=8, size=(0.65, 0.95))
    bR = unit(rot(f, (0, -0.4, 0.9)))
    gs.cleaver(sc, f.J["gripR"], hR, bR, L=3.9, W=2.3, ws=1.6, seed=seed, bloody=True)
    # belt: a second cleaver through it, a saw-knife, hooks with trophies
    gs.cleaver(sc, f.t(2.4, -1.2, 17.0), rot(f, (0.05, 0.05, -1)), rot(f, (1, -0.3, 0)), L=2.4, W=1.4, ws=1.3)
    knife(sc, f.t(-2.3, -1.4, 16.9), rot(f, (-0.1, 0, -1)), rot(f, (-1, 0, 0)), L=2.6, W=0.6, steel=G["IRON_LT"],
          handle=G["LEATHER_DK"])
    a = front(-1.1, 17.4, -0.1)
    a = f.t(-1.1, -3.0, 17.4) if a is None else a
    b = a + (0, -0.25, -1.3)
    links(sc, a, b, G["IRON"], r=0.2)  # a trophy skull on a chain off the apron strings
    from bards import skull
    skull(sc, b + (0, -0.1, -0.75), rot(f, (0.3, -1, 0)), (0, 0, 1), s=0.75, bone=G["BONE"])
    a = front(1.0, 17.4, -0.1)
    a = f.t(1.0, -3.0, 17.4) if a is None else a
    hook_chain(sc, a, a + (0, -0.2, -1.5), G["IRON"], s=1.0, out=rot(f, (0.3, -1, 0)))
    gs.orc_face(sc, f, hair="mohawk", paint="claw", mouth="roar", tusk=1.2)
    with sc.part("base"):
        pool(sc, (2.0, -5.5), n=5, seed=seed)
    return f


# ---------------------------------------------------------------- elves: the carver's flourish
def carving_blade(sc, g, h, b, L=5.4, colour=None):
    """An elegant curved carving blade: green-wrapped grip, a little crescent quillon, a long slender blade that
    sweeps back toward its spine and comes to a fine upturned point, a silver line along the back."""
    import elfarmy as ea
    E = ea.E
    h, b, s = _frame(h, b)
    colour = colour or E["STEEL"]
    sc.capsule(g - h * 0.8, g + h * 0.55, 0.22, 0.2, E["NIGHT"], k=0.04, noise=(0.02, 10, 2))
    sc.ellipsoid(g - h * 0.95, (0.22, 0.22, 0.3), E["SILVER"], axes=(b, h), k=0.04)
    sc.chain([g + h * 0.65 - b * 0.55 + h * 0.2, g + h * 0.65, g + h * 0.65 + b * 0.6 + h * 0.15], [0.07, 0.16, 0.07],
             E["SILVER"], k=0.04)
    spine = []
    for t in np.arange(0.0, L, 0.2):
        u = t / L
        c = g + h * (0.75 + t) - b * (0.5 * u * u)
        tan = unit(h - b * 1.0 * u)
        bt = unit(b - tan * np.dot(b, tan))
        w = 0.55 * (1 - u ** 1.6) + 0.1
        sc.box(c + bt * (w / 2 - 0.12), (w / 2 + 0.04, 0.16, 0.07), 0.03, colour, axes=(bt, tan), k=0.04, sharp=1.0,
               mat="metal")
        spine.append(c - bt * 0.12)
    sc.chain(spine[::3], [0.06] * len(spine[::3]), E["SILVER"], k=0.02)
    gore_blade(sc, g + h * 0.75, h, b, s, L * 0.7, 0.4, 6, seed=7)


def elf_butcher(sc):
    """An elf carver mid-flourish, poised in an arabesque on one foot, the other leg swept out behind: one curved
    carving blade flung high behind her, the other cutting low in front, silver hair whipping round. An ivory
    silk apron with a silver hem over the green under-dress, spattered to the waist; a roll of slender knives at
    the hip, a whetstone on a chain. A rapt, delighted smile and wide eyes."""
    import elfarmy as ea
    from marines import rot, grip_on
    E = ea.E
    seed = 26
    # the free leg swept out behind nearly straight, the knee flexed the natural way (heel lifting, not dropping)
    ARAB = (((-1.6, 5.0, 14.2), (-1.8, 10.6, 13.3), (-0.05, 0.9, -0.45)), ((1.6, -1.9, 10.3), (1.9, -1.2, 4.1), (0.25, -1, 0)))
    f = ea.elf(sc, seed, ARAB, drop=0.2, female=True, lean=0.32, twist=0.45, head_turn=-0.55, head_tilt=-0.05,
               lifted=R, toes={R: (-0.05, 0.9, -0.45)}, hem=10.5)
    hR = unit(rot(f, (-0.6, 0.55, 0.55)))
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-4.4, 2.6, 3.2)), hR, rot(f, (0, -0.3, 1)), pole=(-0.6, 1, -0.4))
    hL = unit(rot(f, (0.55, -0.75, -0.3)))
    grip_on(f, L, f.J["shoulderL"] + rot(f, (2.4, -5.0, -1.8)), hL, rot(f, (0, 0, 1)), pole=(1, 0.3, -1))
    ea.sleeves(sc, f)
    ea.armour(sc, f, pauldrons=False, scale=False)
    apron(sc, f, E["IVORY"], strap=E["SILVER"], hem=10.8, r0=3.0, r1=2.3, squash=1.2, bib_out=2.25, bib_w=1.6,
          noise=(0.03, 5, 0), turn=0.6, trim=E["SILVER"])
    gore(sc, f, seed=seed, n=6, size=(0.45, 0.6))
    carving_blade(sc, f.J["gripR"], hR, rot(f, (0, 0.4, 1)), L=5.6)
    carving_blade(sc, f.J["gripL"], hL, rot(f, (0.3, 0.2, -1)), L=5.0)
    roll = f.t(2.3, -0.3, 16.6)
    sc.box(roll, (0.35, 0.8, 1.0), 0.15, E["LEATHER"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.1)
    for i in range(3):
        sc.capsule(roll + rot(f, (0, -0.5 + 0.5 * i, 0.9)), roll + rot(f, (0.05, -0.55 + 0.5 * i, 1.7)), 0.12, 0.11,
                   E["WOOD"], k=0.03)
    links(sc, f.t(-2.0, -0.8, 17.4), f.t(-2.3, -1.0, 15.6), E["SILVER"], r=0.16)
    sc.box(f.t(-2.3, -1.0, 14.9), (0.25, 0.18, 0.7), 0.15, "#8a8a84", k=0.05)  # whetstone
    ea.bare_head(sc, f, seed, style="ponytail", hair=ea.HAIRS[0])
    hp = f.hp
    fw, hx, hn = ea.head_axes(f)
    with sc.dense(2.0):  # rapt: brows high, eyes wide, a thin delighted smile
        for s_ in (-1, 1):
            sc.capsule(hp(s_ * 0.2, -1.58, 0.55), hp(s_ * 0.92, -1.38, 0.78), 0.1, 0.07, ea.HAIRS[0], sharp=0.97,
                       k=0.05)
        sc.capsule(hp(-0.45, -1.52, -1.0), hp(0, -1.62, -1.12), 0.07, None, "#7a2a2a", k=0.03, sharp=1.0)
        sc.capsule(hp(0, -1.62, -1.12), hp(0.45, -1.52, -1.0), 0.07, None, "#7a2a2a", k=0.03, sharp=1.0)
    with sc.part("base"):
        pool(sc, (2.5, -4.5), n=5, seed=seed)
    return f


# ---------------------------------------------------------------- fae: the bramble flayer
def thorn_blade(sc, g, h, b, L=4.6):
    """A blade grown, not forged: a cedar haft, a long hooked thorn of dark heartwood for a blade, its edge set with
    smaller thorns, bramble twined round the grip."""
    import fae
    h, b, s = _frame(h, b)
    sc.capsule(g - h * 0.9, g + h * 0.6, 0.23, 0.21, fae.CEDAR_DK, k=0.04, noise=(0.02, 7, 1))
    fae.bramble_twine(sc, g - h * 0.7, g + h * 0.5, 0.24, turns=1.2)
    pts = [g + h * (0.6 + t) + b * (0.4 * (t / L) ** 2 * L * 0.25) for t in np.linspace(0, L, 8)]
    sc.chain(pts, list(np.linspace(0.42, 0.04, 8)), fae.BARK, k=0.08, noise=(0.03, 7, 1))
    for i in range(1, 7):
        p, tg = pts[i], unit(pts[i + 1] - pts[i - 1])
        e = unit(b - tg * np.dot(b, tg))
        sc.capsule(p + e * 0.2, p + e * (0.65 - 0.05 * i) - tg * 0.25, 0.12, 0.02, fae.THORN, k=0.03)
    gore_blade(sc, g + h * 0.6, h, b, s, L * 0.7, 0.3, 5, seed=3)


def bramble_hook(sc, top, out, s=1.0):
    """A hook of twisted bramble wood hanging from top, thorns along it."""
    import fae
    out = unit(out)
    z = np.array([0, 0, 1.0])
    pts = [top, top - z * 1.2 * s, top - z * 1.9 * s + out * 0.4 * s, top - z * 1.7 * s + out * 1.0 * s,
           top - z * 1.0 * s + out * 1.1 * s]
    sc.chain(pts, [0.14 * s, 0.14 * s, 0.13 * s, 0.1 * s, 0.03], fae.BRAMBLE, k=0.04)
    for p in pts[1:3]:
        sc.capsule(p, p + unit(-out + z * 0.3) * 0.35 * s, 0.07, 0.02, fae.THORN, k=0.02)


def fmr_butcher(sc):
    """A fern-army flayer down in a feral squat, one gloved hand clawed into the turf, the other drawing back a
    long hooked thorn-blade to strike; a bark-leather apron over the gauze, stiff with sap and blood, bramble hooks
    and a bone saw of knapped flint on the vine belt. No skin shows: bark helm, gloves and wrappings."""
    import fae
    from marines import rot
    seed = 27
    SQ = (((-3.6, -2.4, 7.8), (-3.4, 1.8, 4.1), (-0.5, -1, 0)), ((3.4, -3.4, 8.5), (3.9, 0.6, 4.1), (0.45, -1, 0)))
    f = fae.fern_soldier(sc, seed, SQ, drop=5.4, lean=0.55, twist=0.35, head_turn=-0.45, head_tilt=-0.35,
                         build="avg")
    # left: hand clawed into the ground in front
    place_hand(f, L, np.array([3.6, -5.2, 3.45]), unit(rot(f, (0.2, -1, -0.15))), (0, 0, -1), "open",
               pole=(1, 0.2, 0.4))
    # right: the thorn blade drawn back high behind the shoulder
    hR = unit(rot(f, (-0.35, 0.45, 0.8)))
    fae.hold_shaft(f, R, f.J["shoulderR"] + rot(f, (-1.8, 2.0, 2.8)), hR, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.4))
    fae.finish(sc, f, seed, hair=True, fruit=False)
    apron(sc, f, "#5a4030", strap=fae.BARK, hem=12.0, r0=3.3, r1=2.5, squash=1.15, bib_out=2.4, bib_w=1.7,
          noise=(0.05, 5, 1), turn=0.6)
    gore(sc, f, seed=seed, n=6, cols=(BLOOD, "#4a3a18"))
    with sc.scaled(fae.HEROIC, pivot=f.J["gripR"].copy()):
        thorn_blade(sc, f.J["gripR"], hR, rot(f, (0, -0.5, 0.8)), L=4.2)
    for x in (-2.2, 2.3):
        a = f.t(x, -0.9, 17.2)
        bramble_hook(sc, a, rot(f, (np.sign(x) * 0.4, -1, 0)), s=1.0)
    # a saw of knapped flint teeth set in a cedar bow, hung on the right hip
    bone_saw(sc, f.t(-2.6, 0.6, 16.8), rot(f, (0, 0.4, -1)), rot(f, (-1, 0, 0)), L=2.6, H=0.9, frame=fae.CEDAR_DK,
             blade="#8a8a92", handle=fae.BARK_LT, teeth=8)
    with sc.part("base"):
        pool(sc, (-2.0, -4.6), n=5, seed=seed)
    return f


# ---------------------------------------------------------------- kobolds: the cleaver stuck fast
def kobold_butcher(sc):
    """A kobold hauling with both claws on the handle of a cleaver far too big for it, stuck fast edge-down in the
    floor: leaning right back, heels dug in, tail lashing, cackling with its tongue out. A leather apron to its
    shins, a ring of tiny knives, hooks and a bone on the belt; bare-headed, no cap."""
    import kobolds as kb
    from horde import hold_shaft
    K = kb.K
    seed = 28
    HAUL = (((-2.3, 0.8, 9.6), (-2.5, 3.6, 4.2), (-0.35, -1, 0)), ((2.4, -4.2, 10.4), (2.6, -6.6, 4.4), (0.2, -1, 0.15)))
    kb.kb_base(sc, seed)
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, HAUL, drop=0.9, lean=-0.15, twist=0.25, turn=-0.35, tilt=-0.1, build="avg",
                      kit=dict(pouches=2, coil=False, rope=False), tail_dir=(0.6, 1, 0.1))  # (no rope through the bib)
        # arms out in front, the cleaver's plane kept on the body's centre line, clear of the apron and the
        # braced forward leg (a steeper, nearer blade cut through both)
        h = unit((0.0, -1, -0.62))
        g = np.array([-0.9, -2.9, 17.4])
        hold_shaft(f, R, g, -h, (1, 0, 0.3), pole=(-1, 0.3, -0.6))
        hold_shaft(f, L, g + h * 1.1, -h, (-1, 0, 0.3), pole=(1, 0.3, -0.6))
        kb.uniform(sc, f)
        apron(sc, f, "#5a3a24", strap=K["LEATHER_DK"], hem=8.6, r0=3.2, r1=2.5, squash=1.15, bib_out=2.35,
              noise=(0.04, 5, 0), turn=0.5, hug=0.3)  # the bib moulded to the chest, the arms in front of it
        gore(sc, f, seed=seed, n=6)
        gc = f.J["gripR"]
        bl = cleaver(sc, f.J["gripL"], h, (0, 0, -1), L=10.5, W=8.5, steel=K["IRON_LT"], edge="#b0aca4",
                     handle=K["WOOD"], rivet=K["BRASS"], th=0.24, grip_len=1.6, hr=0.3, bloody=14, seed=seed, back=0.5)
        for i, x in enumerate((-2.0, -1.2, 1.4, 2.1)):  # little knives and hooks on the belt
            a = f.t(x, -1.7 if abs(x) < 1.8 else -0.6, 17.0)
            if i % 2:
                hook_chain(sc, a, a + (0, -0.1, -1.0), K["IRON"], s=0.9, out=(np.sign(x) * 0.3, -1, 0))
            else:
                knife(sc, a, (0.1 * np.sign(x), -0.1, -1), (np.sign(x), 0, 0), L=1.8, W=0.5, steel=K["IRON_LT"],
                      handle=K["WOOD_DK"])
        kb.cap(sc, f, None, seed=seed, mouth="open", blood=True)  # bare-headed
    with sc.part("base"):  # the floor split where the blade went in
        c = (bl[0] * kb.KS, bl[1] * kb.KS)
        for dx in (-1.6, 1.6):
            sc.box((c[0], c[1] + dx * 1.1, 3.05), (0.18, 1.4, 0.15), 0.05, "#2a2420", k=0.05)
        pool(sc, c, n=6, spread=1.5, seed=seed)
    return kb.finish(sc, f)


# ---------------------------------------------------------------- skeletons: the dead butcher at his block
def skel_butcher(sc):
    """A long-dead butcher still at work: bent over his chopping block, one bony hand pinning a joint of meat to it,
    the other raising a rust-eaten cleaver high for the next blow. A rotted, blood-black apron, a crumpled cap,
    a broken cleaver and a knife left stuck in the block, a hook on a chain at his hip. Dark empty sockets."""
    import skelhost as sh
    from marines import rot
    from skeletons import RUST, RUST_DK, RUST_LT, OLD_BONE, rag_belt
    C = sh.C
    seed = 29
    BENT = (((-2.5, -0.6, 9.6), (-3.0, 0.8, 4.1), (-0.45, -1, 0)), ((2.4, -1.8, 9.7), (2.9, -1.2, 4.1), (0.4, -1, 0)))
    blk = np.array([0.6, -6.0, 3.0])
    BH = 11.0  # a waist-high butcher's block, so the pinning hand reaches it on a normal-length arm
    with sc.part("figure"):  # the chopping block: a thick stump, grain rings on top, axe-scarred (shapes the profile)
        sc.cylinder(blk + (0, 0, BH / 2 - 0.01), (0, 0, 1), 2.6, BH / 2, 0.3, "#5a4330", k=0.1, noise=(0.04, 6, 1))
        sc.cylinder(blk + (0, 0, BH), (0, 0, 1), 2.45, 0.05, 0.05, "#7a6040", k=0.05)
        for r in (0.8, 1.6):
            sc.torus(blk + (0, 0, BH + 0.04), (0, 0, 1), r, 0.05, colour="#4a3424", k=0.02)
        for a in (0.6, 2.0):
            sc.box(blk + (0.8 * np.cos(a), 0.8 * np.sin(a), BH), (1.0, 0.05, 0.1), 0.02, None, op="s",
                   axes=((np.cos(a + 1.5), np.sin(a + 1.5), 0), (np.cos(a), np.sin(a), 0)), k=0.02)
    btop = blk[2] + BH
    f, H = sh.dead(sc, seed, BENT, rocks=[(-6.5, 4.8, 1.2, 1.0, 0.5)], drop=1.0, lean=0.55, twist=0.2,
                   head_turn=-0.3, head_tilt=-0.45)
    APRON = "#6a5a44"
    apron(sc, f, APRON, strap=C["LEATHER_DK"], hem=10.0, r0=2.9, r1=2.0, squash=1.2, bib_out=1.85, bib_w=1.5,
          noise=(0.06, 5, 0), turn=0.5, belt=False)
    rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(0.4,), knot=False)
    gore(sc, f, seed=seed, n=8, cols=("#2e1a14", "#3e1a12"))
    # the joint of meat on the block, the left hand pinning it
    jm = blk + np.array([1.0, 0.2, BH + 0.75])
    sc.ellipsoid(jm, (1.6, 0.95, 0.75), "#6e2a24", axes=((0.9, 0.45, 0), (-0.45, 0.9, 0)), k=0.3, noise=(0.05, 6, 0))
    sc.ellipsoid(jm + (0.3, 0.25, 0.3), (1.2, 0.7, 0.5), "#c8b490", axes=((0.9, 0.45, 0), (-0.45, 0.9, 0)), k=0.3,
                 sharp=0.85)
    sc.capsule(jm - (1.3, 0.65, 0), jm - (2.3, 1.15, -0.1), 0.3, 0.32, OLD_BONE, k=0.08)
    sc.sphere(jm - (2.4, 1.2, -0.1), 0.45, OLD_BONE, k=0.1)
    place_hand(f, L, jm + (0.1, 0.05, 0.95), rot(f, (-0.3, -1, 0)), (0, 0, -1), "open", pole=(1, 0.6, 0.3))
    # the right hand raises the cleaver high
    hR = unit(rot(f, (-0.55, 0.4, 0.75)))
    from marines import grip_on
    grip_on(f, R, f.J["shoulderR"] + rot(f, (-1.3, 0.4, 5.4)), hR, rot(f, (1, 0, 0)), pole=(-1, 0.4, -0.3))
    with sc.scaled(1.4, pivot=f.J["gripR"].copy()):
        cleaver(sc, f.J["gripR"], hR, rot(f, (0, -0.8, 0.6)), L=3.2, W=2.1, steel=RUST, edge=RUST_LT,
                handle=C["WOOD"], rivet=RUST_DK, bloody=8, seed=seed)
    # left in the block: a broken cleaver and a knife, stuck in the wood (with the block, in the figure part)
    with sc.part("figure"):
        kh = unit((0.55, -0.35, 0.75))
        cleaver(sc, blk + np.array([-1.6, -0.6, BH]) + kh * 2.6, -kh, unit((0.3, 0.2, -1)), L=1.6, W=1.6,
                steel=RUST_DK, edge=RUST, handle=C["WOOD"], rivet=RUST_DK, hole=False)
        knife(sc, blk + np.array([1.4, -1.3, BH]) + np.array([0, 0, 1.9]), (0.1, -0.15, -1), (1, 0, 0), L=1.6,
              W=0.5, steel=RUST, handle=C["LEATHER_DK"])
    # a side of meat slung over the left shoulder and down across the back: red cut face up with the ribs in it,
    # a rind of fat round its edge, a shank bone out of the low end
    MEAT, FAT = "#7a2a22", "#c8b490"
    loc = [(2.5, -1.0, 23.0), (2.4, 0.7, 24.5), (1.6, 2.3, 23.7), (0.5, 2.7, 21.9), (-0.6, 2.6, 20.1),
           (-1.3, 2.3, 18.5)]
    pts = [f.t(*p) for p in loc]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        m = (a + b) / 2
        al = unit(b - a)
        nrm = unit(m - f.t(0, 0.4, (loc[i][2] + loc[i + 1][2]) / 2 - 0.6))
        nrm = unit(nrm - al * np.dot(nrm, al))
        w = unit(np.cross(al, nrm))
        half = np.linalg.norm(b - a) / 2 + 1.1  # long overlaps, so the slab runs on without seams
        wid = 1.35 - 0.1 * abs(i - 2)
        sc.ellipsoid(m + nrm * 0.05, (half, wid + 0.18, 0.34), FAT, axes=(al, w), k=0.4)
        sc.ellipsoid(m + nrm * 0.27, (half, wid, 0.36), MEAT, axes=(al, w), k=0.4, noise=(0.04, 5, 0))
        if i in (2, 3):
            for t in (0.25, 0.75):  # rib bones showing in the cut face
                c = a + (b - a) * t + nrm * 0.52
                sc.capsule(c - w * wid * 0.75, c + w * wid * 0.75, 0.1, None, OLD_BONE, k=0.08)
    sh_ = pts[-1] + unit(pts[-1] - pts[-2]) * 0.6
    sc.capsule(sh_, sh_ + unit(pts[-1] - pts[-2]) * 1.4, 0.32, 0.28, OLD_BONE, k=0.1)
    sc.sphere(sh_ + unit(pts[-1] - pts[-2]) * 1.6, 0.45, OLD_BONE, k=0.1)
    a = f.t(-1.9, -0.9, 17.6)
    hook_chain(sc, a, a + (0, -0.1, -1.4), RUST_DK, s=0.9, out=rot(f, (-0.3, -1, 0)))
    sh.flat_cap(sc, H, C["BROWN"])
    with sc.part("base"):
        pool(sc, (blk[0] + 2.2, blk[1] + 0.5), n=4, spread=1.0, seed=seed, colour="#3e1a12")
    return f


BUTCHERS = {"lg_butcher": lg_butcher, "sq_butcher": sq_butcher, "ma_butcher": ma_butcher, "pa_butcher": pa_butcher,
            "ct_butcher": ct_butcher, "orc_butcher": orc_butcher, "elf_butcher": elf_butcher,
            "fmr_butcher": fmr_butcher, "kobold_butcher": kobold_butcher, "skel_butcher": skel_butcher}
