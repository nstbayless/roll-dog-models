"""Druids: one nature magic-user per army, each in that army's uniform and palette but overtaken by the green.
  lg_druid   the Legion's hedge-witch: an old grey-bearded veteran stooped over a gnarled oak staff crowned with
             mistletoe, moss on his pads and helmet, ivy up his puttees, a crow on his shoulder, green light cupped
             in his palm
  sq_druid   the Squad's field botanist: kneeling, driving a hydroponic growth lance into the ground, a ring of
             light and seedlings bursting up round its tip; sprouts growing in a planter on her helmet, vines
             spilling from her pack's grow-tanks
  rd_druid   the raiders' junk-and-weed shaman: a rusted pipe staff held high, a potted cactus in a tin can on top,
             weeds growing out of an oil-can pauldron, a lizard on the pipe, a fistful of glowing pollen flung out
  mr_druid   the Marines' warden: heavy armour split by roots that crawl down his legs into the ground, an
             overgrown rifle carried as a staff with a sapling growing out of the muzzle, a tree frog on his pad
  ct_druid   the Cult's rot-druid: a rotten black staff crowned with glowing toadstools, bracket fungus up her hood
             and shoulders, mycelium cracking her mask, rot-light and dead leaves from her open hand, a toad on her shoulder
  fae_druid  a misremembered fern soldier: bark helm under a bleached stag-skull mask with great antlers, a staff of
             three living strands twisted round an amber seed, a whirl of leaves thrown from her hand
Shared pieces: branch (gnarled staff through a fist), leaf, vine, wrap_vine, moss, shroom, bracket, sprout,
green_magic, crow, toad, frog, lizard. Built like specialists.py: each army's own body and kit helpers."""
import numpy as np

from body import sgn, R, L
from scene import unit, perp_frame, shade
from squad import place_hand, KNEEL, KNEEL_DROP, WIDE, STAND
from squad import soldier as sq_soldier, kit as sq_kit, helmet as sq_helmet, P
from specialists import thrust_rays
import legion as lg
import raiders as rd
import marines as mr
import cultists as ct
import fae

hold_shaft = rd.hold_shaft

LEAF, LEAF_LT, LEAF_DK, AUTUMN = "#4f7a2a", "#7aa23e", "#34561e", "#b8762a"
MOSS, MOSS_LT, MOSS_DK = "#5d7a2c", "#8aa04a", "#3c5420"
VINE, ROOT, ROOT_DK = "#4a5226", "#5e4430", "#3e2c1e"
OAK, OAK_DK, SOIL, STEM = "#5e4a36", "#3e3022", "#2e2218", "#e4dcc4"
LEAVES = (LEAF, LEAF_LT, LEAF_DK)


def materials(sc):
    sc.material("matte", MOSS, MOSS_LT, MOSS_DK, ROOT, ROOT_DK, OAK, OAK_DK, SOIL)
    sc.material("satin", LEAF, LEAF_LT, LEAF_DK, AUTUMN, VINE, STEM)
    sc.texture((0.03, 7, 1), OAK, OAK_DK, ROOT, ROOT_DK)


# ---------------------------------------------------------------- foliage
def leaf(sc, base_pt, along, normal, size, colour, k=0.04, mat=None):
    """A leaf growing out of base_pt along `along`, its flat face toward `normal`."""
    along = unit(along)
    normal = np.asarray(normal, float) - along * np.dot(normal, along)
    normal = unit(normal) if np.linalg.norm(normal) > 1e-3 else perp_frame(along)[0]
    side = np.cross(normal, along)
    sc.ellipsoid(np.asarray(base_pt, float) + along * size * 0.5, (size * 0.34, size * 0.55, max(0.09, size * 0.09)),
                 colour, axes=(side, along), k=k, mat=mat)


def vine(sc, pts, r=0.14, colour=VINE, leaves=LEAVES, every=1, size=0.65, rng=None, outs=None, start=1):
    """A vine along pts with leaves on alternate sides. outs: per-point surface normals (leaves lie flat on the
    surface the vine crawls over); default: leaves face up."""
    rng = rng or np.random.default_rng(0)
    pts = [np.asarray(p, float) for p in pts]
    sc.chain(pts, [r] * len(pts), colour, k=0.05)
    for i in range(start, len(pts), every):
        tg = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        out = np.asarray(outs[i], float) if outs is not None else np.array([0, 0, 1.0])
        side = np.cross(tg, out)
        side = unit(side) if np.linalg.norm(side) > 1e-3 else perp_frame(tg)[0]
        s_ = 1 if i % 2 else -1
        o = unit(side * s_ + tg * 0.45 + out * 0.15 + rng.normal(0, 0.12, 3))
        leaf(sc, pts[i] + o * r * 0.2, o, np.cross(o, tg) if outs is None else out,
             size * rng.uniform(0.8, 1.15), leaves[(i + int(rng.integers(3))) % len(leaves)])


def wrap_vine(sc, a, b, rad, turns=1.5, phase=0.0, rng=None, n=14, **kw):
    """A leafy vine spiralling round the segment a-b at radius rad (a limb or a shaft)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = unit(b - a)
    u, v = perp_frame(ax)
    pts, outs = [], []
    for i in range(n):
        t = i / (n - 1)
        th = phase + 2 * np.pi * turns * t
        o = u * np.cos(th) + v * np.sin(th)
        pts.append(a + (b - a) * t + o * rad)
        outs.append(o)
    vine(sc, pts, rng=rng, outs=outs, **kw)
    return pts


def moss(sc, spots, rng, colour=MOSS, size=0.8, hang=0.0):
    """Moss cushions probed onto whatever is there. spots: (start point, probe direction). hang: length of the
    strands of moss trailing down from each cushion."""
    for p, d in spots:
        d = unit(d)
        q = sc.surface(np.asarray(p, float), d, reach=8)
        if q is None:
            continue
        n = -d
        u, v = perp_frame(n)
        a = rng.uniform(0, 2 * np.pi)
        ax = u * np.cos(a) + v * np.sin(a)
        sz = size * rng.uniform(0.8, 1.25)
        sc.ellipsoid(q + n * 0.05, (sz, sz * 0.75, 0.26), colour, axes=(ax, np.cross(n, ax)), k=0.2,
                     noise=(0.05, 8, 0))
        sc.ellipsoid(q + n * 0.16 + ax * sz * 0.35, (sz * 0.55, sz * 0.45, 0.22), MOSS_LT,
                     axes=(ax, np.cross(n, ax)), k=0.15, noise=(0.04, 9, 0))
        if hang:
            for j in range(2):
                top = q + n * 0.15 + ax * sz * (0.5 - j) * 0.8
                ln = hang * rng.uniform(0.6, 1.1)
                pts = [top + np.array([rng.normal(0, 0.12), rng.normal(0, 0.12), -ln * t]) + n * 0.2 * t
                       for t in np.linspace(0, 1, 4)]
                sc.chain(pts, [0.17, 0.14, 0.12, 0.11], MOSS_DK, k=0.06, noise=(0.03, 9, 0))


def shroom(sc, q, n, h=0.8, r=0.55, cap="#a8281e", stem=STEM, mat=None, spots=None):
    """A mushroom on stalk from q along n."""
    n = unit(n)
    u, v = perp_frame(n)
    top = np.asarray(q, float) + n * h
    rs = max(0.13, r * 0.3)
    sc.capsule(np.asarray(q, float) - n * 0.25, top, rs * 1.1, rs, stem, k=0.08)
    sc.ellipsoid(top + n * 0.04, (r, r, r * 0.62), cap, axes=(u, v), k=0.06, clip=(-n, top - n * 0.04), clipk=0.03,
                 mat=mat)
    if spots:
        for a in (0.4, 2.3, 4.4):
            sc.sphere(top + n * (r * 0.42) + (u * np.cos(a) + v * np.sin(a)) * r * 0.5, 0.11, spots, k=0.03)
    return top


def bracket(sc, q, n, w=0.9, colour="#8a6a44", under="#d8ccaa"):
    """A shelf fungus jutting from a surface at q (n: the outward normal, made level)."""
    n = np.asarray(n, float) * (1, 1, 0)
    n = unit(n) if np.linalg.norm(n) > 1e-3 else np.array([0, -1.0, 0])
    side = np.cross((0, 0, 1), n)
    sc.ellipsoid(q + n * 0.1, (w, w * 0.8, 0.24), colour, axes=(side, n), k=0.12, noise=(0.03, 8, 2))
    sc.ellipsoid(q + n * 0.12 - np.array([0, 0, 0.12]), (w * 0.9, w * 0.72, 0.16), under, axes=(side, n), k=0.08)
    sc.ellipsoid(q + n * 0.15 + np.array([0, 0, 0.1]), (w * 0.8, w * 0.65, 0.18), shade(colour, 1.25),
                 axes=(side, n), k=0.08)


def sprout(sc, q, n, h, rng, cols=LEAVES, size=0.6, r=0.12):
    """A seedling standing up from q: a curved stem and two leaves."""
    n = unit(n)
    u, v = perp_frame(n)
    bend = (u * rng.normal() + v * rng.normal()) * 0.25 * h
    top = q + n * h + bend
    sc.chain([q - n * 0.2, q + n * h * 0.55 + bend * 0.3, top], [r * 1.15, r, r * 0.9], cols[0], k=0.05)
    side = unit(u * rng.normal() + v * rng.normal())
    for s_ in (-1, 1):
        o = unit(side * s_ + n * 0.6)
        leaf(sc, top, o, np.cross(o, side), size * rng.uniform(0.85, 1.15), cols[(1 + s_) // 2 % len(cols)])
    return top


def green_magic(sc, c, fwd, colour, rng, n=7, length=4.2, spread=0.65, leaves=LEAVES, core=0.45, leaf_size=0.6,
                r0=0.2, leaf_at=(3, 6), curl=(0.3, 0.6)):
    """Living magic: a glowing seed of light with curling tendrils thrusting forward along fwd (lopsided, not a
    radial burst), leaves caught on them."""
    c, fwd = np.asarray(c, float), unit(fwd)
    a, b = perp_frame(fwd)
    with sc.dense(1.3):
        sc.sphere(c, core, colour, k=0.1, mat="glow")
    for i in range(n):
        ang = rng.uniform(0, 2 * np.pi)
        sp = spread * rng.uniform(0.2, 1.0)
        d = unit(fwd + (a * np.cos(ang) + b * np.sin(ang)) * sp)
        ln = length * rng.uniform(0.5, 1.1)
        u2, v2 = perp_frame(d)
        ph, turns, cu = rng.uniform(0, 2 * np.pi), rng.uniform(0.5, 1.0), rng.uniform(*curl)
        ts = np.linspace(0, 1, 9)
        pts = [c + d * ln * t + (u2 * np.cos(ph + t * turns * 2 * np.pi) + v2 * np.sin(ph + t * turns * 2 * np.pi))
               * cu * np.sin(np.pi * t * 0.8) for t in ts]
        sc.chain(pts, list(np.linspace(r0, 0.11, 9)), colour, k=0.05, mat="glow")
        for j in leaf_at:
            if rng.uniform() < 0.8:
                tg = unit(pts[j + 1] - pts[j])
                o = unit(tg + (u2 * rng.normal() + v2 * rng.normal()) * 0.8)
                leaf(sc, pts[j], o, np.cross(o, tg) + rng.normal(0, 0.3, 3), leaf_size * rng.uniform(0.8, 1.2),
                     leaves[(i + j) % len(leaves)])


# ---------------------------------------------------------------- staffs
def branch(sc, bottom, grip, top, r0, r1, colour, rng, wobble=0.3, knots=3, straight=2.2, seg=2.0, k=0.1):
    """A gnarled wooden staff from bottom through grip to top: knotted and wandering, but straight through the
    fist so the hand closes on it. Returns its points and radii."""
    bottom, grip, top = (np.asarray(p, float) for p in (bottom, grip, top))
    ax = unit(top - bottom)
    u, v = perp_frame(ax)
    Lb, Lt = np.linalg.norm(grip - bottom), np.linalg.norm(top - grip)
    raw = ([bottom + (grip - bottom) * t for t in np.linspace(0, 1, max(2, int(Lb / seg)) + 1)] +
           [grip + (top - grip) * t for t in np.linspace(0, 1, max(2, int(Lt / seg)) + 1)[1:]])
    pts, rads = [], []
    for p in raw:
        s = np.dot(p - bottom, ax) / (Lb + Lt)
        fade = min(1.0, np.linalg.norm(p - grip) / straight)
        pts.append(p + (u * rng.normal() + v * rng.normal()) * wobble * fade)
        rads.append(r0 + (r1 - r0) * s)
    sc.chain(pts, rads, colour, k=k, noise=(0.03, 7, 1))
    cand = [i for i in range(1, len(pts) - 1) if np.linalg.norm(pts[i] - grip) > 1.6]
    for i in rng.choice(cand, size=min(knots, len(cand)), replace=False):
        o = unit(u * rng.normal() + v * rng.normal())
        sc.sphere(pts[i] + o * rads[i] * 0.3, rads[i] * 1.3, colour, k=0.15, noise=(0.03, 7, 1))
        sc.capsule(pts[i], pts[i] + unit(o + ax * 0.7) * (0.6 + rads[i]), rads[i] * 0.55, 0.12, colour, k=0.06)
    return pts, rads


def leaf_cluster(sc, p, d, rng, n=5, size=0.7, cols=LEAVES, r=0.13, colour=OAK):
    """A twig ending in a fan of leaves."""
    d = unit(d)
    u, v = perp_frame(d)
    tip = p + d * 0.8
    sc.capsule(p, tip, r, r * 0.8, colour, k=0.04)
    for i in range(n):
        a = i * 2 * np.pi / n + rng.uniform(-0.3, 0.3)
        o = unit(d * 0.8 + (u * np.cos(a) + v * np.sin(a)) * 0.9)
        leaf(sc, tip, o, np.cross(o, u * np.cos(a + 1.57) + v * np.sin(a + 1.57)) + d * 0.2,
             size * rng.uniform(0.8, 1.2), cols[i % len(cols)])


# ---------------------------------------------------------------- companions
def crow(sc, feet, fwd, s=1.0, col="#18181c", col2="#2a2a36"):
    """A crow perched with its feet at `feet`, facing fwd."""
    fwd = np.asarray(fwd, float) * (1, 1, 0)
    fwd = unit(fwd)
    up = np.array([0, 0, 1.0])
    side = np.cross(fwd, up)
    feet = np.asarray(feet, float)

    def F(x, y, z):
        return feet + (side * x + fwd * y + up * z) * s
    sc.material("gloss", "#0a0a0a")
    sc.ellipsoid(F(0, 0, 1.15), (0.75 * s, 1.25 * s, 0.82 * s), col, axes=(side, unit(fwd + up * 0.35)), k=0.2)
    sc.sphere(F(0, 1.0, 2.0), 0.56 * s, col, k=0.25)
    sc.capsule(F(0, 1.45, 2.0), F(0, 2.3, 1.82), 0.23 * s, 0.06, "#2e2e30", k=0.05)  # beak
    for x in (-1, 1):
        e = F(x * 0.36, 1.32, 2.13)
        sc.sphere(e, 0.12 * s, "#0a0a0a", k=0.02, sharp=1.0)
        sc.sphere(e + (side * x * 0.08 + fwd * 0.06 + up * 0.05) * s, 0.04 * s + 0.03, "#ffffff", k=0.01, sharp=1.0)
        sc.ellipsoid(F(x * 0.6, -0.25, 1.25), (0.24 * s, 1.25 * s, 0.6 * s), col2,
                     axes=(side, unit(-fwd + up * 0.3)), k=0.12)  # folded wings
        sc.capsule(F(x * 0.3, 0.1, 0.8), F(x * 0.32, 0.25, 0.05), 0.1 * s, 0.09 * s, "#3a3a3a", k=0.03)  # legs
        for a in (-0.5, 0.0, 0.5):
            sc.capsule(F(x * 0.32, 0.25, 0.05), F(x * 0.32 + np.sin(a) * 0.5, 0.25 + np.cos(a) * 0.5, 0.0),
                       0.08 * s, 0.07 * s, "#3a3a3a", k=0.03)
        sc.capsule(F(x * 0.32, 0.25, 0.05), F(x * 0.32, -0.25, 0.0), 0.08 * s, 0.07 * s, "#3a3a3a", k=0.03)
    sc.ellipsoid(F(0, -1.6, 0.85), (0.42 * s, 0.95 * s, 0.13 * s), col2, axes=(side, unit(-fwd - up * 0.35)), k=0.12)


def toad(sc, c, fwd, s=1.0, col="#6a6438", belly="#b8a870", eye="#c8a030"):
    """A squat toad sitting with its belly at c, facing fwd."""
    fwd = np.asarray(fwd, float) * (1, 1, 0)
    fwd = unit(fwd)
    up = np.array([0, 0, 1.0])
    side = np.cross(fwd, up)
    c = np.asarray(c, float)

    def F(x, y, z):
        return c + (side * x + fwd * y + up * z) * s
    sc.material("gloss", eye, "#0a0a0a")
    sc.ellipsoid(F(0, -0.1, 0.55), (1.0 * s, 1.15 * s, 0.68 * s), col, axes=(side, fwd), k=0.25, noise=(0.04, 9, 0))
    sc.ellipsoid(F(0, 0.85, 0.7), (0.82 * s, 0.62 * s, 0.46 * s), col, axes=(side, fwd), k=0.3)
    sc.ellipsoid(F(0, 0.5, 0.25), (0.85 * s, 0.9 * s, 0.32 * s), belly, axes=(side, fwd), k=0.2)
    for x in (-1, 1):
        e = F(x * 0.45, 1.0, 1.08)
        sc.sphere(e, 0.3 * s, eye, k=0.08, sharp=1.0)
        sc.ellipsoid(e + (fwd * 0.16 + side * x * 0.12 + up * 0.08) * s, (0.16 * s, 0.07 * s, 0.07 * s), "#0a0a0a",
                     axes=(side, fwd), k=0.02, sharp=1.0)
        sc.capsule(F(x * 0.55, 0.9, 0.45), F(x * 0.75, 1.35, 0.0), 0.17 * s, 0.14 * s, col, k=0.1)  # front legs
        sc.ellipsoid(F(x * 0.95, -0.55, 0.35), (0.42 * s, 0.8 * s, 0.35 * s), col, axes=(side, fwd), k=0.2)  # haunch
        sc.ellipsoid(F(x * 0.95, 0.05, 0.05), (0.3 * s, 0.55 * s, 0.12 * s), col, axes=(side, fwd), k=0.1)  # foot
        sc.ellipsoid(F(x * 0.9, -0.1, 0.85), (0.22 * s, 0.4 * s, 0.14 * s), shade(col, 0.8), axes=(side, fwd),
                     k=0.1)  # parotoid gland
    for x, y in ((-0.4, -0.4), (0.35, -0.6), (0.1, 0.1), (-0.5, 0.3), (0.55, -0.1)):
        sc.sphere(F(x, y, 1.12), 0.13 * s, shade(col, 0.85), k=0.05)  # warts


def frog(sc, c, fwd, s=1.0, col="#3e8a2a", eye="#e0a020"):
    """A tree frog clinging with its belly at c: bright green, big eyes, splayed toes."""
    fwd = np.asarray(fwd, float) * (1, 1, 0)
    fwd = unit(fwd)
    up = np.array([0, 0, 1.0])
    side = np.cross(fwd, up)
    c = np.asarray(c, float)

    def F(x, y, z):
        return c + (side * x + fwd * y + up * z) * s
    sc.material("gloss", col, eye)
    sc.ellipsoid(F(0, 0, 0.45), (0.75 * s, 1.1 * s, 0.5 * s), col, axes=(side, fwd), k=0.25)
    sc.ellipsoid(F(0, 0.85, 0.55), (0.7 * s, 0.5 * s, 0.38 * s), col, axes=(side, fwd), k=0.3)
    for x in (-1, 1):
        e = F(x * 0.48, 0.95, 0.88)
        sc.sphere(e, 0.3 * s, eye, k=0.06, sharp=1.0)
        sc.sphere(e + (fwd * 0.12 + side * x * 0.17 + up * 0.08) * s, 0.15 * s, "#0a0a0a", k=0.02, sharp=1.0)
        for (a, b) in (((0.45, 0.6, 0.3), (0.95, 1.15, 0.0)), ((0.6, -0.6, 0.3), (1.15, -0.2, 0.0))):
            p0, p1 = F(x * a[0], a[1], a[2]), F(x * b[0], b[1], b[2])
            sc.capsule(p0, p1, 0.16 * s, 0.12 * s, col, k=0.1)
            sc.sphere(p1, 0.16 * s, "#c8d870", k=0.04)  # toe pad


def lizard(sc, spine, outs, s=1.0, col="#7a6a3a", belly="#b8a46a"):
    """A lizard lying along spine (head first), its belly against the surface whose outward normals are outs."""
    spine = [np.asarray(p, float) for p in spine]
    n = len(spine)
    rads = [0.34, 0.38, 0.45, 0.45, 0.38, 0.28, 0.2, 0.15, 0.12, 0.11][:n]
    sc.chain(spine, [r * s for r in rads], col, k=0.15, noise=(0.02, 10, 0))
    hd = unit(spine[0] - spine[1])
    out0 = unit(outs[0])
    side0 = unit(np.cross(hd, out0))
    sc.ellipsoid(spine[0] + hd * 0.35 * s, (0.32 * s, 0.6 * s, 0.24 * s), col, axes=(side0, hd), k=0.15)
    for x in (-1, 1):
        e = spine[0] + hd * 0.25 * s + side0 * x * 0.27 * s + out0 * 0.14 * s
        sc.sphere(e, 0.12 * s, "#e0b030", k=0.02, sharp=1.0)
        sc.sphere(e + side0 * x * 0.07 * s, 0.06 * s + 0.03, "#0a0a0a", k=0.01, sharp=1.0)
    for i in (1, 4):
        tg = unit(spine[i - 1] - spine[i + 1])
        o = unit(outs[i])
        sd = unit(np.cross(tg, o))
        for x in (-1, 1):
            knee = spine[i] + sd * x * 0.75 * s + o * 0.15 * s
            ft = spine[i] + sd * x * 0.95 * s - o * 0.2 * s + tg * (0.35 if i == 1 else -0.25) * s
            sc.chain([spine[i], knee, ft], [0.16 * s, 0.13 * s, 0.11 * s], col, k=0.06)
            for a in (-0.6, 0.0, 0.6):
                sc.capsule(ft, ft + (tg * np.cos(a) + sd * x * np.sin(a)) * 0.35 * s, 0.07 * s + 0.03, 0.08, col,
                           k=0.03)


# ---------------------------------------------------------------- the Legion: hedge-witch
HEDGE = "#9cf06a"
MISTLE, MISTLE_LT, BERRY_W = "#9aae4e", "#b8c46a", "#f2eedc"


def _lg_helmet(sc, f, brow):
    """lg.helmet with the old man's grey brows."""
    C, hp = lg.C, f.hp
    f.head()
    f.brows(brow, 1.35)
    up = unit(hp(0, 0, 1) - f.J["head"])
    c = hp(0, 0.1, 0.75)
    sc.ellipsoid(c + up * 0.15, (1.85, 1.95, 1.2), C["HELM"], k=0.15, sharp=0.97, clip=(-up, c - up * 0.1), clipk=0.05)
    sc.brim(c, 2.75, 0.1, droop=0.06, wave=0.0, colour=C["HELM"], k=0.1)
    sc.torus(c + up * 0.05, up, 1.82, 0.08, Rv=1.92, colour=C["STEEL"], k=0.04)
    for s_ in (-1, 1):
        sc.capsule(hp(s_ * 1.35, -0.2, -0.3), hp(0, -1.0, -1.85), 0.07, None, C["LEATHER"], k=0.04)
    return c, up


def mistletoe(sc, at, out, rng, n=12, reach=1.5):
    """A ball of mistletoe sprouting from `at`: forked green twigs, paired strap leaves, white berries."""
    out = unit(out)
    for i in range(n):
        d = unit(out * 0.9 + rng.normal(0, 0.75, 3))
        mid = at + d * reach * 0.5
        e = at + d * reach * rng.uniform(0.8, 1.1)
        sc.chain([at, mid, e], [0.15, 0.13, 0.11], MISTLE, k=0.05)
        u, v = perp_frame(d)
        for s_ in (-1, 1):
            o = unit(d + u * s_ * 0.7)
            leaf(sc, e, o, v, 0.8, MISTLE_LT if i % 2 else MISTLE)
        for j in range(2):
            sc.sphere(mid + u * (0.25 if j else -0.25) + v * 0.15, 0.2, BERRY_W, k=0.03, mat="gloss")


def lg_druid(sc):
    """Old hedge-witch of the Legion: a grey-bearded veteran stooped over a gnarled oak staff crowned with a ball
    of mistletoe round a glowing seed, moss creeping over his pads and helmet, ivy up his puttees and staff, a crow
    on his left pauldron and green light cupped in his palm, a seedling sprouting from it."""
    C = lg.C
    rng = np.random.default_rng(21)
    f = lg.soldier(sc, 21, legs=STAND, lean=0.14, head_tilt=0.14, head_turn=0.22, skin=4, twist=-0.12)
    materials(sc)
    sc.material("glow", HEDGE)
    sc.material("satin", MISTLE, MISTLE_LT)
    sc.material("gloss", BERRY_W)
    lg.dress_body(sc, f, cross_strap=False)
    sh = f.J["shoulderR"]
    g = sh + np.array([-1.6, -2.7, 0.5])
    bottom = np.array([g[0] - 1.0, g[1] - 1.7, 2.9])
    d = unit(g - bottom)
    hold_shaft(f, R, g, d, (1, 0.2, 0), pole=(-1, 0.4, -0.5))
    place_hand(f, L, f.J["shoulderL"] + np.array([0.3, -4.7, -2.3]), (-0.35, -1, 0.15), (0, 0, 1), "open",
               pole=(1, 0.4, -0.9))
    lg.dress_arms(sc, f)
    gR = f.J["gripR"]
    top = gR + d * 11.5
    pts, rads = branch(sc, bottom, gR, top, 0.6, 0.5, OAK, rng, wobble=0.28)
    # the head: three oak tines curling up round a glowing seed on a stalk
    u, v = perp_frame(d)
    for kk in range(3):
        a = kk * 2 * np.pi / 3 + 0.4
        o = u * np.cos(a) + v * np.sin(a)
        sc.chain([top - d * 0.3, top + o * 0.9 + d * 0.9, top + o * 1.15 + d * 2.1, top + o * 0.45 + d * 3.0],
                 [0.46, 0.36, 0.26, 0.16], OAK, k=0.1, noise=(0.03, 7, 1))
    seed = top + d * 1.7
    sc.capsule(top, seed, 0.24, None, HEDGE, k=0.05, mat="glow")
    with sc.dense(1.4):
        sc.sphere(seed, 0.7, HEDGE, k=0.08, mat="glow")
    tie = top - d * 1.3
    sc.torus(tie, d, 0.58, 0.16, colour=C["RED"], k=0.04)  # red rag tied under the head
    for s_ in (-1, 1):
        o = unit(u * s_ + np.array([0, 0, -0.2]))
        sc.chain([tie + o * 0.45, tie + o * 0.8 - d * 1.0, tie + o * 1.0 - d * 2.0], [0.17, 0.15, 0.13], C["RED"],
                 k=0.05)
    mistletoe(sc, tie + d * 0.4 + v * 0.4, v + u * 0.3, rng, n=14, reach=2.2)
    mistletoe(sc, tie + d * 0.4 - u * 0.4, -u - v * 0.3, rng, n=10, reach=1.9)
    wrap_vine(sc, bottom + d * 0.6, gR - d * 1.4, 0.55, turns=2.2, phase=1.0, rng=rng, n=18, r=0.12, size=0.55)
    # moss over the pads and knee cops, trailing strands; ivy up the left puttee
    moss(sc, [(f.J["shoulderR"] + (-0.9, 0.1, 4), (0, 0, -1)), (f.J["shoulderR"] + (-1.7, 0.6, 4), (0, 0, -1)),
              (f.J["shoulderL"] + (0.4, 0.6, 4), (0, 0, -1)),
              (f.J["kneeR"] + (0, -4, 0.2), (0, 1, 0)), (f.J["kneeL"] + (0.2, -4, 0.0), (0, 1, 0)),
              (f.t(-1.6, -5, 16.0), (0, 1, 0)), (f.t(1.4, -5, 21.6), (0, 1, 0))], rng, hang=1.2)
    kn, an = f.J["kneeL"], f.J["ankleL"]
    wrap_vine(sc, an + (kn - an) * 0.05, kn + (f.J["hipL"] - kn) * 0.3, 1.0, turns=1.3, phase=0.5, rng=rng, n=12,
              r=0.12, size=0.55)
    pts, outs = [], []  # ivy slung across the tunic like a bandolier, left shoulder to right hip
    for x, z in ((2.3, 23.6), (1.6, 22.6), (0.8, 21.4), (0.0, 20.2), (-0.8, 19.0), (-1.6, 17.9), (-2.2, 16.8)):
        q = sc.surface(f.t(x, -6, z), (0, 1, 0))
        if q is not None:
            pts.append(q + np.array([0, 0.05, 0]))
            outs.append(np.array([0, -1.0, 0]))
    if len(pts) >= 2:
        vine(sc, pts, rng=rng, outs=outs, size=0.85, r=0.16)
    lg.satchel(sc, f)
    c = f.t(-1.9, -0.9, 16.6)  # a bundle of dried herbs hanging from the belt
    for j in range(5):
        e = c + np.array([-0.25 + 0.12 * j, -0.2 + 0.08 * j, -2.0 - 0.2 * (j % 2)])
        sc.capsule(c, e, 0.12, 0.11, "#8a7a44", k=0.04)
        leaf(sc, e + (0, 0, 0.4), (0.1 * (j - 2), -0.3, -1), (0, -1, 0), 0.75, ("#7a8a44", "#9a8a4a", AUTUMN)[j % 3])
    sc.torus(c + (0, 0, -0.35), (0, 0, 1), 0.32, 0.1, colour=C["RED"], k=0.03)
    # green light cupped in the left palm, a seedling sprouting from it, tendrils reaching forward
    gL = f.J["gripL"]
    green_magic(sc, gL, (0.15, -1, 0.55), HEDGE, rng, n=7, length=4.6, core=0.6, leaf_size=0.75)
    sprout(sc, gL + (0, 0, 0.3), (0, -0.2, 1), 1.6, rng, size=0.8, r=0.14)
    # the old man: grey beard, mossy helmet with a sprig in the strap, a crow on the left pauldron
    hc, up = _lg_helmet(sc, f, "#c8c4b8")
    f.beard("long", "#bcb7aa", length=1.25)
    moss(sc, [(hc + up * 4 + f.hp(0.6, 0.5, 0) - f.J["head"], -up), (hc + up * 4 + f.hp(-0.7, -0.2, 0) - f.J["head"], -up),
              (hc + up * 4 + f.hp(0.1, 1.2, 0) - f.J["head"], -up)], rng, size=0.9)
    for x in (-2.2, 1.9):  # moss trailing off the brim
        q = sc.surface(f.hp(x, -0.6, 4.0), -up, reach=6)
        if q is not None:
            sc.chain([q, q + (0, 0, -0.7), q + (0.1, -0.1, -1.4)], [0.18, 0.14, 0.11], MOSS_DK, k=0.06)
    leaf_cluster(sc, f.hp(1.6, 0.2, 0.6), unit(f.hp(0.6, 0.5, 1.0) - f.J["head"]), rng, n=4, size=0.8,
                 cols=(LEAF, AUTUMN, LEAF_LT))
    q = sc.surface(f.J["shoulderL"] + (1.2, 0.3, 4), (0, 0, -1))
    if q is not None:
        crow(sc, q - (0, 0, 0.2), (-0.4, -1, 0), s=1.25)
    return f


# ---------------------------------------------------------------- the Squad: field botanist
GROW, FLUID = "#7dffa0", "#46d870"


def growth_lance(sc, tip, top, rng):
    """Hydroponic growth lance: a spade probe at the tip, a segmented alloy shaft with a fluid line, and at the top a
    caged pod of glowing nutrient gel with a sapling bursting out of it."""
    d = unit(top - tip)
    u, v = perp_frame(d)
    G, GL = P["GUN"], P["GUN_LT"]
    sc.capsule(tip + d * 1.0, top, 0.44, 0.44, GL, k=0.05, sharp=1.0)
    sc.ellipsoid(tip + d * 1.0, (0.65, 0.22, 1.3), G, axes=(u, v), k=0.1, sharp=1.0)  # spade probe
    for t in np.arange(3.0, np.linalg.norm(top - tip) - 1, 3.2):
        sc.cylinder(tip + d * t, d, 0.58, 0.24, 0.08, G, k=0.04)
    sc.capsule(tip + d * 2.0 + u * 0.48, top - d * 1.0 + u * 0.48, 0.15, None, FLUID, k=0.03, mat="glow")
    sc.cylinder(top, d, 0.95, 0.35, 0.1, P["ARMOR"], k=0.05)
    pod = top + d * 2.1
    for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):
        o = u * np.cos(a) + v * np.sin(a)
        sc.chain([top + o * 0.75, pod + o * 1.35, top + d * 4.2 + o * 0.55], [0.19, 0.19, 0.19], P["ARMOR_DK"], k=0.05)
    sc.cylinder(top + d * 4.2, d, 0.75, 0.18, 0.06, P["ARMOR"], k=0.04)
    with sc.dense(1.3):
        sc.ellipsoid(pod, (1.1, 1.1, 1.6), GROW, axes=(u, v), k=0.1, mat="glow")
    for kk in range(5):  # the sapling bursting out through the cap
        a = kk * 1.3 + 0.3
        o = u * np.cos(a) + v * np.sin(a)
        h = 1.0 + 0.25 * (kk % 3)
        pts = [pod + d * 1.0, top + d * 4.6 + o * 0.35, top + d * (5.8 + h * 0.6) + o * 1.3,
               top + d * (6.6 + h * 1.2) + o * 2.3]
        sc.chain(pts, [0.3, 0.25, 0.19, 0.15], "#6a7a3a", k=0.06)
        leaf_cluster(sc, pts[-1], unit(o + d), rng, n=5, size=1.15, colour="#6a7a3a", r=0.15)
        leaf(sc, pts[2], unit(-o + d * 0.4), np.cross(o, d), 1.05, LEAF_LT)
        leaf(sc, pts[1], unit(o * 1.2 - d * 0.2), np.cross(o, d), 0.95, LEAF)
    return pod


def solar_panel(sc, f, side=R):
    """A flexible solar panel strapped flush on the outer thigh: two hinged flat segments, each probed onto the
    surface and tilted to it, dark blue-black cells ruled with thin silver lines in a slim frame, a cable to the belt."""
    CELL, FRAME, SILVER = "#141a2c", "#2e3238", "#c8ccd2"
    sc.material("satin", CELL)
    sc.material("metal", FRAME, SILVER)
    hip, kn = f.J["hip" + side], f.J["knee" + side]
    ax = unit(kn - hip)
    out0 = np.array([sgn(side), 0.0, 0.0])
    out0 = unit(out0 - ax * np.dot(out0, ax))
    w0 = unit(np.cross(ax, out0))
    tops = []
    with sc.dense(1.6), sc.detail(0.07):
        for t in (0.3, 0.62):
            m = hip + (kn - hip) * t
            probe = lambda p: sc.surface(p + out0 * 5, -out0)  # noqa: E731
            qc, qa, qb, qu = probe(m), probe(m + w0 * 0.5), probe(m - w0 * 0.5), probe(m + ax * 0.6)
            if any(q is None for q in (qc, qa, qb, qu)):
                continue
            w, a = unit(qa - qb), unit(qu - qc)
            a = unit(a - w * np.dot(a, w))
            n = unit(np.cross(w, a))
            if np.dot(n, out0) < 0:
                n = -n
            c = qc + n * 0.02
            sc.box(c + n * 0.03, (0.84, 0.94, 0.06), 0.03, FRAME, axes=(w, a), k=0.03)  # slim frame
            sc.box(c + n * 0.13, (0.74, 0.84, 0.06), 0.02, CELL, axes=(w, a), k=0.01)  # cells stand proud of it
            for o in (0.0,):  # silver grid lines: four cells a segment
                sc.capsule(c + n * 0.19 + w * o - a * 0.8, c + n * 0.19 + w * o + a * 0.8, 0.03, None, SILVER, k=0.0)
            for o in (0.0,):
                sc.capsule(c + n * 0.19 + a * o - w * 0.7, c + n * 0.19 + a * o + w * 0.7, 0.03, None, SILVER, k=0.0)
            tops.append((c, n, w, a))
    if len(tops) == 2:  # the hinge between the segments
        (c0, n0, w_, a0), (c1, n1, _, a1) = tops
        h = (c0 + a0 * 0.92 + c1 - a1 * 0.92) / 2 + (n0 + n1) * 0.06
        sc.capsule(h - w_ * 0.75, h + w_ * 0.75, 0.09, None, FRAME, k=0.03)
    if tops:  # a cable from the upper segment up to the belt
        c, n, w, a = tops[0]
        e = c - a * 0.92 + n * 0.08 + w * 0.5
        b = sc.surface(f.t(sgn(side) * 6, -0.4, 17.4), -out0)
        if b is not None:
            mid = (e + b) / 2 + n * 0.25
            sc.chain([e, mid, b], [0.09, 0.09, 0.09], "#1a1a1a", k=0.05)


def sq_druid(sc):
    """The Squad's field botanist, kneeling to drive a hydroponic growth lance into the dirt with both hands: a ring
    of green light and a crop of seedlings burst up round its spade tip. Sprouts grow from a planter on her helmet
    under a little grow-lamp, vines spill out of the grow-tanks on her pack and creep over her armour."""
    rng = np.random.default_rng(22)
    f = sq_soldier(sc, 22, legs=KNEEL, drop=KNEEL_DROP, female=True, build="avg", lean=0.25, head_tilt=0.22,
                   head_turn=0.15)
    materials(sc)
    sc.material("glow", GROW, FLUID)
    tip, top = np.array([-0.3, -6.6, 2.6]), np.array([-4.7, -5.6, 27.0])
    d = unit(top - tip)

    def on(z):
        return tip + d * (z - tip[2]) / d[2]
    hold_shaft(f, R, on(17.4), d, (1, 0.1, 0), pole=(-1, 0.3, -0.6))
    hold_shaft(f, L, on(13.6), d, (-1, -0.2, 0), pole=(1, 0.2, -0.8))
    sq_kit(sc, f)
    solar_panel(sc, f)
    growth_lance(sc, tip, top, rng)
    # the burst at the tip: a ring of light on the ground, spokes to the shaft, seedlings and rays leaping up
    c = np.array([tip[0], tip[1], 3.15])
    sc.torus(c, (0, 0, 1), 2.4, 0.22, colour=GROW, k=0.05, mat="glow")
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        o = np.array([np.cos(a), np.sin(a), 0])
        sc.capsule(c + d * 0.9, c + o * 2.4, 0.16, None, GROW, k=0.04, mat="glow")
    for a in np.linspace(0.2, 2 * np.pi + 0.2, 10, endpoint=False):
        o = np.array([np.cos(a), np.sin(a), 0])
        rr = 2.4 if a < 3.5 else 1.4
        sprout(sc, c - (0, 0, 0.1) + o * rr, (0.3 * np.cos(a), 0.3 * np.sin(a), 1), rng.uniform(1.4, 2.8), rng,
               size=1.0, r=0.15)
    thrust_rays(sc, c + d * 0.5, (0, 0, 1), GROW, count=9, length=4.5, spread=0.8, bias=(0.2, -0.2, 0), rad=0.16,
                seed=22, r_in=0.3)
    # grow-tanks on the pack, vines spilling out and creeping over the armour
    X, Y = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    for s_ in (-1, 1):
        tc = f.t(s_ * 1.35, 3.7, 21.4)
        sc.cylinder(tc, (0, -0.25, 1), 0.72, 1.5, 0.2, P["ARMOR_DK"], k=0.1)
        q = sc.surface(tc + X * s_ * 3, -X * s_)
        if q is not None:
            sc.box(q + X * s_ * 0.02, (0.08, 0.3, 1.0), 0.06, FLUID, axes=(Y, (0, 0, 1)), k=0.03, mat="glow")
        sc.cylinder(tc + np.array([0, -0.38, 1.6]), (0, -0.25, 1), 0.6, 0.12, 0.05, SOIL, k=0.05)
    va = f.t(-1.35, 3.6, 23.3)
    vine(sc, [va, va + np.array([-0.6, -0.3, 0.9]), f.J["shoulderR"] + (-0.6, 0.6, 1.4),
              f.J["shoulderR"] + (-1.6, -0.6, 0.2), f.J["shoulderR"] + (-1.9, -1.0, -1.5)], rng=rng, size=0.95,
         r=0.16)
    vb = f.t(1.35, 3.6, 23.3)
    vine(sc, [vb, vb + np.array([0.5, 0.4, 0.8]), vb + np.array([1.0, 0.9, -0.6]), vb + np.array([1.3, 1.1, -2.4])],
         rng=rng, size=0.7)
    pts, outs = [], []
    for x, z in ((-1.2, 23.2), (-0.6, 22.2), (0.2, 21.6), (0.9, 20.6), (1.4, 19.4)):  # creeping across the chest
        q = sc.surface(f.t(x, -6, z), (0, 1, 0))
        if q is not None:
            pts.append(q + np.array([0, -0.08, 0]))
            outs.append(np.array([0, -1.0, 0]))
    if len(pts) >= 2:
        vine(sc, pts, rng=rng, outs=outs, size=0.85, r=0.15)
    kn, hip = f.J["kneeL"], f.J["hipL"]  # vines up the raised thigh and round the grounded shin
    wrap_vine(sc, kn + (hip - kn) * 0.05, hip + (kn - hip) * 0.15, 1.75, turns=1.2, phase=2.0, rng=rng, n=10,
              r=0.15, size=0.8)
    kn, an = f.J["kneeR"], f.J["ankleR"]
    wrap_vine(sc, kn + (an - kn) * 0.15, an, 1.0, turns=1.0, phase=0.4, rng=rng, n=8, r=0.15, size=0.8)
    q = sc.surface(f.J["shoulderL"] + (0.6, -0.2, 4), (0, 0, -1))  # a flower on the left pauldron
    if q is not None:
        sc.sphere(q + (0, 0, 0.15), 0.3, "#f0d040", k=0.05)
        for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
            o = np.array([np.cos(a), np.sin(a), 0.15])
            leaf(sc, q + (0, 0, 0.12), o, (0, 0, 1), 0.75, "#e8e4f0")
    sq_helmet(sc, f)
    # planter on the helmet crown: a tray of soil sprouting seedlings, a grow-lamp on a bent arm
    hp, hc = f.hp, f.J["head"]
    hn = unit(hp(0, 0, 1) - hc)
    pc = hp(0, 0.35, 2.15)
    sc.cylinder(pc, hn, 1.35, 0.32, 0.12, P["ARMOR_DK"], k=0.12)
    sc.cylinder(pc + hn * 0.3, hn, 1.12, 0.1, 0.05, SOIL, k=0.05, noise=(0.04, 8, 0))
    for i in range(9):
        a = i * 2.4
        rr = 0.75 * np.sqrt((i + 0.5) / 9)
        u_, v_ = perp_frame(hn)
        q = pc + hn * 0.38 + (u_ * np.cos(a) + v_ * np.sin(a)) * rr
        sprout(sc, q, hn + (u_ * np.cos(a) + v_ * np.sin(a)) * 0.3, rng.uniform(0.6, 1.4), rng, size=0.6, r=0.11)
    arm0 = hp(1.25, 0.9, 1.9)
    lamp = hp(0.3, -0.4, 3.6)
    sc.chain([arm0, hp(1.2, 0.6, 3.5), lamp + (hp(0.6, 0, 0) - hc)], [0.13, 0.12, 0.12], P["GUN"], k=0.04)
    sc.box(lamp, (0.55, 0.35, 0.16), 0.08, P["GUN"], axes=(unit(hp(1, 0, 0) - hc), unit(hp(0, 1, 0) - hc)), k=0.04)
    with sc.dense(1.3):
        sc.box(lamp - hn * 0.14, (0.45, 0.25, 0.06), 0.04, GROW, axes=(unit(hp(1, 0, 0) - hc), unit(hp(0, 1, 0) - hc)),
               k=0.02, mat="glow")
    return f


# ---------------------------------------------------------------- the raiders: junk-and-weed shaman
TOXIC = "#9cff4a"
CACTUS, CACTUS_DK, BLOOM = "#5a8a4a", "#3e6a36", "#e8508a"


def pipe_staff(sc, bottom, grip, top, rng):
    """Rusted water pipe: flanged couplings, a valve wheel, weeds growing from the joints, junk hung on wire,
    and on top a tin can planted with a barrel cactus in bloom."""
    K = rd.K
    d = unit(top - bottom)
    u, v = perp_frame(d)
    sc.capsule(bottom, top, 0.44, None, K["RUST"], k=0.05, noise=(0.04, 5, 0))
    sc.cylinder(bottom, d, 0.5, 0.25, 0.08, K["SCRAP_DK"], k=0.05)
    for t in (0.22, 0.78):
        p = bottom + (top - bottom) * t
        sc.cylinder(p, d, 0.66, 0.24, 0.08, K["SCRAP_DK"], k=0.05)  # coupling
        for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):
            sc.sphere(p + (u * np.cos(a) + v * np.sin(a)) * 0.5 + d * 0.2, 0.1, K["CHROME"], k=0.02)
        for j in range(5):  # weeds out of the joint
            o = unit((u * np.cos(j * 1.3) + v * np.sin(j * 1.3)) * 0.8 + d * 0.9)
            e = p + d * 0.25 + o * rng.uniform(1.2, 1.9)
            sc.chain([p + d * 0.2 + o * 0.3, (p + e) / 2 + o * 0.2 + d * 0.3, e], [0.13, 0.11, 0.1],
                     ("#8a8a3a", "#6a7a2e", "#a89a4a")[j % 3], k=0.04)
    vp = bottom + (top - bottom) * 0.64  # T-junction with a valve wheel
    sc.capsule(vp, vp + u * 0.9, 0.28, None, K["RUST"], k=0.05)
    sc.torus(vp + u * 1.0, u, 0.6, 0.12, colour="#8a2a1e", k=0.03)
    for a in (0, 1.57):
        o = v * np.cos(a) + np.cross(u, v) * np.sin(a)
        sc.capsule(vp + u * 1.0 - o * 0.6, vp + u * 1.0 + o * 0.6, 0.09, None, "#8a2a1e", k=0.02)
    # junk on wire: bottle caps and a little skull
    hp_ = bottom + (top - bottom) * 0.86
    sc.torus(hp_, d, 0.42, 0.08, colour=K["SCRAP"], k=0.02)
    for j, a in enumerate((0.3, 1.5, 2.9, 4.2)):
        o = u * np.cos(a) + v * np.sin(a)
        e = hp_ + o * 0.5 - d * (1.1 + 0.4 * (j % 2))
        sc.capsule(hp_ + o * 0.42, e, 0.08, None, K["SCRAP"], k=0.02)
        if j == 2:
            sc.ellipsoid(e - d * 0.4, (0.42, 0.36, 0.48), "#e8e0c8", k=0.08)
            for x in (-1, 1):
                sc.sphere(e - d * 0.35 + o * 0.38 + np.cross(o, d) * x * 0.16, 0.12, None, op="s", k=0.02)
        else:
            sc.cylinder(e - d * 0.15, o, 0.3, 0.06, 0.03, (K["CHROME"], "#c83a2a", K["BRASS"])[j % 3], k=0.02)
    # the tin can and its cactus
    can = top + d * 0.8
    sc.cylinder(can, d, 1.05, 0.95, 0.06, K["RUST"], k=0.06, noise=(0.03, 6, 0))
    sc.cylinder(can, d, 1.09, 0.4, 0.03, "#c8b048", k=0.02)  # faded label
    for t in (-0.85, 0.85):
        sc.torus(can + d * t, d, 1.07, 0.07, colour=K["SCRAP"], k=0.02)
    sc.cylinder(can + d * 0.92, d, 0.95, 0.08, 0.04, SOIL, k=0.04)
    cb = can + d * 1.0
    cc = cb + d * 1.2
    sc.ellipsoid(cc, (0.95, 0.95, 1.4), CACTUS, axes=(u, v), k=0.1)
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):  # ribs and spines
        o = u * np.cos(a) + v * np.sin(a)
        sc.capsule(cb + d * 0.2 + o * 0.75, cc + d * 1.2 + o * 0.25, 0.2, 0.12, CACTUS_DK, k=0.12)
        for t in (0.35, 0.75):
            p = cb + d * (0.2 + 2.2 * t) + o * (0.95 - 0.5 * t * t)
            sc.capsule(p, p + unit(o + d * 0.3) * 0.4, 0.06, 0.04, "#e8e0c0", k=0.01)
    arm = cb + d * 0.9 + v * 0.8  # a side arm
    sc.chain([arm, arm + v * 0.7, arm + v * 0.9 + d * 1.0], [0.4, 0.38, 0.34], CACTUS, k=0.15)
    fl = cc + d * 1.35  # the bloom
    sc.sphere(fl, 0.28, "#f0d060", k=0.05)
    for a in np.linspace(0, 2 * np.pi, 7, endpoint=False):
        o = unit(u * np.cos(a) + v * np.sin(a) + d * 0.5)
        leaf(sc, fl, o, np.cross(o, u * np.cos(a + 1.57) + v * np.sin(a + 1.57)), 0.9, BLOOM)


def broken_vial(sc, xy, rng):
    """A seed vial dropped and smashed on the ground: the cracked lower half on its side, glass shards and the
    cork scattered, and a glowing green puddle spreading out of it in runnels."""
    K = rd.K
    top = sc.surface(np.array([xy[0], xy[1], 12.0]), (0, 0, -1), reach=14)
    gz = top[2] if top is not None else 3.2
    c = np.array([xy[0], xy[1], gz])
    d = unit(np.array([0.8, -0.5, 0.0]))
    with sc.part("base"):
        sc.ellipsoid(c + (0.4, -0.2, 0.0), (2.0, 1.4, 0.16), TOXIC, axes=((0.8, -0.5, 0), (0.5, 0.8, 0)), k=0.25,
                     mat="glow", noise=(0.06, 4, 0))  # the puddle
        for a in (0.4, 1.9, 3.6, 5.0):  # runnels seeping away
            o = np.array([np.cos(a), np.sin(a), 0.0])
            sc.capsule(c + o * 1.0 + (0, 0, 0.05), c + o * rng.uniform(2.2, 3.0) + (0, 0, 0.02), 0.22, 0.1, TOXIC,
                       k=0.15, mat="glow")
        p0 = c - d * 0.6 + (0, 0, 0.32)  # the vial's lower half lying on its side, open end ragged
        sc.capsule(p0, p0 + d * 0.9, 0.32, None, "#9ab8a0", k=0.03)
        sc.capsule(p0, p0 + d * 0.6, 0.22, None, TOXIC, k=0.03, mat="glow")
        for t in range(3):
            q = p0 + d * 0.95 + perp_frame(d)[0] * 0.25 * np.cos(t * 2.1) + perp_frame(d)[1] * 0.25 * np.sin(t * 2.1)
            sc.cone(q[0], q[1], q[2] - 0.1, q[2] + 0.35, 0.12, 0.02, "#9ab8a0", k=0.02)  # jagged lip
        for t in range(5):  # shards
            a = rng.uniform(0, 2 * np.pi)
            q = c + np.array([np.cos(a), np.sin(a), 0]) * rng.uniform(0.9, 2.0) + (0, 0, 0.15)
            sc.box(q, (0.22, 0.12, 0.04), 0.02, "#b8d0bc", axes=((np.cos(a), np.sin(a), 0.3), (-np.sin(a), np.cos(a), 0)),
                   k=0.02)
        sc.cylinder(c + d * 1.9 + (0.3, 0.6, 0.22), (0.3, 0.9, 0.2), 0.24, 0.18, 0.04, K["LEATHER"], k=0.03)  # cork


def rd_druid(sc):
    """Junk-and-weed shaman of the wasteland: a rusted pipe staff held high and out to the side, a potted cactus in
    a tin can blooming on top, weeds growing out of the couplings and out of the oil can strapped on as a pauldron, a lizard climbing
    the pipe; green war paint, glowing seed vials on his belt, and a fistful of glowing pollen flung out ahead of him."""
    K = rd.K
    SKIN, COAT = "#a8764e", "#6a6448"
    rng = np.random.default_rng(23)
    f = rd.raider(sc, 23, SKIN, legs=WIDE, build="slim", head_tilt=-0.08, head_turn=0.3, lean=-0.03, twist=0.15)
    materials(sc)
    sc.material("glow", TOXIC)
    sc.material("satin", CACTUS, CACTUS_DK, BLOOM)
    f.trousers(K["CLOTH"], thick=0.24)
    f.boots(K["LEATHER_DK"], height=0.45, cuff=K["SCRAP"])
    f.torso()
    rd.war_paint(sc, f, "#3a6a2a")
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=2.0, lapel=rd.CLUB, patch=False)  # club cut over the bare chest
    rd.duster(sc, f, COAT, hem=7.0)
    rd.back_patch(sc, f, 20.4, scale=1.05)  # colours stitched onto the duster's back
    c = f.belt(17.4, K["LEATHER_DK"], K["SCRAP"], thick=0.4)
    for x in (-1.4, -0.8):  # seed vials hung on the belt, glowing
        q = sc.surface(f.t(x, -5, 16.8), (0, 1, 0))
        if q is not None:
            sc.capsule(q + (0, -0.25, 0.1), q + (0, -0.25, -0.8), 0.22, None, TOXIC, k=0.04, mat="glow")
            sc.cylinder(q + (0, -0.25, 0.25), (0, 0, 1), 0.24, 0.12, 0.04, K["CHROME"], k=0.03)
    sh = f.J["shoulderR"]
    g = sh + rd.rot(f, (-4.0, -1.4, 2.2))
    d = unit(rd.rot(f, (-0.12, -0.08, 1.0)))
    hold_shaft(f, R, g, d, rd.rot(f, (1, 0.15, 0)), pole=(-0.4, 0.6, -1))
    place_hand(f, L, f.J["shoulderL"] + rd.rot(f, (1.4, -5.4, -2.2)), rd.rot(f, (0.2, -1, 0.1)),
               rd.rot(f, (0, -0.6, 0.8)), "open", pole=(1, 0.3, -0.7))
    for sd in (R, L):
        f.sleeve(sd, COAT, thick=0.2, to=0.55, noise=(0.05, 4, 0))
        rd.wraps(sc, f, sd)
    rd.spiked_band(sc, f, L, at=0.28, n=5)
    rd.chain(sc, f.t(-2.0, -1.4, 17.0), f.t(1.2, -1.9, 15.9), 0.2, K["CHROME"])  # wallet chain
    gR = f.J["gripR"]
    bottom, top = gR - d * 7.0, gR + d * 8.0
    pipe_staff(sc, bottom, gR, top, rng)
    # a lizard climbing the pipe below the fist, on its outer side
    o = unit(rd.rot(f, (-1, 0.3, 0)) - d * np.dot(rd.rot(f, (-1, 0.3, 0)), d))
    spine = [gR - d * (1.9 + 0.75 * i) + o * 0.88 + np.cross(d, o) * 0.15 * np.sin(i * 0.9) for i in range(10)]
    lizard(sc, spine, [o] * 10, s=1.3)
    # a cut-down oil can strapped on the left shoulder as a pauldron, planted with weeds and a dandelion
    shL = f.J["shoulderL"]
    oL = np.array([1.0, 0, 0])
    n = unit(oL * 0.6 + (0, 0, 1))
    tc = shL + oL * 0.55 + (0, 0, 0.55)
    u_, v_ = perp_frame(n)
    sc.sphere(shL + oL * 0.3 + (0, 0, 0.1), 1.0, COAT, k=0.3)  # padding under the can
    sc.cylinder(tc, n, 1.35, 0.55, 0.12, K["RUST"], k=0.12, noise=(0.03, 6, 0))
    sc.torus(tc + n * 0.55, n, 1.3, 0.12, colour=K["SCRAP"], k=0.04)
    sc.cylinder(tc + n * 0.5, n, 1.15, 0.1, 0.05, SOIL, k=0.05, noise=(0.04, 8, 0))
    sc.cylinder(tc - n * 0.1, n, 1.38, 0.2, 0.03, "#3a6a8a", k=0.02)  # faded paint band
    strap = [tc + rd.rot(f, (-0.6, -0.9, -0.3))]  # strap lying across the chest to the right hip
    for x, z in ((1.6, 22.6), (0.7, 21.3), (-0.3, 19.9), (-1.2, 18.5)):
        q = sc.surface(f.t(x, -5, z), (0, 1, 0))
        if q is not None:
            strap.append(q + np.array([0, -0.06, 0]))
    sc.chain(strap, [0.15] * len(strap), K["LEATHER_DK"], k=0.04, sharp=1.0)
    tc = tc + n * 0.35
    for j in range(9):
        a = j * 0.7
        rr = 0.6 * (j % 3) / 2
        p = tc + n * 0.25 + (u_ * np.cos(a) + v_ * np.sin(a)) * rr
        o2 = unit(n + (u_ * np.cos(a) + v_ * np.sin(a)) * 0.5)
        e = p + o2 * rng.uniform(1.3, 2.2)
        sc.chain([p, (p + e) / 2 + o2 * 0.1 + rng.normal(0, 0.15, 3), e], [0.14, 0.12, 0.1],
                 ("#8a8a3a", "#6a7a2e", "#a89a4a", LEAF)[j % 4], k=0.04)
    e = tc + n * 3.0 + u_ * 0.4
    sc.chain([tc + n * 0.2, tc + n * 1.6 + u_ * 0.2, e], [0.13, 0.12, 0.11], "#6a7a2e", k=0.04)
    sc.sphere(e + n * 0.3, 0.55, "#eeeade", k=0.05, noise=(0.05, 10, 0))  # dandelion clock
    # pollen flung out of the open left hand
    gL = f.J["gripL"]
    green_magic(sc, gL, rd.rot(f, (0.35, -1, 0.3)), TOXIC, rng, n=8, length=4.4,
                core=0.5, leaves=("#c8c050", LEAF_LT, "#e8e2a0"), leaf_size=0.5)
    moss(sc, [(f.J["shoulderR"] + (-0.6, 0.4, 4), (0, 0, -1)), (f.t(-2.4, 4, 20.0), (0, -1, 0)),
              (f.t(1.8, 4, 14.0), (0, -1, 0))], rng, size=0.9, hang=1.0)
    for sd in (R, L):  # weeds growing out of the boot tops
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        top_ = an + (kn - an) * 0.45
        for j in range(4):
            a = j * 1.6 + (0.5 if sd == L else 0)
            o = np.array([np.cos(a), np.sin(a), 0])
            p = top_ + o * 0.75
            e = p + unit(o * 0.6 + np.array([0, 0, 1])) * rng.uniform(1.0, 1.8)
            sc.chain([p - o * 0.1, (p + e) / 2 + o * 0.15, e], [0.13, 0.11, 0.1], ("#8a8a3a", "#6a7a2e", "#a89a4a")[j % 3],
                     k=0.04)
    rd.spiked_collar(sc, f, spikes=7)
    f.head()
    f.brows("#2a1e16", 1.2)
    f.hair("ponytail", "#2a2018")
    rd.bandana(sc, f, rd.CLUB)
    f.beard("full", "#2a2018", length=0.8)
    rd.goggles(sc, f, on_eyes=False)
    hp, hc = f.hp, f.J["head"]
    for j, (x, z) in enumerate(((-1.3, 1.0), (1.35, 0.9))):  # a sprig of leaves tucked over each ear
        p = hp(x, 0.5, z)
        o = unit(p - hc)
        leaf_cluster(sc, p - o * 0.2, unit(o + (hp(0, 1, 0.6) - hc)), rng, n=3, size=0.75, cols=(LEAF, "#a89a4a"),
                     colour="#6a7a2e")
    broken_vial(sc, np.array([-4.3, -5.2]), rng)
    return f


# ---------------------------------------------------------------- the Marines: rooted warden
BIO = "#5affc0"


def root_path(sc, probes, sink=0.06, ground=None):
    """Probe each (start, direction) onto the body; return the hits pulled slightly in, plus the ground point."""
    pts = []
    for p, dr in probes:
        q = sc.surface(np.asarray(p, float), dr, reach=8)
        if q is not None:
            pts.append(q + unit(dr) * sink)
    if ground is not None:
        pts.append(np.asarray(ground, float))
    return pts


def rootlets(sc, p, rng, n=4, ln=1.6, r=0.2):
    """Roots splaying out over the ground from p."""
    for j in range(n):
        a = rng.uniform(0, 2 * np.pi)
        o = np.array([np.cos(a), np.sin(a), 0])
        e = p + o * ln * rng.uniform(0.7, 1.2)
        e[2] = 3.0
        sc.chain([p, (p + e) / 2 + np.array([0, 0, 0.15]), e], [r, r * 0.75, 0.12], ROOT, k=0.06)


def mr_druid(sc):
    """The Marines' warden: a heavy man in thick armour split by roots that push out from under the plates and crawl
    down his legs into the ground, moss and ferns over his pads and helmet. He carries his rifle upright as a staff,
    overgrown with vines and a sapling sprouting from the muzzle, roots trailing from the butt; his other hand thrusts
    out a ward of green light and whirling leaves. A tree frog sits on his shoulder pad."""
    rng = np.random.default_rng(24)
    f = mr.marine(sc, 24, mr.BRACED, drop=0.7, build="heavy", lean=0.05, twist=-0.3, head_turn=0.35,
                  head_tilt=0.04)
    materials(sc)
    sc.material("glow", BIO)
    S = 1.6
    G = f.J["shoulderR"] + mr.rot(f, (-1.7, -2.6, -2.3))
    d = unit(mr.rot(f, (-0.05, -0.08, 1.0)))
    uR = mr.rot(f, (0, -1, 0))
    uR = unit(uR - d * np.dot(uR, d))
    hold_shaft(f, R, G, d, mr.rot(f, (1, 0.1, 0)), pole=(-1, 0.4, -0.5))
    fw = unit(mr.rot(f, (0.8, -1, -0.05)))
    place_hand(f, L, f.J["shoulderL"] + fw * 6.3 + np.array([0, 0, -0.4]), mr.rot(f, (0.1, -0.15, 1)), fw, "open",
               pole=(1, 0.3, -0.8))
    mr.sleeves(sc, f)
    mr.camo(sc, f, 24)
    mr.armour(sc, f, elbows=True)
    mr.webbing(sc, f, pouches=2, canteen=True, pack=True)
    for sd in (R, L):  # heavier pauldrons over the pads
        sh = f.J["shoulder" + sd]
        a = unit(f.J["elbow" + sd] - sh)
        n = unit(a * -0.3 + np.array([0, 0, 1.0]) + np.array([sgn(sd) * 0.3, 0, 0]))
        c = sh + a * 0.5 + (0, 0, 0.55)
        sc.ellipsoid(c, (1.85, 1.8, 1.45), mr.M["ARMOR"], shell=0.2, k=0.1, sharp=0.95, clip=(-n, c + n * -0.1),
                     clipk=0.05)
        sc.sphere(sh + (0, 0, 0.2), 1.05, mr.M["ARMOR"], k=0.2)
        sc.torus(c + n * 0.35, n, 1.35, 0.1, colour=mr.M["ARMOR_LT"], k=0.03)
    gR = f.J["gripR"]
    P0 = gR - d * 4.3 * S
    with sc.scaled(S, pivot=P0):
        mr._mr_rifle(sc, P0, d, uR)
    butt, muzzle = P0 - d * 3.2 * S, P0 + d * 5.4 * S
    # the rifle overgrown: vines spiralling up it, a sapling out of the muzzle, roots trailing from the butt
    wrap_vine(sc, butt + d * 0.5, gR - d * 0.9, 0.75, turns=1.8, phase=0.3, rng=rng, n=14, r=0.13, size=0.7)
    wrap_vine(sc, gR + d * 0.9, muzzle, 0.42, turns=1.2, phase=2.0, rng=rng, n=8, r=0.12, size=0.6)
    v1 = unit(np.cross(d, uR))
    trunk = [muzzle - d * 0.6, muzzle + d * 1.6 + uR * 0.2, muzzle + d * 3.4 - v1 * 0.3, muzzle + d * 5.2 + uR * 0.3,
             muzzle + d * 6.6 - uR * 0.1]
    sc.chain(trunk, [0.44, 0.38, 0.32, 0.26, 0.2], ROOT, k=0.1, noise=(0.03, 7, 1))
    for j, (i, o) in enumerate(((1, uR + v1 * 0.5), (2, -uR + v1 * 0.3), (3, -v1 + uR * 0.4), (3, v1 - uR * 0.2))):
        e = trunk[i] + unit(o + d * 0.9) * 2.2
        sc.chain([trunk[i], (trunk[i] + e) / 2 + d * 0.3, e], [0.26, 0.2, 0.15], ROOT, k=0.06)
        leaf_cluster(sc, e, unit(o + d * 0.6), rng, n=5, size=1.3, colour=ROOT, r=0.15)
    leaf_cluster(sc, trunk[-1], d, rng, n=6, size=1.4, colour=ROOT, r=0.17)
    pod = trunk[2] - v1 * 0.4 - d * 0.6  # a glowing seed pod hanging from the sapling
    sc.capsule(trunk[2], pod, 0.12, None, ROOT, k=0.03)
    with sc.dense(1.3):
        sc.ellipsoid(pod - d * 0.5, (0.42, 0.42, 0.62), BIO, k=0.05, mat="glow")
    moss(sc, [(butt + uR * 3 + d * 1.0, -uR), (P0 + uR * 3 + d * 2.5 * S, -uR)], rng, size=0.7)
    gz = np.array([butt[0], butt[1], 3.0])
    for j, o in enumerate(((0.9, -0.6), (-0.8, -0.4), (0.2, 0.9))):
        e = gz + np.array([o[0] * 1.6, o[1] * 1.6, 0.05])
        mid = (butt + e) / 2 + np.array([o[0] * 0.4, o[1] * 0.4, 0])
        sc.chain([butt + d * 0.3, mid, e], [0.3, 0.24, 0.2], ROOT, k=0.08, noise=(0.03, 7, 1))
        rootlets(sc, e, rng, n=3, ln=1.3, r=0.18)
    # roots pushing out from under the plates and crawling down to the ground
    fwv = mr.rot(f, (0, 1, 0))
    for sd, x0 in ((R, -2.0), (L, 2.1)):
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        s_ = sgn(sd)
        probes = [(f.t(x0, -6, 20.0), fwv), (f.t(x0 + s_ * 0.3, -6, 18.4), fwv), (f.t(x0 + s_ * 0.2, -6, 17.2), fwv)]
        for t in (0.25, 0.5, 0.75):
            p = hip + (kn - hip) * t
            probes.append((p + np.array([s_ * 2.6, -1.2, 0]), unit(np.array([-s_ * 2.6, 1.2, 0]))))
        for t in (0.2, 0.5, 0.8):
            p = kn + (an - kn) * t
            probes.append((p + np.array([s_ * 2.4, -0.8, 0]), unit(np.array([-s_ * 2.4, 0.8, 0]))))
        gp = an + np.array([s_ * 1.3, -0.4, 0])
        gp[2] = 3.05
        pts = root_path(sc, probes, ground=gp)
        if len(pts) >= 3:
            sc.chain(pts, list(np.linspace(0.46, 0.3, len(pts))), ROOT, k=0.08, noise=(0.03, 7, 1))
            for i in (1, 4):  # glowing sap where the roots split the plates
                if i < len(pts) - 1:
                    sc.sphere(pts[i] + (pts[i] - f.J["pelvis"]) * 0.0, 0.2, BIO, k=0.03, mat="glow")
            rootlets(sc, gp, rng, n=4, ln=1.6, r=0.24)
    for sd in (R, L):  # roots bursting through the pauldron tops
        sh = f.J["shoulder" + sd]
        q = sc.surface(sh + (sgn(sd) * 1.2, 0.4, 5), (0, 0, -1))
        if q is not None:
            o = np.array([sgn(sd), 0.3, 0.1])
            sc.chain([q - (0, 0, 0.4), q + (0, 0, 0.3) + o * 0.5, q + o * 1.3 + (0, 0, -0.2),
                      q + o * 1.7 + (0, 0, -1.4)], [0.28, 0.24, 0.2, 0.14], ROOT, k=0.08, noise=(0.03, 7, 1))
    moss(sc, [(f.J["shoulderR"] + (-1.2, -0.5, 5), (0, 0, -1)), (f.J["shoulderL"] + (0.9, 0.6, 5), (0, 0, -1)),
              (f.J["kneeR"] + (0, -4, 0.0), (0, 1, 0)), (f.J["kneeL"] + (0, -4, 0.2), (0, 1, 0)),
              (f.t(-1.0, -6, 21.6), (0, 1, 0)), (f.t(0.3, 6, 22.8), (0, -1, 0))], rng, hang=1.0)
    b = f.t(0, 2.9, 21.2)  # ferns sprouting from the pack's poncho roll
    for j, x in enumerate((-1.4, -0.2, 1.1)):
        fae.frond(sc, b + mr.rot(f, (x, 0.2, 2.6)), mr.rot(f, (x * 0.3, 0.6, 1.0)), (0, 1, 0.2), 3.0 + 0.4 * (j % 2),
                  LEAF if j % 2 else LEAF_LT)
    # the ward of green light from the open left hand
    gL = f.J["gripL"]
    green_magic(sc, gL, fw + np.array([0, 0, 0.2]), BIO, rng, n=8, length=4.6, core=0.55)
    mr.helmet(sc, f, 24, monocle=True)
    f.brows(mr.HAIRS[0], 1.0)
    mr.face_paint(sc, f)
    hp, hc = f.hp, f.J["head"]
    hn = unit(hp(0, 0, 1) - hc)
    moss(sc, [(hc + hn * 5 + (hp(0.5, 0.4, 0) - hc), -hn), (hc + hn * 5 + (hp(-0.6, 0.6, 0) - hc), -hn)], rng, size=1.0)
    for j, a in enumerate((0.6, 2.2, 3.4)):  # fern fronds tucked in the helmet band
        o = hp(np.cos(a) * 2.0, np.sin(a) * 2.2, 0.45) - hc
        fae.frond(sc, hc + o * 1.0, unit(o + hn * 1.5), hn, 2.4, LEAF if j % 2 else LEAF_LT, n=7)
    q = sc.surface(f.J["shoulderL"] + (1.4, -0.4, 5), (0, 0, -1))
    if q is not None:
        frog(sc, q - (0, 0, 0.15), mr.rot(f, (0.2, -1, 0)), s=1.15)
    return f


# ---------------------------------------------------------------- the Cult: rot-druid
ROT, SPORE, FUNGUS, FUNGUS_LT, BLACKWOOD = "#c6e83c", "#9a9470", "#8a6a44", "#c8b088", "#2e2620"
MOULD = ("#4e5e34", "#66703e", "#3e4a2c")


def rot_staff(sc, bottom, grip, top, rng):
    pts, rads = branch(sc, bottom, grip, top, 0.58, 0.46, BLACKWOOD, rng, wobble=0.35, knots=4)
    d = unit(top - bottom)
    u, v = perp_frame(d)
    # the crook: the top curls over into a hook, glowing toadstools sprouting all along it
    hook = [top - d * 0.4, top + d * 1.5 + u * 0.4, top + d * 3.0 + u * 1.6, top + d * 3.3 + u * 3.2,
            top + d * 2.4 + u * 4.1, top + d * 1.2 + u * 4.0]
    sc.chain(hook, [0.48, 0.45, 0.4, 0.35, 0.3, 0.25], BLACKWOOD, k=0.1, noise=(0.03, 7, 1))
    for i, (p, sz) in enumerate(((hook[2], 0.95), (hook[3], 0.8), (hook[1], 0.6), (hook[4], 0.6),
                                 (hook[2] + (hook[3] - hook[2]) * 0.5, 0.5))):
        n = unit(d * 1.0 + (p - (top + u * 2.0)) * 0.3 + rng.normal(0, 0.25, 3))
        with sc.dense(1.2):
            shroom(sc, p + n * 0.3, n, 0.7 + 0.6 * sz, sz + 0.3, ROT, stem="#d8d0a8", mat="glow")
    for j, p in enumerate((hook[5], hook[4])):  # puffy mould and grey moss trailing from the hook's end
        sc.chain([p, p - d * 1.0 + v * 0.2, p - d * 2.2 - v * 0.1], [0.2, 0.16, 0.12], "#8a8a6a", k=0.06,
                 noise=(0.03, 9, 0))
    for t, side in ((0.6, u), (0.72, -v), (0.38, v), (0.86, -u)):  # bracket fungi up the shaft
        p = bottom + (top - bottom) * t
        bracket(sc, p + side * 0.4, side, w=1.15, colour=FUNGUS, under=FUNGUS_LT)
    with sc.dense(1.2):
        for t, side in ((0.5, -u), (0.25, u)):
            p = bottom + (top - bottom) * t
            shroom(sc, p + side * 0.45, unit(side + d * 1.2), 0.6, 0.5, ROT, stem="#d8d0a8", mat="glow")


def ct_druid(sc):
    """The Cult's rot-druid, striding forward on a rotten black staff that curls into a crook crowned with glowing
    toadstools, bracket fungus climbing her hood and shoulders, mushrooms sprouting through the mycelium that cracks
    her bone mask, mould eating the robe's hem; a cloud of glowing spores drifts from her open hand, a fat toad
    squats on her shoulder."""
    rng = np.random.default_rng(25)
    f = ct.cultist(sc, 25, mr.STRIDE, drop=0.9, lean=0.14, twist=0.35, head_tilt=0.12, head_turn=-0.2, female=True)
    materials(sc)
    sc.material("glow", ROT)
    sc.material("matte", SPORE, FUNGUS, FUNGUS_LT, BLACKWOOD, *MOULD)
    g = f.J["shoulderL"] + ct.rot(f, (1.6, -2.9, 0.4))
    bottom = np.array([g[0] + 1.1, g[1] - 2.0, 2.9])
    d = unit(g - bottom)
    hold_shaft(f, L, g, d, ct.rot(f, (-1, 0.2, 0)), pole=(1, 0.4, -0.5))
    fwR = ct.rot(f, (-0.55, -1, 0.15))
    place_hand(f, R, f.J["shoulderR"] + unit(fwR) * 6.2 + np.array([0, 0, -0.4]), fwR, (0, 0, 1), "open",
               pole=(-1, 0.2, -0.8))
    ct.sleeves(sc, f)
    gL = f.J["gripL"]
    rot_staff(sc, bottom, gL, gL + d * 10.5, rng)
    gR = f.J["gripR"]  # rot magic off the open hand: glowing tendrils, dead leaves caught in them
    green_magic(sc, gR, fwR + np.array([0, 0, 0.35]), ROT, rng, n=7, length=4.6, core=0.5, r0=0.15, leaf_size=0.8,
                leaves=("#6a5a3a", FUNGUS, "#4e5e34", "#7a4a2a"), leaf_at=(2, 4, 6), curl=(0.4, 0.8))
    # mould on the hem, toadstools at its edge
    for i in range(60):
        a = rng.uniform(0, 2 * np.pi)
        z = rng.uniform(4.5, 9.0)
        p = np.array([6 * np.cos(a), 6 * np.sin(a), z])
        q = sc.surface(p, unit(-p * (1, 1, 0)), reach=6)
        if q is not None:
            for x in np.arange(-0.3, 0.31, 0.12):
                for y in np.arange(-0.3, 0.31, 0.12):
                    sc.point(q + np.array([x * np.sin(a), -x * np.cos(a), y]) + unit(p * (1, 1, 0)) * 0.03,
                             MOULD[i % 3])
    for a in (2.0, 3.6, 4.4, 5.4):
        p = np.array([6 * np.cos(a), 6 * np.sin(a), rng.uniform(5.0, 8.0)])
        q = sc.surface(p, unit(-p * (1, 1, 0)), reach=6)
        if q is not None:
            n = unit(p * (1, 1, 0) + np.array([0, 0, 1.2]))
            shroom(sc, q - n * 0.1, n, 0.55, 0.45, "#c8a870", spots="#e8dcc0")
    # bracket fungi up the back and shoulders
    for p, n in ((f.t(-2.2, 1.8, 21.0), ct.rot(f, (-0.6, 1, 0))), (f.t(-1.6, 2.0, 19.4), ct.rot(f, (-0.3, 1, 0))),
                 (f.t(1.4, 2.2, 22.4), ct.rot(f, (0.4, 1, 0))), (f.t(-2.6, 1.0, 22.6), ct.rot(f, (-1, 0.4, 0)))):
        q = sc.surface(p + unit(n) * 4, -unit(n))
        if q is not None:
            bracket(sc, q, n, w=1.25, colour=FUNGUS, under=FUNGUS_LT)
    ct.hood(sc, f)
    ct.mask(sc, f)
    hp, hc = f.hp, f.J["head"]
    fwd = unit(hp(0, -1, 0) - hc)
    hn = unit(hp(0, 0, 1) - hc)
    with sc.detail(0.08):  # pale mycelium threads cracking the mask
        for s_, pts in ((-1, [(0.1, 1.3), (-0.4, 1.0), (-0.6, 0.55), (-1.0, 0.3), (-1.2, -0.4)]),
                        (1, [(0.0, 1.35), (0.35, 0.95), (0.9, 0.85), (1.15, 0.2), (0.9, -0.9), (0.7, -1.5)])):
            for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
                for t in np.linspace(0, 1, 6):
                    q = sc.surface(hp(x0 + (x1 - x0) * t, -4, z0 + (z1 - z0) * t), -fwd, reach=5)
                    if q is not None:
                        sc.point(q + fwd * 0.02, "#f0ead0")
    with sc.dense(1.3):  # little mushrooms sprouting from the mask's brow and the hood
        for x, z, h, r in ((-0.9, 1.35, 0.45, 0.32), (-0.55, 1.6, 0.6, 0.38), (1.0, 1.1, 0.35, 0.26)):
            q = sc.surface(hp(x, -4, z), -fwd, reach=5)
            if q is not None:
                shroom(sc, q, unit(fwd * 0.5 + hn), h, r, "#b89a6a", stem="#e8dcc0")
    q = sc.surface(f.J["shoulderR"] + (-0.6, 0.2, 5), (0, 0, -1))
    if q is not None:
        toad(sc, q - (0, 0, 0.3), ct.rot(f, (-0.5, -1, 0)), s=1.4)
    for sd in (R, L):  # grey moss trailing from the sleeves
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        for j, p in enumerate((sh + (el - sh) * 0.5, el, el + (wr - el) * 0.4)):
            q = sc.surface(p + np.array([0, 0, -3]), (0, 0, 1))
            if q is None:
                continue
            ln = rng.uniform(1.4, 2.4)
            sc.chain([q + (0, 0, 0.15), q + np.array([rng.normal(0, 0.15), 0.1, -ln * 0.5]),
                      q + np.array([rng.normal(0, 0.2), 0.2, -ln])], [0.2, 0.16, 0.12], "#8a8a6a", k=0.06,
                     noise=(0.03, 9, 0))
    with sc.part("base"):  # a ring of glowing toadstools on the ground behind her
        for a in np.linspace(0.3, np.pi - 0.3, 7):
            p = np.array([7.8 * np.cos(a), 7.8 * np.sin(a), 2.9])
            hh = rng.uniform(0.5, 1.1)
            with sc.dense(1.2):
                shroom(sc, p, (rng.normal(0, 0.15), rng.normal(0, 0.15), 1), hh, 0.35 + 0.25 * hh, ROT,
                       stem="#d8d0a8", mat="glow")
    return f


# ---------------------------------------------------------------- the fae: stag-skull druid of the fern soldiers
BONE, BONE_DK = "#e8e0c8", "#b8ac90"


def twisted_staff(sc, bottom, grip, top, rng):
    """Three living strands twisted round each other, rooted at the foot, opening at the top into a cage round an
    amber seed, leaves and fern fronds sprouting."""
    d = unit(top - bottom)
    u, v = perp_frame(d)
    Lt = np.linalg.norm(top - bottom)
    tg = np.dot(grip - bottom, d)
    n = 26
    for kk in range(3):
        pts, rads = [], []
        for i in range(n):
            s = i / (n - 1)
            z = s * Lt
            th = kk * 2 * np.pi / 3 + s * 2 * np.pi * 2.4
            r = 0.24 + (0.75 * np.sin(np.pi * (s - 0.8) / 0.2) if s > 0.8 else 0.0)  # opening round the seed
            r = r + 0.25 * max(0.0, 1 - z / 1.6)  # flaring into roots at the foot
            c = bottom + d * z + (grip - (bottom + d * tg)) * np.exp(-((z - tg) / 2.5) ** 2)
            pts.append(c + (u * np.cos(th) + v * np.sin(th)) * r)
            rads.append(0.26 if s < 0.9 else 0.26 - 0.1 * (s - 0.9) / 0.1)
        sc.chain(pts, rads, fae.CEDAR if kk else fae.BARK_LT, k=0.08, noise=(0.02, 7, 1))
    seed = bottom + d * (Lt * 0.9)
    with sc.dense(1.4):
        sc.sphere(seed, 0.7, fae.AMBER, k=0.08, mat="glow")
    for kk in range(3):  # spokes so the seed sits in its cage
        th = kk * 2 * np.pi / 3 + 0.9 * 2 * np.pi * 2.4
        sc.capsule(seed, seed + (u * np.cos(th) + v * np.sin(th)) * 0.85, 0.14, None, fae.AMBER, k=0.04, mat="glow")
    for kk in range(3):  # roots at the foot
        a = kk * 2.1 + 0.5
        o = np.array([np.cos(a), np.sin(a), 0])
        e = bottom + o * 1.8
        e[2] = 3.0
        sc.chain([bottom + d * 0.6, bottom + o * 0.9 + np.array([0, 0, 0.3]), e], [0.28, 0.22, 0.14], fae.BARK_LT,
                 k=0.06)
    for t, a in ((0.28, 0.5), (0.45, 2.6), (0.62, 4.4), (0.78, 1.2)):  # leaves along the strands
        p = bottom + d * Lt * t
        o = u * np.cos(a) + v * np.sin(a)
        leaf_cluster(sc, p + o * 0.25, unit(o + d * 0.5), rng, n=3, size=0.8, cols=(fae.FERN, fae.FERN_LT, LEAF),
                     colour=fae.CEDAR, r=0.12)
    tip = bottom + d * Lt
    for j, a in enumerate((0.3, 2.4, 4.5)):  # fern fronds out of the crown
        o = u * np.cos(a) + v * np.sin(a)
        fae.frond(sc, tip - d * 0.2 + o * 0.2, unit(o * 0.7 + d), o, 3.8, fae.FERN_LT if j % 2 else fae.FERN, n=8)
    return seed


def stag_skull_helm(sc, f):
    """A close bark helm (cap, cheek guards, neck guard) under a bleached stag skull worn as a mask: the cranium
    over the brow, a long muzzle over the face, sockets lit amber, great antlers."""
    hp, hc = f.hp, f.J["head"]
    hn = unit(hp(0, 0, 1) - hc)
    fw = unit(hp(0, -1, 0) - hc)
    sd_ = np.cross(fw, hn)
    sc.material("gloss", BONE)
    HELM = fae.CEDAR_DK
    with sc.dense(1.5):
        sc.ellipsoid(hp(0, 0.1, 0.35), (1.72, 1.98, 1.95), HELM, k=0.2, noise=(0.03, 7, 1))
        sc.ellipsoid(hp(0, -0.4, -0.95), (1.58, 1.65, 1.42), HELM, k=0.35, noise=(0.03, 7, 1))
        sc.ellipsoid(hp(0, 1.35, -1.75), (1.62, 0.75, 0.9), HELM, axes=(sd_, unit(-fw * 0.8 - hn * 0.6)), k=0.3)
        sc.torus(hp(0, 1.55, -2.15), unit(-hn * 0.8 - fw * 0.5), 1.55, 0.13, Rv=0.7, u=sd_, colour=fae.CEDAR, k=0.08)
        sc.torus(hp(0, 0.1, 0.0), hn, 1.85, 0.14, Rv=2.05, colour=fae.CEDAR, k=0.06)  # brow band
        # the skull: cranium over the brow, a long muzzle jutting forward and down over the face
        sc.ellipsoid(hp(0, -1.05, 0.85), (1.5, 1.25, 1.1), BONE, k=0.2)
        mz = unit(fw * 0.86 - hn * 0.5)
        m0 = hp(0, -1.7, -0.25)
        sc.ellipsoid(m0 + mz * 0.7, (0.95, 1.55, 0.7), BONE, axes=(sd_, mz), k=0.35)
        sc.ellipsoid(m0 + mz * 1.9, (0.62, 0.75, 0.5), BONE, axes=(sd_, mz), k=0.25)  # nose end
        for s_ in (-1, 1):
            sc.capsule(hp(s_ * 1.35, -1.3, 0.55), m0 + mz * 0.6 + sd_ * s_ * 0.75 - hn * 0.2, 0.2, 0.15, BONE_DK,
                       k=0.12)  # cheekbone
        for i in range(5):  # teeth along the upper jaw
            for s_ in (-1, 1):
                sc.sphere(m0 + mz * (0.4 + 0.32 * i) + sd_ * s_ * (0.6 - 0.05 * i) - hn * 0.62, 0.13, BONE_DK, k=0.03)
        tipc = m0 + mz * 2.55
        for s_ in (-1, 1):
            sc.ellipsoid(tipc + sd_ * s_ * 0.22 + hn * 0.2, (0.14, 0.3, 0.2), None, axes=(sd_, mz), op="s",
                         k=0.04)  # nostrils
            e = hp(s_ * 0.85, -1.95, 0.55)
            sc.sphere(e, 0.5, None, op="s", k=0.06)  # eye socket, lit from deep inside
            sc.sphere(e - fw * 0.2, 0.46, fae.AMBER, k=0.02, mat="glow")
    for x, y in ((-0.7, -0.6), (0.6, -0.3), (0.1, 0.3)):  # moss on the crown of the skull
        q = sc.surface(hp(x, y, 4.5), -hn, reach=5)
        if q is not None:
            sc.ellipsoid(q, (0.45, 0.4, 0.18), fae.MOSS, axes=perp_frame(hn), k=0.08, noise=(0.03, 9, 0))
    fae.antlers(sc, hp(0, -0.7, 1.6), fw, hn, size=1.3, tines=4, colour=BONE, asym=0.18)


def fae_druid(sc):
    """A misremembered fern-soldier druid: the leafy limbs, nightgown scraps and cedar plate of her sisters, a bark
    helm under a bleached stag-skull mask with great antlers, a staff of three living strands twisted round an amber
    seed planted at her side; her free hand flings a whirl of amber light and leaves."""
    rng = np.random.default_rng(26)
    f = fae.fern_soldier(sc, 13, mr.STRIDE, drop=0.7, lean=0.1, twist=0.35, head_turn=-0.15, head_tilt=0.0)
    g = f.J["shoulderL"] + fae.rot(f, (1.7, -2.4, 0.9))
    bottom = np.array([g[0] + 1.3, g[1] - 1.6, 2.9])
    d = unit(g - bottom)
    hold_shaft(f, L, g, d, fae.rot(f, (-1, 0.2, 0)), pole=(1, 0.4, -0.5))
    fwR = unit(fae.rot(f, (-0.9, -1, 0.1)))
    place_hand(f, R, f.J["shoulderR"] + fwR * 6.4 + np.array([0, 0, -0.6]), fae.rot(f, (-0.1, -0.2, 1)), fwR, "open",
               pole=(-1, 0.3, -0.7))
    for sd in (R, L):
        f.sleeve(sd, fae.LEAF, thick=0.2, to=0.8, cuff=fae.BARK_LT)
    fae.night_and_wood(sc, f, 13)
    fae.kit(sc, f, 13, fronds=False)
    gL = f.J["gripL"]
    twisted_staff(sc, bottom, gL, gL + d * 10.0, rng)
    gR = f.J["gripR"]
    green_magic(sc, gR, fwR + np.array([0, 0, 0.3]), fae.AMBER, rng, n=7, length=5.0, core=0.5, r0=0.13,
                leaf_size=1.0, leaves=(fae.FERN, AUTUMN, fae.FERN_LT, "#a84a22"), leaf_at=(2, 4, 6, 7),
                curl=(0.5, 0.9))
    stag_skull_helm(sc, f)
    hp = f.hp
    sc.chain([hp(0, 1.0, -0.3), hp(0.2, 1.9, -1.3), hp(0.4, 2.3, -2.6), hp(0.3, 2.5, -3.7)], [0.5, 0.42, 0.34, 0.2],
             fae.MOSS, k=0.2, noise=(0.05, 7, 0))  # moss-green braid
    return f


DRUIDS = {"lg_druid": lg_druid, "sq_druid": sq_druid, "rd_druid": rd_druid, "mr_druid": mr_druid,
          "ct_druid": ct_druid, "fae_druid": fae_druid}
